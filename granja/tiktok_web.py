"""Subida a TikTok desde el navegador (Playwright), sin API.

El login lo hacés VOS una vez, a mano, en la ventana que se abre: tu contraseña no pasa por el código ni se guarda.
La sesión queda en state/tiktok_perfil (cookies de Chromium) y se reutiliza en cada subida.
Ojo: TikTok cambia su página seguido; si un paso falla, se guarda una captura en out/error_subida.png.
"""
import random
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from . import config

PERFIL = config.ESTADO / "tiktok_perfil"
UPLOAD = "https://www.tiktok.com/tiktokstudio/upload?from=webapp"


def _contexto(p, visible):
    return p.chromium.launch_persistent_context(
        str(PERFIL), headless=not visible, viewport={"width": 1280, "height": 900}, locale="es-AR",
        args=["--disable-blink-features=AutomationControlled"])


def login():
    """Abre TikTok; iniciás sesión a mano. Cuando detecta la sesión, se cierra solo."""
    with sync_playwright() as p:
        ctx = _contexto(p, True)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.tiktok.com/login")
        print("Iniciá sesión en la ventana que se abrió (resolvé el captcha si aparece). Espero hasta 10 minutos…")
        fin = time.time() + 600
        while time.time() < fin:
            if any(c["name"] == "sessionid" for c in ctx.cookies()):
                time.sleep(3)
                print("Sesión guardada.")
                break
            time.sleep(2)
        else:
            print("Se acabó el tiempo sin detectar el login.")
        ctx.close()


COMODINES = ["matematica", "aprendeentiktok", "estudiar", "facultad", "parcial", "humor", "fyp", "profe", "cbc", "secundaria"]


def humanizar(meta):
    """Una persona no escribe todas las descripciones con la misma plantilla: a veces en minúscula, a veces sin
    'Parte k/n', con 1 a 4 hashtags que cambian de un video a otro. Se decide al subir (vale para toda la cola)."""
    r = random.Random()
    d = (meta.get("descripcion") or meta.get("titulo", "")).strip()
    credito = ""
    if " · Fondo:" in d:  # el crédito del fondo (licencia CC BY) se respeta tal cual
        d, credito = d.split(" · Fondo:", 1)
        credito = " · Fondo:" + credito
    if r.random() < 0.4:
        d = d.replace(" · Parte ", ". parte ").replace("Parte ", "parte ")
    if r.random() < 0.35:
        d = d[:1].lower() + d[1:]
    if meta.get("formato") == "dilema" and r.random() < 0.85:  # pregunta directa: comentar es contestar A o B
        d = d.rstrip(".?¿ ") + r.choice([". ¿vos qué elegías?", ". ¿lo tocabas?", " (comentá qué hacías)", ". yo elegía mal 💀"])
    elif meta.get("es_truco") and r.random() < 0.8:
        d = d.rstrip(".") + r.choice([". guardalo para el parcial 📌", " (guardalo)", ". mandáselo al que se lo olvida siempre", " 📌"])
    elif r.random() < 0.3:
        d = d.rstrip(".") + r.choice(["", " jaja", " 💀", " 😭", " (no es joda)", " 🫠"])
    propios = [h for h in (meta.get("hashtags") or []) if h not in COMODINES]
    tags = propios[:r.randint(1, 2)] + r.sample(COMODINES, r.randint(0, 2))
    r.shuffle(tags)
    return dict(meta, descripcion=d + credito, hashtags=list(dict.fromkeys(tags))[:4])


def _caption(meta):
    pie = " ".join(f"#{h}" for h in meta.get("hashtags") or [])
    return f"{meta.get('descripcion') or meta.get('titulo', '')} {pie}".strip()


def _escribir_descripcion(page, editor, meta):
    """Escribe el texto de una vez (type() se perdía al re-renderizar el editor) y verifica que quedó."""
    base = (meta.get("descripcion") or meta.get("titulo", "")).strip()
    for _ in range(3):
        editor.click()
        page.keyboard.press("Meta+A" if sys.platform == "darwin" else "Control+A")
        page.keyboard.press("Backspace")
        page.keyboard.insert_text(base + " ")
        for h in meta.get("hashtags") or []:
            page.keyboard.type("#" + h.lstrip("#"), delay=40)
            page.wait_for_timeout(400)
            page.keyboard.type(" ")
        page.wait_for_timeout(800)
        if base[:12] in editor.inner_text():
            return
    print("[tiktok] aviso: la descripción no quedó completa")


