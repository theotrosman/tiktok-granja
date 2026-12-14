"""Guiones de matemática con Groq. Cada tema es un CURSO de 3 a 5 videos (partes), uno por idea,
con humor argentino de situaciones cotidianas. Una segunda pasada revisa la matemática."""
import json
import random
import re
import time

from groq import APIError, Groq

from . import config
from .estado import guardar, leer

TEMAS = [
    "probabilidad: por qué es imposible ganarle al casino y qué pasa con Monty Hall",
    "la paradoja del cumpleaños y por qué las coincidencias no son magia",
    "números gigantes: de un millón a un googol y por qué el universo no alcanza para escribirlos",
    "el infinito: hay infinitos más grandes que otros (el hotel de Hilbert)",
    "doblar un papel: crecimiento exponencial y por qué llegás a la Luna",
    "interés compuesto: cómo funcionan las estafas piramidales y las deudas que explotan",
    "la sucesión de Fibonacci y los patrones que la naturaleza repite sin que nadie se lo pida",
    "el número pi y por qué nadie logró llegar al final",
    "teoría de juegos: el dilema del prisionero y por qué traicionar a veces conviene",
    "las paradojas de Zenón: por qué Aquiles no alcanza a la tortuga y cómo lo resuelven los límites",
    "criptografía: cómo los números primos protegen tu contraseña",
    "estadística: cómo te mienten con los gráficos y los promedios",
    "geometría: por qué las pizzas son redondas y las cajas cuadradas",
    "el teorema de Bayes: por qué un test positivo no significa que estés enfermo",
    "combinatoria: cuántas formas hay de mezclar un mazo de cartas (nunca repetiste una)",
    "logaritmos: cómo medimos terremotos y por qué el sonido se mide raro",
    "derivadas: la matemática de lo que cambia (y por qué el freno de tu auto la usa)",
    "integrales: sumar infinitas cosas chiquitas, de áreas raras a la nafta que gastás",
    "matrices: cómo una imagen o un videojuego son tablas de números",
    "números complejos: el número que no existe pero hace funcionar tu celular",
    "el teorema de Pitágoras y las mil formas de demostrarlo",
    "números primos: por qué los matemáticos están obsesionados con ellos",
    "el problema del viajante: por qué repartir paquetes eficiente es un infierno matemático",
    "fractales: figuras infinitas y por qué la costa de un país no tiene largo fijo",
]
VOCES = ["es-UY-MateoNeural", "es-AR-ElenaNeural", "es-UY-ValentinaNeural", "es-MX-JorgeNeural",
         "es-CL-LorenzoNeural", "es-ES-AlvaroNeural", "es-CO-GonzaloNeural", "es-VE-SebastianNeural", "es-US-AlonsoNeural"]
TIPOS = {"texto_grande", "ecuacion", "grafico", "numero", "figura", "lista"}
MOODS = {"feliz", "enojado", "loco", "asombrado"}

PLAN = """Sos docente de matemática y armás cursos cortos para TikTok. Dividí el tema en 3 a 5 partes (cada parte es un video de un minuto) para que un alumno aprenda de verdad, de lo más básico a lo aplicado. Cada parte enseña UNA sola idea y se apoya en la anterior. Escribí en {idioma}.
Respondé SOLO JSON: {{"partes":[{{"titulo":"título corto y llamativo","idea":"qué se aprende en esta parte, en una frase"}}]}}"""

