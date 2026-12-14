"""Motor 3D propio (solo numpy + Pillow): cámara en perspectiva con movimiento real, cajas con luz y niebla,
personajes de bloques articulados, un pueblo, y una balanza gigante que se inclina.

    render3d(v, t, p, tl) -> (imagen RGB 720x1280, [(x, y, texto, tam, color)])   # etiquetas para dibujar encima

Se usa en la escena 'pueblo3d' de granja/animacion.py. Algoritmo del pintor con recorte contra el plano cercano:
sin z-buffer, suficiente para escenas de pocos cientos de caras.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

W, H = 720, 1280
LUZ = np.array([-0.45, 0.85, -0.35])
LUZ = LUZ / np.linalg.norm(LUZ)
CIELOS = {"dia": ((70, 150, 240), (190, 225, 250)), "noche": ((8, 10, 40), (60, 45, 100)), "rojo": ((80, 8, 20), (245, 115, 40))}
SUELO = {"dia": ((92, 165, 70), (80, 150, 60)), "noche": ((30, 70, 50), (26, 60, 44)), "rojo": ((120, 95, 55), (105, 82, 48))}
CAMISAS = [(60, 120, 230), (230, 80, 80), (80, 200, 110), (240, 190, 50), (180, 90, 220), (240, 130, 40)]
PIEL = (246, 205, 160)
PELOS = [(60, 38, 24), (235, 190, 70), (30, 30, 36), (150, 70, 40), (200, 90, 140), (90, 60, 140)]


def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


I3 = np.eye(3)
_CARAS = []
for _eje in range(3):
    for _sig in (-1, 1):
        _n = np.zeros(3)
        _n[_eje] = _sig
        _u, _v = np.zeros(3), np.zeros(3)
        _u[(_eje + 1) % 3] = 1
        _v[(_eje + 2) % 3] = 1
        _CARAS.append((_n, _n * 0.5 + _u * 0.5 + _v * 0.5, _n * 0.5 - _u * 0.5 + _v * 0.5, _n * 0.5 - _u * 0.5 - _v * 0.5, _n * 0.5 + _u * 0.5 - _v * 0.5))


def caja(pivote, desplaz, tam, color, R=I3):
    """Cuboide de tamaño `tam`, con su centro en pivote + R @ desplaz (para articular miembros alrededor de un pivote)."""
    tam = np.array(tam, dtype=float)
    out = []
    for n, a, b, c, d in _CARAS:
        vs = np.array([pivote + R @ (np.asarray(desplaz) + q * tam) for q in (a, b, c, d)])
        out.append((vs, color, R @ n))
    return out


def piramide(centro, base, alto, color):
    h = base / 2
    ap = np.array(centro) + [0, alto, 0]
    esq = [np.array(centro) + [dx * h, 0, dz * h] for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    out = []
    for k in range(4):
        a, b = esq[k], esq[(k + 1) % 4]
        n = np.cross(b - a, ap - a)
        n = n / (np.linalg.norm(n) + 1e-9)
        out.append((np.array([a, b, ap, ap]), color, n))
    return out


class Camara:
    def __init__(self, pos, objetivo, foco=900.0):
        self.pos = np.array(pos, dtype=float)
        f = np.array(objetivo, dtype=float) - self.pos
        self.f = f / np.linalg.norm(f)
        self.r = np.cross(self.f, [0, 1, 0])
        self.r /= np.linalg.norm(self.r)
        self.u = np.cross(self.r, self.f)
        self.foco = foco

    def cam(self, p):
        d = np.asarray(p) - self.pos
        return np.array([d @ self.r, d @ self.u, d @ self.f])

    def proy(self, p):
        c = self.cam(p)
        if c[2] < 0.3:
            return None
        return (W / 2 + self.foco * c[0] / c[2], H * 0.42 - self.foco * c[1] / c[2], c[2])


def _recortar(pts):
    """Sutherland-Hodgman contra el plano z = 0.3 (en espacio de cámara)."""
    out = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        ia, ib = a[2] >= 0.3, b[2] >= 0.3
        if ia:
            out.append(a)
        if ia != ib:
            k = (0.3 - a[2]) / (b[2] - a[2])
            out.append(a + (b - a) * k)
    return out


def dibujar(img, caras, cam, niebla_col, tipo_niebla=70.0):
    """Pinta caras ordenadas de lejos a cerca (algoritmo del pintor)."""
    d = ImageDraw.Draw(img)
    lista = []
    for vs, col, n in caras:
        c = vs.mean(0)
        if np.dot(n, cam.pos - c) <= 0:
            continue
        cs = [cam.cam(v) for v in vs]
        if max(q[2] for q in cs) < 0.3:
            continue
        lista.append((sum(q[2] for q in cs) / len(cs), cs, col, n))
    lista.sort(key=lambda x: -x[0])
    for prof, cs, col, n in lista:
        poli = _recortar(cs)
        if len(poli) < 3:
            continue
        luz = 0.5 + 0.5 * max(0.0, float(np.dot(n, LUZ)))
        k = max(0.0, min(1.0, prof / tipo_niebla)) ** 1.4
        c = tuple(int((col[j] * luz) * (1 - k) + niebla_col[j] * k) for j in range(3))
        pts = [(W / 2 + cam.foco * q[0] / q[2], H * 0.42 - cam.foco * q[1] / q[2]) for q in poli]
        d.polygon(pts, fill=c)
        if prof < 40:
            d.line(pts + [pts[0]], fill=tuple(int(x * 0.55) for x in c), width=1)


# ---------- personaje de bloques ----------
def pose(accion, t, p, k):
    """Ángulos de las articulaciones según la acción. Devuelve dict con brazos (rx, rz), piernas (rx), salto, caída, cara."""
    f = math.sin(t * 12 + k)
    P = dict(bl=(0.05 + 0.08 * f, 0.0), br=(-0.05 - 0.08 * f, 0.0), ll=0.0, lr=0.0, salto=0.04 * abs(math.sin(t * 3 + k)), caida=0.0, cara="normal", giro=0.0, temblor=0.0, avance=0.0)
    if accion == "saluda":
        P["br"] = (math.pi * 0.95 + 0.25 * math.sin(t * 9), 0.35)
    elif accion == "salta":
        P["salto"] = abs(math.sin(t * 5 + k)) * 1.6
        P["bl"], P["br"] = (math.pi * 0.9, 0.2), (math.pi * 0.9, -0.2)
        P["cara"] = "risa"
    elif accion == "corre":
        P["bl"], P["br"] = (f * 0.9, 0), (-f * 0.9, 0)
        P["ll"], P["lr"] = (-f * 0.7), (f * 0.7)
        P["avance"] = math.sin(t * 2.0 + k) * 3.0
    elif accion == "asusta":
        P["bl"], P["br"] = (math.pi * 0.85 + 0.2 * f, 0.5), (math.pi * 0.85 - 0.2 * f, -0.5)
        P["cara"] = "susto"
        P["temblor"] = 0.07
        P["salto"] = abs(math.sin(t * 9 + k)) * 0.25
    elif accion == "cae":
        P["caida"] = -1.45 * min(1.0, p / 0.5)
        P["cara"] = "susto"
    elif accion == "rie":
        P["bl"], P["br"] = (0.3 + 0.4 * f, 0.3), (0.3 - 0.4 * f, -0.3)
        P["cara"] = "risa"
        P["temblor"] = 0.05
    elif accion == "baila":
        P["bl"], P["br"] = (math.pi * 0.8 + 0.5 * f, 0.4), (math.pi * 0.8 - 0.5 * f, -0.4)
        P["ll"], P["lr"] = 0.35 * f, -0.35 * f
        P["giro"] = 0.35 * math.sin(t * 5 + k)
        P["cara"] = "risa"
    elif accion == "señala":
        P["br"] = (math.pi * 0.5, 0.0)
        P["cara"] = "normal"
    elif accion == "explota":
        P["cara"] = "susto"
        P["bl"], P["br"] = (math.pi * 0.85, 0.5), (math.pi * 0.85, -0.5)
    return P


def personaje(pos, giro_y, accion, t, p, k, camisa, pantalon, esc=1.0, expl=0.0):
    """Lista de caras de un personaje estilo Roblox, articulado. expl>0: las partes salen despedidas."""
    P = pose(accion, t, p, k)
    pos = np.array(pos, dtype=float) + [P["avance"], P["salto"] * esc, 0]
    Rg = ry(giro_y + P["giro"] + (math.sin(t * 40) * P["temblor"]))
    if P["caida"]:
        Rg = Rg @ rx(P["caida"])
    u = esc
    caras = []
    centro = pos + [0, 1.5 * u, 0]

    def parte(pivote_loc, desp, tam, col, R=I3):
        piv = pos + Rg @ (np.array(pivote_loc) * u)
        if expl > 0:
            dir_ = (piv + Rg @ (np.array(desp) * u)) - centro
            nrm = np.linalg.norm(dir_) + 1e-6
            piv = piv + dir_ / nrm * expl * 5.0 + [0, expl * 3.0 - 6.0 * expl * expl, 0]
            R = rx(expl * 5 * (1 + hash(str(pivote_loc)) % 3)) @ R
        return caja(piv, Rg @ (np.array(desp) * u), np.array(tam) * u, col, Rg @ R)

    pelo = PELOS[k % len(PELOS)]
    zap = (40, 40, 52)
    # piernas con zapatillas
    for lado, ang in ((-1, P["ll"]), (1, P["lr"])):
        caras += parte((lado * 0.3, 1.0, 0), (0, -0.5, 0), (0.58, 1.0, 0.52), pantalon, rx(ang))
        caras += parte((lado * 0.3, 1.0, 0), (0, -0.92, -0.1), (0.64, 0.2, 0.72), zap, rx(ang))
    # torso con cinturón y cuello
    caras += parte((0, 1.0, 0), (0, 0.6, 0), (1.3, 1.2, 0.68), camisa)
    caras += parte((0, 1.0, 0), (0, 0.04, 0), (1.34, 0.16, 0.72), (35, 35, 45))
    # brazos con manos (piel)
    for lado, (a_, z) in ((-1, P["bl"]), (1, P["br"])):
        R = rz(lado * z) @ rx(a_)
        caras += parte((lado * 0.9, 1.95, 0), (0, -0.4, 0), (0.46, 0.9, 0.52), camisa, R)
        caras += parte((lado * 0.9, 1.95, 0), (0, -1.0, 0), (0.42, 0.34, 0.46), PIEL, R)
    # cabeza: cuello, cara, pelo con flequillo
    caras += parte((0, 2.2, 0), (0, 0.1, 0), (0.5, 0.25, 0.5), PIEL)
    caras += parte((0, 2.2, 0), (0, 0.55, 0), (1.12, 1.05, 1.04), PIEL)
    caras += parte((0, 2.2, 0), (0, 1.12, 0.03), (1.2, 0.34, 1.12), pelo)
    caras += parte((0, 2.2, 0), (0, 0.78, 0.5), (1.2, 0.3, 0.16), pelo)
    ojo, blanco, boca = (25, 25, 35), (255, 255, 255), (120, 35, 40)
    for lado in (-1, 1):
        caras += parte((0, 2.2, 0), (lado * 0.62, 0.55, 0), (0.12, 0.34, 0.3), PIEL)  # orejas
        if P["cara"] == "risa":
            caras += parte((0, 2.2, 0), (lado * 0.27, 0.66, -0.53), (0.3, 0.09, 0.05), ojo)
        else:
            gr = 0.4 if P["cara"] == "susto" else 0.32
            caras += parte((0, 2.2, 0), (lado * 0.27, 0.64, -0.53), (gr, gr * 1.1, 0.05), blanco)
            caras += parte((0, 2.2, 0), (lado * 0.27, 0.62, -0.56), (gr * 0.5, gr * 0.6, 0.05), ojo)
        caras += parte((0, 2.2, 0), (lado * 0.27, 0.9, -0.53), (0.34, 0.07, 0.05), pelo)  # cejas
        caras += parte((0, 2.2, 0), (lado * 0.4, 0.34, -0.53), (0.2, 0.12, 0.05), (245, 150, 140))  # cachetes
    if P["cara"] == "susto":
        caras += parte((0, 2.2, 0), (0, 0.2, -0.54), (0.26, 0.3, 0.05), boca)
    elif P["cara"] == "risa":
        caras += parte((0, 2.2, 0), (0, 0.26, -0.54), (0.5, 0.2, 0.05), boca)
        caras += parte((0, 2.2, 0), (0, 0.33, -0.57), (0.4, 0.07, 0.05), blanco)
    else:
        caras += parte((0, 2.2, 0), (-0.14, 0.24, -0.54), (0.2, 0.07, 0.05), boca)
        caras += parte((0, 2.2, 0), (0.1, 0.27, -0.54), (0.22, 0.07, 0.05), boca)
    return caras



def monstruo(pos, esc, t, p, expl=0.0):
    """Monstruo de bloques: cuerpo violeta, cuernos, ojos que brillan, dientes y brazos que se agitan."""
    verde, osc = (120, 60, 170), (70, 30, 110)
    x, y, z = pos
    f = math.sin(t * 6)
    caras = []

    def b(desp, tam, col, R=I3):
        d_ = np.array(desp) * esc
        piv = np.array([x, y + abs(f) * 0.25 * esc, z]) + d_
        if expl > 0:
            n = np.linalg.norm(d_) + 1e-6
            piv = piv + d_ / n * expl * 9 + [0, expl * 4 - 7 * expl * expl, 0]
            R = rx(expl * 6 + len(str(desp))) @ R
        return caja(piv, 0, np.array(tam) * esc, col, R)

    caras += b((-0.8, 1.0, 0), (0.9, 2.0, 0.9), osc) + b((0.8, 1.0, 0), (0.9, 2.0, 0.9), osc)
    caras += b((0, 3.0, 0), (3.2, 2.6, 1.8), verde)
    caras += b((0, 2.6, -0.95), (2.0, 1.4, 0.1), (200, 160, 220))
    for lado in (-1, 1):
        caras += b((lado * 2.2, 3.4 + 0.4 * f * lado, -0.2), (0.9, 2.4, 0.9), verde, rz(lado * (0.5 + 0.3 * f)))
        caras += b((lado * 2.6, 2.2, -0.2), (1.0, 0.8, 1.0), (90, 200, 90))
    caras += b((0, 5.2, -0.1), (2.4, 1.9, 2.0), verde)
    for lado in (-1, 1):
        caras += b((lado * 0.6, 5.5, -1.06), (0.55, 0.55, 0.08), (255, 240, 60))
        caras += b((lado * 0.6, 5.5, -1.1), (0.2, 0.3, 0.08), (30, 10, 10))
        caras += b((lado * 0.95, 6.5, 0), (0.45, 1.0, 0.45), (240, 235, 210))
    caras += b((0, 4.7, -1.06), (1.5, 0.45, 0.08), (60, 10, 20))
    for k in (-0.5, 0, 0.5):
        caras += b((k, 4.9, -1.1), (0.22, 0.3, 0.08), (255, 255, 255))
    return caras

# ---------- escenario ----------
def suelo(cielo):
    a, b = SUELO[cielo]
    caras = []
    caras.append((np.array([[-300, 0, -300], [300, 0, -300], [300, 0, 300], [-300, 0, 300]], dtype=float)[::-1], tuple(int(x * 0.9) for x in a), np.array([0, 1.0, 0])))
    for i in range(-5, 5):
        for j in range(-2, 9):
            x0, z0 = i * 5.0, j * 5.0
            camino = abs(x0 + 2.5) < 3
            col = ((205, 178, 120) if (i + j) % 2 else (193, 164, 108)) if camino else (a if (i + j) % 2 else b)
            if camino and cielo == "rojo":
                col = (150, 110, 70)
            caras.append((np.array([[x0, 0.01, z0], [x0, 0.01, z0 + 5], [x0 + 5, 0.01, z0 + 5], [x0 + 5, 0.01, z0]]), col, np.array([0, 1.0, 0])))
    return caras


def casa(x, z, col, techo, escala=1.0):
    s = escala
    c = caja(np.array([x, 1.5 * s, z]), 0, (4.4 * s, 3.0 * s, 4.4 * s), col)
    c += piramide([x, 3.0 * s, z], 5.4 * s, 2.2 * s, techo)
    c += caja(np.array([x, 0.9 * s, z - 2.22 * s]), 0, (0.9 * s, 1.8 * s, 0.1), (90, 58, 34))
    c += caja(np.array([x + 1.4 * s, 1.9 * s, z - 2.22 * s]), 0, (0.9 * s, 0.8 * s, 0.1), (255, 226, 130))
    c += caja(np.array([x - 1.4 * s, 1.9 * s, z - 2.22 * s]), 0, (0.9 * s, 0.8 * s, 0.1), (255, 226, 130))
    return c


def arbol(x, z):
    return caja(np.array([x, 1.0, z]), 0, (0.7, 2.0, 0.7), (110, 76, 44)) + caja(np.array([x, 3.0, z]), 0, (2.6, 2.2, 2.6), (60, 140, 55)) + caja(np.array([x, 4.5, z]), 0, (1.6, 1.4, 1.6), (70, 155, 62))


def pila(n, tam, centro, colores):
    """n cubos apilados en capas de 3x3 sobre `centro` (la cara de arriba de la bandeja)."""
    caras = []
    for k in range(n):
        capa, q = divmod(k, 9)
        i, j = divmod(q, 3)
        pos = np.array(centro) + [(j - 1) * tam * 1.08, tam / 2 + capa * tam * 1.02, (i - 1) * tam * 1.08]
        caras += caja(pos, 0, (tam, tam, tam), colores[k % len(colores)])
    return caras


def balanza(cfg, p, t):
    """Balanza gigante en la plaza. cfg: izq/der (cubos), caja_x (bool), antes (dict con valores iniciales), inclinacion."""
    antes = cfg.get("antes") or {}
    k = min(1.0, p / 0.5)
    mix = lambda a, b: a + (b - a) * k * k * (3 - 2 * k)
    izq_n = int(cfg.get("izq", 0)) if (not antes or p >= 0.5) else int(antes.get("izq", cfg.get("izq", 0)))
    der_n = int(cfg.get("der", 0)) if (not antes or p >= 0.5) else int(antes.get("der", cfg.get("der", 0)))
    caja_x = bool(cfg.get("caja_x")) if (not antes or p >= 0.5) else bool(antes.get("caja_x", cfg.get("caja_x")))
    w_izq = float(cfg.get("peso_izq", izq_n + (8 if caja_x else 0)))
    w_der = float(cfg.get("peso_der", der_n))
    if antes:
        w_izq0 = float(antes.get("peso_izq", antes.get("izq", 0) + (8 if antes.get("caja_x") else 0)))
        w_der0 = float(antes.get("peso_der", antes.get("der", 0)))
        w_izq, w_der = mix(w_izq0, w_izq), mix(w_der0, w_der)
    tot = max(w_izq + w_der, 1.0)
    th_obj = float(np.clip((w_der - w_izq) / tot * 1.2, -0.55, 0.55))
    th = th_obj + 0.018 * math.sin(t * 3.0)
    base = np.array([0.0, 0.0, 7.0])
    L = 3.8
    caras = []
    caras += caja(base + [0, 0.25, 0], 0, (2.2, 0.5, 2.2), (90, 90, 110))
    caras += caja(base + [0, 2.6, 0], 0, (0.4, 4.2, 0.4), (130, 100, 70))
    pv = base + [0, 4.7, 0]
    caras += caja(pv, 0, (L * 2 + 0.6, 0.3, 0.4), (150, 115, 80), rz(th))
    etiquetas = []
    for lado in (-1, 1):
        ext = pv + [lado * L * math.cos(th), lado * L * math.sin(th), 0]
        bandeja = ext + [0, -2.1, 0]
        caras += caja(ext + [0, -1.0, 0], 0, (0.07, 2.0, 0.07), (200, 200, 210))
        caras += caja(bandeja, 0, (2.6, 0.18, 2.6), (210, 190, 120))
        tope = bandeja + [0, 0.09, 0]
        if lado == -1:
            n, x = izq_n, caja_x
            if x:
                caras += caja(tope + [0, 0.6, 0], 0, (1.3, 1.2, 1.3), (190, 255, 0))
                etiquetas.append((tope + [0, 0.6, -0.68], "x", 1.0, (10, 10, 15)))
                tope = tope + [0.0, 0.0, 0.0]
                caras += pila(n, 0.5, tope + [0.55, 1.2, 0.0], [(255, 64, 150), (0, 222, 255), (255, 150, 0)]) if n else []
            else:
                caras += pila(n, 0.55, tope, [(255, 64, 150), (0, 222, 255), (255, 150, 0)])
        else:
            tam = 0.55 if der_n <= 9 else 0.42
            caras += pila(der_n, tam, tope, [(255, 150, 0), (255, 64, 150), (0, 222, 255)])
        tx = cfg.get("izq_txt") if lado == -1 else cfg.get("der_txt")
        if tx:
            etiquetas.append((bandeja + [0, 2.6 + (0.8 if lado == -1 and caja_x else 0), 0], str(tx), 1.0, (255, 255, 255)))
    return caras, etiquetas


def camara(modo, t, p, objetivo=(0.0, 3.0, 7.0)):
    ox, oy, oz = objetivo
    if modo == "orbita":
        a = -0.55 + 1.1 * p
        pos = (ox + 15 * math.sin(a), 4.2 + 0.5 * math.sin(t * 0.8), oz - 15 * math.cos(a))
    elif modo == "cerca":
        pos = (ox - 2.5 + 1.2 * math.sin(t * 0.7), 3.0, oz - 15.0 + 2.5 * p)
        objetivo = (ox, 2.6, oz)
    elif modo == "alto":
        pos = (ox + 4 * math.sin(t * 0.5), 11.0 - 2.0 * p, oz - 9.0)
    else:  # frente: se acerca despacio, con un poquito de pulso
        pos = (ox + 1.0 * math.sin(t * 0.6), 3.6 + 0.2 * math.sin(t * 0.9), oz - 17.5 + 3.0 * p)
        objetivo = (ox, 2.2, oz - 3.0)
    pos = (pos[0] + 0.12 * math.sin(t * 1.3), pos[1] + 0.09 * math.sin(t * 1.9 + 1), pos[2] + 0.1 * math.sin(t * 1.1))
    return Camara(pos, objetivo)



def dibujar_grupos(img, grupos, cam, niebla_col):
    """Cada objeto (personaje, casa, árbol...) es un grupo: se ordenan los grupos por distancia y, dentro de cada uno, las caras.
    Así las partes de un objeto nunca se mezclan con las de otro (era la causa de los personajes 'bugueados')."""
    orden = []
    for caras, fog in grupos:
        if not caras:
            continue
        c = np.mean([vs.mean(0) for vs, _, _ in caras], axis=0)
        orden.append((cam.cam(c)[2], caras, fog))
    orden.sort(key=lambda x: -x[0])
    for _, caras, fog in orden:
        dibujar(img, caras, cam, niebla_col, fog)


def nubes_y_astros(img, cielo, t):
    """Sol/luna, nubes que se desplazan y estrellas que titilan, dibujados sobre el cielo (2D)."""
    d = ImageDraw.Draw(img, "RGBA")
    if cielo == "noche":
        rr = np.random.default_rng(4)
        for _ in range(70):
            x, y, ph = rr.integers(0, W), rr.integers(0, 520), rr.random() * 6
            a = int(120 + 120 * math.sin(t * 3 + ph))
            d.rectangle((x, y, x + 3, y + 3), fill=(255, 255, 255, max(40, a)))
        d.ellipse((540, 110, 640, 210), fill=(240, 240, 220, 255))
        d.ellipse((565, 125, 665, 225), fill=(10, 14, 48, 255))
    else:
        sol = (255, 244, 170, 255) if cielo == "dia" else (255, 190, 80, 255)
        for r, a in ((95, 40), (70, 70), (48, 255)):
            d.ellipse((120 - r, 150 - r, 120 + r, 150 + r), fill=sol[:3] + (a,))
    col = (255, 255, 255, 215) if cielo == "dia" else ((60, 40, 50, 190) if cielo == "rojo" else (80, 85, 130, 160))
    for k in range(7):
        x = (k * 190 + t * (10 + 7 * (k % 3))) % (W + 400) - 200
        y = 70 + (k * 67) % 300
        s = 0.8 + (k % 3) * 0.35
        for dx, dy, w, h in ((0, 0, 150, 44), (30, -26, 90, 42), (80, -14, 100, 40), (-30, 8, 90, 34)):
            d.rounded_rectangle((x + dx * s, y + dy * s, x + (dx + w) * s, y + (dy + h) * s), radius=int(20 * s), fill=col)


def arbol_v(x, z, t):
    sw = 0.14 * math.sin(t * 1.7 + x * 0.7)
    return (caja(np.array([x, 1.0, z]), 0, (0.7, 2.0, 0.7), (110, 76, 44))
            + caja(np.array([x + sw, 3.0, z]), 0, (2.6, 2.2, 2.6), (60, 140, 55))
            + caja(np.array([x + sw * 1.6, 4.5, z]), 0, (1.6, 1.4, 1.6), (72, 158, 64)))


def decorado(t, cielo):
    """Lo que le da vida al pueblo: montañas, valla, faroles, molino que gira, humo, flores, mariposas, pájaros. Devuelve grupos."""
    G = []
    for x in range(-150, 151, 60):
        G.append((piramide([x + 12, 0, 120], 70, 34 + (x % 25), (105, 120, 160) if cielo == "dia" else (50, 55, 90)), 200.0))
    for lado in (-1, 1):  # valla a los costados del camino
        for z in range(-4, 44, 4):
            f = caja(np.array([lado * 5.8, 0.6, z]), 0, (0.25, 1.2, 0.25), (150, 110, 70))
            f += caja(np.array([lado * 5.8, 0.95, z + 2]), 0, (0.12, 0.14, 4.0), (170, 128, 84))
            f += caja(np.array([lado * 5.8, 0.55, z + 2]), 0, (0.12, 0.14, 4.0), (170, 128, 84))
            G.append((f, 70.0))
    for z in (4, 15, 27, 38):  # faroles
        for lado in (-1, 1):
            f = caja(np.array([lado * 6.6, 1.8, z]), 0, (0.2, 3.6, 0.2), (60, 60, 70))
            f += caja(np.array([lado * 6.6, 3.8, z]), 0, (0.7, 0.7, 0.7), (255, 238, 150) if cielo != "dia" or True else (255, 238, 150))
            G.append((f, 70.0))
    wx, wz = -24.0, 34.0  # molino
    f = caja(np.array([wx, 3.0, wz]), 0, (4.0, 6.0, 4.0), (225, 215, 190)) + piramide([wx, 6.0, wz], 4.8, 2.4, (170, 70, 60))
    ang = t * 1.1
    R = rz(ang)
    for k in range(4):
        f += caja(np.array([wx, 5.0, wz - 2.2]), np.array([0, 3.2, 0]), (0.5, 6.0, 0.15), (245, 245, 245), R @ rz(k * math.pi / 2))
    G.append((f, 90.0))
    rr = np.random.default_rng(11)
    flores = []
    for _ in range(46):
        x = rr.choice([-1, 1]) * rr.uniform(7, 26)
        z = rr.uniform(-6, 40)
        col = [(255, 90, 150), (255, 220, 60), (255, 255, 255), (120, 160, 255)][rr.integers(0, 4)]
        sw = 0.08 * math.sin(t * 2 + x)
        flores += caja(np.array([x + sw, 0.3, z]), 0, (0.12, 0.6, 0.12), (50, 130, 50)) + caja(np.array([x + sw, 0.7, z]), 0, (0.34, 0.3, 0.34), col)
    G.append((flores, 60.0))
    rocas = []
    for k in range(26):  # piedritas sobre el camino
        rocas += caja(np.array([rr.uniform(-4.5, 4.5), 0.05, rr.uniform(-8, 30)]), 0, (rr.uniform(0.3, 0.7), 0.1, rr.uniform(0.3, 0.6)), (150, 128, 90))
    for k in range(10):
        x, z = rr.choice([-1, 1]) * rr.uniform(6.5, 20), rr.uniform(-4, 38)
        rocas += caja(np.array([x, 0.35, z]), 0, (rr.uniform(0.6, 1.3), 0.7, rr.uniform(0.6, 1.2)), (140, 140, 150))
    G.append((rocas, 60.0))
    mar = []
    for k in range(5):  # mariposas
        a = t * (1.2 + 0.2 * k) + k * 1.7
        x, y, z = 4 * math.sin(a) + (k - 2) * 2.2, 2.2 + 0.7 * math.sin(a * 2.3) + 0.4 * k % 2, 6 + 5 * math.cos(a * 0.9) + k * 1.5
        ala = 0.25 + 0.2 * abs(math.sin(t * 14 + k))
        col = [(255, 130, 60), (255, 230, 80), (255, 120, 190), (150, 200, 255), (255, 255, 255)][k]
        mar += caja(np.array([x, y, z]), 0, (0.4, 0.06, ala), col) + caja(np.array([x, y, z]), 0, (0.07, 0.07, 0.3), (40, 30, 30))
    G.append((mar, 60.0))
    pj = []
    for k in range(4):  # pájaros cruzando el cielo
        x = ((t * (3 + k) + k * 17) % 90) - 45
        y = 13 + 2.5 * math.sin(t + k) + k
        ala = 0.9 * math.sin(t * 10 + k)
        pj += caja(np.array([x, y, 28 + 6 * k]), 0, (0.8, 0.25, 0.35), (50, 50, 60))
        pj += caja(np.array([x - 0.5, y + ala * 0.5, 28 + 6 * k]), 0, (0.7, 0.08, 0.4), (70, 70, 80))
        pj += caja(np.array([x + 0.5, y + ala * 0.5, 28 + 6 * k]), 0, (0.7, 0.08, 0.4), (70, 70, 80))
    G.append((pj, 200.0))
    return G


def humo(x, z, t, k):
    f = []
    for j in range(4):
        q = ((t * 0.6 + j * 0.25 + k * 0.13) % 1.0)
        f += caja(np.array([x + 1.2 + 0.7 * q + 0.3 * math.sin(t + j), 4.4 + 3.4 * q, z]), 0, (0.4 + 0.9 * q,) * 3, (235 - int(40 * q),) * 3)
    return f


def paseantes(t, cielo):
    """Vecinos de fondo que caminan por el camino, para que el pueblo esté vivo."""
    G = []
    for k in range(3):
        z = 9 + ((t * (1.6 + 0.3 * k) + k * 9) % 34)
        x = (-1) ** k * (1.4 + 0.8 * k)
        G.append((personaje((x, 0, z), 0.0 if k % 2 == 0 else math.pi, "corre", t * 0.5 + k, 0.5, k + 2, CAMISAS[(k + 3) % 6], (60, 60, 80), 1.0), 70.0))
    return G


def render3d(v, t, p, tl):
    cielo = str(v.get("cielo", "dia"))
    cielo = cielo if cielo in CIELOS else "dia"
    a, b = CIELOS[cielo]
    g = np.linspace(0, 1, H)[:, None, None]
    img = Image.fromarray((np.array(a) * (1 - g) + np.array(b) * g).astype("uint8") * np.ones((H, W, 3), dtype="uint8"))
    nubes_y_astros(img, cielo, t)
    cam = camara(str(v.get("camara", "frente")), t, p)
    base_suelo = suelo(cielo)
    grupos = decorado(t, cielo) + paseantes(t, cielo)
    cols_casa = [(222, 205, 170), (200, 150, 120), (210, 180, 140), (190, 170, 200)]
    cols_techo = [(200, 60, 60), (150, 70, 160), (60, 110, 170), (200, 120, 50)]
    for lado in (-1, 1):
        for k in range(4):
            x = lado * (9 + k * 0.5 + (k % 2) * 1.5)
            z = 2 + k * 6.5
            grupos.append((casa(x, z, cols_casa[k % 4], cols_techo[k % 4], 1.0) + humo(x, z, t, k + (lado > 0) * 2), 70.0))
    for x, z in ((-6.5, 4), (7.5, 9), (-12, 16), (13, 20), (-8, 24), (8, 28), (-16, 8), (16, 12), (-20, 22), (20, 30), (-10, 34), (10, 36)):
        grupos.append((arbol_v(x, z, t), 70.0))
    etiquetas = []
    if isinstance(v.get("balanza"), dict):
        cb, eb = balanza(v["balanza"], p, t)
        grupos.append((cb, 70.0))
        etiquetas += eb
    if v.get("cartel"):
        grupos.append((caja(np.array([-5.2, 1.4, 4.2]), 0, (0.25, 2.8, 0.25), (110, 76, 44)) + caja(np.array([-5.2, 3.1, 4.1]), 0, (4.2, 2.1, 0.2), (225, 185, 125)), 70.0))
        etiquetas.append((np.array([-5.2, 3.1, 3.95]), str(v["cartel"]).upper()[:40], 2.0, (50, 28, 12)))
    m = v.get("monstruo")
    if isinstance(m, dict):
        z0, z1 = float(m.get("z0", 20)), float(m.get("z1", 9))
        q = min(1.0, p / 0.8)
        ex = max(0.0, (p - 0.55) / 0.45) if m.get("explota") else 0.0
        if ex < 0.95:
            grupos.append((monstruo((float(m.get("x", 0)), 0, z0 + (z1 - z0) * q), float(m.get("esc", 1.0)), t, p, ex), 90.0))
    pers = v.get("personajes", 3)
    if isinstance(pers, (int, float)):
        n = int(max(1, min(6, pers)))
        pers = [{"x": (-1) ** k * (2.6 + 1.5 * (k // 2)), "z": 1.0 + 1.1 * (k % 3)} for k in range(n)]
    accion = str(v.get("accion", "saluda"))
    for k, pe in enumerate(pers):
        acc = pe.get("accion") or (accion if k == 0 else ("asusta" if accion in ("explota", "cae", "asusta") else ("baila" if accion in ("baila", "rie") else ("saluda" if k % 2 else "parado"))))
        expl = 0.0
        if acc == "explota":
            expl = max(0.0, (p - 0.45) / 0.55)
            if expl > 0.9:
                continue
        gx = float(pe.get("x", 0))
        giro = math.pi + 0.3 * math.sin(k * 1.7 + t * 0.6)  # mira a cámara, con un leve vaivén
        grupos.append((personaje((gx, 0, float(pe.get("z", 4))), giro, acc if (acc != "explota" or p > 0.4) else "asusta", t + k * 0.6, p, k,
                                 CAMISAS[k % 6], (50, 60, 130) if k % 2 else (70, 70, 80), 1.0, expl), 70.0))
    dibujar(img, base_suelo, cam, b)
    dibujar_grupos(img, grupos, cam, b)
    if any(isinstance(pe, dict) and (pe.get("accion") == "explota") for pe in pers) or accion == "explota":
        q = (p - 0.45) / 0.15
        if 0 < q < 1:
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 245, 210)), 0.75 * (1 - q))
    out = []
    for pos, texto, esc, col in etiquetas:
        pr = cam.proy(pos)
        if pr:
            out.append((pr[0], pr[1], texto, max(12, int(esc * 26 * cam.foco / pr[2] / 30)), col))
    return img, out
