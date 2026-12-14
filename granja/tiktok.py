"""Subida a TikTok con la Content Posting API oficial (Direct Post, FILE_UPLOAD).

IMPORTANTE: mientras tu app de TikTok no pase la auditoría, la API solo permite publicar en privado
(SELF_ONLY). Ver README.
"""
import json
import math
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests

from . import config

TOKENS = config.ESTADO / "tiktok_tokens.json"
REDIRECT = "http://localhost:8765/callback"
API = "https://open.tiktokapis.com/v2"


def _guardar(t: dict):
    t["obtenido"] = time.time()
    TOKENS.write_text(json.dumps(t))
    TOKENS.chmod(0o600)


def autorizar():
    """Una sola vez: abre el navegador, vos aprobás, queda guardado el token."""
    if not config.TIKTOK_CLIENT_KEY:
        raise SystemExit("Falta TIKTOK_CLIENT_KEY en .env")
    url = (
        "https://www.tiktok.com/v2/auth/authorize/?"
        f"client_key={config.TIKTOK_CLIENT_KEY}&scope=user.info.basic,video.publish"
        f"&response_type=code&redirect_uri={REDIRECT}&state=granja"
    )
    codigo = {}

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            q = parse_qs(urlparse(self.path).query)
            codigo["code"] = q.get("code", [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("Listo, ya podés cerrar esta pestaña.".encode())

        def log_message(self, *a):
            pass

    print("Abriendo el navegador para autorizar en TikTok…")
    webbrowser.open(url)
    srv = HTTPServer(("localhost", 8765), H)
    srv.handle_request()
    r = requests.post(f"{API}/oauth/token/", data={
        "client_key": config.TIKTOK_CLIENT_KEY, "client_secret": config.TIKTOK_CLIENT_SECRET,
        "code": codigo["code"], "grant_type": "authorization_code", "redirect_uri": REDIRECT,
    }, timeout=30)
    r.raise_for_status()
    _guardar(r.json())
    print("Autorizado.")


def _token() -> str:
    t = json.loads(TOKENS.read_text())
    if time.time() > t["obtenido"] + t["expires_in"] - 300:
        r = requests.post(f"{API}/oauth/token/", data={
            "client_key": config.TIKTOK_CLIENT_KEY, "client_secret": config.TIKTOK_CLIENT_SECRET,
            "grant_type": "refresh_token", "refresh_token": t["refresh_token"],
        }, timeout=30)
        r.raise_for_status()
        t = r.json()
        _guardar(t)
    return t["access_token"]


def subir(video: Path, meta: dict) -> str:
    tok = _token()
    tamano = video.stat().st_size
    trozo = min(tamano, 10 * 1024 * 1024)
    n = math.ceil(tamano / trozo)
    pie = " ".join(f"#{h.lstrip('#')}" for h in meta.get("hashtags", []))
    titulo = f"{meta.get('descripcion', meta['titulo'])} {pie}".strip()[:2000]
    cuerpo = {
        "post_info": {
            "title": titulo,
            "privacy_level": config.TIKTOK_PRIVACIDAD,
            "disable_comment": False, "disable_duet": True, "disable_stitch": True,
            "is_aigc": config.TIKTOK_AIGC,
        },
        "source_info": {"source": "FILE_UPLOAD", "video_size": tamano, "chunk_size": trozo, "total_chunk_count": n},
    }
    h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}
    r = requests.post(f"{API}/post/publish/video/init/", headers=h, json=cuerpo, timeout=30)
    r.raise_for_status()
    datos = r.json()
    if datos.get("error", {}).get("code") != "ok":
        raise RuntimeError(f"TikTok rechazó el init: {datos}")
    url, pub_id = datos["data"]["upload_url"], datos["data"]["publish_id"]

    with open(video, "rb") as f:
        for i in range(n):
            datos_trozo = f.read(trozo)
            ini = i * trozo
            up = requests.put(url, data=datos_trozo, headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(datos_trozo)),
                "Content-Range": f"bytes {ini}-{ini + len(datos_trozo) - 1}/{tamano}",
            }, timeout=300)
            up.raise_for_status()

    for _ in range(30):  # esperar el resultado
        time.sleep(4)
        s = requests.post(f"{API}/post/publish/status/fetch/", headers=h, json={"publish_id": pub_id}, timeout=30).json()
        estado = s.get("data", {}).get("status")
        if estado == "PUBLISH_COMPLETE":
            return pub_id
        if estado == "FAILED":
            raise RuntimeError(f"Falló la publicación: {s}")
    return pub_id
