"""Motor de animación propio. Estilo de la casa: TIPOGRAFÍA BRUTA sobre fondos hechos con fórmulas.

Fondos oscuros que se mueven despacio (conjuntos de Julia, ondas, túneles: matemática de verdad), mensajes en barras
negras y ácidas que entran de golpe, y un glitch corto solo en el hook y en los cortes. Nada de dibujitos.

Se dibuja con Pillow + numpy cuadro por cuadro (720x1280; se escala a 1080x1920 al codificar).
"""
import bisect
import math
import random
import re
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
NEGRO, BLANCO = (10, 10, 15), (246, 246, 240)
ACIDO, ROSA, CIAN, NARANJA = (190, 255, 0), (255, 64, 150), (0, 222, 255), (255, 150, 0)
ACENTOS = [ACIDO, ROSA, CIAN, NARANJA]

# ---------- tipografías con respaldo por carácter ----------
_S = Path("/System/Library/Fonts/Supplemental")
FAMILIAS = {
    "negra": [(_S / "Arial Black.ttf", 0), (_S / "Arial Unicode.ttf", 0)],
    "mono": [(_S / "Courier New Bold.ttf", 0), (Path("/System/Library/Fonts/Menlo.ttc"), 1), (_S / "Arial Unicode.ttf", 0)],
}
_DEJAVU = (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), 0)
_cmaps, _fonts = {}, {}


def _cmap(ruta, i):
    if (ruta, i) not in _cmaps:
        try:
            _cmaps[(ruta, i)] = set(TTFont(str(ruta), fontNumber=i, lazy=True).getBestCmap().keys())
        except Exception:
            _cmaps[(ruta, i)] = set()
    return _cmaps[(ruta, i)]


def _font(ruta, i, tam):
    if (ruta, i, tam) not in _fonts:
        _fonts[(ruta, i, tam)] = ImageFont.truetype(str(ruta), tam, index=i)
    return _fonts[(ruta, i, tam)]


def corridas(s, fam, tam):
    cadena = [c for c in FAMILIAS[fam] if c[0].exists()] or [_DEJAVU]
    out = []
    for ch in s:
        for ruta, i in cadena:
            if ord(ch) in _cmap(ruta, i) or (ruta, i) == cadena[-1]:
                f = _font(ruta, i, tam)
                break
        if out and out[-1][1] is f:
            out[-1][0] += ch
        else:
            out.append([ch, f])
    return out


def ancho_txt(s, tam, fam="negra"):
    return sum(f.getlength(t) for t, f in corridas(str(s), fam, tam))


def txt(d, xy, s, tam, fill=BLANCO, fam="negra", borde=0, borde_col=NEGRO, ancla="m"):
    runs = corridas(str(s), fam, tam)
    ancho = sum(f.getlength(t) for t, f in runs)
    x, y = xy
    x0 = x - ancho / 2 if ancla == "m" else (x if ancla == "l" else x - ancho)
    yb = y + tam * 0.34
    for t, f in runs:
        d.text((x0, yb), t, font=f, fill=fill, anchor="ls", stroke_width=borde, stroke_fill=borde_col)
        x0 += f.getlength(t)
    return ancho


def envolver(s, tam, maximo, fam="negra"):
    lineas, actual = [], ""
    for palabra in str(s).split():
        prueba = (actual + " " + palabra).strip()
        if actual and ancho_txt(prueba, tam, fam) > maximo:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    if actual:
        lineas.append(actual)
    return lineas or [""]


# ---------- utilidades ----------
def c01(x):
    return max(0.0, min(1.0, x))


def pop(x):
    x = c01(x)
    c1 = 1.70158
    return max(0.0, 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2)


def suave(x):
    x = c01(x)
    return 1 - (1 - x) ** 3


def pegar(img, capa, centro, ang=0.0, esc=1.0):
    if esc <= 0.02:
        return
    if ang:
        capa = capa.rotate(ang, resample=Image.BICUBIC, expand=True)
    if esc != 1:
        capa = capa.resize((max(1, int(capa.width * esc)), max(1, int(capa.height * esc))), Image.BILINEAR)
    img.paste(capa, (int(centro[0] - capa.width / 2), int(centro[1] - capa.height / 2)), capa)