SISTEMA = """Sos el guionista de un canal de TikTok argentino que enseña matemática con animaciones, humor bizarro y lenguaje de barrio. Escribís en {idioma}, como habla la gente en la calle.
OBJETIVO: que se aprenda de verdad la idea de esta parte y que sea IMPOSIBLE de skipear.
HOOK (primera escena, lo más importante): una primera frase de máximo 14 palabras, bizarra, impactante y casi ilegal de tan absurda, que prometa algo que se cumple al final. Ejemplos del nivel que busco: 'Si doblás un papel cuarenta y dos veces, llegás a la Luna.' / 'Existe un número tan grande que no entra en el universo, ni escrito con átomos.' / 'Hay una trampa matemática por la que el casino siempre te gana, aunque juegues bien.' La frase tiene que dar curiosidad inmediata y un poco de miedo. En partes 2 en adelante: mismo nivel de hook, con una referencia de media línea a lo anterior.
HUMOR: bizarro y absurdo de verdad, que dé risa de verdad. NADA de humor 'argentino' forzado ni referencias de postal: prohibido el mate, el asado, el colectivo, el dólar, la Scaloneta, la suegra, el WhatsApp de la familia, el kiosco, y cualquier lista de tópicos locales. La gracia sale de la lógica: agarrar una idea matemática y llevarla a una consecuencia delirante contada con cara seria (deadpan); comparaciones surrealistas y muy específicas; escalada (cada frase más desquiciada que la anterior); un giro inesperado en las últimas palabras de la frase; datos reales que suenan inventados; el profe que se queda sin palabras ante lo absurdo del universo; narrador que habla con total seriedad de cosas ridículas. Los chistes son de ingenio, no de rellenar con muletillas. Hablá natural en español rioplatense, sin forzarlo ni exagerar el acento.
LENGUAJE: callejero y sin filtro, pero con criterio: entre dos y cuatro groserías por video (pelotudo, la puta madre, mierda, carajo, qué hijo de puta), solo cuando suman como remate o sorpresa. Burlas amistosas al espectador de vez en cuando. PROHIBIDO: insultos discriminatorios (raza, género, orientación, discapacidad, nacionalidad), odio, sexo explícito, violencia real, autolesiones, personas reales por su nombre. Los datos tienen que ser verdaderos: no inventes cifras ni hechos.
CÓMO ENSEÑAR: una analogía cotidiana primero, después la regla, después UN ejemplo hecho paso a paso con números chicos (visual 'ecuacion' con los pasos), después el error más común, y al final un mini desafío para comentar. Si no es la última parte, cerrá con un gancho hacia la siguiente. Si es la última, resumí todo el curso en una frase.
ENGANCHE (sin pasarte, sin mentir): en los primeros tres segundos tiene que haber hook hablado y texto grande en pantalla. Dejá un bucle abierto (una pregunta o promesa) que se cierra recién en la última escena. La última escena propone UN desafío concreto para comentar (una cuenta chica cuya respuesta se pueda escribir) y su última frase tiene que poder engancharse con la primera del video, para que dé ganas de volver a mirarlo. Nada de pedir likes ni seguir más de una vez, y nada que el video no cumpla: lo que promete el hook se resuelve de verdad.
RITMO: nunca estático. 11 a 14 escenas de 2 a 4 segundos cada una (máximo 14 palabras de narración por escena); 120 a 160 palabras de narración en total, el video dura menos de un minuto. Frases cortas y cortantes. Cambio visual en cada escena. Alterná los tipos de visual y no repitas el mismo dos veces seguidas. Poné 'reaccion' (sticker gritón de 1 a 2 palabras como BOOM, ¿QUÉ?, NOOO, PA!, CARAJO) en una de cada dos escenas, en las que caiga el remate del chiste.
NARRACIÓN: es texto para leer en voz alta. SIN símbolos matemáticos, sin ^, sin llaves, sin signos igual; escribí 'x al cuadrado', 'dos más tres', 'raíz de nueve'. Los números van con letras (en los visuales, en cambio, con cifras). Sin emojis ni hashtags.
MATEMÁTICA: 100% correcta. Verificá cada cuenta.
VISUALES (uno por escena, en "visual"):
- {{"tipo":"texto_grande","texto":"máx 6 palabras"}}
- {{"tipo":"ecuacion","lineas":["2x + 3 = 11","2x = 8","x = 4"]}}  (2 a 4 líneas de máx 22 caracteres, pasos de un ejemplo; usá ² ³ √ π × ÷ ∫ Σ →; la última es el resultado)
- {{"tipo":"grafico","expr":"x**2","xmin":-3,"xmax":3,"area":false}}  (solo x, sin, cos, tan, exp, log, sqrt, abs, pi; "area":true rellena bajo la curva)
- {{"tipo":"numero","desde":0,"hasta":5050,"etiqueta":"texto corto"}}  (cuenta de desde hasta, enteros)
- {{"tipo":"figura","forma":"triangulo|circulo|cuadrado","etiquetas":["3","4","5"]}}  (triángulo rectángulo: [base, altura, hipotenusa])
- {{"tipo":"lista","items":["..",".."]}}  (máx 4 ítems de máx 24 caracteres)
Cada escena lleva "mood": feliz, enojado, loco o asombrado (la cara del profe), "narracion", y opcionalmente "reaccion".
Respondé SOLO JSON: {{"titulo":"título del video","descripcion":"descripción para TikTok, máx 80 caracteres: una pregunta o un dato incompleto que dé curiosidad, sin hashtags","resumen":"qué se enseñó, una frase","hashtags":["5 sin #, incluí matematica y argentina"],"escenas":[...]}}"""

