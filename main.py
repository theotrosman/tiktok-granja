"""Uso:
  python main.py ejemplo   -> renderiza el video de ejemplo (integrales) sin Groq ni TikTok
  python main.py probar    -> genera UN video con Groq en out/cola, sin subir
  python main.py login     -> iniciás sesión en TikTok a mano, una sola vez
  python main.py correr    -> modo automático: un video cada INTERVALO_MIN minutos
"""
import json
import sys
import threading
import time
import traceback

from granja import config, guion_mate, render


def producir_uno():
    g = guion_mate.generar()
    ruta = render.renderizar(g)
    print(f"[ok] {g['tema']}: {g['titulo']} -> {ruta.name}")
    return ruta


def _productor():
    """Mantiene COLCHON videos listos para que la publicación nunca espere al render."""
    while True:
        try:
            if len(list(config.COLA.glob("*.mp4"))) < config.COLCHON:
                producir_uno()
                continue
        except Exception:
            traceback.print_exc()
            time.sleep(60)
            continue
        time.sleep(20)


def correr():
    from granja import tiktok_web

    threading.Thread(target=_productor, daemon=True).start()
    while True:
        inicio = time.time()
        pendientes = sorted(config.COLA.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if pendientes:
            video = pendientes[0]
            meta = json.loads(video.with_suffix(".json").read_text())
            try:
                tiktok_web.subir(video, meta)
                print(f"[subido] {meta['titulo']}")
                video.rename(video.with_suffix(".subido"))
            except Exception:
                traceback.print_exc()
        else:
            print("[aviso] cola vacía, se espera al próximo turno")
        time.sleep(max(0, config.INTERVALO_MIN * 60 - (time.time() - inicio)))


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "ejemplo":
        from granja.ejemplo_integrales import EJEMPLO
        print(render.renderizar(EJEMPLO))
    elif orden == "probar":
        producir_uno()
    elif orden == "login":
        from granja import tiktok_web
        tiktok_web.login()
    elif orden == "correr":
        correr()
    else:
        print(__doc__)
