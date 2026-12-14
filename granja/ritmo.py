"""Ritmo de publicación pensado para que la cuenta crezca de forma orgánica y no parezca un robot:
- el intervalo base (INTERVALO_MIN) se estira al principio (cuenta nueva = pocos videos por día) y se acorta de a poco;
- cada espera varía al azar (nunca la misma hora exacta);
- de noche no se publica;
- tope de videos por día;
- si el programa se reinicia, respeta la espera desde la última publicación (no sube de golpe).
"""
import random
import time
from datetime import datetime, timedelta

from . import config
from .estado import guardar, leer

DESCANSO = (1, 8)        # no se publica entre la 1:00 y las 8:00 (hora de la compu)
TOPE_DIARIO = 8
CALENTAMIENTO = [(3, 1.5), (7, 1.2)]   # (hasta el día N de vida de la cuenta, multiplicador del intervalo)


def _estado():
    e = leer("ritmo.json", {"primera": None, "ultima": 0, "hoy": {"dia": "", "n": 0}})
    if not e["primera"]:
        e["primera"] = datetime.now().isoformat()
    return e


def factor(e):
    dias = (datetime.now() - datetime.fromisoformat(e["primera"])).days
    for hasta, f in CALENTAMIENTO:
        if dias < hasta:
            return f
    return 1.0


def espera_segundos(e):
    return config.INTERVALO_MIN * 60 * factor(e) * random.uniform(0.75, 1.3)


def _ajustar_noche(ts):
    """Nada de noche; y la mañana temprano (8 a 11, todos en clase o trabajando) se corre al pico del mediodía."""
    d = datetime.fromtimestamp(ts)
    if DESCANSO[0] <= d.hour < DESCANSO[1]:
        d = d.replace(hour=DESCANSO[1], minute=0, second=0)
    if DESCANSO[1] <= d.hour < 11:
        d = d.replace(hour=11, minute=random.randint(30, 59), second=0)
    return d.timestamp()


def proximo_turno():
    """Cuándo toca publicar (timestamp). Bloquea hasta entonces lo decide quien llama."""
    e = _estado()
    base = e["ultima"] + espera_segundos(e) if e["ultima"] else time.time()
    t = _ajustar_noche(max(base, time.time() if not e["ultima"] else base))
    hoy = datetime.fromtimestamp(t).strftime("%Y-%m-%d")
    if e["hoy"]["dia"] == hoy and e["hoy"]["n"] >= TOPE_DIARIO:  # tope: mañana a la mañana
        manana = datetime.fromtimestamp(t).replace(hour=DESCANSO[1], minute=random.randint(5, 50), second=0) + timedelta(days=1)
        t = manana.timestamp()
    guardar("ritmo.json", e)
    return t


def registrar():
    e = _estado()
    ahora = datetime.now()
    dia = ahora.strftime("%Y-%m-%d")
    e["hoy"] = {"dia": dia, "n": (e["hoy"]["n"] + 1) if e["hoy"]["dia"] == dia else 1}
    e["ultima"] = time.time()
    guardar("ritmo.json", e)
