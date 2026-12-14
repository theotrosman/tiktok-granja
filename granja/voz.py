"""Narración con edge-tts (gratis) y tiempos palabra por palabra para los subtítulos.
Cada personaje del elenco habla con SU voz (siempre la misma, para que se lo reconozca de oído): el video
deja de ser un monólogo y pasa a ser una escena con diálogo."""
import asyncio
import re
import subprocess
import threading
from pathlib import Path

import edge_tts
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

# voz, ajuste de tono y de velocidad (sobre la velocidad del video) de cada personaje
ELENCO = {
    "economista": ("es-ES-AlvaroNeural", "+4Hz", 0),      # pedante, de manual
    "abogado": ("es-MX-JorgeNeural", "-12Hz", -6),        # grave y lento: todo es una apelación
    "seguro": ("es-VE-SebastianNeural", "+8Hz", 14),      # vendedor a mil por hora
    "intendente": ("es-CL-LorenzoNeural", "-16Hz", -4),   # solemne, de acto oficial
}
VOCES_ELENCO = {v[0] for v in ELENCO.values()}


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


def _correr(hacer):
    """asyncio.run(hacer()), pero si este hilo ya tiene un loop andando (el mundo 3D deja Playwright abierto entre
    videos y con eso cualquier asyncio.run falla), la voz se sintetiza en un hilo aparte con su propio loop."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(hacer())
    out = {}

    def hilo():
        try:
            out["ok"] = asyncio.run(hacer())
        except BaseException as ex:  # noqa: BLE001  (se relanza en el hilo que llamó)
            out["error"] = ex
    t = threading.Thread(target=hilo, daemon=True)
    t.start()
    t.join()
    if "error" in out:
        raise out["error"]
    return out.get("ok")


def narrar(texto: str, voz: str, destino: Path, velocidad: str = "+8%", tono: str = "+0Hz"):
    """Devuelve la lista de palabras con su inicio/fin en segundos."""
    return _correr(lambda: _sintetizar(texto, voz, destino, velocidad, tono))


def _sumar(vel, extra):
    base = int(re.sub(r"[^\d-]", "", vel) or 0)
    return f"{base + extra:+d}%"


def quien_habla(e):
    return e.get("habla") if e.get("habla") in ELENCO else "narrador"


def narrar_escenas(escenas, voz: str, destino: Path, velocidad: str = "+8%", tono: str = "+0Hz"):
    """Como narrar() con el texto de todas las escenas, pero cada tramo lo dice quien lo dice ('habla' en la
    escena): el narrador con su voz y el elenco con la suya. Los tramos se recortan (sin el silencio que deja
    edge-tts), se pegan con un respiro corto y se corren los tiempos de las palabras."""
    grupos = []  # [(quien, [índices de escenas])]
    for i, e in enumerate(escenas):
        q = quien_habla(e)
        if grupos and grupos[-1][0] == q:
            grupos[-1][1].append(i)
        else:
            grupos.append((q, [i]))
    if len(grupos) == 1:
        return narrar(" ".join(e["narracion"] for e in escenas), voz, destino, velocidad, tono)

    async def todo():
        out = []
        for k, (q, idx) in enumerate(grupos):
            v, t, extra = ELENCO.get(q, (voz, tono, 0))
            parte = destino.with_name(f"tramo{k}.mp3")
            pal = await _sintetizar(" ".join(escenas[i]["narracion"] for i in idx), v, parte, _sumar(velocidad, extra), t)
            out.append((parte, pal))
        return out

    RESPIRO = 0.12  # entre que uno termina y el otro contesta: rápido, como un corte de diálogo
    palabras, t0, wavs = [], 0.0, []
    for k, (parte, pal) in enumerate(_correr(todo)):
        if not pal:
            raise RuntimeError("tramo de voz vacío")
        ini, fin = max(0.0, pal[0]["t"] - 0.05), pal[-1]["fin"] + RESPIRO
        wav = destino.with_name(f"tramo{k}.wav")
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(parte), "-ss", f"{ini:.3f}", "-t", f"{fin - ini:.3f}",
                        "-af", f"apad=whole_dur={fin - ini:.3f}", "-ar", "24000", "-ac", "1", str(wav)], check=True)
        palabras += [{"t": p["t"] - ini + t0, "fin": p["fin"] - ini + t0, "w": p["w"]} for p in pal]
        t0 += fin - ini
        wavs.append(wav)
    entradas = [x for w in wavs for x in ("-i", str(w))]
    subprocess.run([FFMPEG, "-y", "-v", "error", *entradas, "-filter_complex",
                    "".join(f"[{k}:a]" for k in range(len(wavs))) + f"concat=n={len(wavs)}:v=0:a=1[a]",
                    "-map", "[a]", "-b:a", "128k", str(destino)], check=True)
    return palabras
