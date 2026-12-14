"""Portadas diseñadas. TikTok usa el primer cuadro del video como portada, y en la grilla del perfil la muestra
recortada a 3:4 (la franja del medio). Cada video arranca con 2 cuadros de portada (0,07 s: en el feed casi no se ve;
en el perfil es lo que hace que alguien entre a mirar y siga la cuenta):
- de fondo, el momento más colorido del propio video, desenfocado y oscurecido (nada compite con el texto);
- arriba, una etiqueta con el formato (HISTORIA DE REDDIT, DILEMA, TRUCO PARA EL PARCIAL, PARTE 2/4);
- en el medio, el gancho en letras enormes con *una o dos palabras* resaltadas (el campo 'portada' del guion; si no
  hay, sale del título);
- abajo, el tema (menos en las historias de reddit: ahí el giro a la matemática es la sorpresa).
Mismo diseño en todos los videos: la grilla del perfil se ve como un canal, no como videos sueltos.
Uso suelto (para los videos que ya están en la cola): python -m granja.portadas"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from . import config
from .animacion import ACIDO, BLANCO, CIAN, NARANJA, NEGRO, ROSA, _barra, ancho_txt, txt

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1080, 1920
ARRIBA, ABAJO = 300, 1620  # dentro de la franja que se ve en la grilla del perfil (1080x1440 centrada), con margen
DURA = 0.07  # 2 cuadros a 30 fps
REDDIT = {"reddit_especial", "reddit_picante", "reddit_biblioteca", "reddit_joda"}


def _limpio(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def tema_corto(meta):
    """El tema que va abajo: lo que está antes de ':' en el título ('Regla de la cadena: el monstruo...'), si es corto."""
    for t in (_limpio(meta.get("titulo")), _limpio(meta.get("tema"))):
        if ":" in t:
            a = t.split(":", 1)[0].strip()
            if 3 <= len(a) <= 28 and len(a.split()) <= 4:
                return a.upper()
    a = _limpio(meta.get("tema"))
    return a.upper() if 3 <= len(a) <= 28 else ""


def etiquetas(meta):
    """(etiqueta de arriba, su color, línea de abajo)."""
    f = meta.get("formato") or ""
    parte = meta.get("parte") or None
    serie = f"PARTE {parte[0]}/{parte[1]}" if parte and parte[1] > 1 else ""
    tema = tema_corto(meta)
    if f in REDDIT:
        return "HISTORIA DE REDDIT", ROSA, ""
    if f == "dilema":
        return "DILEMA", CIAN, tema
    if meta.get("es_truco"):
        return "TRUCO PARA EL PARCIAL", ACIDO, " · ".join(x for x in (tema, serie) if x)
    if serie:
        return serie, NARANJA, tema
    return (tema or "MATEMÁTICA"), NARANJA, ""


def texto_de(meta):
    """El gancho de la portada: el campo 'portada' (con *palabras* para resaltar); si no hay, la historia del título
    (lo que va después de ':'), sin cortar frases a la mitad."""
    t = _limpio(meta.get("portada"))
    if not t:
        t = _limpio(meta.get("titulo"))
        if ":" in t and meta.get("formato") not in REDDIT:
            a, b = (x.strip() for x in t.split(":", 1))
            t = b if len(b.split()) >= 3 else a
        t = re.sub(r"\s*\(.*?\)\s*", " ", t).strip()
        ws = t.split()
        if len(ws) > 9:
            corte = re.split(r"[,.;!?]", t)[0].strip()
            t = corte if 3 <= len(corte.split()) <= 9 else " ".join(ws[:8]) + "…"
    t = t.rstrip(" .,;:").upper()
    if "*" not in t:  # sin marca: se resalta la palabra más larga (la que más dice)
        ws = t.split()
        if ws:
            k = max(range(len(ws)), key=lambda i: len(re.sub(r"\W", "", ws[i])))
            ws[k] = f"*{ws[k]}*"
            t = " ".join(ws)
    return t


def _tokens(t):
    """[(palabra, resaltada)]: '*una o varias palabras*' entre asteriscos van resaltadas."""
    out, dentro = [], False
    for w in t.split():
        abre, limpio = w.startswith("*"), w.strip("*")
        cierra = w.endswith("*") and (len(w) > 1 or not abre)
        if abre:
            dentro = True
        if limpio:
            out.append((limpio, dentro))
        if cierra:
            dentro = False
    return out


def _ancho(linea, tam):
    grupos = sum(1 for k, (_, r) in enumerate(linea) if r and (k == 0 or not linea[k - 1][1]))
    return sum(ancho_txt(w, tam) for w, _ in linea) + tam * 0.3 * (len(linea) - 1) + 32 * grupos


def _lineas(tokens, tam, maximo):
    lineas, actual = [], []
    for tok in tokens:
        if actual and _ancho(actual + [tok], tam) > maximo:
            lineas.append(actual)
            actual = [tok]
        else:
            actual = actual + [tok]
    if actual:
        lineas.append(actual)
    # sin viudas: una palabra sola abajo ('C') se lleva compañía del renglón de arriba si entra
    if len(lineas) >= 2 and len(lineas[-1]) == 1 and len(lineas[-2]) >= 3 and _ancho(lineas[-2][-1:] + lineas[-1], tam) <= maximo:
        lineas[-1] = lineas[-2][-1:] + lineas[-1]
        lineas[-2] = lineas[-2][:-1]
    return lineas


def _fondo(img):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(18))
    img = ImageEnhance.Color(img).enhance(1.4)
    a = np.asarray(img).astype(np.float32)
    yy = np.linspace(-1, 1, H)[:, None]
    xx = np.linspace(-1, 1, W)[None, :]
    f = (0.42 + 0.3 * np.abs(yy) ** 1.6) * (1 - 0.3 * np.clip(np.hypot(xx, yy) - 0.75, 0, 1))
    return Image.fromarray(np.clip(a * f[..., None], 0, 255).astype(np.uint8))


def _chip(d, texto, y, tam, fondo, maximo=900):
    while tam > 30 and ancho_txt(texto, tam) > maximo:
        tam -= 3
    a = ancho_txt(texto, tam) + 64
    _barra(d, W / 2 - a / 2, y, W / 2 + a / 2, y + tam * 1.7, fondo, NEGRO, 12)
    txt(d, (W / 2, y + tam * 0.85), texto, tam, NEGRO)


def componer(fondo, meta):
    """La portada (1080x1920) sobre un cuadro del video."""
    img = _fondo(fondo)
    d = ImageDraw.Draw(img)
    eti, col, abajo = etiquetas(meta)
    _chip(d, eti, ARRIBA + 30, 58, col)
    resalte = ROSA if col == ACIDO else ACIDO

    tokens = _tokens(texto_de(meta))
    arriba_txt, abajo_txt = ARRIBA + 200, ABAJO - (170 if abajo else 60)
    for tam in (168, 150, 134, 120, 108, 96, 86, 78, 70):
        lineas = _lineas(tokens, tam, 950)
        alto = len(lineas) * tam * 1.24
        if len(lineas) <= 5 and alto <= abajo_txt - arriba_txt and all(_ancho(l, tam) <= 1000 for l in lineas):
            break
    y = (arriba_txt + abajo_txt) / 2 - alto / 2 + tam * 0.62
    esp = tam * 0.3
    for linea in lineas:
        x = W / 2 - _ancho(linea, tam) / 2
        k = 0
        while k < len(linea):
            if linea[k][1]:  # grupo resaltado: un solo cartel detrás de las palabras seguidas
                j = k
                while j + 1 < len(linea) and linea[j + 1][1]:
                    j += 1
                ancho = sum(ancho_txt(w, tam) for w, _ in linea[k:j + 1]) + esp * (j - k)
                _barra(d, x, y - tam * 0.68, x + ancho + 32, y + tam * 0.66, resalte, NEGRO, 12)
                xx = x + 16
                for w, _ in linea[k:j + 1]:
                    txt(d, (xx, y), w, tam, NEGRO, ancla="l")
                    xx += ancho_txt(w, tam) + esp
                x += ancho + 32 + esp
                k = j + 1
            else:
                w = linea[k][0]
                txt(d, (x, y), w, tam, BLANCO, borde=max(8, tam // 11), borde_col=NEGRO, ancla="l")
                x += ancho_txt(w, tam) + esp
                k += 1
        y += tam * 1.24
    if abajo:
        _chip(d, abajo, ABAJO - 130, 46, BLANCO)
    return img


def _duracion(ruta):
    r = subprocess.run([FFMPEG, "-i", str(ruta)], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def _cuadro(ruta, t, carpeta):
    out = Path(carpeta) / f"c_{t:.2f}.png"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(ruta), "-frames:v", "1", "-vf", "scale=540:960", str(out)],
                   capture_output=True)
    return Image.open(out).convert("RGB") if out.exists() else None


def _colorido(img):
    """Cuánto color tiene el cuadro (métrica de Hasler-Süsstrunk más contraste): gana el más vistoso."""
    a = np.asarray(img.resize((180, 320)), dtype=float)
    rg = a[..., 0] - a[..., 1]
    yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    return float(np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean()) + 0.15 * a.std())


def mejor_fondo(ruta, carpeta, dur=None):
    """Entre 8 momentos del video (sin el arranque ni el cierre con el desafío), el más colorido."""
    dur = dur or _duracion(ruta)
    cs = [(t, _cuadro(ruta, t, carpeta)) for t in (dur * (0.12 + 0.1 * k) for k in range(8))]
    cs = [(t, c) for t, c in cs if c is not None]
    return max(cs, key=lambda tc: _colorido(tc[1]))[1] if cs else None


def poner(ruta, meta):
    """Pega la portada en los 2 primeros cuadros del video (re-codifica la imagen; el audio queda intacto).
    Devuelve True si la puso."""
    ruta = Path(ruta)
    dur = _duracion(ruta)
    if dur < 2:
        return False
    with tempfile.TemporaryDirectory() as tmp:
        fondo = mejor_fondo(ruta, tmp, dur)
        if fondo is None:
            return False
        tapa = Path(tmp) / "portada.png"
        componer(fondo, meta).save(tapa)
        salida = Path(tmp) / "con_portada.mp4"
        cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(ruta), "-i", str(tapa),
               "-filter_complex", f"[1:v]format=rgba[c];[0:v][c]overlay=0:0:enable='lt(t,{DURA})'[v]",
               "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "5M",
               "-bufsize", "10M", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(salida)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode or not salida.exists() or _duracion(salida) < dur - 0.3:
            print(f"[portada] falló en {ruta.name}: {r.stderr[-300:]}")
            return False
        if not ruta.exists():  # se publicó (y se borró) mientras tanto: no se resucita
            return False
        temporal = ruta.with_name(ruta.stem + ".portada.tmp")
        shutil.copyfile(salida, temporal)
        os.replace(temporal, ruta)  # cambio atómico: la cola nunca ve un video a medias
    return True


def _portadas_escritas():
    """{título: portada} de los guiones escritos a mano (para los videos que ya estaban en la cola)."""
    try:
        from . import biblioteca
        return {g["titulo"]: g["portada"] for g in biblioteca.LISTA if g.get("portada")}
    except Exception:  # noqa: BLE001
        return {}


def _escribir(ruta, datos):
    tmp = ruta.with_name(ruta.name + ".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False))
    os.replace(tmp, ruta)


def cola():
    """Pone portada a los videos de la cola que no tienen (conserva la fecha de cada uno: el orden no cambia)."""
    escritas, hechos = _portadas_escritas(), 0
    for v in sorted(config.COLA.glob("*.mp4"), key=lambda p: p.stat().st_mtime):
        j = v.with_suffix(".json")
        try:
            meta = json.loads(j.read_text())
            st = v.stat()
        except (OSError, ValueError):
            continue
        if meta.get("con_portada"):
            continue
        if not meta.get("portada") and meta.get("titulo") in escritas:
            meta["portada"] = escritas[meta["titulo"]]
        if poner(v, meta):
            meta["con_portada"] = True
            _escribir(j, meta)
            os.utime(v, (st.st_atime, st.st_mtime))
            os.utime(j, (st.st_atime, st.st_mtime))
            hechos += 1
            print(f"[portada] {v.name}: {texto_de(meta)}", flush=True)
    return hechos


if __name__ == "__main__":
    print(f"[portada] {cola()} videos con portada nueva", file=sys.stderr)
