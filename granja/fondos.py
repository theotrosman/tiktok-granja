"""Videos de fondo "satisfying" automáticos desde Pexels (licencia libre, sin atribución)."""
import random

import requests

from . import config

BUSQUEDAS = [
    "kinetic sand cutting", "satisfying slime", "soap cutting asmr", "marble run", "paint mixing",
    "hydraulic press", "domino chain", "liquid pour", "oddly satisfying", "wax melting",
    "sand art", "lava lamp", "glitter flow", "clay molding", "ink in water",
]


def _descargar(consulta: str) -> bool:
    r = requests.get(
        "https://api.pexels.com/videos/search",
        headers={"Authorization": config.PEXELS_API_KEY},
        params={"query": consulta, "orientation": "portrait", "size": "medium", "per_page": 15},
        timeout=30,
    )
    r.raise_for_status()
    videos = r.json().get("videos", [])
    random.shuffle(videos)
    for v in videos:
        destino = config.FONDOS / f"pexels_{v['id']}.mp4"
        if destino.exists():
            continue
        archivos = [f for f in v["video_files"] if f.get("height", 0) >= 1280 and f["file_type"] == "video/mp4"]
        if not archivos:
            continue
        mejor = min(archivos, key=lambda f: f["height"])  # el más liviano que alcance
        with requests.get(mejor["link"], stream=True, timeout=120) as dl:
            dl.raise_for_status()
            with open(destino, "wb") as f:
                for trozo in dl.iter_content(1 << 20):
                    f.write(trozo)
        return True
    return False


def abastecer(minimo: int = 12):
    """Mantiene una biblioteca local de fondos. Sin clave de Pexels, usa lo que haya en assets/backgrounds."""
    if not config.PEXELS_API_KEY:
        return
    for _ in range(8):
        if len(list(config.FONDOS.glob("*.mp4"))) >= minimo:
            return
        try:
            _descargar(random.choice(BUSQUEDAS))
        except requests.RequestException as e:
            print(f"[fondos] Pexels falló: {e}")
            return


def elegir():
    """Devuelve un video de fondo, o None (el render usa un degradé animado como respaldo)."""
    abastecer()
    videos = list(config.FONDOS.glob("*.mp4")) + list(config.FONDOS.glob("*.mov"))
    return random.choice(videos) if videos else None