EJEMPLO = open(__file__.replace("guion_mate.py", "ejemplo_guion.json.txt"), encoding="utf-8").read()

VERIFICAR = """Sos un profesor de matemática estricto. Te paso un guion de video en JSON. Revisá que TODA la matemática sea correcta (cuentas, fórmulas, resultados, expresiones de gráficos), que cada visual coincida con lo que dice la narración de su escena y que la narración no tenga símbolos matemáticos (deben estar escritos con palabras). Corregí lo que esté mal sin perder el humor ni el estilo y devolvé el JSON completo con el mismo formato. Solo JSON."""


def _cliente():
    if not config.GROQ_API_KEY:
        raise SystemExit("Falta GROQ_API_KEY en .env")
    return Groq(api_key=config.GROQ_API_KEY)


def _extraer(texto):
    m = re.search(r"\{.*\}", texto or "", re.S)
    if not m:
        raise ValueError("sin JSON")
    return json.loads(m.group(0))


def _llamar(cliente, sistema, usuario, temp, intentos=4, esfuerzo="low"):
    """Groq a veces devuelve vacío o rompe el modo JSON: se reintenta, y se cae a texto libre si hace falta."""
    ultimo = None
    for n in range(intentos):
        try:
            args = dict(model=config.GROQ_MODEL, temperature=temp, max_completion_tokens=12000,
                        extra_body={"reasoning_effort": esfuerzo},
                        messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}])
            if n % 2 == 0:
                args["response_format"] = {"type": "json_object"}
            r = cliente.chat.completions.create(**args)
            return _extraer(r.choices[0].message.content)
        except (APIError, ValueError, json.JSONDecodeError) as e:
            ultimo = e
            time.sleep(2 + n * 2)
    raise RuntimeError(f"Groq falló: {ultimo}")


def _texto(x):
    if isinstance(x, dict):
        x = next((v for v in x.values() if isinstance(v, str)), "")
    x = str(x or "").strip()
    return "" if x.lower() in ("none", "null", "ninguna", "n/a") else x


def _trozos(n, maximo=15):
    """Parte una narración larga en frases cortas para que las escenas duren 2 a 4 segundos."""
    frases = [f for f in re.split(r"(?<=[.!?])\s+", n) if f]
    out = []
    for f in frases:
        pal = f.split()
        while len(pal) > maximo:  # frase larga: cortar en la coma más cercana a la mitad, o en el medio
            medio = len(pal) // 2
            cortes = [i + 1 for i, w in enumerate(pal[:-3]) if w.endswith(",") and 4 <= i + 1 <= len(pal) - 4]
            c = min(cortes, key=lambda i: abs(i - medio)) if cortes else medio
            out.append(" ".join(pal[:c]))
            pal = pal[c:]
        if out and len(" ".join(pal).split()) < 4 and len(out[-1].split()) + len(pal) <= maximo + 3:
            out[-1] += " " + " ".join(pal)
        else:
            out.append(" ".join(pal))
    return out or [n]


