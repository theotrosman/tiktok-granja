"""El cerebro de la granja: aprende solo de los resultados reales del canal.

1) Mide: lee de TikTok Studio las visualizaciones, me gusta y comentarios de cada video publicado.
2) Decide: un bandido bayesiano (muestreo de Thompson) elige formato de hook, fondo, voz y tema; lo que rinde más
   se elige más seguido, pero siempre se sigue explorando (con pocos datos prácticamente es al azar).
3) Aprende reglas: cada tanto un modelo de lenguaje mira los mejores y peores videos y escribe lecciones, que se
   agregan al prompt de los guiones siguientes.
4) Critica: antes de renderizar, un crítico le pone nota al guion (hook, humor, claridad visual, didáctica) y si es
   flojo lo hace reescribir con el consejo.
Con pocos videos una red neuronal no tiene de dónde aprender; esto sí funciona con 10 o 20 datos y mejora con más.
"""
import json
import math
import random
import re
import statistics
import time

from .estado import guardar, leer

EDAD_MIN = 6 * 3600          # un video se evalúa recién a las 6 horas de publicado
CADA_LECCIONES = 6           # lecciones nuevas cada 6 videos medidos
EXPLORACION = 0.12           # probabilidad de elegir al azar aunque haya datos


def _pubs():
    return leer("publicados.json", [])


def registrar_publicacion(meta):
    pubs = _pubs()
    pubs.append({"ts": time.time(), "desc": (meta.get("descripcion") or "")[:70], "titulo": meta.get("titulo"),
                 **{k: meta.get(k) for k in ("formato", "fondo", "voz", "tema", "hook", "rasgos")},
                 "vistas": None, "likes": None, "coments": None})
    guardar("publicados.json", pubs[-400:])


def parsear_studio(texto):
    """Convierte el texto de la lista de contenido de TikTok Studio en [{desc, vistas, likes, coments}]."""
    lineas = [l.strip() for l in texto.splitlines() if l.strip()]
    filas, i = [], 0
    while i < len(lineas):
        if re.fullmatch(r"\d{1,2}:\d{2}", lineas[i]):
            j, desc = i + 1, []
            while j < len(lineas) and not re.fullmatch(r"\d{1,2} \w{3,4}\.?,? \d{1,2}:\d{2}", lineas[j]):
                desc.append(lineas[j])
                j += 1
            nums = []
            k = j + 1
            while k < len(lineas) and len(nums) < 3:
                v = lineas[k].replace(".", "").replace(",", "")
                if v.isdigit():
                    nums.append(int(v))
                k += 1
            if j < len(lineas) and len(nums) == 3:
                filas.append({"desc": " ".join(desc), "vistas": nums[0], "likes": nums[1], "coments": nums[2]})
            i = j
        i += 1
    return filas


def actualizar_metricas(filas):
    pubs, n = _pubs(), 0
    for p in pubs:
        for f in filas:
            if p["desc"] and f["desc"].startswith(p["desc"][:40]):
                p["vistas"], p["likes"], p["coments"] = f["vistas"], f["likes"], f["coments"]
                n += 1
    guardar("publicados.json", pubs)
    return n


def actualizar_retencion(filas):
    """Guarda la curva de retención de TikTok en cada publicación (se empareja por id o por el comienzo de la descripción)."""
    pubs, n = _pubs(), 0
    for f in filas:
        desc = re.sub(r"\s+", " ", f.get("desc") or "")
        for p in pubs:
            if p.get("aweme_id") == f["id"] or (not p.get("aweme_id") and p["desc"] and desc.startswith(re.sub(r"\s+", " ", p["desc"])[:40])):
                p["aweme_id"] = f["id"]
                p["ret"] = {k: f.get(k) for k in ("curva", "prom", "completo", "vistas", "dur")}
                n += 1
                break
    guardar("publicados.json", pubs)
    return n


def puntaje(p):
    """Más vistas importan, pero pesan mucho la proporción de me gusta y comentarios (señal de que gustó)."""
    v = p["vistas"] or 0
    return math.log1p(v) + 30 * ((p["likes"] or 0) + 3 * (p["coments"] or 0)) / max(v, 20)


def _medidos():
    return [p for p in _pubs() if p.get("vistas") is not None and time.time() - p["ts"] > EDAD_MIN]


def elegir(brazo, opciones):
    """Thompson sampling: de cada opción se sortea un puntaje plausible según lo medido; gana el mayor."""
    opciones = list(opciones)
    if len(opciones) == 1:
        return opciones[0]
    datos = [p for p in _medidos() if p.get(brazo)]
    todos = [puntaje(p) for p in datos]
    gm = statistics.mean(todos) if todos else 0.0
    sd0 = max(statistics.pstdev(todos), 0.8) if len(todos) > 1 else 1.5
    if random.random() < EXPLORACION:
        return random.choice(opciones)
    mejor, mejor_v = None, -1e9
    for o in opciones:
        xs = [puntaje(p) for p in datos if p[brazo] == o]
        mu = statistics.mean(xs) if xs else gm
        v = random.gauss(mu, sd0 / math.sqrt(len(xs) + 1))
        if v > mejor_v:
            mejor, mejor_v = o, v
    return mejor


