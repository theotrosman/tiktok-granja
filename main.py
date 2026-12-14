"""Uso:
  python main.py probar    -> genera UN video con Groq en out/pendientes, sin subir
  python main.py login     -> iniciás sesión en TikTok a mano, una sola vez
  python main.py correr    -> modo automático (ritmo orgánico, aprende de las métricas)
  python main.py reporte   -> qué formatos, fondos y voces rinden más
  python main.py biblioteca [todos] -> renderiza videos escritos a mano (cursos) a la cola
  python main.py exportar  -> vuelca las métricas anónimas a docs/datos.json (para los gráficos)
  python main.py subir     -> publica YA el video más viejo de la cola
  python main.py estado    -> resumen: cola, próxima publicación, últimos subidos y qué necesita atención
"""
import json
import random
import shutil
import sys
import threading
import time
import traceback

from granja import cerebro, config, guion_mate, render
from granja.aviso import avisar
from granja.estado import guardar, leer


_turno_biblioteca = [False]


def producir_uno(solo_groq=False):
    """Alterna: un video de la biblioteca (escritos a mano) y uno generado con Groq, así salen intercalados."""
    from granja import biblioteca
    _turno_biblioteca[0] = not _turno_biblioteca[0]
    if _turno_biblioteca[0] and not solo_groq and biblioteca.pendientes():
        return biblioteca.siguiente()
    from granja import picantes
    g = None
    if render.clips_de_fondo() and random.random() < picantes.PROBABILIDAD:  # la historia picante: el formato estrella
        try:
            g = picantes.generar()
        except guion_mate.LimiteDiario:
            raise
        except Exception as ex:  # noqa: BLE001  (si falla, sale un video común)
            print(f"[picante] no salió: {str(ex)[:120]}")
    g = g or guion_mate.generar()
    ruta = render.renderizar(g)
    print(f"[ok] {g['tema']}: {g['titulo']} -> {ruta.name}")
    return ruta


def _limpiar_restos():
    """Al arrancar: borra videos sin su .json y carpetas de trabajo de renders que se cortaron."""
    for v in config.COLA.glob("*.mp4"):
        if not v.with_suffix(".json").exists():
            v.unlink(missing_ok=True)
    if config.TRABAJO.exists():
        for d in config.TRABAJO.iterdir():  # solo restos de más de 2 horas: otro proceso puede estar renderizando ahora
            if d.is_dir() and time.time() - d.stat().st_mtime > 7200:
                shutil.rmtree(d, ignore_errors=True)


avisado = [False]


fallos = [0]


def _productor():
    """Mantiene COLCHON videos listos para que la publicación nunca espere al render."""
    while True:
        try:
            if not guion_mate.presupuesto_ok():
                print("[groq] presupuesto diario de tokens usado: se sigue publicando lo que hay en cola y se genera mañana")
                time.sleep(1800)
                continue
            if len(list(config.COLA.glob("*.mp4"))) < config.COLCHON:
                producir_uno()
                fallos[0] = 0
                continue
        except guion_mate.LimiteDiario as e:
            print(f"[groq] límite diario de Groq alcanzado: la granja se reactiva sola en {e.espera // 60} min")
            time.sleep(e.espera)
            continue
        except Exception as e:
            traceback.print_exc()
            fallos[0] += 1
            if fallos[0] >= 3:
                avisar("productor", f"No puedo generar videos (3 fallos seguidos): {str(e)[:100]}")
            time.sleep(60)
            continue
        fallos[0] = 0
        time.sleep(20)


ultima_medicion = [0.0]


def medir(tiktok_web):
    """Lee los números reales de los videos publicados para que el cerebro aprenda (y la retención, para la red)."""
    from granja import red
    ultima_medicion[0] = time.time()
    try:
        n = cerebro.actualizar_metricas(cerebro.parsear_studio(tiktok_web.leer_metricas()))
        print(f"[cerebro] métricas actualizadas ({n} videos)")
        n = cerebro.actualizar_retencion(tiktok_web.leer_retencion())
        print(f"[red] retención leída de {n} videos; " + (f"entrenada con {red.entrenar()} videos" if n else "sin cambios"))
    except Exception:
        traceback.print_exc()


