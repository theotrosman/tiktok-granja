import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

MUSICA = RAIZ / "assets" / "music"
COLA = RAIZ / "out" / "cola"
TRABAJO = RAIZ / "out" / "trabajo"
ESTADO = RAIZ / "state"
for _d in (MUSICA, COLA, TRABAJO, ESTADO):
    _d.mkdir(parents=True, exist_ok=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
IDIOMA = os.getenv("IDIOMA", "español rioplatense")
VOZ_NARRADOR = os.getenv("VOZ_NARRADOR", "es-AR-TomasNeural")
NOMBRE_CANAL = os.getenv("NOMBRE_CANAL", "Mate Sin Filtro")
INTERVALO_MIN = int(os.getenv("INTERVALO_MIN", "15"))
COLCHON = int(os.getenv("COLCHON", "4"))
# 1 = se ve la ventana del navegador al subir (recomendado al principio); 0 = oculto
TIKTOK_VISIBLE = os.getenv("TIKTOK_VISIBLE", "1") == "1"
