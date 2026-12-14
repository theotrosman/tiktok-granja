"""Mundo 3D de verdad: three.js (WebGL, z-buffer, luces y sombras) corriendo en el Chromium de Playwright, sin ventana.

    render3d(v, t, p, tl) -> (imagen RGB 720x1280, [])

La escena vive en granja/web3d/mundo.html: pueblo con casas, árboles, molino, montañas, nubes, humo, mariposas; personajes de bloques
articulados con cara; monstruo; balanza; cartel. Todo es función de `t` (sin azar ni estado), así cada cuadro sale igual siempre.
La librería three.js se baja a assets/vendor/three.module.min.js (ver README: python main.py preparar3d).
"""
import base64
import io
import threading
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent
HTML = RAIZ / "web3d" / "mundo.html"
THREE = RAIZ.parent / "assets" / "vendor" / "three.module.min.js"
THREE_URL = "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.min.js"
W, H = 720, 1280

_estado = threading.local()


def preparar():
    """Baja three.js (una vez) a assets/vendor."""
    if THREE.exists():
        return
    import urllib.request

    THREE.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(THREE_URL, THREE)


class _Mundo:
    def __init__(self):
        from playwright.sync_api import sync_playwright

        preparar()
        self.pw = sync_playwright().start()
        self.nav = self.pw.chromium.launch(args=["--use-angle=metal", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader", "--enable-webgl"])
        self.pag = self.nav.new_page(viewport={"width": W, "height": H})
        self.pag.route("https://granja.local/**", self._servir)
        self.pag.on("pageerror", lambda e: print("[3d] error de página:", str(e)[:200]))
        self.pag.goto("https://granja.local/index.html")
        self.pag.wait_for_function("window.__ok === true", timeout=60000)

    @staticmethod
    def _servir(ruta):
        u = ruta.request.url
        if u.endswith("index.html"):
            ruta.fulfill(body=HTML.read_text(), content_type="text/html")
        elif u.endswith("three.js"):
            ruta.fulfill(body=THREE.read_bytes(), content_type="application/javascript")
        else:
            ruta.fulfill(status=404, body="")

    def cuadro(self, v, t, p, tl):
        url = self.pag.evaluate("([v, t, p, tl]) => window.renderAt(v, t, p, tl)", [v, t, p, tl])
        img = Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGB")
        flash = self.pag.evaluate("window.__flash || 0")
        if flash > 0:
            img = Image.blend(img, Image.new("RGB", img.size, (255, 245, 210)), min(1.0, flash))
        return img

    def cerrar(self):
        try:
            self.nav.close()
            self.pw.stop()
        except Exception:
            pass


def render3d(v, t, p, tl):
    m = getattr(_estado, "mundo", None)
    if m is None:
        m = _estado.mundo = _Mundo()
    return m.cuadro(v, float(t), float(p), float(tl)), []


def cerrar():
    m = getattr(_estado, "mundo", None)
    if m is not None:
        m.cerrar()
        _estado.mundo = None
