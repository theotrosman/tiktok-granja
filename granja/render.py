"""Arma el video: animación propia + voz + subtítulos palabra por palabra + música."""
import json
import random
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path

import imageio_ffmpeg

from . import config, sfx, voz
from PIL import Image

from .animacion import Animador, H, W

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FUENTES = Path("/System/Library/Fonts/Supplemental")
FPS = 30


def _t(seg):
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _ass(palabras, destino, fin_total):
    cab = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n"
        "[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
        "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,"
        "MarginL,MarginR,MarginV,Encoding\n"
        "Style: Base,Arial Black,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,130,130,490,1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    ev, grupos, actual = [], [], []
    for q in palabras:  # grupos de hasta 3 palabras y 20 letras: que el renglón entre siempre en la pantalla
        letras = sum(len(x["w"]) for x in actual) + len(q["w"])
        if actual and (len(actual) >= 3 or letras > 20):
            grupos.append(actual)
            actual = []
        actual.append(q)
    if actual:
        grupos.append(actual)
    for gi, chunk in enumerate(grupos):
        for k, p in enumerate(chunk):
            fin = chunk[k + 1]["t"] if k + 1 < len(chunk) else (
                grupos[gi + 1][0]["t"] if gi + 1 < len(grupos) else min(p["fin"] + 0.3, fin_total))
            texto = " ".join(
                ("{\\c&H00FFBE&\\fscx110\\fscy110}" + censurar(q["w"]).upper() + "{\\r}") if j == k else censurar(q["w"]).upper()
                for j, q in enumerate(chunk))
            ev.append(f"Dialogue: 0,{_t(p['t'])},{_t(fin)},Base,,0,0,0,,{texto}")
    destino.write_text(cab + "\n".join(ev) + "\n", encoding="utf-8")


MALAS = re.compile(
    r"^(put[oa]s?|mierda|carajo|pelotud[oa]s?|bolud[oa]s?|forr[oa]s?|conchud[oa]s?|concha|verga|culo|cag[aoá]\w*|garch\w*|pij[ao]|chota|"
    r"mogolic\w*|idiota|imbecil|estupid[oa]|hdp)$", re.I)


def censurar(w):
    """Las groserías se ven como P**** en los subtítulos (la voz no se toca)."""
    m = re.match(r"^(\W*)(\w+)(\W*)$", w, re.U)
    if not m:
        return w
    a, nucleo, b = m.groups()
    if MALAS.match(nucleo):
        nucleo = nucleo[0] + "*" * (len(nucleo) - 1)
    return a + nucleo + b


def _duracion(ruta):
    r = subprocess.run([FFMPEG, "-i", str(ruta)], capture_output=True, text=True)
    for linea in r.stderr.splitlines():
        if "Duration:" in linea:
            h, m, s = linea.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise RuntimeError("No pude leer la duración")


FONDOS = config.RAIZ / "assets" / "fondos"