def elegir_de_la_cola(pendientes):
    """Sale el más viejo, salvo que la red neuronal ya sepa algo: entonces, entre los 4 más viejos, el que predice
    que más retiene (los demás salen después; nunca se quedan para siempre porque siempre se mira entre los viejos)."""
    from granja import red
    from granja.guion_mate import nivel

    for v in pendientes:  # un video pedido a mano (prioridad) sale antes que todo
        try:
            if json.loads(v.with_suffix(".json").read_text()).get("prioridad"):
                return v
        except (OSError, ValueError):
            pass

    def nivel_de(v):
        try:
            return nivel(json.loads(v.with_suffix(".json").read_text()).get("tema"))
        except (OSError, ValueError):
            return "facu"
    # mezcla: después de dos de facu va uno de secundario; si no, facu (entre los más viejos de ese nivel)
    ultimos = [nivel(p.get("tema")) for p in cerebro._pubs()[-2:]]
    quiero = "secundario" if ultimos == ["facu", "facu"] else "facu"
    del_nivel = [v for v in pendientes if nivel_de(v) == quiero]
    pendientes = del_nivel or pendientes
    candidatos = pendientes[:4]
    con_rasgos = []
    for v in candidatos:
        try:
            r = json.loads(v.with_suffix(".json").read_text()).get("rasgos")
        except (OSError, ValueError):
            r = None
        if r:
            con_rasgos.append((v, r))
    if len(con_rasgos) >= 2 and red.listo():
        ps = red.puntajes([r for _, r in con_rasgos], sortear=True)
        mejor = con_rasgos[max(range(len(ps)), key=lambda i: ps[i])][0]
        print(f"[red] sale primero {mejor.name} (retención predicha {max(ps):.0f})")
        return mejor
    return pendientes[0]


