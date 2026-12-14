"""Guiones de matemática con Groq: hook bizarro, humor vulgar rioplatense, una escena animada por idea."""
import json
import random

from groq import Groq

from . import config
from .estado import ya_usada, registrar

TEMAS = [
    "integrales", "derivadas", "teorema de Pitágoras", "números primos", "0,999... es igual a 1", "por qué no se divide por cero",
    "interés compuesto", "la paradoja del cumpleaños", "el problema de Monty Hall", "logaritmos", "la sucesión de Fibonacci",
    "el número pi", "factoriales", "el infinito y sus tamaños", "regla de tres y porcentajes", "seno y coseno",
    "ecuaciones cuadráticas (Bhaskara)", "límites", "números complejos", "combinatoria", "la suma de Gauss del 1 al 100",
    "probabilidad y la falacia del jugador", "área y volumen de una esfera", "la ley de los grandes números", "la Torre de Hanoi",
    "fracciones", "potencias y raíces", "el número e", "vectores", "matrices", "estadística: media, mediana y moda",
    "funciones lineales", "el teorema del punto fijo", "paridad y números impares", "criterios de divisibilidad",
    "series geométricas", "ecuaciones con dos incógnitas", "la regla de los signos (menos por menos)", "conjuntos y diagramas de Venn",
    "el teorema de Bayes",
]
TIPOS = {"texto_grande", "ecuacion", "grafico", "numero", "figura", "lista"}
MOODS = {"feliz", "enojado", "loco", "asombrado"}

SISTEMA = """Sos el guionista de un canal de TikTok que enseña matemática con animaciones y humor guarango. Escribís en {idioma}.
OBJETIVO: que se aprenda de verdad el tema y que no se pueda dejar de mirar.
ESTILO: lenguaje vulgar y divertido (boludo, puta madre, mierda, carajo, hijo de puta como exclamación), burlas amistosas al espectador, comparaciones absurdas y cotidianas (plata, fútbol, fin de mes, el ex). PROHIBIDO: insultos discriminatorios, odio, sexo explícito, violencia real, autolesiones, personas reales.
HOOK (primera escena): una afirmación bizarra, impactante e imposible a primera vista que el video va a demostrar (ej: "1 más 2 más 3 hasta el infinito da menos un doceavo, y se usa en física"). Tiene que generar una pregunta abierta que recién se responde cerca del final.
ESTRUCTURA: 8 a 10 escenas, de 4 a 7 segundos cada una. 110 a 150 palabras de narración en total. Frases cortas, un chiste cada dos frases, un cambio visual en cada escena. Penúltima escena: la conclusión clara en una frase. Última: invitación a seguir/comentar con un gancho para el próximo tema.
MATEMÁTICA: tiene que ser 100% correcta. Verificá cada cuenta. Los números en la narración van escritos con letras (se leen en voz alta); en los visuales, con cifras.
VISUALES (uno por escena, en "visual"):
- {{"tipo":"texto_grande","texto":"máx 6 palabras"}}
- {{"tipo":"ecuacion","lineas":["2x + 3 = 11","2x = 8","x = 4"]}}  (2 a 4 líneas, máx 22 caracteres cada una, usá ² ³ √ π × ÷ ∫ Σ →; la última línea es el resultado)
- {{"tipo":"grafico","expr":"x**2","xmin":-3,"xmax":3,"area":false}}  (solo x, sin, cos, tan, exp, log, sqrt, abs, pi; "area":true rellena bajo la curva)
- {{"tipo":"numero","desde":0,"hasta":5050,"etiqueta":"texto corto"}}  (cuenta de desde hasta, enteros)
- {{"tipo":"figura","forma":"triangulo|circulo|cuadrado","etiquetas":["3","4","5"]}}  (triángulo rectángulo: [base, altura, hipotenusa])
- {{"tipo":"lista","items":["..",".."]}}  (máx 4 ítems de máx 24 caracteres)
Cada escena también lleva "mood": feliz, enojado, loco o asombrado (la cara del profe), y "narracion": lo que se dice mientras se ve.
Respondé SOLO un JSON válido: {{"titulo":"...","descripcion":"máx 100 caracteres, sin hashtags","hashtags":["4 sin #"],"escenas":[...]}}"""

VERIFICAR = """Sos un profesor de matemática estricto. Te paso un guion de video en JSON. Revisá que TODA la matemática sea correcta (cuentas, fórmulas, resultados, expresiones de gráficos) y que cada visual coincida con lo que dice la narración de su escena. Corregí lo que esté mal sin cambiar el tono vulgar ni el estilo y devolvé el JSON completo con el mismo formato. Si ya está bien, devolvelo igual. Solo JSON."""


def _cliente():
    if not config.GROQ_API_KEY:
        raise SystemExit("Falta GROQ_API_KEY en .env")
    return Groq(api_key=config.GROQ_API_KEY)


def _llamar(cliente, sistema, usuario, temp):
    r = cliente.chat.completions.create(
        model=config.GROQ_MODEL, temperature=temp, response_format={"type": "json_object"},
        messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}])
    return json.loads(r.choices[0].message.content)


def _normalizar(g):
    escenas = []
    for e in g["escenas"]:
        n = str(e["narracion"]).strip()
        vis = e.get("visual") if isinstance(e.get("visual"), dict) else {}
        if vis.get("tipo") not in TIPOS:
            vis = {"tipo": "texto_grande", "texto": " ".join(n.split()[:5])}
        escenas.append({"narracion": n, "visual": vis, "mood": e.get("mood") if e.get("mood") in MOODS else "feliz"})
    g["escenas"] = escenas
    g["voz"] = config.VOZ_NARRADOR
    g["hashtags"] = [str(h).lstrip("#") for h in g.get("hashtags", [])][:5]
    g["descripcion"] = str(g.get("descripcion", g["titulo"]))[:100]
    return g


def generar(intentos=4):
    cliente = _cliente()
    libres = [t for t in TEMAS if not ya_usada(t)] or TEMAS
    for _ in range(intentos):
        tema = random.choice(libres)
        try:
            g = _llamar(cliente, SISTEMA.format(idioma=config.IDIOMA),
                        f"Tema: {tema}. Hacelo original y que el hook sea tan bizarro que nadie pueda hacer scroll.", 1.0)
            g = _llamar(cliente, VERIFICAR, json.dumps(g, ensure_ascii=False), 0.0)  # segunda pasada: matemática correcta
            g["titulo"] = str(g.get("titulo", tema)).strip()
            if not 6 <= len(g["escenas"]) <= 12:
                continue
            g = _normalizar(g)
        except (KeyError, TypeError, json.JSONDecodeError):
            continue
        g["tema"] = tema
        registrar(tema)
        return g
    raise RuntimeError("Groq no devolvió un guion válido")
