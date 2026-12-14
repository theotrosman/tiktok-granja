"""Motor de animación propio. Estilo de la casa: pizarrón oscuro con tiza neón que "hierve",
símbolos flotando, flash entre escenas y un profe que mueve la boca cuando habla.

Todo se dibuja con Pillow cuadro por cuadro (720x1280, se escala a 1080x1920 al codificar).
"""
import math
import random
import re
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
AMARILLO, ROSA, CIAN, VERDE, BLANCO = (255, 214, 10), (255, 61, 129), (25, 227, 255), (124, 255, 107), (245, 245, 240)
ACENTOS = [AMARILLO, CIAN, ROSA, VERDE]
FONDOS = [((16, 20, 48), (46, 16, 72)), ((8, 32, 44), (12, 12, 40)), ((40, 12, 40), (14, 18, 52)), ((10, 38, 30), (14, 14, 44))]
SIMBOLOS = ["π", "Σ", "∫", "√", "∞", "±", "x²", "÷", "θ", "Δ", "%", "7", "=", "ƒ"]

_SUP = Path("/System/Library/Fonts/Supplemental")
_cache_fuentes = {}


def fuente(tam, unicode_=False):
    clave = (tam, unicode_)
    if clave not in _cache_fuentes:
        candidatas = ([_SUP / "Arial Unicode.ttf"] if unicode_ else []) + [
            _SUP / "Arial Black.ttf", _SUP / "Arial Bold.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
        for r in candidatas:
            if r.exists():
                _cache_fuentes[clave] = ImageFont.truetype(str(r), tam)
                break
        else:
            _cache_fuentes[clave] = ImageFont.load_default()
    return _cache_fuentes[clave]


# ---------- utilidades ----------
def c01(x):
    return max(0.0, min(1.0, x))


def pop(x):  # rebote al aparecer
    x = c01(x)
    c1 = 1.70158
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def suave(x):
    x = c01(x)
    return 1 - (1 - x) ** 3


def _fondo(i):
    a, b = FONDOS[i % len(FONDOS)]
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(a) * (1 - g) + np.array(b) * g) * np.ones((H, W, 3))
    return Image.fromarray(arr.astype("uint8"))


def tiza(d, pts, color, ancho, t):
    """Línea que 'hierve': jitter distinto cada tanto, como dibujo a mano."""
    r = random.Random(int(t * 10) * 7919 + len(pts))
    pj = [(x + r.uniform(-1.6, 1.6), y + r.uniform(-1.6, 1.6)) for x, y in pts]
    d.line(pj, fill=color, width=ancho, joint="curve")
    for x, y in (pj[0], pj[-1]):
        d.ellipse((x - ancho / 2, y - ancho / 2, x + ancho / 2, y + ancho / 2), fill=color)


def texto(d, xy, s, fnt, fill=BLANCO, borde=0):
    d.text(xy, s, font=fnt, fill=fill, anchor="mm", stroke_width=borde, stroke_fill=(10, 10, 20))


def _tramo(pts, frac):
    """Primer 'frac' de la longitud de una polilínea."""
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


def _capa_pop(tam, dibujar, escala, centro, img):
    """Dibuja en una capa transparente, la escala y la pega: animación de 'pop'."""
    capa = Image.new("RGBA", tam, (0, 0, 0, 0))
    dibujar(ImageDraw.Draw(capa))
    if escala <= 0.02:
        return
    capa = capa.resize((max(1, int(tam[0] * escala)), max(1, int(tam[1] * escala))), Image.BILINEAR)
    img.paste(capa, (int(centro[0] - capa.width / 2), int(centro[1] - capa.height / 2)), capa)