def clips_de_fondo():
    """Videos de fondo que pone el usuario (gameplays, parkour, lo que sea) en assets/fondos/."""
    FONDOS.mkdir(parents=True, exist_ok=True)
    return sorted(p for p in FONDOS.iterdir() if p.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv"))


class _Lector:
    """Lee un video de fondo cuadro por cuadro (en loop, desde un punto al azar), ya recortado a vertical."""

    def __init__(self, ruta, inicio):
        self.p = subprocess.Popen(
            [FFMPEG, "-loglevel", "error", "-stream_loop", "-1", "-ss", f"{inicio:.2f}", "-i", str(ruta), "-an",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def __call__(self):
        b = self.p.stdout.read(W * H * 3)
        return Image.frombytes("RGB", (W, H), b) if len(b) == W * H * 3 else Image.new("RGB", (W, H), (20, 20, 25))

    def cerrar(self):
        self.p.kill()
        self.p.wait()


ROLES = [("economista", r"economista|repartidor|cajero"), ("abogado", r"abogado|constructora"), ("seguro", r"del seguro|vendedor de seguros|seguros"),
         ("intendente", r"intendente"), ("comite", r"comit[eé]"), ("yo", r"\b(yo|me|mi|nos|fuimos|probé|medí|descubrí|expliqué|abrí)\b")]


def asignar_elenco(escenas):
    """Pone 'quien' a cada personaje de las escenas 3D según a quién nombra la narración, así el economista es siempre
    el mismo muñeco con su traje y la gente lo reconoce. Sin nadie nombrado, sigue el elenco de la escena anterior."""
    anterior = ["yo"]
    for e in escenas:
        v = e.get("visual")
        if not isinstance(v, dict) or v.get("tipo") != "pueblo3d":
            continue
        pe = v.get("personajes", 3)
        if not isinstance(pe, list):
            n = max(1, min(6, int(pe or 3) if str(pe).isdigit() else 3))
            pe = [{"x": (1 if k % 2 else -1) * (2.6 + 1.5 * (k // 2)), "z": 1 + 1.1 * (k % 3)} for k in range(n)]
            v["personajes"] = pe
        txt = str(e.get("narracion", "")).lower()
        hits = []
        for j, (rol, rx) in enumerate(ROLES):
            m = re.search(rx, txt)
            if m:
                hits += [(m.start(), j, i, r) for i, r in enumerate(["economista", "abogado", "seguro"] if rol == "comite" else [rol])]
        nombrados = list(dict.fromkeys(h[3] for h in sorted(hits)))
        # los nombrados primero; los lugares que sobran, para los que venían en la escena anterior y para mí
        elenco = list(dict.fromkeys(nombrados + anterior + ["yo"]))
        for k, p in enumerate(pe):
            if isinstance(p, dict) and not p.get("quien") and k < len(elenco):
                p["quien"] = elenco[k]
        if nombrados:
            anterior = nombrados
    return escenas


def portada(g):
    """Título corto para los primeros segundos: la parte después de ':' del título (la historia), o el título entero."""
    t = str(g.get("portada") or g.get("titulo") or "").strip()
    t = t.split(":", 1)[1].strip() if ":" in t else t
    return t[:48] or None


def renderizar(g, salida_dir=None, musica_vol=0.12):
    id_ = uuid.uuid4().hex[:8]
    w = config.TRABAJO / id_
    w.mkdir(parents=True)
    try:
        return _renderizar(g, w, id_, salida_dir)
    finally:  # aunque falle, no quedan carpetas de trabajo colgadas
        shutil.rmtree(w, ignore_errors=True)


def _renderizar(g, w, id_, salida_dir):
    escenas = asignar_elenco(g["escenas"])
    v0 = escenas[0].get("visual") if escenas else None
    if isinstance(v0, dict) and v0.get("tipo") == "pueblo3d":  # el primer cuadro ya se mueve: la cámara se acerca de golpe al narrador
        cam = v0.get("camara")
        resto = [c for c in (cam if isinstance(cam, list) else [cam]) if c and c != "crash"]
        v0["camara"] = ["crash"] + resto[:1]
    texto = " ".join(e["narracion"] for e in escenas)
    for intento in range(4):  # el servicio de voz a veces devuelve un audio vacío: se reintenta antes de rendirse
        palabras = voz.narrar(texto, g.get("voz", config.VOZ_NARRADOR), w / "voz.mp3", g.get("velocidad", "+10%"), g.get("tono", "+0Hz"))
        try:
            if palabras and _duracion(w / "voz.mp3") > 1:
                break
        except RuntimeError:
            pass
        time.sleep(5 * (intento + 1))
    else:
        raise RuntimeError("el servicio de voz no devolvió audio después de 4 intentos")

    # cuándo empieza cada escena: según cuántas palabras tiene la narración anterior
    inicios, acum = [], 0
    for e in escenas:
        inicios.append(0.0 if not inicios else palabras[min(acum, len(palabras) - 1)]["t"] - 0.05)
        acum += len(e["narracion"].split())
    dur = _duracion(w / "voz.mp3") + 0.4
    _ass(palabras, w / "subs.ass", dur)
    fondo, lector = g.get("fondo", "formulas"), None
    if fondo == "clip":
        clip = random.choice(clips_de_fondo())
        ini = random.uniform(0, max(0.0, _duracion(clip) - dur - 2))
        lector = _Lector(clip, ini)
        try:  # crédito del creador del fondo (las licencias CC BY lo piden)
            cred = json.loads((FONDOS / "creditos.json").read_text()).get(clip.stem)
            if cred and "Fondo:" not in g["descripcion"]:
                g["descripcion"] = f"{g['descripcion']} · Fondo: {cred}"
        except (OSError, ValueError):
            pass
    an = Animador(escenas, inicios, dur, palabras, config.NOMBRE_CANAL, g.get("parte"), config.MARCA, fondo, lector, portada(g))

    destino = (salida_dir or config.COLA) / f"{id_}.mp4"
    parcial = w / "salida.mp4"  # se arma en la carpeta de trabajo y recién completo pasa a la cola
    eventos = sfx.plan(escenas, inicios, dur)
    audio = "[1:a]volume=1.0[a]"
    if eventos:
        partes = ["[1:a]volume=1.0[v0]"]
        for k, (seg, ruta, vol) in enumerate(eventos):
            ms = int(seg * 1000)
            partes.append(f"[{k + 2}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms},volume={vol}[s{k}]")
        etiquetas = "[v0]" + "".join(f"[s{k}]" for k in range(len(eventos)))
        audio = ";".join(partes) + f";{etiquetas}amix=inputs={len(eventos) + 1}:duration=first:normalize=0[a]"
    filtro = (
        f"[0:v]scale=1080:1920:flags=lanczos,ass=subs.ass:fontsdir={FUENTES}[v];"
        + audio
    )
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "voz.mp3", *[x for e in eventos for x in ("-i", str(e[1]))],
           "-filter_complex", filtro, "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-maxrate", "4M", "-bufsize", "8M", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "salida.mp4"]
    with open(w / "ffmpeg.log", "w") as log:
        proc = subprocess.Popen(cmd, cwd=w, stdin=subprocess.PIPE, stderr=log)
        try:
            for i in range(int(dur * FPS)):
                proc.stdin.write(an.cuadro(i / FPS).tobytes())
            proc.stdin.close()
        except BrokenPipeError:
            pass
        proc.wait()
        if lector:
            lector.cerrar()
    if proc.returncode:
        raise RuntimeError((w / "ffmpeg.log").read_text()[-1500:])
    destino.with_suffix(".json").write_text(json.dumps(
        {k: g.get(k) for k in ("titulo", "descripcion", "hashtags", "parte", "formato", "fondo", "voz", "tema", "hook")}, ensure_ascii=False))
    shutil.move(str(parcial), str(destino))  # el mp4 aparece en la cola al final: nunca hay videos a medias
    return destino
