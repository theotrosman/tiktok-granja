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
    gris = arr.mean(axis=2, keepdims=True)
    arr = gris * 0.4 + arr * 0.6  # menos saturado: que el fondo no compita con lo que se explica
    return Image.fromarray((np.clip(arr * 0.34, 0, 1) * 255).astype("uint8")).resize((W, H), Image.BILINEAR)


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
    for tam in (104, 92, 80, 70, 60, 50, 44, 38):
        lineas = envolver(s, tam, 470)
        if len(lineas) * int(tam * 1.5) <= 470 and max(ancho_txt(l, tam) for l in lineas) <= 600:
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
    pegar(img, capa, (W // 2 + r.uniform(-sh, sh), 580 + r.uniform(-sh, sh)), math.sin(t * 2.0) * 1.3,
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
        while tam > 22 and ancho_txt(l, tam, "mono") > 470:
            tam -= 3
        while len(l) > 4 and ancho_txt(l, tam, "mono") > 470:  # último recurso: nunca se sale de la pantalla
            l = l[:-2].rstrip() + "…"
        y = 330 + k * 140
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
    L, R, T, B = 100, 600, 300, 800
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
    # los saltos y las asíntotas no se unen con una raya: la curva se corta donde la función pega un salto
    tramos = [[]]
    for q in pts:
        if tramos[-1] and abs(q[1] - tramos[-1][-1][1]) > 0.4 * (B - T):
            tramos.append([])
        tramos[-1].append(q)
    for k, tramo in enumerate(tramos):
        if len(tramo) > 1:
            linea(d, tramo, col, 7)
        if len(tramos) > 1 and tramo:  # bolitas abiertas en los bordes del salto (ahí la función no llega)
            for x, y in ([tramo[-1]] if k < len(tramos) - 1 else []) + ([tramo[0]] if k > 0 else []):
                if T < y < B:
                    d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(8, 8, 14), outline=col, width=5)
    if len(pts) > 1:
        x, y = pts[-1]
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=BLANCO)
    e = str(v.get("muestra") or "y = " + str(v.get("expr", "")).replace("**", "^").replace("*", "·"))
    a = ancho_txt(e, 38, "mono")
    _barra(d, W / 2 - a / 2 - 22, 196, W / 2 + a / 2 + 22, 262, NEGRO, col, 7)
    txt(d, (W / 2, 229), e, max(10, int(38 * min(pop(tl / .4), 1.1))), BLANCO, "mono")


def esc_numero(img, d, v, p, tl, col, t, i):
    try:
        a, b = float(v.get("desde", 0)), float(v.get("hasta", 100))
    except (TypeError, ValueError):
        a, b = 0, 100
    k = suave(p / 0.8)
    if v.get("escala") == "log" and a > 0 and b > 0:  # lo exponencial se cuenta como crece: lento y después explota
        x = math.exp(math.log(a) + (math.log(b) - math.log(a)) * k)
    else:
        x = a + (b - a) * k
    try:
        dec = max(0, min(4, int(v.get("decimales") or 0)))
    except (TypeError, ValueError):
        dec = 0
    s = f"{x:,.{dec}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    s = f"{v.get('prefijo', '')}{s}{v.get('sufijo', '')}"
    tam = 190 if len(s) <= 4 else (140 if len(s) <= 6 else 96)
    while tam > 40 and ancho_txt(s, tam) > 640:
        tam -= 6
    tam = max(10, int(tam * (1 + 0.04 * math.sin(t * 9) * (1 if p < 0.85 else 0))))
    txt(d, (W / 2 + 9, 509), s, tam, col, "negra", borde=0)
    txt(d, (W / 2, 500), s, tam, BLANCO, "negra", borde=8, borde_col=NEGRO)
    for k, l in enumerate(envolver(str(v.get("etiqueta", "")).upper(), 36, 470, "mono")[:3]):
        a = ancho_txt(l, 40, "mono")
        _barra(d, W / 2 - a / 2 - 18, 670 + k * 78 - 34, W / 2 + a / 2 + 18, 670 + k * 78 + 34, NEGRO, col, 6)
        txt(d, (W / 2, 670 + k * 78), l, 40, BLANCO, "mono")