def _agregar_sonido(page):
    """Agrega un sonido de la lista 'Para ti' (lo que está en tendencia) de TikTok, a volumen bajito.
    Va por coordenadas del editor de TikTok Studio (ventana de 1280x900). Si algo falla, el video sale igual sin sonido."""
    try:
        page.get_by_text("Sonidos", exact=True).first.click(timeout=8000)
        page.wait_for_timeout(5000)
        k = random.randint(0, 5)
        page.mouse.click(389, 256 + 64 * k)  # botón "+" de la canción k
        page.wait_for_timeout(4500)
        page.mouse.click(520, 800)  # seleccionar la pista de música en la línea de tiempo
        page.wait_for_timeout(2000)
        page.mouse.click(1125, 193, click_count=3)  # campo "Volumen (dB)"
        page.keyboard.type(str(config.SONIDO_DB))
        page.keyboard.press("Enter")
        page.wait_for_timeout(1500)
        page.get_by_role("button", name="Guardar").first.click(timeout=8000)
        page.wait_for_timeout(6000)
        print(f"[tiktok] sonido en tendencia agregado (#{k + 1}, {config.SONIDO_DB} dB)")
    except Exception as e:
        print("[tiktok] no pude agregar sonido:", str(e)[:100])
        try:
            page.get_by_role("button", name="Cancelar").first.click(timeout=3000)
            page.wait_for_timeout(2000)
        except Exception:
            pass


LISTO = re.compile(r"(se (ha )?publicado|publicaci[oó]n (exitosa|completada)|tu video (se est[aá] publicando|ya est[aá])|"
                   r"subir (otro|otra|m[aá]s)|upload another|your video (has been|is being) (posted|uploaded)|video published|"
                   r"administrar publicaciones|manage posts)", re.I)


def _confirmado(page, url0, espera=90):
    """True si TikTok mostró que el video se publicó (cambió de página o apareció el aviso). Antes se daba por hecho."""
    fin = time.time() + espera
    while time.time() < fin:
        if page.url != url0 and "upload" not in page.url:
            return True
        try:
            if LISTO.search(page.inner_text("body", timeout=3000)):
                return True
        except Exception:
            pass
        page.wait_for_timeout(3000)
    return False


def subir(video: Path, meta: dict) -> bool:
    """Sube y devuelve True solo si TikTok confirma la publicación."""
    with sync_playwright() as p:
        ctx = _contexto(p, config.TIKTOK_VISIBLE)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            for intento in range(4):  # a veces TikTok corta la primera carga (ERR_ABORTED) mientras redirige
                try:
                    page.goto(UPLOAD, wait_until="domcontentloaded")
                    break
                except Exception:
                    if intento == 3:
                        raise
                    page.wait_for_timeout(4000)
            page.wait_for_timeout(5000)
            if "login" in page.url:
                raise RuntimeError("No hay sesión de TikTok: corré `python main.py login`")
            page.locator('input[type="file"]').first.set_input_files(str(video))

            page.get_by_text(re.compile(r"^(Sustituir|Replace)$")).first.wait_for(timeout=240_000)  # terminó de cargar el video
            page.wait_for_timeout(2000)
            _agregar_sonido(page)
            try:
                page.get_by_text(re.compile(r"^(Sustituir|Replace)$")).first.wait_for(timeout=240_000)
            except Exception:
                pass
            page.wait_for_timeout(2000)
            editor = page.locator('div[contenteditable="true"]').first
            _escribir_descripcion(page, editor, meta)

            # etiqueta "Contenido generado por IA" (TikTok la exige): está dentro de "Mostrar más"
            try:
                mas = page.get_by_text("Mostrar más", exact=True)
                if mas.count():
                    mas.first.click(timeout=3000)
                    page.wait_for_timeout(1000)
                fila = page.get_by_text("Contenido generado por IA", exact=True).first
                fila.scroll_into_view_if_needed(timeout=5000)
                sw = fila.locator("xpath=ancestor::div[.//input[contains(@class,'Switch__input')]][1]").locator(
                    "input[class*='Switch__input']").first
                if not sw.is_checked():
                    sw.click(force=True, timeout=5000)
                    page.wait_for_timeout(1500)
                    ok = page.get_by_role("button", name=re.compile(r"^(activar|turn on|aceptar|confirmar|entendido)$", re.I))
                    if ok.count():
                        ok.first.click(timeout=3000)
                print("[tiktok] etiqueta IA activada:", sw.is_checked())
            except Exception as e:
                print("[tiktok] no pude activar la etiqueta de IA:", str(e)[:100])

            boton = page.locator('[data-e2e="post_video_button"], button:has-text("Publicar"), button:has-text("Post")').last
            for _ in range(120):  # esperar a que termine de procesar el video
                if boton.is_enabled():
                    break
                page.wait_for_timeout(3000)
            url0 = page.url
            boton.click()
            ahora = page.get_by_role("button", name=re.compile(r"publicar ahora|post now", re.I))
            page.wait_for_timeout(3000)
            if ahora.count():
                ahora.first.click()
            ok = _confirmado(page, url0)
            captura = config.RAIZ / "out" / "error_subida.png"
            if ok:
                captura.unlink(missing_ok=True)  # la captura de un error viejo ya no aplica
            else:
                page.screenshot(path=str(captura))
            return ok
        except Exception:
            page.screenshot(path=str(config.RAIZ / "out" / "error_subida.png"))
            raise
        finally:
            ctx.close()