def _normalizar(g):
    escenas = []
    for e in g["escenas"]:
        n = re.sub(r"\s+", " ", _texto(e["narracion"]))
        vis = e.get("visual") if isinstance(e.get("visual"), dict) else {k: v for k, v in e.items() if k not in ("narracion", "mood", "reaccion", "visual")}
        if vis.get("tipo") not in TIPOS:
            vis = {"tipo": "texto_grande", "texto": " ".join(n.split()[:5])}
        mood = e.get("mood") if e.get("mood") in MOODS else "feliz"
        for j, trozo in enumerate(_trozos(n)):
            if j == 0:
                escenas.append({"narracion": trozo, "visual": vis, "mood": mood, "reaccion": _texto(e.get("reaccion"))[:14].upper() or None})
            else:  # escena extra: las últimas palabras en grande, como remate
                clave = re.sub(r"[^\w¿?¡! ]", "", " ".join(trozo.split()[-4:]))
                escenas.append({"narracion": trozo, "visual": {"tipo": "texto_grande", "texto": clave}, "mood": mood, "reaccion": None})
    g["escenas"] = escenas
    g["hashtags"] = [str(h).lstrip("#") for h in g.get("hashtags", [])][:5]
    return g


def generar():
    cliente = _cliente()
    est = leer("series.json", {"actual": None, "usados": []})
    act = est.get("actual")
    if not act or act["hechas"] >= len(act["partes"]):
        libres = [t for t in TEMAS if t not in est["usados"]] or TEMAS
        tema = random.choice(libres)
        plan = _llamar(cliente, PLAN.format(idioma=config.IDIOMA), f"Tema: {tema}", 0.7)["partes"][:5]
        voz, tono, vel = random.choice(VOCES), random.choice(["-6Hz", "-3Hz", "+0Hz", "+3Hz", "+6Hz"]), random.choice(["+6%", "+10%", "+14%"])
        act = {"tema": tema, "partes": plan, "hechas": 0, "resumenes": [], "voz": voz, "tono": tono, "velocidad": vel}
    k, n = act["hechas"], len(act["partes"])
    contexto = {"tema": act["tema"], "plan_del_curso": act["partes"], "esta_es_la_parte": k + 1, "de": n,
                "partes_anteriores": act["resumenes"], "es_la_ultima": k + 1 == n}
    for _ in range(3):
        try:
            g = _llamar(cliente, SISTEMA.format(idioma=config.IDIOMA) + EJEMPLO, json.dumps(contexto, ensure_ascii=False), 1.0, esfuerzo="medium")
            g = _llamar(cliente, VERIFICAR, json.dumps(g, ensure_ascii=False), 0.0)
            if not 7 <= len(g["escenas"]) <= 24:
                continue
            g = _normalizar(g)
            break
        except (KeyError, TypeError, RuntimeError):
            continue
    else:
        raise RuntimeError("Groq no devolvió un guion válido")
    titulo = str(g.get("titulo", act["partes"][k]["titulo"])).strip()
    g["titulo"] = titulo
    g["parte"] = (k + 1, n)
    g["voz"], g["tono"], g["velocidad"] = act.get("voz", config.VOZ_NARRADOR), act.get("tono", "+0Hz"), act.get("velocidad", "+10%")
    g["tema"] = act["tema"]
    gancho = _texto(g.get("descripcion")) or titulo
    g["descripcion"] = f"Parte {k + 1}/{n} · {gancho}"[:100]
    fijos = ["matematica", "aprendeentiktok"]
    g["hashtags"] = ([h for h in g.get("hashtags", []) if h.lower() not in fijos][:3] + fijos)[:5]
    guardar("ultimo_guion.json", g)
    act["hechas"] = k + 1
    act["resumenes"].append(str(g.get("resumen", act["partes"][k]["idea"])))
    if act["hechas"] >= n:
        est["usados"].append(act["tema"])
    est["actual"] = act
    guardar("series.json", est)
    return g