def reporte():
    pubs = _medidos()
    if not pubs:
        return "Todavía no hay videos medidos (se miden a las 6 horas de publicados)."
    out = [f"{len(pubs)} videos medidos"]
    for brazo in ("formato", "fondo", "voz", "tema"):
        grupos = {}
        for p in pubs:
            if p.get(brazo):
                grupos.setdefault(p[brazo], []).append(p)
        out.append(f"\nPor {brazo}:")
        for o, ps in sorted(grupos.items(), key=lambda kv: -statistics.mean(puntaje(p) for p in kv[1])):
            out.append(f"  {statistics.mean(puntaje(p) for p in ps):5.2f} | {len(ps)} videos | {sum(p['vistas'] for p in ps) // len(ps)} vistas prom. | {str(o)[:60]}")
    return "\n".join(out)


# ---------- lecciones (el modelo de lenguaje aprende de los mejores y los peores) ----------
def lecciones_lista():
    from . import red
    try:
        de_la_red = red.lecciones()  # salen directo de las curvas de retención: no gastan tokens
    except Exception:
        de_la_red = []
    return leer("lecciones.json", {"reglas": []})["reglas"] + de_la_red


def lecciones_texto():
    ls = leer("lecciones.json", {"reglas": [], "medidos_al_aprender": 0})["reglas"]
    if not ls:
        return ""
    return "\nLO QUE APRENDIMOS DE LOS RESULTADOS REALES DE ESTE CANAL (respetalo, viene de datos):\n" + "\n".join(f"- {r}" for r in ls)


def aprender(llamar, cliente):
    """Si hay suficientes videos medidos nuevos, pide lecciones nuevas. `llamar` es guion_mate._llamar."""
    est = leer("lecciones.json", {"reglas": [], "medidos_al_aprender": 0})
    med = sorted(_medidos(), key=puntaje)
    if len(med) < max(CADA_LECCIONES, est["medidos_al_aprender"] + CADA_LECCIONES):
        return False
    f = lambda p: {"titulo": p["titulo"], "formato": p.get("formato"), "fondo": p.get("fondo"), "gancho": p.get("hook"),
                   "vistas": p["vistas"], "me_gusta": p["likes"], "comentarios": p["coments"]}
    datos = {"mejores": [f(p) for p in med[-4:]], "peores": [f(p) for p in med[:4]], "reglas_actuales": est["reglas"]}
    sistema = ("Sos analista de un canal de TikTok de matemática. Te paso los videos que mejor y peor rindieron (vistas, me gusta, "
               "comentarios) y las reglas actuales. Escribí una lista actualizada de hasta 8 reglas concretas y accionables para "
               "los próximos guiones (qué tipo de gancho, de tema, de formato o de tono repetir y qué evitar), basadas SOLO en la "
               "evidencia; si algo no está claro, no lo afirmes. Respondé solo JSON: {\"reglas\":[\"...\"]}")
    try:
        r = llamar(cliente, sistema, json.dumps(datos, ensure_ascii=False), 0.3)
        reglas = [str(x)[:220] for x in r.get("reglas", [])][:8]
    except Exception:
        return False
    if reglas:
        guardar("lecciones.json", {"reglas": reglas, "medidos_al_aprender": len(med)})
        return True
    return False


# ---------- crítico (nota al guion antes de gastar render) ----------
CRITICO = """Sos un editor implacable de TikTok educativo. Evaluá este guion de video de matemática de 1 a 10 sumando: (a) el hook de la primera escena frena el scroll en 2 segundos, (b) el humor es gracioso de verdad y no forzado, (c) cada visual muestra lo que se está explicando y el video se entiende sin audio (mucha imagen, poca voz; el elenco del pueblo actúa los chistes), (d) alguien que no sabe nada entiende la idea, (e) el final da ganas de comentar, (f) tiene la mala leche del canal: puteadas como remate y nada tibio. Revisá que el "error común" que muestra sea de verdad un error que la gente comete y que la cuenta de ese error esté bien hecha. Revisá también que TODA la matemática sea correcta (cuentas, fórmulas, resultados): si hay un error matemático, la nota máxima es 4 y el consejo dice exactamente qué corregir. Sé exigente: un 7 es un guion bueno de verdad. Respondé solo JSON: {"nota":número,"consejo":"2 o 3 frases con los cambios concretos más importantes para mejorarlo"}"""


def _t(x):
    return str(x or "")[:160]


def criticar(llamar, cliente, g):
    try:
        compacto = {"titulo": g.get("titulo"), "escenas": [{"dice": _t(e.get("narracion")), "muestra": json.dumps(e.get("visual"), ensure_ascii=False)[:160] if isinstance(e.get("visual"), dict) else None} for e in g.get("escenas", [])]}
        r = llamar(cliente, CRITICO, json.dumps(compacto, ensure_ascii=False), 0.2)
        return float(r.get("nota", 7)), str(r.get("consejo", ""))[:600]
    except Exception:
        return 7.0, ""


def exportar(destino=None):
    """Métricas anónimas (sin títulos, ganchos ni cuenta) para los gráficos de docs/. Después: git add docs/datos.json && git push."""
    from pathlib import Path

    destino = Path(destino) if destino else Path(__file__).resolve().parent.parent / "docs" / "datos.json"
    filas = [{"fecha": time.strftime("%Y-%m-%d", time.localtime(p["ts"])), **{k: p.get(k) for k in ("formato", "fondo", "voz")},
              "tema": (p.get("tema") or "")[:40], "vistas": p["vistas"], "likes": p["likes"], "coments": p["coments"]}
             for p in sorted(_medidos(), key=lambda p: p["ts"])]
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(filas, ensure_ascii=False, indent=1))
    print(f"{len(filas)} videos exportados a {destino}")