def correr():
    from granja import ritmo, tiktok_web

    _limpiar_restos()
    threading.Thread(target=_productor, daemon=True).start()
    while True:
        turno = ritmo.proximo_turno()
        guardar("proximo.json", {"ts": turno})
        if turno - time.time() > 0:
            print(f"[ritmo] próxima publicación a las {time.strftime('%H:%M', time.localtime(turno))}")
        while time.time() < turno:
            if turno - time.time() > 900 and time.time() - ultima_medicion[0] > 3 * 3600:
                medir(tiktok_web)
            time.sleep(min(300, max(1, turno - time.time())))
        if not (config.RAIZ / "state" / "publicar_ok").exists():  # hasta que des el OK, se genera pero no se sube nada
            print("[espera] videos generándose; no se publica hasta que se apruebe (state/publicar_ok)")
            time.sleep(300)
            continue
        pendientes = sorted(config.COLA.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if not pendientes:
            avisar("cola", "La cola de videos está vacía: no hay nada para publicar")
            time.sleep(300)
            continue
        video = elegir_de_la_cola(pendientes)
        meta = tiktok_web.humanizar(json.loads(video.with_suffix(".json").read_text()))
        try:
            if not tiktok_web.subir(video, meta):
                apartar(video, "TikTok no confirmó la publicación")
                time.sleep(600)
                continue
            print(f"[subido] {meta['titulo']}")
            ritmo.registrar()
            cerebro.registrar_publicacion(meta)
            video.unlink(missing_ok=True)  # ya publicado: se borra para no ocupar espacio
            video.with_suffix(".json").unlink(missing_ok=True)
        except Exception as e:
            traceback.print_exc()
            if "sesión" in str(e):
                avisar("sesion", "Se cerró la sesión de TikTok: corré  python main.py login  y entrá de nuevo")
            else:
                avisar("subida", f"Falló una subida a TikTok (se reintenta en 10 min): {str(e)[:90]}")
            time.sleep(600)  # algo falló: no se reintenta a toda velocidad


def apartar(video, motivo):
    """Un video que quizás no se publicó va a out/revisar (ni se borra ni se reintenta solo: evita duplicados)."""
    dest = config.RAIZ / "out" / "revisar"
    dest.mkdir(parents=True, exist_ok=True)
    for f in (video, video.with_suffix(".json")):
        if f.exists():
            shutil.move(str(f), str(dest / f.name))
    avisar("revisar", f"{motivo}: {video.name} quedó en out/revisar. Fijate en TikTok si salió o no.")


def estado():
    from datetime import datetime
    from granja import biblioteca
    cola = sorted(config.COLA.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
    from granja import red
    print(red.estado())
    print(f"COLA: {len(cola)} videos listos (en orden de publicación)")
    for v in cola[:8]:
        try:
            print("  -", json.loads(v.with_suffix(".json").read_text())["titulo"][:70])
        except (OSError, ValueError, KeyError):
            print("  -", v.name)
    if len(cola) > 8:
        print(f"  … y {len(cola) - 8} más")
    prox = leer("proximo.json", {}).get("ts")
    if prox:
        print(f"PRÓXIMA PUBLICACIÓN: {datetime.fromtimestamp(prox).strftime('%d/%m %H:%M')}")
    r = leer("ritmo.json", {"hoy": {"dia": "", "n": 0}})
    hoy = datetime.now().strftime("%Y-%m-%d")
    print(f"HOY: {r['hoy']['n'] if r['hoy']['dia'] == hoy else 0} publicados")
    pubs = leer("publicados.json", [])[-5:]
    if pubs:
        print("ÚLTIMOS SUBIDOS:")
        for p in reversed(pubs):
            m = "sin medir" if p.get("vistas") is None else f"{p['vistas']} vistas, {p['likes']} me gusta, {p['coments']} coment."
            print(f"  - {datetime.fromtimestamp(p['ts']).strftime('%d/%m %H:%M')} | {str(p.get('titulo'))[:50]} | {m}")
    print(f"BIBLIOTECA: {len(biblioteca.pendientes())} guiones escritos a mano sin renderizar")
    print(f"GROQ: {guion_mate._uso()['tokens']} de {config.GROQ_TOKENS_DIA} tokens usados hoy")
    rev = list((config.RAIZ / "out" / "revisar").glob("*.mp4")) if (config.RAIZ / "out" / "revisar").exists() else []
    atencion = []
    if rev:
        atencion.append(f"{len(rev)} video(s) en out/revisar: fijate en TikTok si se publicaron")
    if not (config.RAIZ / "state" / "publicar_ok").exists():
        atencion.append("la publicación está pausada (falta state/publicar_ok)")
    if len(cola) < 2:
        atencion.append("la cola está casi vacía")
    if (config.RAIZ / "out" / "error_subida.png").exists():
        atencion.append("hay una captura de un error de subida en out/error_subida.png")
    print("ATENCIÓN: " + ("; ".join(atencion) if atencion else "nada, todo en orden"))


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
    if orden == "preparar3d":
        from granja import mundo3d
        mundo3d.preparar()
        print("three.js listo en assets/vendor/")
    elif orden == "biblioteca":
        from granja import biblioteca
        for _ in range(len(biblioteca.LISTA) if "todos" in sys.argv[2:] else 1):
            if biblioteca.siguiente() is None:
                print("la biblioteca ya está completa")
                break
    elif orden == "exportar":
        cerebro.exportar()
    elif orden == "probar":
        while True:
            try:
                producir_uno(solo_groq=True)  # probar = ver lo que la granja escribe sola con Groq
                break
            except guion_mate.LimiteDiario as e:
                print(f"[groq] límite diario alcanzado: reintento solo en {e.espera // 60} min")
                time.sleep(e.espera)
    elif orden == "clave":
        clave()
    elif orden == "empezar":
        empezar()
    elif orden == "login":
        from granja import tiktok_web
        tiktok_web.login()
    elif orden == "estado":
        estado()
    elif orden == "reporte":
        print(cerebro.reporte())
    elif orden == "correr":
        correr()
    elif orden == "subir":  # sube YA el video más viejo de la cola (sin esperar el turno) y cuenta como publicación
        from granja import ritmo, tiktok_web
        v = sorted(config.COLA.glob("*.mp4"), key=lambda p: p.stat().st_mtime)[0]
        m = tiktok_web.humanizar(json.loads(v.with_suffix(".json").read_text()))
        if not tiktok_web.subir(v, m):
            apartar(v, "TikTok no confirmó la publicación")
            sys.exit(1)
        ritmo.registrar()
        cerebro.registrar_publicacion(m)
        v.unlink(missing_ok=True)
        v.with_suffix(".json").unlink(missing_ok=True)
        print(f"[subido] {m['titulo']}")
    else:
        print(__doc__)
