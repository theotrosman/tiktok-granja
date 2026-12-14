"""Efectos de sonido REALES (virales / memes) puestos en los remates. No genera ningún sonido: usa los archivos
que haya en assets/sfx/ (wav, mp3, ogg, m4a). Sin archivos, el video sale solo con la voz.

Convenciones por nombre de archivo (todas opcionales):
  hook_*.mp3    suena una vez al arrancar el video            (ej: hook_vineboom.mp3)
  corte_*.mp3   puede sonar en los cambios de escena, bajito  (ej: corte_whoosh.mp3)
  cualquier otro nombre = gag: suena en los remates (escenas con sticker de reacción)  (ej: fahhh.mp3)
"""
import random

from . import config

SFX = config.RAIZ / "assets" / "sfx"
EXT = {".wav", ".mp3", ".ogg", ".m4a"}
MAX_GAGS, SEPARACION = 7, 3.2  # sin pasarse: pocos efectos y bien espaciados


def _archivos():
    SFX.mkdir(parents=True, exist_ok=True)
    return sorted(p for p in SFX.iterdir() if p.suffix.lower() in EXT)


def plan(escenas, inicios, dur):
    """Devuelve [(segundo, ruta, volumen)] con los efectos del video."""
    todos = _archivos()
    if not todos:
        return []
    hooks = [p for p in todos if p.name.lower().startswith("hook_")]
    cortes = [p for p in todos if p.name.lower().startswith("corte_")]
    gags = [p for p in todos if p not in hooks and p not in cortes and p.stem.lower() != "huss"]
    eventos, ultimo = [], -99.0
    por_nombre = {p.stem.lower(): p for p in todos}
    for i, e in enumerate(escenas):  # efecto pedido por el guion para una escena puntual ("sfx": "huss")
        if e.get("sfx") and str(e["sfx"]).lower() in por_nombre:
            eventos.append((inicios[i] + 0.1, por_nombre[str(e["sfx"]).lower()], 0.75))
        if e.get("sfx_fin") and str(e["sfx_fin"]).lower() in por_nombre and i + 1 < len(inicios):  # justo cuando termina la frase
            eventos.append((inicios[i + 1] - 0.15, por_nombre[str(e["sfx_fin"]).lower()], 0.7))
    if hooks:
        eventos.append((0.05, random.choice(hooks), 0.55))
    # remates automáticos según lo que pasa en pantalla
    for i, e in enumerate(escenas):
        v = e.get("visual", {})
        fin = inicios[i + 1] if i + 1 < len(inicios) else dur
        dur_e = fin - inicios[i]
        acc = [str(v.get("accion", ""))] + [str(pe.get("accion", "")) for pe in (v.get("personajes") if isinstance(v.get("personajes"), list) else []) if isinstance(pe, dict)]
        mon = v.get("monstruo")
        if "explota" in acc or (isinstance(mon, dict) and mon.get("explota")):
            for nombre in ("hook_vineboom", "vineboom"):
                if nombre in por_nombre:
                    eventos.append((inicios[i] + dur_e * 0.55, por_nombre[nombre], 0.8))
                    break
        elif v.get("tipo") == "personas" and "bruh" in por_nombre:
            eventos.append((inicios[i] + dur_e * 0.6, por_nombre["bruh"], 0.6))
        elif isinstance(mon, dict) and "scratch" in por_nombre and i > 0:
            eventos.append((inicios[i] + 0.1, por_nombre["scratch"], 0.55))
    candidatas = [i for i in range(1, len(escenas)) if all(abs(inicios[i] - ev[0]) > 2.0 for ev in eventos)]
    random.shuffle(candidatas)
    elegidas = []
    for i in candidatas:  # remates: pocos y separados
        if len(elegidas) >= MAX_GAGS or not gags:
            break
        if all(abs(inicios[i] - inicios[j]) >= SEPARACION for j in elegidas):
            elegidas.append(i)
    for i in sorted(elegidas):
        eventos.append((inicios[i] + 0.05, random.choice(gags), 0.5))
    if cortes:  # cambio de mundo (del pueblo 3D a la clase y al revés): siempre con whoosh, que se note el salto
        for i in range(1, len(escenas)):
            t3 = lambda e: isinstance(e.get("visual"), dict) and e["visual"].get("tipo") == "pueblo3d"
            if t3(escenas[i]) != t3(escenas[i - 1]) and all(abs(inicios[i] - e[0]) > 0.6 for e in eventos):
                eventos.append((inicios[i] - 0.12, random.choice(cortes), 0.4))
                ultimo = inicios[i]
    if cortes:  # cortes de escena: uno de cada tres, muy bajito
        for i in range(2, len(escenas), 3):
            if inicios[i] - ultimo > 2.5 and all(abs(inicios[i] - e[0]) > 1.2 for e in eventos):
                eventos.append((inicios[i], random.choice(cortes), 0.22))
                ultimo = inicios[i]
    return [e for e in eventos if e[0] < dur - 0.3]
