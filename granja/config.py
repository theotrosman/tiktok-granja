import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

FONDOS = RAIZ / "assets" / "backgrounds"
MUSICA = RAIZ / "assets" / "music"
COLA = RAIZ / "out" / "cola"
TRABAJO = RAIZ / "out" / "trabajo"
ESTADO = RAIZ / "state"
for _d in (FONDOS, MUSICA, COLA, TRABAJO, ESTADO):
    _d.mkdir(parents=True, exist_ok=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "")
IDIOMA = os.getenv("IDIOMA", "español rioplatense")
VOZ_NARRADOR = os.getenv("VOZ_NARRADOR", "es-AR-TomasNeural")
VOZ_NARRADORA = os.getenv("VOZ_NARRADORA", "es-AR-ElenaNeural")
INTERVALO_MIN = int(os.getenv("INTERVALO_MIN", "15"))
COLCHON = int(os.getenv("COLCHON", "4"))
TIKTOK_CLIENT_KEY = os.getenv("TIKTOK_CLIENT_KEY", "")
TIKTOK_CLIENT_SECRET = os.getenv("TIKTOK_CLIENT_SECRET", "")
TIKTOK_PRIVACIDAD = os.getenv("TIKTOK_PRIVACIDAD", "SELF_ONLY")
TIKTOK_AIGC = os.getenv("TIKTOK_AIGC", "1") == "1"

ANCHO, ALTO = 1080, 1920
