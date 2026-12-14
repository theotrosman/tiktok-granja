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
MAX_GAGS, SEPARACION = 4, 6.0  # sin pasarse: pocos efectos y bien espaciados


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
    gags = [p for p in todos if p not in hooks and p not in cortes]
    eventos, ultimo = [], -99.0
    if hooks:
        eventos.append((0.05, random.choice(hooks), 0.55))
    candidatas = [i for i, e in enumerate(escenas) if e.get("reaccion") and i > 0]
    random.shuffle(candidatas)
    elegidas = []
    for i in candidatas:  # remates: pocos y separados
        if len(elegidas) >= MAX_GAGS or not gags:
            break
        if all(abs(inicios[i] - inicios[j]) >= SEPARACION for j in elegidas):
            elegidas.append(i)
    for i in sorted(elegidas):
        eventos.append((inicios[i] + 0.05, random.choice(gags), 0.5))
    if cortes:  # cortes de escena: uno de cada tres, muy bajito
        for i in range(2, len(escenas), 3):
            if inicios[i] - ultimo > 2.5 and all(abs(inicios[i] - e[0]) > 1.2 for e in eventos):
                eventos.append((inicios[i], random.choice(cortes), 0.22))
                ultimo = inicios[i]
    return [e for e in eventos if e[0] < dur - 0.3]