def esc_figura(img, d, v, p, tl, col, t, i):
    forma = str(v.get("forma", "triangulo"))
    et = [str(e) for e in v.get("etiquetas", [])] + ["", "", "", ""]
    ang = math.sin(t * 0.8) * 0.07

    def rot(pt, c=(W / 2, 520)):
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
        cx, cy, r = W // 2, 520, 200
        pts = [(cx + r * math.cos(a / 60 * 2 * math.pi - math.pi / 2), cy + r * math.sin(a / 60 * 2 * math.pi - math.pi / 2)) for a in range(61)]
        linea(d, tramo(pts, p / 0.6), col, 8)
        if p > 0.6:
            k = suave((p - 0.6) / 0.2)
            linea(d, [(cx, cy), (cx + r * k, cy)], BLANCO, 6)
            d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=BLANCO)
            chip((cx + r / 2, cy - 54), et[0], 2)
        return
    if forma == "cuadrado":
        pts = [rot(q) for q in [(190, 320), (530, 320), (530, 660), (190, 660), (190, 320)]]
        pos = [rot(q) for q in [(360, 270), (600, 490), (360, 710), (120, 490)]]
    else:
        pts = [rot(q) for q in [(150, 760), (570, 760), (150, 360), (150, 760)]]
        pos = [rot(q) for q in [(360, 826), (100, 560), (420, 520)]]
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
        while tam > 24 and ancho_txt(it, tam, "mono") > 420:
            tam -= 3
        capa = Image.new("RGBA", (640, 120), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        _barra(dc, 10, 12, 620, 100, NEGRO, col, 8)
        dc.rectangle((26, 36, 66, 76), fill=col)
        txt(dc, (92, 56), it, tam, BLANCO, "mono", ancla="l")
        pegar(img, capa, (W // 2, 350 + k * 140), 0, min(q, 1.06))




# ---------- animaciones que ilustran el tema ----------
def _num(x, defecto=0.0):
    try:
        return float(str(x).replace(".", "").replace(",", ".")) if isinstance(x, str) else float(x)
    except (TypeError, ValueError):
        return defecto


def _fmt(x):
    return f"{x:,.0f}".replace(",", ".") if abs(x) >= 1000 or x == int(x) else f"{x:.1f}".replace(".", ",")


def esc_barras(img, d, v, p, tl, col, t, i):
    its = [(str(a.get("nombre", ""))[:18], _num(a.get("valor"))) for a in v.get("items", []) if isinstance(a, dict)][:5] or [("?", 1.0)]
    mx = max(abs(x) for _, x in its) or 1.0
    n, L, maxw, y0 = len(its), 70, 480, 290
    paso = min(128, 560 // n)
    for k, (nom, val) in enumerate(its):
        q = suave((p - 0.04 - k * 0.09) / 0.32)
        y = y0 + k * paso
        c = ACENTOS[k % 4]
        txt(d, (L, y), nom.upper(), 28, BLANCO, "mono", borde=3, ancla="l")
        w = max(8, maxw * abs(val) / mx * q)
        h = paso * 0.5
        d.rectangle((L + 9, y + 25 + 9, L + 9 + w, y + 25 + 9 + h), fill=NEGRO)
        d.rectangle((L, y + 25, L + w, y + 25 + h), fill=c)
        s = _fmt(val * q)
        if w > 250:
            txt(d, (L + w - 12, y + 25 + h / 2), s, 34, NEGRO, "negra", ancla="r")
        else:
            txt(d, (L + w + 16, y + 25 + h / 2), s, 34, BLANCO, "negra", borde=4, ancla="l")
    ln = v.get("linea")
    if isinstance(ln, dict):
        lv = _num(ln.get("valor"))
        x = L + maxw * min(abs(lv) / mx, 1.12) * suave((p - 0.5) / 0.22)
        for yy in range(y0 - 20, y0 + n * paso, 22):
            d.line((x, yy, x, yy + 12), fill=BLANCO, width=5)
        nm = str(ln.get("nombre", "")).upper()[:16]
        a = ancho_txt(nm, 28, "mono") + 28
        _barra(d, min(max(x - a / 2, 20), W - 20 - a), y0 - 78, min(max(x - a / 2, 20), W - 20 - a) + a, y0 - 30, ACIDO, NEGRO, 6)
        txt(d, (min(max(x, 20 + a / 2), W - 20 - a / 2), y0 - 54), nm, 28, NEGRO, "mono")


def _persona(d, cx, cy, s, c):
    d.ellipse((cx - s * .22, cy - s * .5, cx + s * .22, cy - s * .06), fill=c, outline=NEGRO, width=3)
    d.polygon([(cx - s * .3, cy), (cx + s * .3, cy), (cx + s * .36, cy + s * .48), (cx - s * .36, cy + s * .48)], fill=c, outline=NEGRO)


def esc_personas(img, d, v, p, tl, col, t, i):
    tot = int(max(2, min(100, _num(v.get("total"), 10))))
    mar = int(max(0, min(tot, _num(v.get("marcadas"), 1))))
    cols = tot if tot <= 5 else (5 if tot <= 10 else (8 if tot < 30 else 10))
    filas = math.ceil(tot / cols)
    s = min(96, 540 / cols, 470 / filas)
    x0, y0 = W / 2 - (cols - 1) * s * .75 / 2 - s * .3 + s * .3, 300
    for k in range(tot):
        q = pop((p - k / tot * 0.45) / 0.12)
        if q <= 0:
            continue
        r_, c_ = divmod(k, cols)
        x, y = W / 2 + (c_ - (cols - 1) / 2) * s * .85, y0 + r_ * s * 1.15 + s * .5
        marcada = k >= tot - mar
        salto = 0
        if marcada and p > 0.55:
            salto = -abs(math.sin(t * 6 + k)) * s * .12
        _persona(d, x, y + salto, s * min(q, 1.1), ROSA if (marcada and p > 0.55) else (200, 200, 205))
    y_t = y0 + filas * s * 1.15 + 60
    s_txt = f"{mar} DE {tot}"
    a = ancho_txt(s_txt, 64) + 50
    q = pop((p - 0.6) / 0.15)
    if q > 0:
        _barra(d, W / 2 - a / 2, y_t - 46, W / 2 + a / 2, y_t + 46, ROSA, NEGRO, 8)
        txt(d, (W / 2, y_t), s_txt, max(10, int(64 * min(q, 1.08))), BLANCO)
    et = str(v.get("etiqueta", "")).upper()
    if et and p > 0.7:
        for k, l in enumerate(envolver(et, 32, 480, "mono")[:2]):
            txt(d, (W / 2, y_t + 84 + k * 44), l, 32, BLANCO, "mono", borde=4)


def _cara_dado(d, cx, cy, s, n, col):
    d.rectangle((cx - s, cy - s, cx + s, cy + s), fill=BLANCO, outline=NEGRO, width=6)
    pos = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
           5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[n]
    for a, b in pos:
        d.ellipse((cx + a * s * .5 - s * .15, cy + b * s * .5 - s * .15, cx + a * s * .5 + s * .15, cy + b * s * .5 + s * .15), fill=NEGRO)


def esc_simulacion(img, d, v, p, tl, col, t, i):
    dado = str(v.get("que", "dado")) != "moneda"
    caras = 6 if dado else 2
    if "_c" not in v:
        rng = np.random.default_rng(7)
        tiros = rng.integers(0, caras, 900)
        v["_c"] = tiros
    tiros = v["_c"]
    n = max(1, int(len(tiros) * suave(p / 0.92) ** 1.6))
    cuenta = np.bincount(tiros[:n], minlength=caras)
    ult = int(tiros[n - 1])
    if dado:
        _cara_dado(d, W / 2, 330 + math.sin(t * 20) * 4 * (p < 0.92), 70, ult + 1, col)
    else:
        d.ellipse((W / 2 - 70, 260, W / 2 + 70, 400), fill=NARANJA, outline=NEGRO, width=6)
        txt(d, (W / 2, 330), "CARA" if ult == 0 else "CRUZ", 40, NEGRO)
    base, tope, L, R = 880, 520, 90, 630
    bw = (R - L) / caras
    mx = max(cuenta.max(), n / caras * 1.3, 1)
    for k in range(caras):
        h = (base - tope) * cuenta[k] / mx
        x = L + k * bw
        c = ACENTOS[k % 4]
        d.rectangle((x + 8, base - h + 7, x + bw - 6, base + 7), fill=NEGRO)
        d.rectangle((x + 4, base - h, x + bw - 10, base), fill=c)
        txt(d, (x + bw / 2 - 3, base + 36), str(k + 1) if dado else ("CARA", "CRUZ")[k], 34, BLANCO, "negra", borde=4)
    ey = base - (base - tope) * (n / caras) / mx
    for xx in range(L, R, 26):
        d.line((xx, ey, xx + 14, ey), fill=BLANCO, width=4)
    txt(d, (W / 2, 470), f"{n} TIRADAS", 34, BLANCO, "mono", borde=4)


def esc_recta(img, d, v, p, tl, col, t, i):
    a0, a1 = _num(v.get("min"), 0), _num(v.get("max"), 10)
    if a1 <= a0:
        a1 = a0 + 10
    pts = [(str(x.get("nombre", ""))[:14], _num(x.get("x"))) for x in v.get("puntos", []) if isinstance(x, dict)][:4] or [("?", (a0 + a1) / 2)]
    L, R, y = 80, 640, 560
    tx = lambda x: L + (x - a0) / (a1 - a0) * (R - L)
    d.rectangle((L - 8, y - 6, R + 8, y + 6), fill=BLANCO)
    for k in range(11):
        d.line((L + k * (R - L) / 10, y - 16, L + k * (R - L) / 10, y + 16), fill=BLANCO, width=3)
    txt(d, (L, y + 54), _fmt(a0), 30, BLANCO, "mono", borde=3)
    txt(d, (R, y + 54), _fmt(a1), 30, BLANCO, "mono", borde=3)
    for k, (nom, x) in enumerate(pts):
        q = c01((p - 0.1 - k * 0.17) / 0.2)
        if q <= 0:
            continue
        c = ACENTOS[k % 4]
        px = tx(min(max(x, a0), a1))
        py = y - (1 - pop(q)) * 260
        arriba = k % 2 == 0
        d.line((px, py, px, y), fill=c, width=5)
        d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=c, outline=NEGRO, width=5)
        s = f"{nom.upper()}: {_fmt(x)}" if nom else _fmt(x)
        aw = ancho_txt(s, 26, "mono") + 26
        bx = min(max(px - aw / 2, 14), W - 14 - aw)
        by = py - 90 if arriba else y + 110 + (k // 2) * 0
        _barra(d, bx, by, bx + aw, by + 50, NEGRO, c, 6)
        txt(d, (bx + aw / 2, by + 25), s, 26, BLANCO, "mono")


def esc_flujo(img, d, v, p, tl, col, t, i):
    pasos = [str(x)[:18] for x in v.get("pasos", [])][:4] or ["?"]
    n = len(pasos)
    y0, paso = 300, min(170, 560 // max(n, 1))
    act = min(n - 1, int(p * (n + 0.6)))
    for k, s in enumerate(pasos):
        q = pop((p - k * 0.12) / 0.15)
        if q <= 0:
            continue
        y = y0 + k * paso
        on = k == act
        c = ACENTOS[k % 4]
        capa = Image.new("RGBA", (520, 120), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        _barra(dc, 10, 10, 500, 100, c if on else NEGRO, NEGRO if on else c, 8)
        dc.rectangle((26, 30, 68, 80), fill=NEGRO if on else c)
        txt(dc, (47, 55), str(k + 1), 34, c if on else NEGRO)
        tam = 34
        while tam > 20 and ancho_txt(s.upper(), tam) > 380:
            tam -= 3
        txt(dc, (290, 56), s.upper(), tam, NEGRO if on else BLANCO)
        pegar(img, capa, (W // 2, y + 40), 0, min(q, 1.06) * (1.04 if on else 1.0))
        if k < n - 1 and q > 0.5:
            ya, yb = y + 108, y + paso - 18
            d.line((W / 2, ya, W / 2, yb), fill=BLANCO, width=6)
            d.polygon([(W / 2 - 16, yb - 10), (W / 2 + 16, yb - 10), (W / 2, yb + 10)], fill=BLANCO)
    f = (t * 0.9) % 1.0
    yy = y0 + 40 + f * (n - 1) * paso
    d.ellipse((W / 2 + 270 - 16, yy - 16, W / 2 + 270 + 16, yy + 16), fill=ACIDO, outline=NEGRO, width=4)


def esc_circulos(img, d, v, p, tl, col, t, i):
    its = [(str(a.get("nombre", ""))[:16], _num(a.get("valor"), 1)) for a in v.get("items", []) if isinstance(a, dict)][:3]
    if len(its) < 2:
        return esc_texto_grande(img, d, {"texto": "?"}, p, tl, col, t, i)
    mx = max(x for _, x in its) or 1.0
    n = len(its)
    R = 150 if n == 2 else 105
    xs = [190, 520] if n == 2 else [125, 360, 595]
    for k, (nom, val) in enumerate(its):
        q = pop((p - k * 0.14) / 0.22)
        if q <= 0:
            continue
        r = max(10, R * math.sqrt(abs(val) / mx)) * min(q, 1.08)
        cx, cy = xs[k], 520 + math.sin(t * 2 + k * 2) * 8
        c = ACENTOS[k % 4]
        d.ellipse((cx - r + 8, cy - r + 8, cx + r + 8, cy + r + 8), fill=NEGRO)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c, outline=NEGRO, width=5)
        for j, l in enumerate(envolver(nom.upper(), 26, 190, "mono")[:2]):
            txt(d, (cx, 520 + R + 56 + j * 36), l, 26, BLANCO, "mono", borde=4)
        txt(d, (cx, 520 + R + 130), _fmt(val), 40, c, "negra", borde=5)


def esc_reddit(img, d, v, p, tl, col, t, i):
    sub = str(v.get("sub", "r/HistoriasZarpadas"))[:26]
    tit = str(v.get("titulo", v.get("texto", "")))[:150]
    q = pop(tl / 0.28)
    k = int(len(tit) * suave(p / 0.8))
    lineas = envolver(tit[:k] if k < len(tit) else tit, 38, 470, "negra")[:6]
    h = 220 + len(lineas) * 54
    capa = Image.new("RGBA", (620, h + 30), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    _barra(dc, 12, 12, 600, h, BLANCO, NEGRO, 12)
    dc.ellipse((36, 34, 90, 88), fill=NARANJA, outline=NEGRO, width=4)
    txt(dc, (108, 52), sub, 26, NEGRO, "mono", ancla="l")
    txt(dc, (108, 82), "publicado por u/anonimo · hace 3 h", 20, (90, 90, 100), "mono", ancla="l")
    for j, l in enumerate(lineas):
        txt(dc, (40, 138 + j * 54), l, 38, NEGRO, "negra", ancla="l")
    ups = int(48200 * suave(p / 0.9))
    y = h - 40
    dc.polygon([(44, y + 8), (64, y - 18), (84, y + 8)], fill=NARANJA)
    txt(dc, (100, y - 2), _fmt(ups), 26, NEGRO, "mono", ancla="l")
    txt(dc, (300, y - 2), "3,1K COMENTARIOS", 24, (90, 90, 100), "mono", ancla="l")
    pegar(img, capa, (W // 2, 560), math.sin(t * 1.5) * 1.0, min(q, 1.05))


# ---------- fondo: parkour de bloques (estilo voxel, dibujado por código; no usa material de nadie) ----------
_CIELO = None
_LANES = [0]
_r = random.Random(11)
while len(_LANES) < 3000:
    _LANES.append(max(-1, min(1, _LANES[-1] + _r.choice([-1, 0, 0, 1]))))


def _mezcla(a, b, k):
    return tuple(int(a[j] * (1 - k) + b[j] * k) for j in range(3))


def fondo_parkour(t):
    global _CIELO
    if _CIELO is None:
        g = np.linspace(0, 1, H)[:, None, None]
        _CIELO = ((np.array([60, 140, 235]) * (1 - g) + np.array([175, 220, 250]) * g) * np.ones((H, W, 3))).astype(np.uint8)
    img = Image.fromarray(_CIELO.copy())
    d = ImageDraw.Draw(img)
    for k in range(6):  # nubes de bloques que pasan
        x = (k * 210 + t * 16) % (W + 260) - 130
        y = 150 + (k * 83) % 280
        d.rectangle((x, y, x + 120, y + 34), fill=(252, 252, 255))
        d.rectangle((x + 26, y - 24, x + 92, y), fill=(252, 252, 255))
    f, cx, cy, camy, sp, ancho, prof, lw = 640.0, W / 2, 470.0, 2.5, 2.7, 1.7, 1.7, 2.1
    camz = t * 6.5
    n0 = int(camz / sp)
    fr = (camz / sp) - n0
    sm = fr * fr * (3 - 2 * fr)
    camx = (_LANES[n0 + 2] * sm + _LANES[n0 + 1] * (1 - sm)) * lw
    cielo_lejos = (175, 220, 250)
    for n in range(n0 + 24, n0 - 1, -1):
        z0 = n * sp - camz + 1.0
        z1 = z0 + prof
        if z1 < 0.6:
            continue
        z0 = max(z0, 0.6)
        X = _LANES[n] * lw
        x0, x1 = X - ancho / 2 - camx, X + ancho / 2 - camx
        P = lambda x, y, z: (cx + x * f / z, cy + (camy - y) * f / z)
        fog = c01((z1 - 8) / 20)
        top = [P(x0, 0, z0), P(x1, 0, z0), P(x1, 0, z1), P(x0, 0, z1)]
        fro = [P(x0, 0, z0), P(x1, 0, z0), P(x1, -1.5, z0), P(x0, -1.5, z0)]
        d.polygon(fro, fill=_mezcla((134, 96, 67), cielo_lejos, fog))
        d.polygon(top, fill=_mezcla((98, 168, 60) if n % 2 else (88, 156, 52), cielo_lejos, fog))
        for u in (1 / 3, 2 / 3):  # juntas entre bloques
            a, b = P(x0 + (x1 - x0) * u, 0, z0), P(x0 + (x1 - x0) * u, 0, z1)
            d.line((a, b), fill=_mezcla((60, 120, 40), cielo_lejos, fog), width=2)
        d.line(top + [top[0]], fill=_mezcla((40, 90, 30), cielo_lejos, fog), width=2)
        d.line(fro[:2], fill=_mezcla((70, 50, 30), cielo_lejos, fog), width=3)
    # el corredor (de espaldas)
    u = f / 5.5
    jump = max(0.0, math.sin((camz / sp) * math.pi * 2 - 0.4)) * 0.8
    fy = cy + (camy - jump) * f / 5.5
    px = cx
    d.ellipse((px - u * .5, cy + camy * f / 5.5 - 8, px + u * .5, cy + camy * f / 5.5 + 8), fill=(60, 110, 40))
    sw = math.sin(t * 13)
    for lado in (-1, 1):
        lift = max(0.0, sw * lado) * u * .22
        d.rectangle((px + lado * u * .25 - u * .24 * (lado < 0) - u * .02 * (lado > 0) - (0 if lado < 0 else 0), fy - u * .75 - lift, px + lado * u * .25 + u * .24 * (lado > 0) + u * .02 * (lado < 0), fy - lift), fill=(52, 52, 160), outline=(20, 20, 70))
    d.rectangle((px - u * .26, fy - u * 1.5, px + u * .26, fy - u * .75), fill=(0, 172, 172), outline=(0, 70, 80))
    for lado in (-1, 1):
        sub = max(0.0, -sw * lado) * u * .25
        d.rectangle((px + lado * u * .26 + (0 if lado > 0 else -u * .22), fy - u * 1.5 - sub, px + lado * u * .26 + (u * .22 if lado > 0 else 0), fy - u * .85 - sub), fill=(205, 155, 112), outline=(110, 80, 50))
    d.rectangle((px - u * .26, fy - u * 2.0, px + u * .26, fy - u * 1.5), fill=(70, 46, 28), outline=(30, 20, 10))
    return img


# ---------- cálculo: derivadas e integrales que se ven ----------
def _marco(d, v, col):
    if "_xy" not in v:
        _calcular(v)
    if v["_xy"] is None:
        return None
    xs, ys, x0, x1, lo, hi = v["_xy"]
    L, R, T, B = 100, 600, 300, 800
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
    return xs, ys, x0, x1, lo, hi, tx, ty, (L, R, T, B)


def _expr_chip(d, v, col, tl, prefijo="f(x) = "):
    e = prefijo + str(v.get("expr", "")).replace("**", "^").replace("*", "·")
    tam = 38
    while tam > 20 and ancho_txt(e, tam, "mono") > 520:
        tam -= 2
    a = ancho_txt(e, tam, "mono")
    _barra(d, W / 2 - a / 2 - 22, 196, W / 2 + a / 2 + 22, 262, NEGRO, col, 7)
    txt(d, (W / 2, 229), e, max(10, int(tam * min(pop(tl / .4), 1.1))), BLANCO, "mono")


def esc_tangente(img, d, v, p, tl, col, t, i):
    m_ = _marco(d, v, col)
    if m_ is None:
        return esc_texto_grande(img, d, {"texto": v.get("expr", "?")}, p, tl, col, t, i)
    xs, ys, x0, x1, lo, hi, tx, ty, (L, R, T, B) = m_
    ok = np.isfinite(ys)
    pts = [(tx(xs[j]), ty(ys[j])) for j in range(len(xs)) if ok[j] and T - 60 <= ty(ys[j]) <= B + 60]
    if len(pts) > 1:
        linea(d, pts, col, 7)
    j = min(max(int(6 + suave(p / 0.92) * (len(xs) - 13)), 2), len(xs) - 3)
    m = (ys[j + 1] - ys[j - 1]) / (xs[j + 1] - xs[j - 1]) if np.isfinite(ys[j - 1]) and np.isfinite(ys[j + 1]) else 0.0
    xp, yp = xs[j], ys[j]
    dx = (x1 - x0) * 0.22
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    cm = ROSA if m > 0.05 else (CIAN if m < -0.05 else BLANCO)
    dc.line((tx(xp - dx), ty(yp - m * dx), tx(xp + dx), ty(yp + m * dx)), fill=cm, width=8)
    capa = capa.crop((L - 26, T - 26, R + 26, B + 26))
    img.paste(capa, (L - 26, T - 26), capa)
    x, y = tx(xp), ty(yp)
    if T <= y <= B:
        d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=BLANCO, outline=NEGRO, width=4)
    s = f"PENDIENTE = {m:.2f}".replace(".", ",")
    a = ancho_txt(s, 40) + 44
    _barra(d, L + 6, T + 6, L + 6 + a, T + 66, cm, NEGRO, 8)  # arriba a la izquierda, dentro del gráfico: abajo van los subtítulos
    txt(d, (L + 6 + a / 2, T + 36), s, 40, NEGRO)
    _expr_chip(d, v, col, tl)


def esc_riemann(img, d, v, p, tl, col, t, i):
    v.setdefault("xmin", v.get("a", 0))
    v.setdefault("xmax", v.get("b", 3))
    m_ = _marco(d, v, col)
    if m_ is None:
        return esc_texto_grande(img, d, {"texto": v.get("expr", "?")}, p, tl, col, t, i)
    xs, ys, x0, x1, lo, hi, tx, ty, (L, R, T, B) = m_
    a, b = max(_num(v.get("a"), x0), x0), min(_num(v.get("b"), x1), x1)
    if b <= a:
        a, b = x0, x1
    n = int(3 * 2 ** (4 * suave(p / 0.85)))
    dxr = (b - a) / n
    base = ty(min(max(0.0, lo), hi))
    total = 0.0
    for k in range(n):
        xa = a + k * dxr
        h = float(np.interp(xa, xs, np.nan_to_num(ys)))
        total += h * dxr
        yt = min(max(ty(h), T), B)
        d.rectangle((tx(xa), min(yt, base), tx(xa + dxr), max(yt, base)), fill=tuple(int(c * .5) for c in ROSA), outline=ROSA if n < 30 else None, width=2)
    ok = np.isfinite(ys)
    pts = [(tx(xs[j]), ty(ys[j])) for j in range(len(xs)) if ok[j] and T - 60 <= ty(ys[j]) <= B + 60]
    if len(pts) > 1:
        linea(d, pts, col, 6)
    for s, y in ((f"{n} RECTÁNGULOS", T + 40), (f"ÁREA ≈ {total:.2f}".replace(".", ","), T + 112)):  # dentro del gráfico, arriba: abajo van los subtítulos
        a_ = ancho_txt(s, 34) + 40
        prim = y == T + 40
        _barra(d, L + 6, y - 32, L + 6 + a_, y + 32, NEGRO if prim else ACIDO, ACIDO if prim else NEGRO, 6)
        txt(d, (L + 6 + a_ / 2, y), s, 34, BLANCO if prim else NEGRO)
    _expr_chip(d, v, col, tl)


# ---------- "En este pueblo...": aldea en 3D isométrico (cubos con techo, como bloques) ----------
def _poli(d, pts, fill, borde=(20, 20, 30)):
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=borde, width=2)


def _casa(d, x, y, s, base, techo, salta=0.0):
    y -= salta
    h = s * 0.95
    c_l = tuple(int(c * 0.72) for c in base)
    c_r = tuple(int(c * 0.88) for c in base)
    _poli(d, [(x - s, y - h), (x, y + s * .5 - h), (x, y + s * .5), (x - s, y)], c_l)
    _poli(d, [(x + s, y - h), (x, y + s * .5 - h), (x, y + s * .5), (x + s, y)], c_r)
    ap = (x, y - h - s * .8)
    _poli(d, [(x - s, y - h), (x, y + s * .5 - h), ap], techo)
    _poli(d, [(x + s, y - h), (x, y + s * .5 - h), ap], tuple(int(c * 0.8) for c in techo))
    _poli(d, [(x + s * .2, y + s * .4 - h * .0), (x + s * .6, y + s * .2), (x + s * .6, y - h * .5 + s * .2), (x + s * .2, y - h * .5 + s * .4)], (80, 52, 30))
    _poli(d, [(x - s * .75, y - h * .65), (x - s * .35, y - h * .45), (x - s * .35, y - h * .2), (x - s * .75, y - h * .4)], (255, 226, 130))


def _aldeano(d, x, y, s, c, salta=0.0):
    y -= salta
    d.rectangle((x - s * .12, y - s * .55, x + s * .12, y), fill=c, outline=(20, 20, 30))
    d.rectangle((x - s * .13, y - s * .8, x + s * .13, y - s * .55), fill=(205, 155, 112), outline=(20, 20, 30))


def esc_aldea(img, d, v, p, tl, col, t, i):
    n = int(max(2, min(16, _num(v.get("casas"), 8))))
    mar = int(max(0, min(n, _num(v.get("marcadas"), 0))))
    cols = math.ceil(math.sqrt(n))
    filas = math.ceil(n / cols)
    s = min(74, 330 / (cols + 0.5))
    cx0, cy0 = W / 2, 470 - (filas - 1) * s * .3
    # suelo de pasto
    ext = (max(cols, filas) + .4) * s * 1.25
    suelo = [(cx0, cy0 - s * .9), (cx0 + ext, cy0 - s * .9 + ext * .53), (cx0, cy0 - s * .9 + ext * 1.06), (cx0 - ext, cy0 - s * .9 + ext * .53)]
    _poli(d, suelo, (86, 160, 70), (40, 90, 40))
    orden = sorted(range(n), key=lambda k: (k % cols) + (k // cols))
    for k in orden:
        q = pop((p - k / n * 0.5) / 0.14)
        if q <= 0:
            continue
        gx, gy = k % cols, k // cols
        x = cx0 + (gx - gy) * s * 1.1
        y = cy0 + (gx + gy) * s * .62 + s * 1.2
        marc = k >= n - mar and p > 0.55
        salta = abs(math.sin(t * 5 + k)) * s * .12 if marc else 0.0
        base = (230, 120, 150) if marc else (222, 205, 170)
        techo = (200, 60, 60) if not marc else (130, 40, 160)
        _casa(d, x, y - (1 - min(q, 1)) * 120, s * min(q, 1.05), base, techo, salta)
        _aldeano(d, x + s * .85, y + s * .3, s * min(q, 1.05), (240, 200, 60) if marc else (70, 130, 200), salta)
    if mar and p > 0.6:
        s_txt = f"{mar} DE {n}"
        a = ancho_txt(s_txt, 60) + 50
        _barra(d, W / 2 - a / 2, 840, W / 2 + a / 2, 932, ROSA, NEGRO, 8)
        txt(d, (W / 2, 886), s_txt, max(10, int(60 * min(pop((p - .6) / .15), 1.08))), BLANCO)
    et = str(v.get("etiqueta", "")).upper()
    if et:
        for k, l in enumerate(envolver(et, 32, 480, "mono")[:2]):
            txt(d, (W / 2, 220 + k * 42), l, 32, BLANCO, "mono", borde=4)


def esc_cuenta(img, d, v, p, tl, col, t, i):
    desde = int(max(2, min(9, _num(v.get("desde"), 5))))
    ahora = max(1, desde - int(p * desde * 0.9))
    frac = (p * desde * 0.9) % 1.0
    for k, l in enumerate(envolver(str(v.get("texto", "")), 44, 500, "negra")[:3]):
        a = ancho_txt(l, 44) + 40
        _barra(d, W / 2 - a / 2, 250 + k * 84 - 36, W / 2 + a / 2, 250 + k * 84 + 36, NEGRO, col, 7)
        txt(d, (W / 2, 250 + k * 84), l, 44, BLANCO)
    cx, cy, r = W // 2, 640, 170
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(8, 8, 14), outline=BLANCO, width=6)
    d.arc((cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12), -90, -90 + 360 * (1 - frac), fill=ROSA, width=18)
    txt(d, (cx, cy), str(ahora), int(190 * (1 + 0.12 * (1 - frac))), BLANCO, borde=7)


# ---------- "En este pueblo...": escena 3D con personajes de bloques (la tendencia viral de historias) ----------
_CIELOS = {}
COLORES_P = [(60, 120, 230), (230, 80, 80), (80, 200, 110), (240, 190, 50), (180, 90, 220), (240, 130, 40)]


def _cielo_p(modo):
    if modo not in _CIELOS:
        g = np.linspace(0, 1, 520)[:, None, None]
        a, b = {"dia": ((70, 150, 240), (190, 225, 250)), "noche": ((8, 10, 40), (50, 40, 90)), "rojo": ((90, 10, 20), (240, 110, 40))}.get(modo, ((70, 150, 240), (190, 225, 250)))
        arr = (np.array(a) * (1 - g) + np.array(b) * g) * np.ones((520, W, 3))
        _CIELOS[modo] = arr.astype(np.uint8)
    return _CIELOS[modo]


def _brazo(d, hx, hy, largo, ang, ancho, col):
    a = math.radians(ang)
    ex, ey = hx + largo * math.sin(a), hy + largo * math.cos(a)
    d.line((hx, hy, ex, ey), fill=(20, 20, 30), width=int(ancho + 5))
    d.line((hx, hy, ex, ey), fill=col, width=int(ancho))
    d.ellipse((ex - ancho * .5, ey - ancho * .5, ex + ancho * .5, ey + ancho * .5), fill=(250, 210, 90), outline=(20, 20, 30))


def _roblox(shirt, pants, accion, t, p, u=60):
    """Dibuja un personaje de bloques de frente en su propia capa y devuelve (capa, ancla_pies)."""
    cw, ch = int(u * 6), int(u * 4.4)
    capa = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x, y = cw / 2, ch - u * .25
    fase = math.sin(t * 12)
    corre = accion == "corre"
    ang_i = [8, -8]
    if accion == "saluda":
        ang_i = [8, 150 + math.sin(t * 9) * 28]
    elif accion in ("asusta", "explota"):
        ang_i = [150 + math.sin(t * 25) * 6, -150 - math.sin(t * 25) * 6]
    elif accion in ("salta", "baila", "rie"):
        ang_i = [150 + fase * 25, -150 + fase * 25] if accion == "salta" else [30 + fase * 35, -30 + fase * 35]
    elif corre:
        ang_i = [fase * 50, -fase * 50]
    ll = [fase * 25 if corre else 0, -fase * 25 if corre else 0]
    for k, lado in enumerate((-1, 1)):  # piernas
        hx, hy = x + lado * u * .28, y - u * .95
        a = math.radians(ll[k])
        ex, ey = hx + u * .95 * math.sin(a), hy + u * .95 * math.cos(a)
        d.line((hx, hy, ex, ey), fill=(20, 20, 30), width=int(u * .5 + 5))
        d.line((hx, hy, ex, ey), fill=pants, width=int(u * .5))
    d.rectangle((x - u * .62, y - u * 2.0, x + u * .62, y - u * .85), fill=shirt, outline=(20, 20, 30), width=3)  # torso
    for k, lado in enumerate((-1, 1)):
        _brazo(d, x + lado * u * .8, y - u * 1.85, u * 1.05, ang_i[k] * (1 if lado > 0 else -1) * (-1 if lado < 0 else 1) * (1 if k else 1) if False else (ang_i[0] if lado < 0 else ang_i[1]) * (1 if lado > 0 else -1) * 1, u * .42, shirt)
    d.rectangle((x - u * .5, y - u * 3.05, x + u * .5, y - u * 2.05), fill=(250, 214, 90), outline=(20, 20, 30), width=3)  # cabeza
    ey_ = y - u * 2.6
    if accion in ("asusta", "explota"):
        for lado in (-1, 1):
            d.ellipse((x + lado * u * .22 - u * .12, ey_ - u * .14, x + lado * u * .22 + u * .12, ey_ + u * .1), fill=BLANCO, outline=(20, 20, 30), width=2)
            d.ellipse((x + lado * u * .22 - u * .05, ey_ - u * .08, x + lado * u * .22 + u * .05, ey_ + u * .02), fill=(20, 20, 30))
        d.ellipse((x - u * .1, y - u * 2.35, x + u * .1, y - u * 2.15), fill=(60, 20, 20))
    elif accion == "rie":
        for lado in (-1, 1):
            d.arc((x + lado * u * .22 - u * .12, ey_ - u * .1, x + lado * u * .22 + u * .12, ey_ + u * .12), 200, 340, fill=(20, 20, 30), width=4)
        d.chord((x - u * .25, y - u * 2.45, x + u * .25, y - u * 2.15), 0, 180, fill=(90, 30, 30))
    else:
        for lado in (-1, 1):
            d.ellipse((x + lado * u * .22 - u * .06, ey_ - u * .08, x + lado * u * .22 + u * .06, ey_ + u * .06), fill=(20, 20, 30))
        d.arc((x - u * .2, y - u * 2.5, x + u * .2, y - u * 2.2), 20, 160, fill=(20, 20, 30), width=4)
    d.rectangle((x - u * .55, y - u * 3.22, x + u * .55, y - u * 3.0), fill=tuple(c // 2 for c in shirt), outline=(20, 20, 30), width=2)  # pelo
    return capa, (x, y)


def _cartel(d, x, y, s, texto):
    d.rectangle((x - 7 * s, y - 20 * s, x + 7 * s, y + 150 * s), fill=(110, 76, 44), outline=(40, 26, 14), width=3)
    ls = envolver(texto.upper(), 28, 250, "negra")[:3]
    alto = 40 * len(ls) + 30
    d.rectangle((x - 135 * s, y - alto * s - 20 * s, x + 135 * s, y - 20 * s), fill=(220, 180, 120), outline=(60, 40, 20), width=int(5 * s) or 1)
    for k, l in enumerate(ls):
        txt(d, (x, y - alto * s + (22 + k * 40) * s), l, max(10, int(27 * s)), (40, 20, 10))


def esc_pueblo3d(img, d, v, p, tl, col, t, i):
    """Escena en 3D real (granja/mundo3d.py): cámara en movimiento, personajes articulados, balanza que se inclina."""
    from . import mundo3d
    r, etiquetas = mundo3d.render3d(v, t, p, tl)
    img.paste(r, (0, 0))
    for x, y, texto, tam, c in etiquetas:
        tam = min(tam, 44)
        if len(texto) > 9 and " " in texto:  # cartel: parte en dos renglones
            pal = texto.split()
            mitad = len(pal) // 2 or 1
            lineas = [" ".join(pal[:mitad]), " ".join(pal[mitad:])]
            tam = min(tam, 34)
        else:
            lineas = [texto]
        for j, l in enumerate(lineas):
            txt(d, (min(max(x, 120), W - 120), y + (j - (len(lineas) - 1) / 2) * tam * 1.15), l, tam, c, "negra", borde=0)
    if v.get("texto"):
        q = pop((tl - 0.3) / 0.25)
        s_ = str(v["texto"])[:12]
        txt(d, (W / 2 + 5, 465), s_, max(10, int(110 * min(q, 1.1))), NEGRO, "negra", borde=0)
        txt(d, (W / 2, 456), s_, max(10, int(110 * min(q, 1.1))), BLANCO, "negra", borde=9, borde_col=NEGRO)


# ---------- visuales de TRUCOS para memorizar ----------
def _chip(d, cx, cy, s, tam, fondo, letra, sombra=NEGRO, pad=18, maximo=600):
    tam = max(12, int(tam))
    while tam > 16 and ancho_txt(s, tam) > maximo:
        tam -= 2
    a = ancho_txt(s, tam) + 2 * pad
    _barra(d, cx - a / 2, cy - tam * 0.75, cx + a / 2, cy + tam * 0.75, fondo, sombra, 7)
    txt(d, (cx, cy), s, tam, letra)
    return a


def _flecha(d, x0, y0, x1, y1, c, w=6):
    d.line((x0, y0, x1, y1), fill=c, width=w)
    ang = math.atan2(y1 - y0, x1 - x0)
    pts = [(x1, y1), (x1 - 22 * math.cos(ang - 0.45), y1 - 22 * math.sin(ang - 0.45)), (x1 - 22 * math.cos(ang + 0.45), y1 - 22 * math.sin(ang + 0.45))]
    d.polygon(pts, fill=c)


def esc_mnemo(img, d, v, p, tl, col, t, i):
    """La frase para memorizar, pedazo por pedazo: cada palabra se ilumina y debajo aparece el pedazo de fórmula que
    representa. Al final, la fórmula entera armada."""
    pares = [(str(a[0])[:22], str(a[1])[:16]) for a in v.get("pares", []) if isinstance(a, (list, tuple)) and len(a) == 2][:5]
    n = max(1, len(pares))
    y0, paso = 300, min(96, 470 // n)
    for k, (pal, pieza) in enumerate(pares):
        q = pop((p * 1.25 - k / n) / 0.12)
        if q < 0.3:  # entra ya legible (nada de letras diminutas)
            continue
        q = 0.8 + 0.2 * min(q, 1.1)
        y = y0 + k * paso
        c = ACENTOS[k % 4]
        on = int(p * 1.25 * n) == k
        _chip(d, 205, y, pal.upper(), int(34 * min(q, 1.08) * (1.06 if on else 1)), c if on else NEGRO, NEGRO if on else c, maximo=320)
        if q > 0.5:
            _flecha(d, 385, y, 440, y, BLANCO, 5)
            _chip(d, 560, y, pieza, int(38 * min(q, 1.06)), BLANCO, NEGRO, c, maximo=230)
    formula = str(v.get("formula", ""))
    if formula and p > 0.8:
        q = pop((p - 0.8) / 0.1)
        _chip(d, W / 2, y0 + n * paso + 40, formula, int(42 * min(q, 1.06)), ACIDO, NEGRO, ROSA, maximo=640)


def esc_ronda(img, d, v, p, tl, col, t, i):
    """Ciclo que se repite (sen → cos → −sen → −cos): los pasos en círculo y una flecha que gira de uno al otro."""
    its = [str(x)[:10] for x in v.get("items", [])][:6] or ["?"]
    n = len(its)
    cx, cy, R = W / 2, 610, 190
    act = int(tl * 1.4) % n
    for k in range(n):  # flechas curvas entre pasos, por afuera del círculo
        a0, a1 = -math.pi / 2 + 2 * math.pi * k / n + 0.38, -math.pi / 2 + 2 * math.pi * (k + 1) / n - 0.38
        c = ACIDO if k == act else (110, 110, 125)
        w = 8 if k == act else 5
        pts = [(cx + (R + 28) * math.cos(a0 + (a1 - a0) * j / 16), cy + (R + 28) * math.sin(a0 + (a1 - a0) * j / 16)) for j in range(17)]
        d.line(pts, fill=c, width=w, joint="curve")
        _flecha(d, pts[-3][0], pts[-3][1], pts[-1][0], pts[-1][1], c, w)
        if v.get("etiqueta") and k == act:
            m = (a0 + a1) / 2
            txt(d, (cx + (R + 70) * math.cos(m), cy + (R + 70) * math.sin(m)), str(v["etiqueta"])[:10], 26, NEGRO, borde=6, borde_col=ACIDO)
    for k, s in enumerate(its):
        a = -math.pi / 2 + 2 * math.pi * k / n
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        on = k == (act + 1) % n if tl > 0.3 else k == 0
        q = pop((p * 4 - k * 0.3) / 0.4)
        if q > 0:
            _chip(d, x, y, s, int(44 * min(q, 1.06) * (1.15 if on else 1)), ACENTOS[k % 4] if on else NEGRO, NEGRO if on else ACENTOS[k % 4])
    if v.get("centro"):
        txt(d, (cx, cy), str(v["centro"])[:14], 34, BLANCO, borde=6)


def esc_tabla_di(img, d, v, p, tl, col, t, i):
    """Integración tabular: columna D (derivás hasta cero) y columna I (integrás), con flechas en diagonal y signos
    alternados que se dibujan de a una."""
    D = [str(x)[:8] for x in v.get("d", [])][:5]
    I = [str(x)[:8] for x in v.get("i", [])][:5]
    n = min(len(D), len(I))
    xd, xi, y0, paso = 200, 520, 330, 88
    _chip(d, xd, y0 - 70, "D", 40, ROSA, NEGRO)
    _chip(d, xi, y0 - 70, "I", 40, CIAN, NEGRO)
    for k in range(n):
        q = pop((p * 3 - k * 0.35) / 0.3)
        if q <= 0:
            continue
        _chip(d, xd, y0 + k * paso, D[k], int(38 * min(q, 1.06)), BLANCO, NEGRO, ROSA, maximo=220)
        _chip(d, xi, y0 + k * paso, I[k], int(38 * min(q, 1.06)), BLANCO, NEGRO, CIAN, maximo=220)
    for k in range(n - 1):
        q = c01((p - 0.35 - k * 0.12) / 0.12)
        if q <= 0 or D[k].strip() == "0":
            continue
        x0, y0_ = xd + 70, y0 + k * paso + 10
        x1, y1 = xd + 70 + (xi - xd - 140) * q, y0 + k * paso + 10 + (paso - 20) * q
        _flecha(d, x0, y0_, x1, y1, ACIDO, 6)
        signo = "+" if k % 2 == 0 else "−"
        txt(d, ((xd + xi) / 2 - 18, y0 + k * paso + paso / 2 - 6), signo, 50, ACIDO if signo == "+" else ROSA, borde=6)
    res = str(v.get("resultado", ""))
    if res and p > 0.82:
        _chip(d, W / 2, y0 + n * paso + 30, res, int(36 * min(pop((p - 0.82) / 0.1), 1.06)), ACIDO, NEGRO, ROSA, maximo=660)


def esc_sarrus(img, d, v, p, tl, col, t, i):
    """Regla de Sarrus: la matriz con las dos primeras columnas copiadas; primero bajan las diagonales que suman
    (verde), después suben las que restan (rosa); al final, el determinante."""
    m = v.get("m") or [[1, 2, 3], [0, 1, 4], [5, 6, 0]]
    m = [[str(x) for x in fila[:3]] for fila in m[:3]]
    ext = [fila + fila[:2] for fila in m]
    x0, y0, dx, dy = 150, 360, 105, 100
    for r in range(3):
        for c in range(5):
            copia = c >= 3
            q = pop((p * 4 - (c * 0.15 if copia else 0)) / 0.3)
            if q > 0:
                txt(d, (x0 + c * dx, y0 + r * dy), ext[r][c], int(52 * min(q, 1.06)), (150, 150, 160) if copia else BLANCO, borde=6)
    d.line((x0 + 2.5 * dx, y0 - 50, x0 + 2.5 * dx, y0 + 2 * dy + 50), fill=(150, 150, 160), width=3)
    for k in range(3):  # bajan: suman
        q = c01((p - 0.25 - k * 0.07) / 0.1)
        if q > 0:
            xa, ya = x0 + k * dx - 30, y0 - 35
            d.line((xa, ya, xa + (2 * dx + 60) * q, ya + (2 * dy + 70) * q), fill=ACIDO, width=8)
    for k in range(3):  # suben: restan
        q = c01((p - 0.5 - k * 0.07) / 0.1)
        if q > 0:
            xa, ya = x0 + k * dx - 30, y0 + 2 * dy + 35
            d.line((xa, ya, xa + (2 * dx + 60) * q, ya - (2 * dy + 70) * q), fill=ROSA, width=8)
    if p > 0.3:
        _chip(d, 170, y0 + 2 * dy + 110, "BAJAN +", 32, ACIDO, NEGRO)
    if p > 0.55:
        _chip(d, 550, y0 + 2 * dy + 110, "SUBEN −", 32, ROSA, NEGRO)
    if v.get("det") and p > 0.8:
        _chip(d, W / 2, y0 - 110, str(v["det"])[:22], int(42 * min(pop((p - 0.8) / 0.1), 1.06)), BLANCO, NEGRO, ACIDO)


def esc_escalera(img, d, v, p, tl, col, t, i):
    """Escalera que sube escalón por escalón: arriba de cada uno su valor, abajo su etiqueta (ángulos)."""
    esc = [str(x)[:8] for x in v.get("escalones", [])][:6] or ["?"]
    abajo = [str(x)[:6] for x in v.get("abajo", [])]
    n = len(esc)
    ancho = 600 / n
    base = 790
    for k, s in enumerate(esc):
        q = c01((p * 1.6 - k / n) / 0.15)
        if q <= 0:
            continue
        h = 70 + k * 85
        x = 60 + k * ancho
        c = ACENTOS[k % 4]
        y_top = base - h * pop(q)
        _barra(d, x + 4, y_top, x + ancho - 4, base, c, NEGRO, 7)
        txt(d, (x + ancho / 2, y_top - 36), s, 34, BLANCO, borde=6)
        if k < len(abajo):
            txt(d, (x + ancho / 2, base + 34), abajo[k], 30, c, borde=5)
    k = min(n - 1, int(p * 1.6 * n))
    bx = 60 + k * ancho + ancho / 2
    by = base - (70 + k * 85) - 90 - 8 * abs(math.sin(t * 8))
    d.ellipse((bx - 16, by - 16, bx + 16, by + 16), fill=ACIDO, outline=NEGRO, width=4)  # la pelotita que sube los escalones


# ---------- visuales del formato DILEMA ----------
PIEL, PIEL_OSC = (255, 206, 165), (214, 150, 110)


def _dedo(d, x, y_punta, ang=0.0):
    """Dedo índice de dibujito que baja desde arriba (la punta en y_punta)."""
    dx = math.sin(ang) * 30
    d.rounded_rectangle((x - 30 + dx, y_punta - 230, x + 30 + dx, y_punta + 4), 30, fill=PIEL, outline=NEGRO, width=6)
    d.rounded_rectangle((x - 75 + dx * 1.6, y_punta - 420, x + 75 + dx * 1.6, y_punta - 200), 48, fill=PIEL, outline=NEGRO, width=6)
    d.line((x - 20 + dx, y_punta - 170, x + 20 + dx, y_punta - 170), fill=PIEL_OSC, width=5)
    d.rounded_rectangle((x - 18 + dx, y_punta - 52, x + 18 + dx, y_punta - 6), 12, fill=(255, 232, 214), outline=PIEL_OSC, width=3)


def esc_boton(img, d, v, p, tl, col, t, i):
    """EL objeto del hook: un botón rojo gigante sobre un pedestal con cartel (NO TOCAR). Opcional: un dedo que duda o
    que lo aprieta (con flash y el premio que salta), un contador arriba y el riesgo en rosa."""
    cx, cy = W / 2, 590
    toca = v.get("mano") == "toca"
    duda = v.get("mano") == "duda"
    t_toque = 0.36
    hundido = 0.0
    if toca:
        q = (p - t_toque) / 0.06
        hundido = c01(q) if p < t_toque + 0.16 else c01(1 - (p - t_toque - 0.16) / 0.08)
    # resplandor que late (más fuerte justo antes del toque)
    brillo = 0.55 + 0.45 * math.sin(t * 7) ** 2
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    for k in range(7, 0, -1):
        a = int(26 * brillo * (8 - k) / 7)
        dc.ellipse((cx - 170 - k * 26, cy - 90 - k * 18, cx + 170 + k * 26, cy + 70 + k * 18), fill=(255, 40, 40, a))
    img.paste(capa, (0, 0), capa)
    # pedestal con franjas de peligro y el cartel
    d.polygon([(cx - 175, cy + 30), (cx + 175, cy + 30), (cx + 215, cy + 300), (cx - 215, cy + 300)], fill=(40, 42, 52), outline=NEGRO)
    d.rectangle((cx - 215, cy + 300, cx + 215, cy + 322), fill=(25, 26, 32))
    placa = (cx - 165, cy + 120, cx + 165, cy + 210)
    d.rectangle(placa, fill=(255, 214, 0), outline=NEGRO, width=6)
    for k in range(-6, 12):  # franjas negras en diagonal, recortadas a la placa
        x0 = placa[0] + k * 34
        poly = [(x0, placa[1]), (x0 + 17, placa[1]), (x0 + 17 - 40, placa[3]), (x0 - 40, placa[3])]
        poly = [(min(max(px, placa[0]), placa[2]), py) for px, py in poly]
        d.polygon(poly, fill=NEGRO)
    cartel = str(v.get("cartel") or "NO TOCAR")[:14].upper()
    tam = 50
    while tam > 22 and ancho_txt(cartel, tam) > 290:
        tam -= 3
    d.rectangle((cx - ancho_txt(cartel, tam) / 2 - 14, cy + 165 - tam * 0.62, cx + ancho_txt(cartel, tam) / 2 + 14, cy + 165 + tam * 0.62), fill=(255, 214, 0))
    txt(d, (cx, cy + 165), cartel, tam, NEGRO)
    # aro metálico + domo rojo (se hunde al apretarlo)
    d.ellipse((cx - 185, cy - 25, cx + 185, cy + 75), fill=(150, 155, 165), outline=NEGRO, width=6)
    d.ellipse((cx - 160, cy - 12, cx + 160, cy + 58), fill=(90, 92, 100))
    y_top = cy - 70 + hundido * 34
    d.rectangle((cx - 150, y_top + 30, cx + 150, cy + 22), fill=(170, 0, 20))
    d.ellipse((cx - 150, cy - 12, cx + 150, cy + 52), fill=(170, 0, 20), outline=NEGRO, width=5)
    d.ellipse((cx - 150, y_top - 10, cx + 150, y_top + 70), fill=(235, 20, 40), outline=NEGRO, width=6)
    d.ellipse((cx - 95, y_top + 2, cx - 5, y_top + 30), fill=(255, 140, 150))
    # el dedo: duda (tiembla arriba) o aprieta
    if duda:
        _dedo(d, cx + 10, 455 + 14 * math.sin(t * 11) + 6 * math.sin(t * 23), 0.08 * math.sin(t * 5))
    elif toca:
        baja = suave(p / t_toque)
        y = 180 + (cy - 72 - 180) * baja + hundido * 34
        if p > t_toque + 0.24:
            y -= 220 * suave((p - t_toque - 0.24) / 0.2)
        _dedo(d, cx + 10, y)
    # contador y riesgo arriba (encima del dedo)
    if v.get("contador"):
        s_ = str(v["contador"])[:20]
        a = ancho_txt(s_, 46) + 40
        _barra(d, cx - a / 2, 250, cx + a / 2, 318, BLANCO, NEGRO, 8)
        txt(d, (cx, 284), s_, 46, NEGRO)
    if v.get("riesgo"):
        q = pop((p - 0.08) / 0.14)
        if q > 0:
            s_ = str(v["riesgo"])[:24].upper()
            tam_r = 38
            while tam_r > 22 and ancho_txt(s_, tam_r) > 600:
                tam_r -= 2
            a = ancho_txt(s_, tam_r) + 40
            capa = Image.new("RGBA", (int(a) + 30, 90), (0, 0, 0, 0))
            dr = ImageDraw.Draw(capa)
            _barra(dr, 6, 6, a + 6, 74, ROSA, NEGRO, 8)
            txt(dr, ((a + 12) / 2, 40), s_, tam_r, BLANCO)
            pegar(img, capa, (cx, 365), math.sin(t * 3) * 2, min(q, 1.08))
    # el premio salta al apretar (rosa si es pérdida) + flash
    if toca and p > t_toque:
        q = (p - t_toque) / 0.5
        prem = str(v.get("premio") or "")[:22]
        if prem:
            malo = prem.startswith(("−", "-")) or "PERD" in prem.upper()
            tam_p = 64
            while tam_p > 30 and ancho_txt(prem, tam_p) > 640:
                tam_p -= 4
            yp = 420 - 90 * suave(q)
            txt(d, (cx + 6, yp + 6), prem, int(tam_p * min(pop(q / 0.25), 1.08)), NEGRO)
            txt(d, (cx, yp), prem, int(tam_p * min(pop(q / 0.25), 1.08)), ROSA if malo else ACIDO, borde=7, borde_col=NEGRO)
        fl = 1 - (p - t_toque) / 0.025
        if 0 < fl <= 1:
            img.paste((255, 255, 255), (0, 0, W, H), Image.new("L", (W, H), int(110 * fl)))


def _tarjeta(s, sub, c, ancho=600, alto=230):
    capa = Image.new("RGBA", (ancho + 24, alto + 24), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    _barra(dc, 4, 4, ancho, alto, BLANCO, c, 12)
    s = str(s).upper()
    for tam in (68, 60, 52, 46, 40, 34):
        ls = envolver(s, tam, ancho - 70)
        if len(ls) <= 2 and max(ancho_txt(l, tam) for l in ls) <= ancho - 50:
            break
    y0 = (alto + 8) / 2 - (len(ls) - 1) * tam * 0.6 - (22 if sub else 0)
    for k, l in enumerate(ls[:2]):
        txt(dc, ((ancho + 8) / 2, y0 + k * tam * 1.2), l, tam, NEGRO)
    if sub:
        sub = str(sub)[:34]
        tam_s = 30
        while tam_s > 18 and ancho_txt(sub, tam_s, "mono") > ancho - 60:
            tam_s -= 2
        txt(dc, ((ancho + 8) / 2, alto - 40), sub, tam_s, (70, 70, 85), "mono")
    return capa


def esc_versus(img, d, v, p, tl, col, t, i):
    """Dilema de dos opciones, una arriba de la otra con un VS en el medio. Si 'gana' es 'a' o 'b', al final la
    ganadora crece con un tilde y la otra se apaga con una cruz; si no, el VS late con un signo de pregunta."""
    gana = v.get("gana")
    for k, (lado, c, y, desde) in enumerate((("a", CIAN, 340, -1), ("b", ROSA, 700, 1))):
        q = suave((p - k * 0.1) / 0.16)
        if q <= 0:
            continue
        capa = _tarjeta(v.get(lado, "?"), v.get("sub_" + lado, ""), c)
        fin = p > 0.55 and gana in ("a", "b")
        esc = 1.0
        if fin:
            f = suave((p - 0.55) / 0.12)
            esc = 1 + 0.07 * f if gana == lado else 1 - 0.06 * f
        x = W / 2 + desde * (1 - q) * 700
        pegar(img, capa, (x, y), (math.sin(t * 2 + k) * 1.2) if not fin else 0, esc)
        if fin:
            f = suave((p - 0.55) / 0.12)
            if gana == lado:
                d.ellipse((x + 230, y - 140, x + 310, y - 60), fill=ACIDO, outline=NEGRO, width=6)
                txt(d, (x + 270, y - 100), "✓", int(52 * pop((p - 0.55) / 0.12)), NEGRO)
            else:
                sombra = Image.new("L", (W, H), 0)
                ImageDraw.Draw(sombra).rectangle((x - 300, y - 115, x + 300, y + 115), fill=int(150 * f))
                img.paste((10, 10, 15), (0, 0, W, H), sombra)
                g = 14
                d.line((x - 120 * f, y - 80 * f, x + 120 * f, y + 80 * f), fill=ROSA, width=g)
                d.line((x - 120 * f, y + 80 * f, x + 120 * f, y - 80 * f), fill=ROSA, width=g)
    q = pop((p - 0.15) / 0.12)
    if q > 0:
        r = 62 * min(q, 1.1) * (1 + 0.06 * math.sin(t * 8))
        d.ellipse((W / 2 - r, 520 - r, W / 2 + r, 520 + r), fill=NEGRO, outline=ACIDO, width=7)
        txt(d, (W / 2, 520), "VS" if gana in ("a", "b") or int(t * 1.6) % 2 == 0 else "?", int(50 * min(q, 1.1)), ACIDO)


def esc_nada(img, d, v, p, tl, col, t, i):
    """Solo el fondo (gameplay) con los subtítulos: el formato clásico de historia de reddit."""


ESCENAS = {"texto_grande": esc_texto_grande, "ecuacion": esc_ecuacion, "grafico": esc_grafico,
           "numero": esc_numero, "figura": esc_figura, "lista": esc_lista, "barras": esc_barras, "personas": esc_personas,
           "simulacion": esc_simulacion, "recta": esc_recta, "flujo": esc_flujo, "circulos": esc_circulos, "reddit": esc_reddit, "pueblo3d": esc_pueblo3d, "aldea": esc_aldea, "cuenta": esc_cuenta, "tangente": esc_tangente, "riemann": esc_riemann, "mnemo": esc_mnemo, "ronda": esc_ronda, "tabla_di": esc_tabla_di, "sarrus": esc_sarrus, "escalera": esc_escalera, "boton": esc_boton, "versus": esc_versus, "nada": esc_nada}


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
    cx = 200 if lado == 0 else W - 230
    pegar(img, capa, (cx + r.uniform(-4, 4), 215 + r.uniform(-4, 4)), (-7 if lado == 0 else 7) + r.uniform(-3, 3), min(q, 1.12))


def _hud(img, t, fin, canal, parte, col):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W * c01(t / fin), 6), fill=col)
    if parte and parte[1] > 1:  # "PARTE 1/1" no aporta nada
        a = ancho_txt(f"PARTE {parte[0]}/{parte[1]}", 28, "mono") + 30
        d.rectangle((50, 108, 50 + a, 152), fill=BLANCO)
        txt(d, (65, 130), f"PARTE {parte[0]}/{parte[1]}", 28, NEGRO, "mono", ancla="l")
    tam = 24
    while tam > 14 and ancho_txt(canal.upper(), tam, "mono") > 330:
        tam -= 2
    txt(d, (W - 90, 130), canal.upper(), tam, BLANCO, "mono", borde=3, ancla="r")


def _camara(img, t, pulso, golpe=0.0, sacudon=0.0, lado=1):
    """La cámara nunca está quieta: deriva despacio y late con la voz. En cada corte entra con un golpe de zoom
    que se ladea (punch-in) y con los remates tiembla (sacudón): dopamina en cada cambio."""
    z = 1.025 + 0.012 * math.sin(t * 0.8) + 0.012 * pulso + 0.16 * golpe
    th = math.radians(0.7 * math.sin(t * 0.6) + 2.2 * golpe * lado)
    r = random.Random(int(t * 30))
    px = 6 * math.sin(t * 0.5) + sacudon * r.uniform(-16, 16)
    py = 5 * math.cos(t * 0.57) + sacudon * r.uniform(-16, 16)
    cx, cy = W / 2, H / 2
    a, b = math.cos(th) / z, -math.sin(th) / z
    dd, e = math.sin(th) / z, math.cos(th) / z
    return img.transform((W, H), Image.AFFINE, (a, b, cx + px - a * cx - b * cy, dd, e, cy + py - dd * cx - e * cy), Image.BILINEAR)


NOMBRES = {"economista": ("EL ECONOMISTA", (120, 128, 140)), "abogado": ("EL ABOGADO", (30, 30, 36)),
           "seguro": ("EL DEL SEGURO", (255, 205, 0)), "intendente": ("EL INTENDENTE", (30, 60, 150))}


def _quien_habla(img, quien, tl):
    """Cartelito con el nombre del personaje que está hablando (entra de costado): la gente aprende quién es quién."""
    if quien not in NOMBRES:
        return
    nombre, fondo_col = NOMBRES[quien]
    q = pop(tl / 0.2)
    if q <= 0:
        return
    a = ancho_txt(nombre, 34) + 40
    capa = Image.new("RGBA", (int(a) + 24, 80), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    _barra(dc, 6, 6, int(a) + 6, 64, fondo_col, NEGRO, 8)
    claro = sum(fondo_col) > 450
    txt(dc, (6 + a / 2, 35), nombre, 34, NEGRO if claro else BLANCO)
    pegar(img, capa, (W / 2 - (1 - min(q, 1)) * 400, 700), -3, min(q, 1.08))


def _seguir(img, tl, t):
    """Botón de seguir: un círculo rosa con '+' que late al costado derecho (donde TikTok muestra el avatar para
    seguir) y una flecha con SEGUIME que lo señala."""
    q = pop(tl / 0.3)
    if q <= 0:
        return
    d = ImageDraw.Draw(img)
    late = 1 + 0.08 * math.sin(t * 10)
    cx, cy, rr = W - 62, 560, int(34 * min(q, 1.1) * late)
    d.ellipse((cx - rr - 5, cy - rr - 5, cx + rr + 5, cy + rr + 5), fill=BLANCO)
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=ROSA)
    txt(d, (cx, cy - 3), "+", max(10, int(58 * min(q, 1.1))), BLANCO)
    a = ancho_txt("SEGUIME", 46) + 40
    x1 = cx - rr - 22 - 30 * abs(math.sin(t * 6))  # la flecha empuja hacia el botón
    _barra(d, x1 - a - 34, cy - 34, x1 - 34, cy + 34, ACIDO, NEGRO, 8)
    txt(d, (x1 - 34 - a / 2, cy), "SEGUIME", max(10, int(46 * min(q, 1.06))), NEGRO)
    d.polygon([(x1 - 36, cy - 24), (x1, cy), (x1 - 36, cy + 24)], fill=ACIDO)


def _capa_marca(texto):
    """Marca de agua chica y translúcida, arriba a la derecha."""
    capa = Image.new("RGBA", (360, 40), (0, 0, 0, 0))
    txt(ImageDraw.Draw(capa), (350, 20), texto, 22, BLANCO, "mono", ancla="r")
    capa.putalpha(capa.split()[3].point(lambda a: int(a * 0.45)))
    return capa


class Animador:
    def __init__(self, escenas, inicios, fin, palabras, nombre_canal, parte=None, marca=None, fondo="formulas", lector=None, portada=None, estilo=None):
        self.fondo, self.lector = fondo, lector
        self.estilo = estilo or {"acentos": 0, "glitch": 1.0, "marca": True}
        self.portada, self.tam_portada = [], 58
        if portada:  # entra entero en 2 renglones: si no, se achica la letra (nunca se corta el título)
            for tam in (58, 52, 46, 40, 36):
                ls = envolver(str(portada).upper(), tam, 600)
                if len(ls) <= 2:
                    break
            self.portada, self.tam_portada = ls[:2], tam
        self.escenas, self.inicios, self.fin, self.palabras = escenas, inicios, fin, palabras
        self.canal, self.parte = nombre_canal, parte
        self.starts = sorted(w["t"] for w in palabras)
        self.marca = _capa_marca(marca) if marca else None
        self._primero = None
        self.cartel_adelanto = "ESTO TERMINA MAL"
        self.adelanto = None  # índice de la escena que se muestra de adelanto en el arranque (lo pone render)

    def _inicio_turno(self, i):
        """Cuándo empezó a hablar el que habla en la escena i (sus escenas seguidas cuentan como un solo turno)."""
        q = self.escenas[i].get("habla")
        while i > 0 and self.escenas[i - 1].get("habla") == q:
            i -= 1
        return self.inicios[i]

    def _idx(self, t):
        i = 0
        for k, s in enumerate(self.inicios):
            if t >= s:
                i = k
        return i

    def cuadro(self, t):
        img = self._cuadro(t)
        quedan = self.fin - t
        if self.parte and self.parte[0] < self.parte[1] and 0.4 < quedan < 2.8:  # serie: que vayan a buscar la siguiente
            q = pop((2.8 - quedan) / 0.3)
            d = ImageDraw.Draw(img)
            l = f"PARTE {self.parte[0] + 1} EN MI PERFIL"
            a = ancho_txt(l, 44) + 44
            _barra(d, W / 2 - a / 2, 776, W / 2 + a / 2, 844, ACIDO, NEGRO, 8)
            txt(d, (W / 2, 810), l, max(10, int(44 * min(q, 1.06))), NEGRO)
        if quedan < 0.35:  # el final se funde con el primer cuadro: al repetirse, el loop no se nota (más re-vistas)
            if self._primero is None:
                self._primero = self._cuadro(0.0)
            img = Image.blend(img, self._primero, c01(1 - quedan / 0.35))
        return img

    def _cuadro(self, t):
        i = self._idx(t)
        adelanto = self.adelanto is not None and t < 1.5
        if adelanto:  # cold open: el momento más fuerte del video, ya en movimiento, antes de la historia
            i = self.adelanto
        esc = self.escenas[i]
        ini = self.inicios[i]
        fin = self.inicios[i + 1] if i + 1 < len(self.inicios) else self.fin
        p, tl = c01((t - ini) / max(0.1, fin - ini)), t - ini
        if adelanto:
            dur_c = fin - ini
            tl = dur_c * 0.45 + t * 0.9  # el pico de la acción
            p = c01(tl / max(0.1, dur_c))
            if self.cartel_adelanto != "ESTO TERMINA MAL":  # truco: se muestra ya armado entero
                p, tl = 0.97 + 0.02 * c01(t / 1.5), dur_c * 0.97 + t
        elif self.adelanto is not None and i == 0:
            tl = t - 1.5  # la historia arranca recién después del adelanto: golpe de cámara al cortar
        col = ACENTOS[(i + self.estilo.get("acentos", 0)) % 4]
        k_ = bisect.bisect_right(self.starts, t) - 1
        pulso = math.exp(-(t - self.starts[k_]) * 9) if k_ >= 0 else 0.0

        if self.fondo == "clip" and self.lector:
            img = Image.blend(self.lector(), Image.new("RGB", (W, H), (0, 0, 0)), 0.18)
        else:
            img = fondo_parkour(t) if self.fondo == "parkour" else fondo(t * 0.6, i)
        d = ImageDraw.Draw(img)
        random.seed(int(t * 24))
        vis = esc.get("visual", {})
        try:
            ESCENAS.get(vis.get("tipo"), esc_texto_grande)(img, d, vis, p, tl, col, t, i)
        except Exception:  # un visual mal armado nunca rompe el video: se muestra su texto principal, no los datos crudos
            principal = next((str(vis[k]) for k in ("texto", "cartel", "titulo", "expr") if vis.get(k)), "")
            esc_texto_grande(img, d, {"texto": principal[:40] or " ".join(esc.get("narracion", "").split()[:3]).upper()}, p, tl, col, t, i)
        golpe = math.exp(-tl * 14) if (i > 0 or t > 0.15) else 0.0  # el cuadro 0 (miniatura) queda limpio
        sacudon = math.exp(-tl * 7) * (1.0 if esc.get("reaccion") else 0.0) + 0.5 * pulso * (1.0 if esc.get("habla") else 0.0)
        img = _camara(img, t, pulso, golpe, sacudon, 1 if i % 2 else -1)
        # "PARTE 3/4" recién a los 3 segundos: al que llega del feed no hay que decirle de entrada que se perdió dos videos
        _hud(img, t, self.fin, self.canal if self.estilo.get("marca", True) else "", self.parte if t > 3 else None, col)
        if esc.get("seguir"):
            _seguir(img, tl, t)
        quien = esc.get("habla")
        if quien in NOMBRES:
            _quien_habla(img, quien, t - self._inicio_turno(i))
        # glitch: fuerte en el hook, corto en cada corte, un poquito con cada palabra
        glitch = self.estilo.get("glitch", 1.0) * 0.5 * math.exp(-tl * 12) + 0.12 * pulso + (0.9 * math.exp(-tl * 4) if i == 0 else 0.0)
        if t < 0.15:  # el primer cuadro es la miniatura del perfil: limpio, sin glitch
            glitch *= t / 0.15
        img = post(img, t, glitch, i)
        if i > 0 and tl < 0.05:
            img = Image.blend(img, Image.new("RGB", (W, H), BLANCO), 0.35)
        if self.marca is not None:
            img.paste(self.marca, (W - 428, 156), self.marca)
        if adelanto:  # cartel del adelanto, debajo del título
            q = pop(t / 0.25)
            dd = ImageDraw.Draw(img)
            cartel = self.cartel_adelanto
            fondo_c = ROSA if cartel == "ESTO TERMINA MAL" else ACIDO
            a = ancho_txt(cartel, 46) + 44
            yc = 560 if cartel == "ESTO TERMINA MAL" else 1010  # el del truco va abajo, para no tapar el truco
            _barra(dd, W / 2 - a / 2, yc, W / 2 + a / 2, yc + 68, fondo_c, NEGRO, 8)
            txt(dd, (W / 2, yc + 34), cartel, max(10, int(46 * min(q, 1.06))), BLANCO if fondo_c == ROSA else NEGRO)
        fin_portada = 1.5 if self.adelanto is not None else 3.2
        if self.portada and t < fin_portada:  # título de portada: completo desde el cuadro 0 (miniatura) y después se va
            # completo desde el cuadro 0 (TikTok lo usa de miniatura en el perfil), con un latido para que no esté quieto
            q = (1 + 0.05 * math.sin(t * 9) * math.exp(-t)) if t < fin_portada - 0.2 else max(0.0, (fin_portada - t) / 0.2)
            dd = ImageDraw.Draw(img)
            tp = self.tam_portada
            for k, l in enumerate(self.portada):
                a = ancho_txt(l, tp) + 40
                y = 248 + k * int(tp * 1.42)
                _barra(dd, W / 2 - a / 2, y - tp * .66, W / 2 + a / 2, y + tp * .66, ACIDO if k == 0 else BLANCO, NEGRO, 8)
                txt(dd, (W / 2, y), l, max(10, int(tp * min(q, 1.06))), NEGRO)
        return img