# ---------- escenas ----------
def esc_texto_grande(img, d, v, p, tl, col):
    s = str(v.get("texto", "")).upper()
    medidor = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tam, lineas = 64, [s]
    for tam in (130, 110, 92, 78, 64, 52):
        lineas = textwrap.wrap(s, max(6, int(600 / (tam * 0.62))), break_long_words=False) or [s]
        if len(lineas) <= 4 and max(medidor.textlength(l, font=fuente(tam)) for l in lineas) <= 640:
            break
    alto = len(lineas) * int(tam * 1.12) + 40
    parpadeo = AMARILLO if int(tl * 8) % 2 == 0 and tl < 1.2 else col

    def dib(dd):
        for k, l in enumerate(lineas):
            texto(dd, (W // 2, 20 + tam * 0.6 + k * tam * 1.12), l, fuente(tam), parpadeo if k % 2 == 0 else BLANCO, 8)

    sh = max(0, 1 - tl / 0.6) * 14
    _capa_pop((W, alto), dib, pop(tl / 0.35) * (1 + 0.05 * p),
              (W // 2 + random.uniform(-sh, sh), 520 + random.uniform(-sh, sh)), img)


def esc_ecuacion(img, d, v, p, tl, col):
    lineas = [str(x) for x in v.get("lineas", [])][:4] or ["?"]
    n = len(lineas)
    for k, l in enumerate(lineas):
        ini = k / (n + 0.6) * 0.85
        a = suave((p - ini) / 0.12)
        if a <= 0:
            continue
        ultima = k == n - 1
        tam = 74 if ultima else 64
        while tam > 30 and d.textlength(l, font=fuente(tam, True)) > 620:
            tam -= 4
        y = 300 + k * 125
        x = W // 2 + (1 - a) * 260
        if ultima and p > ini + 0.08:
            ancho = d.textlength(l, font=fuente(tam, True)) + 60
            d.rounded_rectangle((W / 2 - ancho / 2, y - 55, W / 2 + ancho / 2, y + 55), 24, outline=col, width=5, fill=(0, 0, 0))
        color = col if ultima else (BLANCO if k == n - 2 else (170, 170, 185))
        texto(d, (x, y), l, fuente(tam, True), color, 3 if ultima else 0)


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


def esc_grafico(img, d, v, p, tl, col):
    if "_xy" not in v:
        _calcular(v)
    if v["_xy"] is None:
        return esc_texto_grande(img, d, {"texto": v.get("expr", "?")}, p, tl, col)
    xs, ys, x0, x1, lo, hi = v["_xy"]
    L, R, T, B = 70, 650, 260, 780
    tx = lambda x: L + (x - x0) / (x1 - x0) * (R - L)
    ty = lambda y: B - (y - lo) / (hi - lo) * (B - T)
    for k in range(7):  # grilla
        d.line((L + k * (R - L) / 6, T, L + k * (R - L) / 6, B), fill=(55, 60, 95), width=1)
        d.line((L, T + k * (B - T) / 6, R, T + k * (B - T) / 6), fill=(55, 60, 95), width=1)
    if x0 < 0 < x1:
        tiza(d, [(tx(0), T), (tx(0), B)], (200, 200, 215), 3, tl)
    if lo < 0 < hi:
        tiza(d, [(L, ty(0)), (R, ty(0))], (200, 200, 215), 3, tl)
    n = max(2, int(len(xs) * suave(p / 0.85)))
    pts = [(tx(xs[i]), min(max(ty(ys[i]), T - 20), B + 20)) for i in range(n) if np.isfinite(ys[i])]
    # área bajo la curva (para integrales): se rellena con rayitas verticales
    if v.get("area") and len(pts) > 1:
        base = min(max(ty(0), T), B) if lo < 0 < hi else B
        for (x, y) in pts[::2]:
            d.line((x, base, x, y), fill=(40, 120, 90), width=3)
    if len(pts) > 1:
        tiza(d, pts, col, 8, tl)
        x, y = pts[-1]
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=BLANCO, outline=col, width=5)
    a = pop(tl / 0.4)
    texto(d, (W // 2, 190), "y = " + str(v.get("expr", "")).replace("**", "^").replace("*", "·"), fuente(max(10, int(54 * min(a, 1.1))), True), BLANCO)


def esc_numero(img, d, v, p, tl, col):
    try:
        a, b = float(v.get("desde", 0)), float(v.get("hasta", 100))
    except (TypeError, ValueError):
        a, b = 0, 100
    x = a + (b - a) * suave(p / 0.8)
    s = f"{int(round(x)):,}".replace(",", ".")
    tam = 190 if len(s) <= 5 else (150 if len(s) <= 7 else 112)
    esc = 1 + 0.06 * math.sin(tl * 12) * (1 if p < 0.85 else 0)
    texto(d, (W // 2, 480), s, fuente(max(10, int(tam * esc))), col, 8)
    for k, l in enumerate(textwrap.wrap(str(v.get("etiqueta", "")).upper(), 24)[:3]):
        texto(d, (W // 2, 660 + k * 54), l, fuente(44), BLANCO, 4)


def esc_figura(img, d, v, p, tl, col):
    forma = str(v.get("forma", "triangulo"))
    et = [str(e) for e in v.get("etiquetas", [])] + ["", "", "", ""]
    if forma == "circulo":
        cx, cy, r = W // 2, 520, 200
        pts = [(cx + r * math.cos(a / 60 * 2 * math.pi - math.pi / 2), cy + r * math.sin(a / 60 * 2 * math.pi - math.pi / 2)) for a in range(61)]
        tiza(d, _tramo(pts, p / 0.6), col, 8, tl)
        if p > 0.6:
            k = suave((p - 0.6) / 0.2)
            tiza(d, [(cx, cy), (cx + r * k, cy)], AMARILLO, 7, tl)
            d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=BLANCO)
            texto(d, (cx + r / 2, cy - 38), et[0], fuente(56, True), AMARILLO, 3)
        return
    if forma == "cuadrado":
        pts = [(180, 300), (540, 300), (540, 660), (180, 660), (180, 300)]
        pos = [(360, 262), (588, 480), (360, 700), (132, 480)]
    else:
        pts = [(150, 720), (570, 720), (150, 350), (150, 720)]
        pos = [(360, 770), (110, 540), (390, 500)]
    tiza(d, _tramo(pts, p / 0.7), col, 8, tl)
    if forma != "cuadrado" and p > 0.5:
        tiza(d, [(150, 690), (180, 690), (180, 720)], BLANCO, 4, tl)
    for k, xy in enumerate(pos):
        if et[k] and p > 0.2 + k * 0.18:
            s = pop((p - 0.2 - k * 0.18) / 0.12)
            texto(d, xy, et[k], fuente(max(10, int(56 * min(s, 1.15))), True), AMARILLO if k == 2 else BLANCO, 3)


def esc_lista(img, d, v, p, tl, col):
    items = [str(x) for x in v.get("items", [])][:4] or ["?"]
    n = len(items)
    for k, it in enumerate(items):
        s = pop((p - k / n * 0.8) / 0.15)
        if s <= 0:
            continue
        y = 290 + k * 135
        tam = 56
        while tam > 30 and d.textlength(it, font=fuente(tam, True)) > 520:
            tam -= 4
        d.ellipse((60, y - 22, 104, y + 22), fill=ACENTOS[k % 4])
        d.text((125, y), it, font=fuente(max(10, int(tam * min(s, 1.1))), True), fill=BLANCO, anchor="lm", stroke_width=2, stroke_fill=(10, 10, 20))


ESCENAS = {"texto_grande": esc_texto_grande, "ecuacion": esc_ecuacion, "grafico": esc_grafico,
           "numero": esc_numero, "figura": esc_figura, "lista": esc_lista}


# ---------- elementos fijos ----------
def _simbolos(d, t, i):
    r = random.Random(i * 31 + 5)
    for k in range(11):
        x = (r.uniform(0, W) + math.sin(t * 0.7 + k) * 25) % W
        y = (r.uniform(0, H) - t * r.uniform(12, 30)) % H
        d.text((x, y), r.choice(SIMBOLOS), font=fuente(r.choice([44, 60, 84]), True), fill=(52, 58, 98), anchor="mm")


def _profe(d, t, hablando, mood, col):
    cx, cy = W // 2, 985 + (math.sin(t * 7) * 5 if hablando else math.sin(t * 2) * 2)
    d.rounded_rectangle((cx - 150, cy + 90, cx + 150, cy + 300), 60, fill=col)  # hombros
    d.ellipse((cx - 108, cy - 110, cx + 108, cy + 110), fill=(255, 201, 139), outline=(10, 10, 20), width=6)
    for dx in (-60, -20, 20, 60):  # pelo parado
        d.line((cx + dx, cy - 105, cx + dx * 1.3, cy - 150 - abs(dx) * 0.3), fill=(40, 28, 20), width=9)
    mira = math.sin(t * 1.3) * 6
    parp = (t % 3.4) < 0.12
    for s in (-1, 1):
        ex = cx + s * 46
        d.ellipse((ex - 34, cy - 50, ex + 34, cy + 16), fill=(255, 255, 255), outline=(10, 10, 20), width=5)
        if not parp:
            d.ellipse((ex - 11 + mira, cy - 28, ex + 11 + mira, cy - 4), fill=(10, 10, 20))
        else:
            d.line((ex - 30, cy - 17, ex + 30, cy - 17), fill=(10, 10, 20), width=6)
    # cejas: (altura, inclinación) por ojo
    altura, incl = {"feliz": (-8, 0), "enojado": (4, 16), "loco": (-14, -10), "asombrado": (-24, 0)}.get(mood, (-8, 0))
    for s in (-1, 1):
        ex = cx + s * 46
        e = incl * (1 if mood != "loco" else s)
        d.line((ex - 32, cy - 72 + altura - s * e, ex + 32, cy - 72 + altura + s * e), fill=(40, 28, 20), width=10)
    if hablando:
        ab = 0.5 + 0.5 * math.sin(t * 38)
        d.ellipse((cx - 36, cy + 42, cx + 36, cy + 56 + 46 * ab), fill=(120, 20, 40), outline=(10, 10, 20), width=5)
    else:
        d.arc((cx - 40, cy + 20, cx + 40, cy + 80), 20, 160, fill=(10, 10, 20), width=6)


class Animador:
    def __init__(self, escenas, inicios, fin, palabras, nombre_canal):
        self.escenas, self.inicios, self.fin, self.palabras, self.canal = escenas, inicios, fin, palabras, nombre_canal
        self.fondos = {}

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
        if i not in self.fondos:
            self.fondos = {i: _fondo(i)}
        img = self.fondos[i].copy()
        d = ImageDraw.Draw(img)
        _simbolos(d, t, i)
        random.seed(int(t * 30))
        vis = esc.get("visual", {})
        ESCENAS.get(vis.get("tipo"), esc_texto_grande)(img, d, vis, p, tl, col)
        hablando = any(w["t"] <= t <= w["fin"] + 0.05 for w in self.palabras)
        _profe(d, t, hablando, esc.get("mood", "feliz"), col)
        d.rectangle((0, 0, W * c01(t / self.fin), 10), fill=col)
        texto(d, (W // 2, 70), self.canal.upper(), fuente(34), (200, 205, 230))
        if tl < 0.18:  # flash entre escenas
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), (1 - tl / 0.18) * 0.55)
        return img