def leer_retencion(maximo=25):
    """Curva de retención real de los últimos videos (TikTok Studio, analítica de cada video).
    Devuelve [{id, desc, curva (por segundo, 1 = todos), prom (s), completo (0-1), vistas, dur (s)}]."""
    datos = {}

    def captar(resp):
        if "/aweme/v2/data/insight" not in resp.url:
            return
        try:
            m = re.search(r"aweme_id%22:%22(\d+)", resp.url) or re.search(r'"aweme_id":"(\d+)"', resp.url)
            d = resp.json()
        except Exception:
            return
        vid = m.group(1) if m else None
        vi = d.get("video_info") or {}
        vid = vid or vi.get("aweme_id")
        if not vid:
            return
        f = datos.setdefault(vid, {"id": vid})
        if vi:
            f["desc"] = vi.get("desc", "")
            f["dur"] = ((vi.get("video") or {}).get("duration") or 0) / 1000
        val = lambda k: ((d.get(k) or {}).get("value") or {})
        if val("video_retention_rate_realtime").get("list"):
            pts = sorted((int(x["timestamp"]), float(x["value"])) for x in val("video_retention_rate_realtime")["list"])
            f["curva"] = [v for _, v in pts]
        if "value" in val("video_per_duration_realtime"):
            f["prom"] = val("video_per_duration_realtime")["value"]
        if "value" in val("video_finish_rate_realtime"):
            f["completo"] = val("video_finish_rate_realtime")["value"]
        if "value" in val("realtime_total_video_views"):
            f["vistas"] = val("realtime_total_video_views")["value"]

    with sync_playwright() as p:
        ctx = _contexto(p, config.TIKTOK_VISIBLE)
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.on("response", captar)
            page.goto("https://www.tiktok.com/tiktokstudio/content", wait_until="domcontentloaded")
            page.wait_for_timeout(9000)
            ids = list(dict.fromkeys(re.findall(r"/(?:video|analytics)/(\d{15,22})", page.content())))[:maximo]
            for vid in ids:
                try:
                    page.goto(f"https://www.tiktok.com/tiktokstudio/analytics/{vid}", wait_until="domcontentloaded")
                    page.wait_for_timeout(7000)
                except Exception:
                    continue
        finally:
            ctx.close()
    return [f for f in datos.values() if f.get("curva")]


def leer_metricas():
    """Texto de la lista de contenido de TikTok Studio (vistas, me gusta y comentarios por video)."""
    with sync_playwright() as p:
        ctx = _contexto(p, config.TIKTOK_VISIBLE)
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto("https://www.tiktok.com/tiktokstudio/content", wait_until="domcontentloaded")
            page.wait_for_timeout(9000)
            return page.inner_text("body")
        finally:
            ctx.close()
