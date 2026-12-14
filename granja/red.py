"""La granja aprende sola de la RETENCIÓN real de TikTok con una red neuronal chica.

1. Al renderizar, cada video guarda sus "rasgos" (cómo está hecho: primera frase, adelanto, diálogo, tipos de escena con
   sus tiempos, estilo, voz, formato...).
2. TikTok Studio da la curva de retención segundo a segundo de cada video publicado (tiktok_web.leer_retencion).
3. Un conjunto de redes neuronales (MLP en numpy, cada una entrenada con un remuestreo distinto de los datos) aprende a
   predecir, a partir de los rasgos, cuánta gente sigue a 1, 2 y 3 segundos, a la mitad, qué parte del video miran y
   cuántos lo terminan. Las redes no coinciden del todo: esa diferencia es la incertidumbre, y se usa para explorar
   (Thompson: se sortea una red y se elige lo que esa red cree mejor).
4. Con eso elige el formato y el estilo de los próximos videos, qué video de la cola sale primero y qué guion de la
   biblioteca se renderiza; y escribe lecciones para Groq (qué escenas hacen que la gente se vaya), sin llamadas extra.

Con pocos videos una red neuronal no sabe nada: hasta MIN_VIDEOS medidos no se usa y decide el bandido de cerebro.py.
"""
import json
import math
import random
import re

import numpy as np

np.seterr(all="ignore")  # la librería de álgebra de macOS tira avisos falsos en matmul (resultados correctos)

from .estado import guardar, leer

MIN_VIDEOS = 10        # videos con retención medida antes de que la red opine
MIN_VISTAS = 20        # una curva con menos vistas es ruido
REDES = 10             # tamaño del conjunto
OCULTAS = 12
OBJETIVOS = ["r1", "r2", "r3", "mitad", "visto", "completo"]
PESO_OBJ = np.array([0.15, 0.15, 0.3, 0.15, 0.17, 0.08])   # el puntaje premia sobre todo no perderlos al principio


# ---------- rasgos ----------
def _palabras(s):
    return len(str(s or "").split())


def rasgos(escenas, inicios=None, dur=None, estilo=None, adelanto=None, extra=None):
    """Cómo está hecho un video. Sirve con el guion solo (antes de renderizar: los tiempos se estiman por palabras)
    o con los tiempos reales del render."""
    from .guion_mate import GROSERIAS
    n = max(1, len(escenas))
    pal = [_palabras(e.get("narracion")) for e in escenas]
    total = max(1, sum(pal))
    if inicios is None:  # ~2,7 palabras por segundo
        acum, inicios = 0, []
        for p in pal:
            inicios.append(acum / 2.7)
            acum += p
        dur = dur or acum / 2.7 + 0.4
    dur = dur or (inicios[-1] + 3)
    tipos = [(e.get("visual") or {}).get("tipo", "texto_grande") for e in escenas]
    texto = " ".join(str(e.get("narracion", "")) for e in escenas)
    primera = re.split(r"(?<=[.!?])\s", str(escenas[0].get("narracion", "")).strip())[0] if escenas else ""
    est = estilo or {}
    r = {
        "dur": dur / 60, "escenas": n / 20, "palabras": total / 120, "ritmo": n / max(dur, 1) * 2,
        "hook_palabras": _palabras(primera) / 20, "hook_seg": (inicios[1] if len(inicios) > 1 else dur) / 8,
        "adelanto": 1.0 if adelanto is not None else 0.0,
        "dialogo": sum(1 for e in escenas if e.get("habla") in ("economista", "abogado", "seguro", "intendente")) / 8,
        "puteadas": len(GROSERIAS.findall(texto)) / 6, "reacciones": sum(1 for e in escenas if e.get("reaccion")) / 8,
        "pregunta_hook": 1.0 if "?" in primera else 0.0, "numero_hook": 1.0 if re.search(r"\d|mil|millón|cien", primera) else 0.0,
        "en3d": tipos.count("pueblo3d") / n, "texto": tipos.count("texto_grande") / n,
        "ecuacion": tipos.count("ecuacion") / n, "ilustrado": sum(1 for t in tipos if t not in ("texto_grande", "ecuacion", "pueblo3d")) / n,
        "primera=" + tipos[0] if tipos else "primera=?": 1.0,
        "marca": 1.0 if est.get("marca", True) else 0.0, "portada": 1.0 if est.get("portada", True) else 0.0,
        "glitch": est.get("glitch", 1.0) / 1.25, "por_grupo": est.get("por_grupo", 3) / 4,
        "letra=" + str((est.get("letra") or ["Arial Black"])[0]): 1.0,
        "mayus": 1.0 if (est.get("letra") or [None, None, None, True])[3] else 0.0,
    }
    for k, v in (extra or {}).items():  # formato, voz, fondo, parte, origen...
        if isinstance(v, str):
            r[f"{k}={v}"] = 1.0
        elif isinstance(v, (int, float)):
            r[k] = float(v)
    # tiempos de cada escena, para ver en la curva en qué escena se va la gente (no entra a la red)
    r["_escenas"] = [[round(inicios[i], 2), tipos[i], escenas[i].get("habla") or ""] for i in range(len(escenas))]
    r["_dur"] = round(dur, 2)
    return r


