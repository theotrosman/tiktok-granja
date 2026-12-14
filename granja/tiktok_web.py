"""Subida a TikTok desde el navegador (Playwright), sin API.

El login lo hacés VOS una vez, a mano, en la ventana que se abre: tu contraseña no pasa por el código ni se guarda.
La sesión queda en state/tiktok_perfil (cookies de Chromium) y se reutiliza en cada subida.
Ojo: TikTok cambia su página seguido; si un paso falla, se guarda una captura en out/error_subida.png.
"""
import re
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


def _caption(meta):
    pie = " ".join(f"#{h}" for h in meta.get("hashtags") or [])
    return f"{meta.get('descripcion') or meta.get('titulo', '')} {pie}".strip()


def subir(video: Path, meta: dict):
    with sync_playwright() as p:
        ctx = _contexto(p, config.TIKTOK_VISIBLE)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            page.goto(UPLOAD, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            if "login" in page.url:
                raise RuntimeError("No hay sesión de TikTok: corré `python main.py login`")
            page.locator('input[type="file"]').first.set_input_files(str(video))

            editor = page.locator('div[contenteditable="true"]').first
            editor.wait_for(timeout=120_000)
            editor.click()
            page.keyboard.press("Meta+A" if __import__("sys").platform == "darwin" else "Control+A")
            page.keyboard.press("Backspace")
            page.keyboard.type(_caption(meta) + " ", delay=25)

            # etiqueta de contenido generado por IA, si la página la ofrece
            ia = page.get_by_text(re.compile(r"contenido generado por IA|AI-generated content", re.I)).first
            if ia.count():
                try:
                    ia.locator("xpath=ancestor::div[.//input[@type='checkbox' or @role='switch']][1]").locator(
                        "input, [role=switch]").first.click(timeout=3000)
                except Exception:
                    pass

            boton = page.locator('[data-e2e="post_video_button"], button:has-text("Publicar"), button:has-text("Post")').last
            for _ in range(120):  # esperar a que termine de procesar el video
                if boton.is_enabled():
                    break
                page.wait_for_timeout(3000)
            boton.click()
            ahora = page.get_by_role("button", name=re.compile(r"publicar ahora|post now", re.I))
            page.wait_for_timeout(3000)
            if ahora.count():
                ahora.first.click()
            page.wait_for_timeout(10_000)
        except Exception:
            page.screenshot(path=str(config.RAIZ / "out" / "error_subida.png"))
            raise
        finally:
            ctx.close()
