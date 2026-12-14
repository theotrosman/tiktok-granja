"""Arma el video: animación propia + voz + subtítulos palabra por palabra + música."""
import json
import re
import subprocess
import uuid
from pathlib import Path

import imageio_ffmpeg

from . import config, sfx, voz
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
        "Style: Base,Arial Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,8,3,2,60,60,190,1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    ev, grupo = [], 3
    for i in range(0, len(palabras), grupo):
        chunk = palabras[i:i + grupo]
        for k, p in enumerate(chunk):
            fin = chunk[k + 1]["t"] if k + 1 < len(chunk) else (
                palabras[i + grupo]["t"] if i + grupo < len(palabras) else min(p["fin"] + 0.3, fin_total))
            texto = " ".join(
                ("{\\c&H00FFBE&\\fscx112\\fscy112}" + censurar(q["w"]).upper() + "{\\r}") if j == k else censurar(q["w"]).upper()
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


def renderizar(g, salida_dir=None, musica_vol=0.12):
    id_ = uuid.uuid4().hex[:8]
    w = config.TRABAJO / id_
    w.mkdir(parents=True)
    escenas = g["escenas"]
    texto = " ".join(e["narracion"] for e in escenas)
    palabras = voz.narrar(texto, g.get("voz", config.VOZ_NARRADOR), w / "voz.mp3", g.get("velocidad", "+10%"), g.get("tono", "+0Hz"))

    # cuándo empieza cada escena: según cuántas palabras tiene la narración anterior
    inicios, acum = [], 0
    for e in escenas:
        inicios.append(0.0 if not inicios else palabras[min(acum, len(palabras) - 1)]["t"] - 0.05)
        acum += len(e["narracion"].split())
    dur = _duracion(w / "voz.mp3") + 0.8
    _ass(palabras, w / "subs.ass", dur)
    an = Animador(escenas, inicios, dur, palabras, config.NOMBRE_CANAL, g.get("parte"), config.MARCA)

    destino = (salida_dir or config.COLA) / f"{id_}.mp4"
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
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(destino)]
    with open(w / "ffmpeg.log", "w") as log:
        proc = subprocess.Popen(cmd, cwd=w, stdin=subprocess.PIPE, stderr=log)
        try:
            for i in range(int(dur * FPS)):
                proc.stdin.write(an.cuadro(i / FPS).tobytes())
            proc.stdin.close()
        except BrokenPipeError:
            pass
        proc.wait()
    if proc.returncode:
        raise RuntimeError((w / "ffmpeg.log").read_text()[-1500:])
    destino.with_suffix(".json").write_text(json.dumps(
        {k: g.get(k) for k in ("titulo", "descripcion", "hashtags", "parte")}, ensure_ascii=False))
    for f in w.iterdir():
        f.unlink()
    w.rmdir()
    return destino