def _sin_privados(r):
    return {k: v for k, v in r.items() if not k.startswith("_")}


# ---------- datos ----------
def objetivos(ret, dur):
    c = ret.get("curva") or []
    if len(c) < 4:
        return None
    en = lambda s: c[min(int(s), len(c) - 1)]
    return [en(1), en(2), en(3), en(dur / 2), max(0.0, min(1.0, (ret.get("prom") or 0) / max(dur, 1))), ret.get("completo") or 0.0]


def _ejemplos():
    from .cerebro import _pubs
    out = []
    for p in _pubs():
        ret, ra = p.get("ret"), p.get("rasgos")
        if not ret or not ra or (ret.get("vistas") or 0) < MIN_VISTAS:
            continue
        y = objetivos(ret, ra.get("_dur") or (ra.get("dur", 0.6) * 60))
        if y:
            hora = time_hora(p.get("ts"))
            x = dict(_sin_privados(ra), hora_sin=math.sin(hora / 24 * 2 * math.pi), hora_cos=math.cos(hora / 24 * 2 * math.pi))
            out.append((x, y, min(1.0, math.log1p(ret["vistas"]) / math.log(300))))
    return out


def time_hora(ts):
    import time as _t
    return _t.localtime(ts or _t.time()).tm_hour + _t.localtime(ts or _t.time()).tm_min / 60


# ---------- red ----------
def _vectorizar(x, vocab):
    v = np.zeros(len(vocab))
    for k, val in x.items():
        if k in vocab:
            v[vocab[k]] = val
    return v


def _entrenar_una(X, Y, w, rng, l2):
    d, h, o = X.shape[1], OCULTAS, Y.shape[1]
    P = {"W1": rng.normal(0, 1 / math.sqrt(d), (d, h)), "b1": np.zeros(h), "W2": rng.normal(0, 1 / math.sqrt(h), (h, o)), "b2": np.zeros(o)}
    m = {k: np.zeros_like(v) for k, v in P.items()}
    s = {k: np.zeros_like(v) for k, v in P.items()}
    lr, b1_, b2_ = 0.01, 0.9, 0.999
    W = w[:, None] / w.mean()
    for it in range(1, 801):
        A = np.tanh(X @ P["W1"] + P["b1"])
        Yh = 1 / (1 + np.exp(-(A @ P["W2"] + P["b2"])))
        dZ2 = (Yh - Y) * W * Yh * (1 - Yh) / len(X)
        g = {"W2": A.T @ dZ2 + l2 * P["W2"], "b2": dZ2.sum(0)}
        dA = dZ2 @ P["W2"].T * (1 - A ** 2)
        g["W1"] = X.T @ dA + l2 * P["W1"]
        g["b1"] = dA.sum(0)
        for k in P:  # Adam
            m[k] = b1_ * m[k] + (1 - b1_) * g[k]
            s[k] = b2_ * s[k] + (1 - b2_) * g[k] ** 2
            P[k] -= lr * (m[k] / (1 - b1_ ** it)) / (np.sqrt(s[k] / (1 - b2_ ** it)) + 1e-8)
    return {k: v.tolist() for k, v in P.items()}


def entrenar():
    """Entrena el conjunto con todo lo medido. Devuelve cuántos videos usó (0 si todavía no alcanza)."""
    ej = _ejemplos()
    if len(ej) < MIN_VIDEOS:
        guardar("red.json", {"listo": False, "videos": len(ej)})
        return 0
    claves = sorted({k for x, _, _ in ej for k in x})
    vocab = {k: i for i, k in enumerate(claves)}
    X = np.array([_vectorizar(x, vocab) for x, _, _ in ej])
    Y = np.clip(np.array([y for _, y, _ in ej]), 0.001, 0.999)
    w = np.array([p for _, _, p in ej])
    rng = np.random.default_rng(len(ej))
    l2 = 0.05 if len(ej) < 30 else 0.01  # con pocos datos, red más "tímida"
    redes = []
    for _ in range(REDES):
        idx = rng.integers(0, len(ej), len(ej))  # bootstrap
        redes.append(_entrenar_una(X[idx], Y[idx], w[idx], rng, l2))
    err = float(np.mean([abs(_salida(r, X) - Y).mean() for r in redes]))
    guardar("red.json", {"listo": True, "videos": len(ej), "vocab": vocab, "redes": redes, "error_medio": round(err, 4)})
    return len(ej)


def _salida(red, X):
    A = np.tanh(X @ np.array(red["W1"]) + np.array(red["b1"]))
    return 1 / (1 + np.exp(-(A @ np.array(red["W2"]) + np.array(red["b2"]))))


_cache = {}


