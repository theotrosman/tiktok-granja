"""Gráficos de data science del proyecto, generados a partir de docs/datos.json.

    python main.py exportar            # vuelca las métricas reales (anónimas) a docs/datos.json
    python -m granja.estadisticas      # regenera docs/img/*.png (lo hace solo GitHub Actions)

Si docs/datos.json no existe o tiene menos de 8 videos medidos, se dibujan datos SIMULADOS y los gráficos lo dicen
en grande: nunca se presentan datos inventados como si fueran reales.
Solo usa matplotlib y numpy (sin dependencias del resto de la granja) para correr liviano en Actions.
"""
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "docs" / "datos.json"
IMG = RAIZ / "docs" / "img"
MIN_REAL = 8

BG, FG, GRID = "#0b0b12", "#f4f4ee", "#2a2a3a"
PAL = ["#beff00", "#ff4096", "#00deff", "#ff9600", "#b57bff", "#ffd84a", "#6dffb0", "#ff7a7a"]


def puntaje(r):
    """Misma fórmula que granja/cerebro.py: log de vistas + proporción de me gusta y comentarios (x3)."""
    v = r["vistas"] or 0
    return math.log1p(v) + 30 * ((r["likes"] or 0) + 3 * (r["coments"] or 0)) / max(v, 20)


def simulados(n=72, semilla=7):
    """Simulación para mostrar cómo se ven los gráficos antes de tener datos reales (un bandido que aprende)."""
    rng = np.random.default_rng(semilla)
    formatos = ["pueblo", "reddit_joda", "quiz", "roast", "trailer", "apuesta", "polemica", "pov"]
    efecto = dict(zip(formatos, [1.0, 0.7, 0.2, 0.5, -0.1, 0.3, 0.6, -0.3]))
    fondos, voces = ["clip", "formulas"], ["Alvaro", "Gonzalo", "Mateo", "Elena"]
    cuentas = {f: [1, 1] for f in formatos}
    filas = []
    for i in range(n):  # muestreo de Thompson con prior Beta sobre "éxito" (puntaje por encima de la mediana)
        f = max(formatos, key=lambda k: rng.beta(*cuentas[k])) if rng.random() > 0.12 else rng.choice(formatos)
        fondo = rng.choice(fondos, p=[0.7, 0.3])
        base = 5.4 + efecto[f] + (0.35 if fondo == "clip" else 0) + rng.normal(0, 0.9)
        vistas = int(max(20, math.exp(base) * rng.lognormal(0, 0.35)))
        tasa = float(np.clip(0.045 + 0.02 * efecto[f] + rng.normal(0, 0.012), 0.005, 0.2))
        likes = int(vistas * tasa)
        com = int(vistas * tasa * float(np.clip(0.12 + rng.normal(0, 0.04), 0.02, 0.4)))
        filas.append({"n": i, "formato": f, "fondo": str(fondo), "voz": str(rng.choice(voces)), "vistas": vistas, "likes": likes, "coments": com})
        cuentas[f][0 if puntaje(filas[-1]) > 6.5 else 1] += 1
    return filas


def cargar():
    if DATOS.exists():
        filas = [r for r in json.loads(DATOS.read_text()) if r.get("vistas") is not None]
        if len(filas) >= MIN_REAL:
            return filas, False
    return simulados(), True


def _estilo(ax, titulo, demo, tam=12):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.tick_params(colors=FG, labelsize=9)
    ax.set_title(titulo + ("  ·  SIMULADO" if demo else ""), color=FG, fontsize=tam, loc="left", fontweight="bold")
    ax.grid(color=GRID, linewidth=0.6, alpha=0.7)
    ax.set_axisbelow(True)


def _fig(w=9, h=5):
    fig = plt.figure(figsize=(w, h), facecolor=BG)
    return fig


def _marca(fig, demo):
    if demo:
        fig.text(0.5, 0.5, "DATOS DE EJEMPLO\n(simulados)", color="#ffffff", alpha=0.07, fontsize=44, rotation=22, ha="center", va="center", fontweight="bold")


def _guardar(fig, nombre):
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / nombre, dpi=130, facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def por_grupo(filas, clave):
    g = {}
    for r in filas:
        g.setdefault(r[clave], []).append(puntaje(r))
    return g


def g_formato(filas, demo):
    g = por_grupo(filas, "formato")
    orden = sorted(g, key=lambda k: np.mean(g[k]))
    fig = _fig(9, 0.55 * len(orden) + 1.6)
    ax = fig.add_subplot(111)
    medias = [np.mean(g[k]) for k in orden]
    err = [np.std(g[k]) / math.sqrt(len(g[k])) if len(g[k]) > 1 else 0 for k in orden]
    ax.barh(orden, medias, xerr=err, color=[PAL[i % len(PAL)] for i in range(len(orden))], ecolor=FG, capsize=3)
    for i, k in enumerate(orden):
        ax.text(0.12, i, f"n={len(g[k])}", color=BG, va="center", fontsize=9, fontweight="bold")
    _estilo(ax, "Puntaje medio por formato de hook (± error estándar)", demo)
    ax.set_xlabel("puntaje = log(vistas) + 30·(likes + 3·comentarios)/vistas", color=FG, fontsize=9)
    _marca(fig, demo)
    _guardar(fig, "puntaje_por_formato.png")


