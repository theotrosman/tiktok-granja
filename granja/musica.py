"""Música de fondo generada por código (lo-fi suave): sin derechos de autor, sin descargas."""
import random
import wave

import numpy as np

from . import config

SR = 44100
# Progresiones en La menor / Do mayor (notas en Hz)
ACORDES = {
    "Am": [220.00, 261.63, 329.63],
    "F": [174.61, 220.00, 261.63],
    "C": [261.63, 329.63, 392.00],
    "G": [196.00, 246.94, 293.66],
    "Em": [164.81, 196.00, 246.94],
    "Dm": [146.83, 220.00, 261.63],
}
PROGRESIONES = [["Am", "F", "C", "G"], ["C", "G", "Am", "F"], ["Am", "Dm", "G", "C"], ["F", "C", "G", "Em"]]


def _nota(freq, dur, vol=0.12):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    onda = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2 * t) + 0.12 * np.sin(2 * np.pi * freq * 3 * t)
    env = np.minimum(t / 0.25, 1.0) * np.exp(-t * 0.55)  # ataque suave, caída lenta
    return vol * onda * env


def generar(segundos: int = 150, semilla=None) -> "Path":
    rnd = random.Random(semilla)
    prog = rnd.choice(PROGRESIONES)
    bpm = rnd.choice([68, 72, 76])
    compas = 4 * 60 / bpm
    total = int(SR * (segundos + compas))
    pista = np.zeros(total)
    i = 0
    while i * compas < segundos:
        nombre = prog[i % 4]
        ini = int(i * compas * SR)
        for f in ACORDES[nombre]:
            n = _nota(f, compas * 1.3, 0.10)
            pista[ini:ini + len(n)] += n[: total - ini]
        # bajo
        b = _nota(ACORDES[nombre][0] / 2, compas, 0.16)
        pista[ini:ini + len(b)] += b[: total - ini]
        # arpegio ligero
        paso = compas / 8
        for k in range(8):
            f = ACORDES[nombre][k % 3] * 2
            n = _nota(f, paso * 1.8, 0.05)
            s = ini + int(k * paso * SR)
            pista[s:s + len(n)] += n[: max(0, total - s)]
        i += 1
    pista = pista[: int(SR * segundos)]
    # eco simple + fade
    eco = np.zeros_like(pista)
    d = int(SR * 0.37)
    eco[d:] = pista[:-d] * 0.35
    pista = pista + eco
    pista = np.convolve(pista, np.ones(24) / 24, mode="same")  # filtro pasa-bajos cálido
    pista /= max(1e-6, np.abs(pista).max()) / 0.8
    pista[: SR * 2] *= np.linspace(0, 1, SR * 2)
    pista[-SR * 3:] *= np.linspace(1, 0, SR * 3)
    destino = config.MUSICA / f"lofi_{semilla if semilla is not None else rnd.randrange(10**6)}.wav"
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((pista * 32767).astype(np.int16).tobytes())
    return destino


def elegir():
    """Una pista al azar; si hay menos de 6, genera una nueva (se acumula una biblioteca)."""
    pistas = list(config.MUSICA.glob("*.wav")) + list(config.MUSICA.glob("*.mp3"))
    if len(pistas) < 6:
        pistas.append(generar(semilla=random.randrange(10**6)))
    return random.choice(pistas)
