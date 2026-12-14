"""Guiones con Groq: historias estilo Reddit y historias con personajes."""
import json
import random
import re

from groq import Groq

from . import config
from .estado import ya_usada, registrar

FORMATOS = [
    # (clave, descripción para el prompt)
    ("aita", "una confesión estilo r/AmITheAsshole: un conflicto cotidiano donde el narrador duda si hizo mal. Termina con un giro."),
    ("venganza", "una venganza maliciosa pero ingeniosa estilo r/MaliciousCompliance o r/pettyrevenge, con un final satisfactorio."),
    ("confesion", "una confesión estilo r/confessions o r/TrueOffMyChest, con un secreto que cambia cómo se ve toda la historia."),
    ("misterio", "una historia corta de misterio o suspenso estilo r/nosleep suave, sin gore, con un final que deja pensando."),
    ("trabajo", "una historia de trabajo o facultad absurda estilo r/TalesFromRetail o r/antiwork, con un jefe o cliente insoportable."),
]

# Personajes con voz propia: de vez en cuando la historia la cuenta uno de ellos.
PERSONAJES = [
    {"nombre": "Don Ernesto", "bio": "jubilado de 74 años, ex colectivero, cuenta anécdotas de 40 años manejando el 60", "voz": "narrador"},
    {"nombre": "Lucía", "bio": "pasante de 23 años en una oficina caótica, sarcástica y muy observadora", "voz": "narradora"},
    {"nombre": "Marcos", "bio": "repartidor de delivery en moto que ve cosas increíbles en cada puerta", "voz": "narrador"},
    {"nombre": "La Abuela Nelly", "bio": "abuela de 81 años, tierna pero con un pasado secreto sorprendente", "voz": "narradora"},
    {"nombre": "Sofi", "bio": "enfermera de guardia nocturna que ha visto de todo", "voz": "narradora"},
    {"nombre": "Tomi", "bio": "adolescente de 16 años con un talento secreto y problemas con su hermano mayor", "voz": "narrador"},
]

SISTEMA = """Sos guionista de videos cortos de TikTok de historias narradas. Escribís en {idioma}, natural y oral, como si se la contaras a un amigo.
Reglas:
- Gancho en la primera frase que haga imposible dejar de escuchar.
- {palabras} palabras en total para la historia. Frases cortas, ritmo ágil, sin relleno.
- Giro o final que satisfaga. Nada de violencia gráfica, odio, sexo explícito ni temas que TikTok baje. Personas inventadas, nada de personas reales.
- No uses emojis, hashtags, acotaciones ni texto entre paréntesis. Solo texto que se pueda leer en voz alta.
- Escribí los números con letras.
Respondé SOLO un JSON válido con estas claves:
"titulo": título tipo post de Reddit (máx 110 caracteres),
"subreddit": nombre de un subreddit inventado verosímil, sin "r/",
"historia": el texto narrado completo,
"hashtags": lista de 4 hashtags relevantes sin "#",
"descripcion": descripción corta para TikTok (máx 100 caracteres, sin hashtags)."""


def _cliente():
    if not config.GROQ_API_KEY:
        raise SystemExit("Falta GROQ_API_KEY en .env")
    return Groq(api_key=config.GROQ_API_KEY)


def generar(intentos: int = 4) -> dict:
    clave, desc = random.choice(FORMATOS)
    personaje = random.choice(PERSONAJES) if random.random() < 0.35 else None
    palabras = random.choice([140, 170, 200, 230])

    if personaje:
        pedido = (
            f"Escribí {desc}\nLa cuenta en primera persona el personaje recurrente {personaje['nombre']} "
            f"({personaje['bio']}). Que se note su personalidad, que la historia sea memorable y que el título "
            f"incluya su nombre o su oficio."
        )
        voz = config.VOZ_NARRADORA if personaje["voz"] == "narradora" else config.VOZ_NARRADOR
    else:
        pedido = f"Escribí {desc}\nNarrador anónimo en primera persona."
        voz = random.choice([config.VOZ_NARRADOR, config.VOZ_NARRADORA])

    cliente = _cliente()
    for _ in range(intentos):
        r = cliente.chat.completions.create(
            model=config.GROQ_MODEL,
            temperature=1.0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SISTEMA.format(idioma=config.IDIOMA, palabras=palabras)},
                {"role": "user", "content": pedido + "\nHacela original; evitá los clichés más repetidos."},
            ],
        )
        try:
            d = json.loads(r.choices[0].message.content)
            titulo = d["titulo"].strip()
            historia = re.sub(r"\s+", " ", d["historia"]).strip()
        except (KeyError, json.JSONDecodeError, AttributeError):
            continue
        if len(historia.split()) < 90 or ya_usada(titulo):
            continue
        d.update(
            titulo=titulo,
            historia=historia,
            voz=voz,
            formato=clave,
            personaje=personaje["nombre"] if personaje else None,
        )
        registrar(titulo)
        return d
    raise RuntimeError("Groq no devolvió una historia válida")