def g_vistas(filas, demo):
    v = np.array([max(r["vistas"], 1) for r in filas])
    fig = _fig(9, 4.6)
    ax = fig.add_subplot(111)
    ax.hist(np.log10(v), bins=18, color=PAL[2], edgecolor=BG)
    ax.axvline(np.log10(np.median(v)), color=PAL[1], linewidth=2.5)
    ax.text(np.log10(np.median(v)), ax.get_ylim()[1] * 0.92, f"  mediana: {int(np.median(v)):,}".replace(",", "."), color=PAL[1], fontsize=10, fontweight="bold")
    _estilo(ax, "Distribución de vistas por video", demo)
    ax.set_xlabel("log10(vistas)", color=FG, fontsize=9)
    ax.set_ylabel("videos", color=FG, fontsize=9)
    _marca(fig, demo)
    _guardar(fig, "distribucion_vistas.png")


def g_engagement(filas, demo):
    fig = _fig(9, 5)
    ax = fig.add_subplot(111)
    fondos = sorted({r["fondo"] for r in filas})
    for i, f in enumerate(fondos):
        sub = [r for r in filas if r["fondo"] == f]
        ax.scatter([r["vistas"] for r in sub], [100 * ((r["likes"] or 0) + 3 * (r["coments"] or 0)) / max(r["vistas"], 20) for r in sub],
                   s=46, color=PAL[i], label=f"fondo: {f}", alpha=0.85, edgecolor=BG)
    ax.set_xscale("log")
    ax.legend(facecolor=BG, labelcolor=FG, edgecolor=GRID)
    _estilo(ax, "Alcance vs. interacción", demo)
    ax.set_xlabel("vistas (escala log)", color=FG, fontsize=9)
    ax.set_ylabel("(likes + 3·comentarios) / vistas  [%]", color=FG, fontsize=9)
    _marca(fig, demo)
    _guardar(fig, "alcance_vs_interaccion.png")


def g_aprendizaje(filas, demo):
    """Lo que hace el cerebro: con el tiempo elige más seguido lo que rinde (mezcla de formatos por tercio + puntaje móvil)."""
    n = len(filas)
    tercios = [filas[: n // 3], filas[n // 3: 2 * n // 3], filas[2 * n // 3:]]
    formatos = sorted({r["formato"] for r in filas})
    fig = _fig(11, 4.8)
    ax = fig.add_subplot(121)
    base = np.zeros(3)
    for i, f in enumerate(formatos):
        cuota = np.array([sum(1 for r in t if r["formato"] == f) / max(len(t), 1) for t in tercios])
        ax.bar(["primer tercio", "segundo", "último"], cuota, bottom=base, color=PAL[i % len(PAL)], label=f, edgecolor=BG)
        base += cuota
    ax.legend(facecolor=BG, labelcolor=FG, edgecolor=GRID, fontsize=7, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    _estilo(ax, "Mezcla de formatos en el tiempo", demo, 10)
    ax2 = fig.add_subplot(122)
    p = np.array([puntaje(r) for r in filas])
    k = max(3, n // 8)
    mov = np.convolve(p, np.ones(k) / k, mode="valid")
    ax2.plot(range(k - 1, n), mov, color=PAL[0], linewidth=2.6)
    ax2.scatter(range(n), p, color=PAL[2], s=14, alpha=0.5)
    _estilo(ax2, "Puntaje por video (media móvil)", demo, 10)
    ax2.set_xlabel("n.º de video publicado", color=FG, fontsize=9)
    fig.subplots_adjust(wspace=0.55)
    _marca(fig, demo)
    _guardar(fig, "aprendizaje.png")


def g_fondo_voz(filas, demo):
    fig = _fig(10, 4.4)
    for j, clave in enumerate(("fondo", "voz")):
        ax = fig.add_subplot(1, 2, j + 1)
        g = por_grupo(filas, clave)
        orden = sorted(g, key=lambda k: -np.mean(g[k]))
        ax.bar(orden, [np.mean(g[k]) for k in orden], color=PAL[j * 2: j * 2 + len(orden)] if len(orden) <= 4 else PAL, edgecolor=BG)
        for i, k in enumerate(orden):
            ax.text(i, 0.1, f"n={len(g[k])}", color=BG, ha="center", fontsize=9, fontweight="bold")
        _estilo(ax, f"Puntaje medio por {clave}", demo)
    fig.subplots_adjust(wspace=0.3)
    _marca(fig, demo)
    _guardar(fig, "fondo_y_voz.png")


def generar():
    filas, demo = cargar()
    for f in (g_formato, g_vistas, g_engagement, g_aprendizaje, g_fondo_voz):
        f(filas, demo)
    print(f"{len(filas)} videos, {'SIMULADOS' if demo else 'reales'} -> {IMG}")


if __name__ == "__main__":
    generar()
