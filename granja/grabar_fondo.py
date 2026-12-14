"""Graba (sin audio) la reproducción de un video de YouTube en un navegador propio y lo guarda como clip de fondo.
Uso: python -m granja.grabar_fondo ID_DEL_VIDEO SEGUNDOS
Solo para videos que permiten reutilización (Creative Commons / sin copyright declarado)."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from . import config

DESTINO = config.RAIZ / "assets" / "fondos"
ORIGEN = "https://granja.local/"


def grabar(vid, segundos):
    DESTINO.mkdir(parents=True, exist_ok=True)
    html = (f'<html><body style="margin:0;background:#000;overflow:hidden"><iframe width="720" height="1280" '
            f'src="https://www.youtube.com/embed/{vid}?autoplay=1&mute=1&controls=0&modestbranding=1&rel=0&playsinline=1&loop=1&playlist={vid}&iv_load_policy=3&disablekb=1" '
            f'frameborder="0" allow="autoplay" referrerpolicy="strict-origin-when-cross-origin" style="border:0"></iframe></body></html>')
    tmp = Path(tempfile.mkdtemp())
    with sync_playwright() as p:
        nav = p.chromium.launch(headless=True, args=["--autoplay-policy=no-user-gesture-required"])
        ctx = nav.new_context(viewport={"width": 720, "height": 1280}, record_video_dir=str(tmp), record_video_size={"width": 720, "height": 1280})
        page = ctx.new_page()
        page.route(ORIGEN + "**", lambda r: r.fulfill(status=200, content_type="text/html", body=html))
        page.goto(ORIGEN)
        page.wait_for_timeout(int((segundos + 4) * 1000))
        page.screenshot(path=str(tmp / "control.png"))
        video = page.video
        ctx.close()
        ruta = Path(video.path())
        nav.close()
    import imageio_ffmpeg

    destino = DESTINO / f"{vid}.mp4"
    # sin los primeros segundos (carga y cartel del título) y sin los bordes donde YouTube dibuja sus controles
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-ss", "4.5", "-i", str(ruta), "-an",
                    "-t", f"{max(5.0, segundos - 2):.1f}",
                    "-vf", "crop=iw:ih*0.76:0:ih*0.13,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280",
                    "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(destino)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return destino, None


if __name__ == "__main__":
    d, c = grabar(sys.argv[1], float(sys.argv[2]))
    print(d, d.stat().st_size // 1024, "KB")
