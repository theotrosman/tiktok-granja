import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

COLA = RAIZ / "out" / "pendientes"
TRABAJO = RAIZ / "out" / "trabajo"
ESTADO = RAIZ / "state"
for _d in (COLA, TRABAJO, ESTADO):
    _d.mkdir(parents=True, exist_ok=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
IDIOMA = os.getenv("IDIOMA", "español rioplatense")
VOZ_NARRADOR = os.getenv("VOZ_NARRADOR", "es-AR-TomasNeural")
NOMBRE_CANAL = os.getenv("NOMBRE_CANAL", "Mi Canal")
MARCA = os.getenv("MARCA", "@tu_usuario")  # marca de agua discreta en cada video
INTERVALO_MIN = int(os.getenv("INTERVALO_MIN", "150"))
COLCHON = int(os.getenv("COLCHON", "2"))
# 1 = se ve la ventana del navegador al subir (recomendado al principio); 0 = oculto
TIKTOK_VISIBLE = os.getenv("TIKTOK_VISIBLE", "1") == "1"
# volumen (dB) del sonido en tendencia que se agrega al video: más negativo = más bajito
SONIDO_DB = int(os.getenv("SONIDO_DB", "-24"))


# Presupuesto diario de tokens de Groq (el plan gratis da ~200.000 por día): al llegar, se deja de generar hasta mañana
GROQ_TOKENS_DIA = int(os.getenv("GROQ_TOKENS_DIA", "150000"))
