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


def _limpiar_restos():
    """Al arrancar: borra videos sin su .json y carpetas de trabajo de renders que se cortaron."""
    for v in config.COLA.glob("*.mp4"):
        if not v.with_suffix(".json").exists():
            v.unlink(missing_ok=True)
    if config.TRABAJO.exists():
        for d in config.TRABAJO.iterdir():
            if d.is_dir():
                for f in d.iterdir():
                    f.unlink(missing_ok=True)
                d.rmdir()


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
    from granja import ritmo, tiktok_web

    _limpiar_restos()
    threading.Thread(target=_productor, daemon=True).start()
    while True:
        turno = ritmo.proximo_turno()
        espera = turno - time.time()
        if espera > 0:
            print(f"[ritmo] próxima publicación a las {time.strftime('%H:%M', time.localtime(turno))}")
            time.sleep(espera)
        pendientes = sorted(config.COLA.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if not pendientes:
            print("[aviso] cola vacía, se espera 5 minutos")
            time.sleep(300)
            continue
        video = pendientes[0]
        meta = json.loads(video.with_suffix(".json").read_text())
        try:
            tiktok_web.subir(video, meta)
            print(f"[subido] {meta['titulo']}")
            ritmo.registrar()
            video.unlink(missing_ok=True)  # ya publicado: se borra para no ocupar espacio
            video.with_suffix(".json").unlink(missing_ok=True)
        except Exception:
            traceback.print_exc()
            time.sleep(600)  # algo falló: no se reintenta a toda velocidad


def clave():
    """Solo pide la clave de Groq (oculta al tipear) y la guarda en .env. Sin tocar el login de TikTok."""
    import getpass

    env = config.RAIZ / ".env"
    lineas = (env if env.exists() else config.RAIZ / ".env.example").read_text().splitlines()
    print("\nPegá la clave de Groq y apretá Enter (no se ve nada mientras pegás, es normal).")
    valor = getpass.getpass("GROQ_API_KEY: ").strip()
    if not valor:
        print("No pegaste nada, no cambió nada.")
        return
    lineas = [f"GROQ_API_KEY={valor}" if l.startswith("GROQ_API_KEY=") else l for l in lineas]
    env.write_text("\n".join(lineas) + "\n")
    env.chmod(0o600)
    print("Guardada en .env. Listo.")


def empezar():
    """Asistente: pide la clave de Groq (no se ve al tipear), la guarda en .env y abre el login de TikTok."""
    import getpass

    env = config.RAIZ / ".env"
    lineas = (env if env.exists() else config.RAIZ / ".env.example").read_text().splitlines()
    print("\n1) Clave de Groq (gratis en https://console.groq.com/keys). Pegala acá y apretá Enter.")
    print("   No se ve nada mientras pegás, es normal. Si ya la cargaste, apretá Enter sin escribir.")
    clave = getpass.getpass("   GROQ_API_KEY: ").strip()
    if clave:
        lineas = [f"GROQ_API_KEY={clave}" if l.startswith("GROQ_API_KEY=") else l for l in lineas]
    env.write_text("\n".join(lineas) + "\n")
    env.chmod(0o600)
    print("   Guardada en .env (ese archivo no se sube a GitHub).\n")
    print("2) Ahora se abre una ventana de TikTok. Iniciá sesión con tu cuenta ahí, a mano.")
    input("   Apretá Enter para abrir la ventana… ")
    from granja import tiktok_web
    tiktok_web.login()
    print("\nListo. Para probar un video:  .venv/bin/python main.py probar")
    print("Para dejarlo automático:      .venv/bin/python main.py correr")


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "ejemplo":
        from granja.ejemplo_integrales import EJEMPLO
        print(render.renderizar(EJEMPLO))
    elif orden == "probar":
        producir_uno()
    elif orden == "clave":
        clave()
    elif orden == "empezar":
        empezar()
    elif orden == "login":
        from granja import tiktok_web
        tiktok_web.login()
    elif orden == "correr":
        correr()
    elif orden == "subir":  # sube YA el video más viejo de la cola (sin esperar el turno) y cuenta como publicación
        from granja import ritmo, tiktok_web
        v = sorted(config.COLA.glob("*.mp4"), key=lambda p: p.stat().st_mtime)[0]
        m = json.loads(v.with_suffix(".json").read_text())
        tiktok_web.subir(v, m)
        ritmo.registrar()
        v.unlink(missing_ok=True)
        v.with_suffix(".json").unlink(missing_ok=True)
        print(f"[subido] {m['titulo']}")
    else:
        print(__doc__)