def tramo(pts, frac):
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    objetivo, acum, out = sum(seg) * c01(frac), 0.0, [pts[0]]
    for i, s in enumerate(seg):
        if acum + s >= objetivo:
            k = (objetivo - acum) / s if s else 0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k))
            return out
        out.append(pts[i + 1])
        acum += s
    return out


def linea(d, pts, col, w):
    """Línea con un resplandor suave (tres pasadas)."""
    d.line(pts, fill=tuple(int(c * 0.28) for c in col), width=w * 3, joint="curve")
    d.line(pts, fill=tuple(int(c * 0.65) for c in col), width=int(w * 1.6), joint="curve")
    d.line(pts, fill=col, width=w, joint="curve")


# ---------- fondos con fórmulas ----------
SW, SH = 216, 384
_X, _Y = np.meshgrid(np.linspace(-1, 1, SW), np.linspace(-SH / SW, SH / SW, SH))
_PAL = [(0.00, 0.12, 0.25), (0.30, 0.45, 0.60), (0.80, 0.90, 0.30), (0.55, 0.20, 0.35)]


def _pal(v, k):
    return 0.5 + 0.5 * np.cos(6.28318 * (v[..., None] + np.array(_PAL[k % 4])))


def sh_julia(t, k):
    c = 0.7885 * np.exp(1j * (0.35 * t + k))
    z = (_X + 1j * _Y) * 1.25
    n = np.zeros(z.shape)
    for _ in range(14):
        m = np.abs(z) < 2.0
        z = np.where(m, z * z + c, z)
        n += m
    return _pal(n / 14 + 0.05 * t, k)


def sh_ondas(t, k):
    x, y = _X * 1.6, _Y * 1.6
    for j in range(3):
        x = x + 0.45 * np.sin(1.9 * y + t * 0.7 + j)
        y = y + 0.45 * np.sin(1.4 * x - t * 0.5 + j * 2)
    return _pal(0.5 * np.sin(3 * x) + 0.5 * np.sin(3 * y) + 0.05 * t, k)


def sh_anillos(t, k):
    s = 0
    for j in range(3):
        s = s + np.sin(16 * np.hypot(_X - 0.7 * math.sin(t * 0.4 + j * 2.1), _Y - 1.1 * math.cos(t * 0.35 + j * 1.7)) - 2.6 * t)
    return _pal(s * 0.2 + 0.5, k)


def sh_tunel(t, k):
    r = np.hypot(_X, _Y * 0.8) + 1e-3
    a = np.arctan2(_Y, _X)
    v = 0.35 / r + 0.5 * t
    return _pal(0.25 * v + 0.25 * np.sin(a * 5 + v * 6), k) * np.clip(r * 1.8, 0.3, 1)[..., None]


SHADERS = [sh_julia, sh_ondas, sh_anillos, sh_tunel]