def _modelo():
    m = leer("red.json", {"listo": False})
    return m if m.get("listo") else None


def listo():
    return _modelo() is not None


def puntajes(rasgos_lista, sortear=False):
    """Puntaje de retención predicho (0-100) para cada juego de rasgos; con sortear=True usa UNA red al azar (explora)."""
    m = _modelo()
    if not m:
        return None
    hora = time_hora(None)
    X = np.array([_vectorizar(dict(_sin_privados(r), hora_sin=math.sin(hora / 24 * 2 * math.pi), hora_cos=math.cos(hora / 24 * 2 * math.pi)), m["vocab"]) for r in rasgos_lista])
    redes = [random.choice(m["redes"])] if sortear else m["redes"]
    Yh = np.mean([_salida(r, X) for r in redes], axis=0)
    return list(100 * (Yh @ PESO_OBJ) / PESO_OBJ.sum())


def elegir(opciones, rasgos_de):
    """Entre varias opciones, la que una red sorteada cree que retiene más. None si la red no está lista."""
    if not listo() or len(opciones) < 2:
        return None
    ps = puntajes([rasgos_de(o) for o in opciones], sortear=True)
    return opciones[int(np.argmax(ps))]


# ---------- lecciones para Groq (salen directo de las curvas, sin gastar tokens) ----------
def _caidas():
    """Por tipo de escena: qué parte de la gente que quedaba se va por segundo mientras esa escena está en pantalla."""
    from .cerebro import _pubs
    acum = {}
    for p in _pubs():
        ret, ra = p.get("ret"), p.get("rasgos") or {}
        c, esc = (ret or {}).get("curva"), ra.get("_escenas")
        if not c or not esc or (ret.get("vistas") or 0) < MIN_VISTAS:
            continue
        dur = ra.get("_dur") or len(c)
        for i, (ini, tipo, habla) in enumerate(esc):
            fin = esc[i + 1][0] if i + 1 < len(esc) else dur
            a, b = int(ini), int(min(fin, len(c) - 1))
            if i == 0 or b <= a or c[a] <= 0.02:
                continue
            caida = (c[a] - c[b]) / c[a] / (b - a)
            clave = tipo + (" con diálogo" if habla else "")
            acum.setdefault(clave, []).append(caida)
    return {k: (sum(v) / len(v), len(v)) for k, v in acum.items() if len(v) >= 4}


def lecciones():
    out = []
    cai = _caidas()
    if len(cai) >= 2:
        orden = sorted(cai.items(), key=lambda kv: kv[1][0])
        mejor, peor = orden[0], orden[-1]
        if peor[1][0] > mejor[1][0] * 1.5:
            out.append(f"Datos reales de retención: con escenas '{peor[0]}' se va el {100 * peor[1][0]:.0f}% de la gente por segundo; "
                       f"con '{mejor[0]}', el {100 * mejor[1][0]:.0f}%. Usá más '{mejor[0]}' y menos '{peor[0]}'.")
    ej = _ejemplos()
    if len(ej) >= MIN_VIDEOS:
        cortos = [y[1] for x, y, _ in ej if x.get("hook_palabras", 1) * 20 <= 8]
        largos = [y[1] for x, y, _ in ej if x.get("hook_palabras", 0) * 20 > 8]
        if len(cortos) >= 3 and len(largos) >= 3:
            a, b = sum(cortos) / len(cortos), sum(largos) / len(largos)
            if abs(a - b) > 0.04:
                out.append(f"Datos reales: con primera frase de hasta 8 palabras sigue mirando el {100 * a:.0f}% a los 2 segundos; "
                           f"con más larga, el {100 * b:.0f}%. " + ("Primera frase corta." if a > b else "No hace falta acortar la primera frase."))
    m = _modelo()
    if m:  # qué cambia la red si se toca una sola cosa de un video típico
        base = {k: float(np.mean([x.get(k, 0.0) for x, _, _ in ej])) for k in m["vocab"]}
        for clave, txt, alto, bajo in (("dialogo", "mucho diálogo entre personajes", 0.6, 0.1),
                                       ("en3d", "mayoría de escenas en el pueblo 3D", 0.7, 0.2),
                                       ("adelanto", "adelanto del final al arrancar", 1.0, 0.0)):
            if clave in m["vocab"]:
                s = puntajes([dict(base, **{clave: alto}), dict(base, **{clave: bajo})])
                if s and abs(s[0] - s[1]) > 2:
                    out.append(f"La red (entrenada con {m['videos']} videos) predice {'+' if s[0] > s[1] else ''}{s[0] - s[1]:.0f} puntos de retención con {txt}.")
    return out[:4]


def estado():
    m = leer("red.json", {"listo": False, "videos": 0})
    if not m.get("listo"):
        return f"red neuronal: esperando datos ({m.get('videos', 0)}/{MIN_VIDEOS} videos con retención medida)"
    return f"red neuronal: lista, {m['videos']} videos, error medio {100 * m['error_medio']:.1f} puntos"
