"""Narración con edge-tts (gratis) y tiempos palabra por palabra para los subtítulos."""
import asyncio
from pathlib import Path

import edge_tts


async def _sintetizar(texto: str, voz: str, destino: Path, velocidad: str, tono: str):
    com = edge_tts.Communicate(texto, voz, rate=velocidad, pitch=tono, boundary="WordBoundary")
    palabras = []
    with open(destino, "wb") as f:
        async for ev in com.stream():
            if ev["type"] == "audio":
                f.write(ev["data"])
            elif ev["type"] == "WordBoundary":
                ini = ev["offset"] / 1e7
                palabras.append({"t": ini, "fin": ini + ev["duration"] / 1e7, "w": ev["text"]})
    return palabras


def narrar(texto: str, voz: str, destino: Path, velocidad: str = "+8%", tono: str = "+0Hz"):
    """Devuelve la lista de palabras con su inicio/fin en segundos."""
    return asyncio.run(_sintetizar(texto, voz, destino, velocidad, tono))
