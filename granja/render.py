"""Arma el video: fondo satisfying + tarjeta estilo Reddit + subtítulos palabra por palabra + voz + música."""
import random
import subprocess
import textwrap
import uuid
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

from . import config, fondos, musica, voz

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FUENTES = Path("/System/Library/Fonts/Supplemental")
FUENTE_NEGRITA = FUENTES / "Arial Bold.ttf"
FUENTE_ASS = "Arial Black"


def _fuente(tam):
    for ruta in (FUENTE_NEGRITA, Path("/Library/Fonts/Arial Bold.ttf"),
                 Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        if ruta.exists():
            return ImageFont.truetype(str(ruta), tam)
    return ImageFont.load_default()


def _tarjeta(titulo: str, subreddit: str, destino: Path):
    ancho = 920
    f_t, f_s, f_p = _fuente(46), _fuente(30), _fuente(28)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lineas = []
    for palabra in titulo.split():
        if lineas and tmp.textlength(lineas[-1] + " " + palabra, font=f_t) < ancho - 100:
            lineas[-1] += " " + palabra
        else:
            lineas.append(palabra)
    alto = 150 + len(lineas) * 62 + 100
    img = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, ancho - 1, alto - 1), 36, fill=(255, 255, 255, 245))
    d.ellipse((40, 36, 104, 100), fill=(255, 69, 0))
    d.text((72, 68), "r", font=_fuente(40), fill="white", anchor="mm")
    d.text((124, 48), f"r/{subreddit}", font=f_s, fill=(20, 20, 20))
    d.text((124, 84), "Publicado por u/anónimo · hace 3 h", font=f_p, fill=(110, 110, 110))
    y = 140
    for l in lineas:
        d.text((50, y), l, font=f_t, fill=(15, 15, 15))
        y += 62
    votos = f"{random.randint(2, 48)},{random.randint(0, 9)}k"
    coment = random.randint(300, 4800)
    d.text((50, alto - 70), f"▲ {votos}   ·   {coment} comentarios   ·   Compartir", font=f_p, fill=(90, 90, 90))
    img.save(destino)


def _t(seg: float) -> str:
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _ass(palabras, destino: Path, fin_total: float):
    cab = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n"
        "[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
        "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,"
        "MarginL,MarginR,MarginV,Encoding\n"
        f"Style: Base,{FUENTE_ASS},96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,9,3,5,60,60,0,1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    eventos = []
    grupo = 3
    for i in range(0, len(palabras), grupo):
        chunk = palabras[i:i + grupo]
        for k, p in enumerate(chunk):
            ini = p["t"]
            fin = chunk[k + 1]["t"] if k + 1 < len(chunk) else (
                palabras[i + grupo]["t"] if i + grupo < len(palabras) else min(p["fin"] + 0.3, fin_total))
            texto = " ".join(
                ("{\\c&H00D7FF&\\fscx112\\fscy112}" + q["w"].upper() + "{\\r}") if j == k else q["w"].upper()
                for j, q in enumerate(chunk)
            )
            eventos.append(f"Dialogue: 0,{_t(ini)},{_t(fin)},Base,,0,0,0,,{texto}")
    destino.write_text(cab + "\n".join(eventos) + "\n", encoding="utf-8")


def _run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r


def _duracion(ruta: Path) -> float:
    r = subprocess.run([FFMPEG, "-i", str(ruta)], capture_output=True, text=True)
    for linea in r.stderr.splitlines():
        if "Duration:" in linea:
            h, m, s = linea.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise RuntimeError("No pude leer la duración")


def renderizar(hist: dict) -> Path:
    id_ = uuid.uuid4().hex[:8]
    w = config.TRABAJO / id_
    w.mkdir(parents=True)
    texto = f"{hist['titulo']}. {hist['historia']}"
    palabras = voz.narrar(texto, hist["voz"], w / "voz.mp3")

    n_titulo = len(hist["titulo"].split())
    fin_titulo = palabras[min(n_titulo, len(palabras)) - 1]["fin"] + 0.3
    cuerpo = palabras[n_titulo:]
    dur = _duracion(w / "voz.mp3") + 0.7

    _tarjeta(hist["titulo"], hist["subreddit"], w / "tarjeta.png")
    _ass(cuerpo, w / "subs.ass", dur)
    pista = musica.elegir()
    fondo = fondos.elegir()

    if fondo:
        ini = random.uniform(0, 20)
        entrada_bg = ["-stream_loop", "-1", "-ss", f"{ini:.1f}", "-i", str(fondo)]
        filtro_bg = "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=brightness=-0.07:saturation=1.15[bg]"
    else:  # sin fondos descargados: degradé animado
        c = random.choice([("0x7b2ff7", "0xf107a3"), ("0x00c6ff", "0x0072ff"), ("0xf7971e", "0xffd200"), ("0x11998e", "0x38ef7d")])
        entrada_bg = ["-f", "lavfi", "-i", f"gradients=s=1080x1920:c0={c[0]}:c1={c[1]}:speed=0.03:rate=30"]
        filtro_bg = "[0:v]format=yuv420p[bg]"

    filtro = (
        f"{filtro_bg};"
        f"[bg][1:v]overlay=(W-w)/2:380:enable='between(t,0.15,{fin_titulo:.2f})'[v1];"
        f"[v1]ass=subs.ass:fontsdir={FUENTES}[v];"
        f"[2:a]volume=1.0[a1];[3:a]volume=0.13,afade=t=in:d=1.5[a2];"
        f"[a1][a2]amix=inputs=2:duration=first:normalize=0[a]"
    )
    salida = config.COLA / f"{id_}.mp4"
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           *entrada_bg, "-i", "tarjeta.png", "-i", "voz.mp3", "-stream_loop", "-1", "-i", str(pista),
           "-filter_complex", filtro, "-map", "[v]", "-map", "[a]",
           "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(salida)]
    _run(cmd, w)
    (config.COLA / f"{id_}.json").write_text(
        __import__("json").dumps({k: hist[k] for k in ("titulo", "descripcion", "hashtags", "subreddit")}, ensure_ascii=False)
    )
    for f in w.iterdir():
        f.unlink()
    w.rmdir()
    return salida