def fondo(t, i):
    arr = SHADERS[i % 4](t, i // 4 + i)
    return Image.fromarray((np.clip(arr * 0.42, 0, 1) * 255).astype("uint8")).resize((W, H), Image.BILINEAR)


_YY, _XX = np.mgrid[0:H, 0:W]
_VIG = (1 - 0.4 * (((_XX - W / 2) / (W / 2)) ** 2 + ((_YY - H / 2) / (H / 2)) ** 2) / 2).astype(np.float32)[..., None]


def post(img, t, glitch, i):
    """Viñeta siempre; separación de colores y cortes horizontales solo cuando hay glitch (hook y cambios de escena)."""
    a = np.asarray(img).astype(np.float32)
    rng = np.random.default_rng(int(t * 24) * 31 + i)
    if glitch > 0.35:
        for _ in range(int(1 + glitch * 3)):
            y0, h = int(rng.integers(0, H - 100)), int(rng.integers(8, 70))
            a[y0:y0 + h] = np.roll(a[y0:y0 + h], int(rng.integers(-50, 50) * min(glitch * 1.4, 1.2)), axis=1)
    dx = int(1 + glitch * 12)
    a[..., 0] = np.roll(a[..., 0], dx, axis=1)
    a[..., 2] = np.roll(a[..., 2], -dx, axis=1)
    return Image.fromarray(np.clip(a * _VIG, 0, 255).astype(np.uint8))


# ---------- escenas ----------
def _barra(d, x0, y0, x1, y1, relleno, sombra_col, off=9):
    d.rectangle((x0 + off, y0 + off, x1 + off, y1 + off), fill=sombra_col)
    d.rectangle((x0, y0, x1, y1), fill=relleno)


def esc_texto_grande(img, d, v, p, tl, col, t, i):
    s = str(v.get("texto", "")).upper()
    tam, lineas = 56, [s]
    for tam in (116, 100, 88, 76, 64, 54):
        lineas = envolver(s, tam, 590)
        if len(lineas) <= 4:
            break
    palabras = [l.split() for l in lineas]
    total = sum(len(x) for x in palabras)
    visibles = max(1, math.ceil(total * suave(tl / 0.4)))
    alto = len(lineas) * int(tam * 1.5) + 70
    capa = Image.new("RGBA", (W, alto), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    for k, ws in enumerate(palabras):
        n = min(len(ws), visibles)
        visibles -= n
        if n <= 0:
            break
        l = " ".join(ws[:n])
        a = ancho_txt(l, tam)
        cy = 40 + tam * 0.75 + k * tam * 1.5
        oscuro = k % 2 == 0
        _barra(dc, W / 2 - a / 2 - 24, cy - tam * 0.68, W / 2 + a / 2 + 24, cy + tam * 0.68,
               NEGRO if oscuro else col, col if oscuro else BLANCO)
        txt(dc, (W / 2, cy), l, tam, BLANCO if oscuro else NEGRO)
    r = random.Random(int(t * 24))
    sh = max(0, 1 - tl / 0.35) * 14
    pegar(img, capa, (W // 2 + r.uniform(-sh, sh), 560 + r.uniform(-sh, sh)), math.sin(t * 2.0) * 1.3,
          pop(tl / 0.3) * (1 + 0.02 * math.sin(t * 4)))


def esc_ecuacion(img, d, v, p, tl, col, t, i):
    lineas = [str(x) for x in v.get("lineas", [])][:4] or ["?"]
    n = len(lineas)
    for k, l in enumerate(lineas):
        ini = k / (n + 0.4) * 0.8
        r = c01((p - ini) / 0.14)
        if r <= 0:
            continue
        ultima = k == n - 1
        tam = 78 if ultima else 64
        while tam > 30 and ancho_txt(l, tam, "mono") > 560:
            tam -= 4
        y = 360 + k * 150
        capa = Image.new("RGBA", (W, 130), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        a = ancho_txt(l, tam, "mono")
        _barra(dc, W / 2 - a / 2 - 30, 14, W / 2 + a / 2 + 30, 116, col if ultima else NEGRO, BLANCO if ultima else col, 8)
        txt(dc, (W / 2, 66), l, tam, NEGRO if ultima else BLANCO, "mono")
        x1 = W / 2 - a / 2 - 30 + (a + 60) * suave(r) + 12
        recorte = capa.crop((0, 0, int(x1), 130))
        img.paste(recorte, (0, int(y - 66)), recorte)


def _seguro(expr):
    expr = str(expr).replace("^", "**").replace("π", "pi")
    if len(expr) > 60 or not re.fullmatch(r"[0-9a-z+\-*/(). ,_]*", expr):
        return None
    return expr


def _calcular(v):
    v["_xy"] = None
    expr = _seguro(v.get("expr", "x"))
    if not expr:
        return
    try:
        x0, x1 = float(v.get("xmin", -3)), float(v.get("xmax", 3))
        xs = np.linspace(x0, x1, 240)
        ns = {n: getattr(np, n) for n in ("sin", "cos", "tan", "exp", "log", "sqrt", "abs", "pi", "e")}
        ns["x"] = xs
        with np.errstate(all="ignore"):
            ys = np.asarray(eval(expr, {"__builtins__": {}}, ns), dtype=float) * np.ones_like(xs)
        ok = np.isfinite(ys)
        if ok.sum() > 10:
            lo, hi = np.percentile(ys[ok], [3, 97])
            if hi - lo < 1e-6:
                lo, hi = lo - 1, hi + 1
            m = (hi - lo) * 0.15
            v["_xy"] = (xs, ys, x0, x1, lo - m, hi + m)
    except Exception:
        v["_xy"] = None


def esc_grafico(img, d, v, p, tl, col, t, i):
    if "_xy" not in v:
        _calcular(v)
    if v["_xy"] is None:
        return esc_texto_grande(img, d, {"texto": v.get("expr", "?")}, p, tl, col, t, i)
    xs, ys, x0, x1, lo, hi = v["_xy"]
    L, R, T, B = 80, 650, 300, 860
    tx = lambda x: L + (x - x0) / (x1 - x0) * (R - L)
    ty = lambda y: B - (y - lo) / (hi - lo) * (B - T)
    d.rectangle((L - 26, T - 26, R + 26, B + 26), fill=(8, 8, 14), outline=col, width=4)
    for k in range(1, 6):
        d.line((L + k * (R - L) / 6, T, L + k * (R - L) / 6, B), fill=(36, 40, 58), width=1)
        d.line((L, T + k * (B - T) / 6, R, T + k * (B - T) / 6), fill=(36, 40, 58), width=1)
    if x0 < 0 < x1:
        d.line((tx(0), T, tx(0), B), fill=(160, 160, 175), width=3)
    if lo < 0 < hi:
        d.line((L, ty(0), R, ty(0)), fill=(160, 160, 175), width=3)
    n = max(2, int(len(xs) * suave(p / 0.85)))
    pts = [(tx(xs[j]), min(max(ty(ys[j]), T - 10), B + 10)) for j in range(n) if np.isfinite(ys[j])]
    if v.get("area") and len(pts) > 1:
        base = min(max(ty(0), T), B) if lo < 0 < hi else B
        for (x, y) in pts[::2]:
            d.line((x, base, x, y), fill=tuple(int(c * 0.45) for c in ROSA), width=5)
    if len(pts) > 1:
        linea(d, pts, col, 7)
        x, y = pts[-1]
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=BLANCO)
    e = "y = " + str(v.get("expr", "")).replace("**", "^").replace("*", "·")
    a = ancho_txt(e, 44, "mono")
    _barra(d, W / 2 - a / 2 - 22, 196, W / 2 + a / 2 + 22, 262, NEGRO, col, 7)
    txt(d, (W / 2, 229), e, max(10, int(44 * min(pop(tl / .4), 1.1))), BLANCO, "mono")


def esc_numero(img, d, v, p, tl, col, t, i):
    try:
        a, b = float(v.get("desde", 0)), float(v.get("hasta", 100))
    except (TypeError, ValueError):
        a, b = 0, 100
    x = a + (b - a) * suave(p / 0.8)
    s = f"{int(round(x)):,}".replace(",", ".")
    tam = 210 if len(s) <= 4 else (160 if len(s) <= 6 else 112)
    tam = max(10, int(tam * (1 + 0.04 * math.sin(t * 9) * (1 if p < 0.85 else 0))))
    txt(d, (W / 2 + 9, 559), s, tam, col, "negra", borde=0)
    txt(d, (W / 2, 550), s, tam, BLANCO, "negra", borde=8, borde_col=NEGRO)
    for k, l in enumerate(envolver(str(v.get("etiqueta", "")).upper(), 40, 560, "mono")[:3]):
        a = ancho_txt(l, 40, "mono")
        _barra(d, W / 2 - a / 2 - 18, 720 + k * 78 - 34, W / 2 + a / 2 + 18, 720 + k * 78 + 34, NEGRO, col, 6)
        txt(d, (W / 2, 720 + k * 78), l, 40, BLANCO, "mono")


def esc_figura(img, d, v, p, tl, col, t, i):
    forma = str(v.get("forma", "triangulo"))
    et = [str(e) for e in v.get("etiquetas", [])] + ["", "", "", ""]
    ang = math.sin(t * 0.8) * 0.07

    def rot(pt, c=(W / 2, 560)):
        x, y = pt[0] - c[0], pt[1] - c[1]
        return (c[0] + x * math.cos(ang) - y * math.sin(ang), c[1] + x * math.sin(ang) + y * math.cos(ang))

    def chip(xy, s, k):
        q = pop((p - 0.2 - k * 0.16) / 0.12)
        if not s or q <= 0:
            return
        a = max(70, ancho_txt(s, 38, "mono") + 36) * min(q, 1.1)
        _barra(d, xy[0] - a / 2, xy[1] - 30, xy[0] + a / 2, xy[1] + 30, ROSA if k == 2 else NEGRO, col, 5)
        txt(d, xy, s, max(10, int(38 * min(q, 1.1))), BLANCO, "mono")

    if forma == "circulo":
        cx, cy, r = W // 2, 560, 220
        pts = [(cx + r * math.cos(a / 60 * 2 * math.pi - math.pi / 2), cy + r * math.sin(a / 60 * 2 * math.pi - math.pi / 2)) for a in range(61)]
        linea(d, tramo(pts, p / 0.6), col, 8)
        if p > 0.6:
            k = suave((p - 0.6) / 0.2)
            linea(d, [(cx, cy), (cx + r * k, cy)], BLANCO, 6)
            d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=BLANCO)
            chip((cx + r / 2, cy - 54), et[0], 2)
        return
    if forma == "cuadrado":
        pts = [rot(q) for q in [(180, 340), (540, 340), (540, 700), (180, 700), (180, 340)]]
        pos = [rot(q) for q in [(360, 290), (610, 520), (360, 750), (110, 520)]]
    else:
        pts = [rot(q) for q in [(130, 800), (590, 800), (130, 380), (130, 800)]]
        pos = [rot(q) for q in [(360, 866), (80, 590), (420, 540)]]
    linea(d, tramo(pts, p / 0.7), col, 8)
    for k, xy in enumerate(pos):
        chip(xy, et[k], k)


def esc_lista(img, d, v, p, tl, col, t, i):
    items = [str(x) for x in v.get("items", [])][:4] or ["?"]
    n = len(items)
    for k, it in enumerate(items):
        q = pop((p - k / n * 0.8) / 0.15)
        if q <= 0:
            continue
        tam = 42
        while tam > 24 and ancho_txt(it, tam, "mono") > 480:
            tam -= 3
        capa = Image.new("RGBA", (640, 120), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        _barra(dc, 10, 12, 620, 100, NEGRO, col, 8)
        dc.rectangle((26, 36, 66, 76), fill=col)
        txt(dc, (92, 56), it, tam, BLANCO, "mono", ancla="l")
        pegar(img, capa, (W // 2, 380 + k * 150), 0, min(q, 1.06))


ESCENAS = {"texto_grande": esc_texto_grande, "ecuacion": esc_ecuacion, "grafico": esc_grafico,
           "numero": esc_numero, "figura": esc_figura, "lista": esc_lista}


# ---------- elementos fijos ----------
def _reaccion(img, texto, tl, t, lado):
    """Sticker de reacción (BOOM, ¿QUÉ?...) que entra de golpe y tiembla."""
    q = pop(tl / 0.22)
    if not texto or q <= 0:
        return
    tam = 54
    while tam > 22 and ancho_txt(texto, tam) > 300:
        tam -= 4
    a = ancho_txt(texto, tam) + 50
    capa = Image.new("RGBA", (int(a) + 30, 120), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    _barra(dc, 8, 8, int(a) + 8, 96, ACIDO, ROSA, 9)
    txt(dc, (8 + a / 2, 52), texto, tam, NEGRO)
    r = random.Random(int(t * 24) + 5)
    cx = 190 if lado == 0 else W - 190
    pegar(img, capa, (cx + r.uniform(-4, 4), 200 + r.uniform(-4, 4)), (-7 if lado == 0 else 7) + r.uniform(-3, 3), min(q, 1.12))


def _hud(img, t, fin, canal, parte, col):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W * c01(t / fin), 6), fill=col)
    if parte:
        a = ancho_txt(f"PARTE {parte[0]}/{parte[1]}", 28, "mono") + 30
        d.rectangle((30, 40, 30 + a, 84), fill=BLANCO)
        txt(d, (45, 62), f"PARTE {parte[0]}/{parte[1]}", 28, NEGRO, "mono", ancla="l")
    tam = 24
    while tam > 14 and ancho_txt(canal.upper(), tam, "mono") > 330:
        tam -= 2
    txt(d, (W - 34, 62), canal.upper(), tam, BLANCO, "mono", borde=3, ancla="r")


def _camara(img, t, pulso):
    """La cámara nunca está quieta: deriva despacio y late con la voz."""
    z = 1.06 + 0.02 * math.sin(t * 0.8) + 0.018 * pulso
    th = math.radians(0.7 * math.sin(t * 0.6))
    px, py = 9 * math.sin(t * 0.5), 7 * math.cos(t * 0.57)
    cx, cy = W / 2, H / 2
    a, b = math.cos(th) / z, -math.sin(th) / z
    dd, e = math.sin(th) / z, math.cos(th) / z
    return img.transform((W, H), Image.AFFINE, (a, b, cx + px - a * cx - b * cy, dd, e, cy + py - dd * cx - e * cy), Image.BILINEAR)


def _capa_marca(texto):
    """Marca de agua chica y translúcida, arriba a la derecha."""
    capa = Image.new("RGBA", (360, 40), (0, 0, 0, 0))
    txt(ImageDraw.Draw(capa), (350, 20), texto, 24, BLANCO, "mono", ancla="r")
    capa.putalpha(capa.split()[3].point(lambda a: int(a * 0.45)))
    return capa


class Animador:
    def __init__(self, escenas, inicios, fin, palabras, nombre_canal, parte=None, marca=None):
        self.escenas, self.inicios, self.fin, self.palabras = escenas, inicios, fin, palabras
        self.canal, self.parte = nombre_canal, parte
        self.starts = sorted(w["t"] for w in palabras)
        self.marca = _capa_marca(marca) if marca else None

    def _idx(self, t):
        i = 0
        for k, s in enumerate(self.inicios):
            if t >= s:
                i = k
        return i

    def cuadro(self, t):
        i = self._idx(t)
        esc = self.escenas[i]
        ini = self.inicios[i]
        fin = self.inicios[i + 1] if i + 1 < len(self.inicios) else self.fin
        p, tl = c01((t - ini) / max(0.1, fin - ini)), t - ini
        col = ACENTOS[i % 4]
        k_ = bisect.bisect_right(self.starts, t) - 1
        pulso = math.exp(-(t - self.starts[k_]) * 9) if k_ >= 0 else 0.0

        img = fondo(t * 0.6, i)
        d = ImageDraw.Draw(img)
        random.seed(int(t * 24))
        vis = esc.get("visual", {})
        ESCENAS.get(vis.get("tipo"), esc_texto_grande)(img, d, vis, p, tl, col, t, i)
        _reaccion(img, esc.get("reaccion"), tl, t, i % 2)
        img = _camara(img, t, pulso)
        _hud(img, t, self.fin, self.canal, self.parte, col)
        # glitch: fuerte en el hook, corto en cada corte, un poquito con cada palabra
        glitch = 0.5 * math.exp(-tl * 12) + 0.12 * pulso + (0.9 * math.exp(-tl * 4) if i == 0 else 0.0)
        img = post(img, t, glitch, i)
        if i == 0 and tl < 0.22:  # el video arranca como señal que se sintoniza
            ruido = Image.fromarray((np.random.default_rng(int(t * 60)).random((H // 4, W // 4)) * 255).astype("uint8")).resize((W, H)).convert("RGB")
            img = Image.blend(ruido, img, tl / 0.22)
        elif tl < 0.05:
            img = Image.blend(img, Image.new("RGB", (W, H), BLANCO), 0.35)
        if self.marca is not None:
            img.paste(self.marca, (W - 372, 104), self.marca)
        return img
