"""Guiones de matemática con Groq. Cada tema es un CURSO de 3 a 5 videos (partes), uno por idea,
con humor argentino de situaciones cotidianas. Una segunda pasada revisa la matemática."""
import json
import os
import random
import re
import time

from groq import APIError, Groq

from . import config
from .estado import guardar, leer

TEMAS = [
    "derivadas: qué son de verdad (la pendiente y la velocidad), las reglas básicas y para qué sirven",
    "integrales: el área bajo la curva, de la suma de Riemann a la regla de Barrow",
    "límites: acercarse sin llegar, continuidad e indeterminaciones",
    "ecuaciones de primer grado: despejar la incógnita sin entrar en pánico",
    "ecuaciones cuadráticas: la fórmula resolvente, el discriminante y la parábola",
    "sistemas de ecuaciones: dos incógnitas, dos rectas que se cruzan",
    "funciones: lineal, cuadrática y exponencial, y cómo leer un gráfico",
    "trigonometría: seno, coseno y el círculo unitario",
    "logaritmos y exponenciales: por qué crecen tan rápido y para qué sirven los logaritmos",
    "matrices y álgebra lineal: vectores, transformaciones y determinantes",
    "probabilidad: casos favorables, independencia y el teorema de Bayes con tests médicos",
    "estadística: media, mediana, desvío estándar y la campana de Gauss",
    "números complejos: la raíz de menos uno y para qué sirve",
    "regla de la cadena, del producto y del cociente: derivar funciones complicadas",
    "integrales por sustitución y por partes",
    "polinomios: raíces, factoreo y Ruffini",
    "inecuaciones y valor absoluto",
    "series y sucesiones: progresiones y series geométricas",
    "optimización con derivadas: máximos y mínimos en problemas reales",
    "ecuaciones diferenciales básicas: cómo se enfría el café y crece una población",
]
VOCES = ["es-UY-MateoNeural", "es-AR-ElenaNeural", "es-UY-ValentinaNeural", "es-MX-JorgeNeural",
         "es-CL-LorenzoNeural", "es-ES-AlvaroNeural", "es-CO-GonzaloNeural", "es-VE-SebastianNeural", "es-US-AlonsoNeural"]
TIPOS = {"texto_grande", "ecuacion", "grafico", "numero", "figura", "lista", "barras", "personas", "simulacion", "recta", "flujo", "circulos", "reddit", "tangente", "riemann"}
ILUSTRADOS = {"tangente", "riemann", "barras", "personas", "simulacion", "recta", "flujo", "circulos", "grafico", "figura", "numero"}
MOODS = {"feliz", "enojado", "loco", "asombrado"}


# Formas de enganchar en los primeros segundos. Cada video usa una distinta; el código elige al azar.
FORMATOS = {
    "reddit_joda": (4, "FORMATO: HISTORIA ZARPADA Y GIRO. Escenas 1 a 3: una historia estilo foro de internet contada en primera persona, ultrazarpada, absurda y delirante, que NO tiene nada que ver con matemática (ni con números ni con cuentas: es un drama de vecinos, familia, bodas, jefes, mascotas, ex, consorcio...), al estilo 'el cachondo de mi hijo hizo tal cosa' (escandaloso y absurdo, no cruel), SIN sexo, violencia real ni discriminación. La escena 1 es el visual 'reddit' con el título de la publicación (máx 110 caracteres, es el hook). Las escenas 2 y 3 continúan la historia: cada una es UNA ORACIÓN COMPLETA de 10 a 14 palabras de narración, con escalada (situación, giro absurdo, desenlace delirante), contada por alguien indignado y con detalles específicos y ridículos; visual 'texto_grande' de máx 4 palabras con lo más bizarro de esa oración. Escena 4: la narración es exactamente 'Era joda. Vamos a estudiar un poquito.' con visual texto_grande 'ERA JODA' y reaccion 'JAJA'. Desde ahí empieza la clase del tema, que es seria en el contenido y bizarra en el tono; la historia queda atrás (se puede hacer un chiste de vuelta a ella al final)."),
    "pregunta_imposible": (0, "FORMATO: PREGUNTA IMPOSIBLE. Abrí con una pregunta que parece absurda o con trampa y cuya respuesta real es contraintuitiva; dejala sin responder hasta después de la mitad."),
    "te_mintieron": (0, "FORMATO: TE MINTIERON. Abrí diciendo, con total seriedad, que algo que todos creen sobre este tema es mentira, y demostralo con números durante el video."),
    "apuesta": (0, "FORMATO: LA APUESTA. Abrí desafiando al espectador: 'te apuesto que no podés/sabés X'. Dejalo pensar un segundo y después demostrá que perdió, con una cuenta que se vea en pantalla."),
    "pov": (0, "FORMATO: POV. Abrí con 'POV:' y una situación cotidiana absurda en la que esta matemática te salva o te arruina la vida; la historia sigue y se resuelve explicando la idea."),
    "magia": (0, "FORMATO: TRUCO DE MAGIA. Abrí con 'pensá un número, no me lo digas' y un truco matemático que lo adivina; recién en la segunda mitad revelás por qué funciona (ahí está la clase)."),
    "noticia": (0, "FORMATO: NOTICIA URGENTE. Abrí como un noticiero dramático: 'URGENTE: científicos confirman que...' con un hecho matemático real que suena a locura; después explicás cómo se sabe."),
    "polemica": (0, "FORMATO: TOMA POLÉMICA. Abrí con una afirmación matemática verdadera que suena a herejía y que va a generar peleas en los comentarios; la defendés con pruebas. Cerrá pidiendo que elijan bando."),
    "confesion": (0, "FORMATO: CONFESIÓN. Abrí con 'confieso que...' algo ridículo y personal relacionado con este tema, y de ahí pasás a la clase como si te estuvieras justificando."),
}
PESOS = {"reddit_joda": 4, "pregunta_imposible": 2, "te_mintieron": 2, "apuesta": 2, "pov": 2, "magia": 1, "noticia": 2, "polemica": 2, "confesion": 1}

PLAN = """Sos docente de matemática de secundaria y de universidad (primeros años) y armás cursos cortos para TikTok pensados para estudiantes que rinden estos temas. Dividí el tema en 3 a 5 partes (cada parte es un video de un minuto) para que un alumno aprenda de verdad, de lo más básico a lo aplicado. Cada parte enseña UNA sola idea y se apoya en la anterior. Escribí en {idioma}.
Respondé SOLO JSON: {{"partes":[{{"titulo":"título corto y llamativo","idea":"qué se aprende en esta parte, en una frase"}}]}}"""

SISTEMA = """Sos el guionista de un canal de TikTok argentino que enseña matemática con animaciones, humor bizarro y lenguaje de barrio. Escribís en {idioma}, como habla la gente en la calle.
{formato}
OBJETIVO: que se aprenda de verdad la idea de esta parte y que sea IMPOSIBLE de skipear.
HOOK (primera escena, lo más importante): una primera frase de máximo 14 palabras, bizarra, impactante y casi ilegal de tan absurda, que prometa algo que se cumple al final. Ejemplos del nivel que busco: 'Si doblás un papel cuarenta y dos veces, llegás a la Luna.' / 'Existe un número tan grande que no entra en el universo, ni escrito con átomos.' / 'Hay una trampa matemática por la que el casino siempre te gana, aunque juegues bien.' La frase tiene que dar curiosidad inmediata y un poco de miedo. En partes 2 en adelante: mismo nivel de hook, con una referencia de media línea a lo anterior.
HUMOR: bizarro y absurdo de verdad, que dé risa de verdad. NADA de humor 'argentino' forzado ni referencias de postal: prohibido el mate, el asado, el colectivo, el dólar, la Scaloneta, la suegra, el WhatsApp de la familia, el kiosco, y cualquier lista de tópicos locales. La gracia sale de la lógica: agarrar una idea matemática y llevarla a una consecuencia delirante contada con cara seria (deadpan); comparaciones surrealistas y muy específicas; escalada (cada frase más desquiciada que la anterior); un giro inesperado en las últimas palabras de la frase; datos reales que suenan inventados; el profe que se queda sin palabras ante lo absurdo del universo; narrador que habla con total seriedad de cosas ridículas. Los chistes son de ingenio, no de rellenar con muletillas. Hablá natural en español rioplatense, sin forzarlo ni exagerar el acento.
LENGUAJE: callejero y sin filtro, pero con criterio: entre dos y cuatro groserías por video (pelotudo, la puta madre, mierda, carajo, qué hijo de puta), solo cuando suman como remate o sorpresa. Burlas amistosas al espectador de vez en cuando. PROHIBIDO: insultos discriminatorios (raza, género, orientación, discapacidad, nacionalidad), odio, sexo explícito, violencia real, autolesiones, personas reales por su nombre. Los datos tienen que ser verdaderos: no inventes cifras ni hechos.
ORDEN OBLIGATORIO DE LAS ESCENAS: hook, clase (analogía, regla, ejemplo con números, error común), y SOLO AL FINAL, en las dos últimas escenas, el desafío para comentar y el gancho/compartir. Nunca pongas el desafío en el medio.
CÓMO ENSEÑAR: una analogía cotidiana primero, después la regla, después UN ejemplo hecho paso a paso con números chicos (visual 'ecuacion' con los pasos), después el error más común, y al final un mini desafío para comentar. Si no es la última parte, cerrá con un gancho hacia la siguiente. Si es la última, resumí todo el curso en una frase.
ENGANCHE (sin pasarte, sin mentir): en los primeros tres segundos tiene que haber hook hablado y texto grande en pantalla. Dejá un bucle abierto (una pregunta o promesa) que se cierra recién en la última escena. La última escena propone UN desafío concreto para comentar (una cuenta chica cuya respuesta se pueda escribir) y su última frase tiene que poder engancharse con la primera del video, para que dé ganas de volver a mirarlo. Nada de pedir likes ni seguir más de una vez, y nada que el video no cumpla: lo que promete el hook se resuelve de verdad.
LIKES Y COMENTARIOS (lo que hace que el video viva): (1) una frase corta, filosa y muy citable, que den ganas de repetir o capturar, en el medio del video; (2) algo con lo que el espectador se identifique ('todos hicimos esto'); (3) UN solo gancho para comentar al final, binario o con número, para que contestar sea facilísimo ('¿A o B? Comentá la letra', 'Escribí el resultado, el primero que acierta gana mi respeto'); (4) una línea para compartir ('mandáselo al que dice que no sirve para nada'). Sin mendigar likes y sin trampas: nada de decir 'seguime o no te lo cuento'.
RITMO: nunca estático. 11 a 14 escenas de 2 a 4 segundos cada una (máximo 14 palabras de narración por escena); 120 a 160 palabras de narración en total, el video dura menos de un minuto. Frases cortas y cortantes. Cambio visual en cada escena. Alterná los tipos de visual y no repitas el mismo dos veces seguidas. IMPORTANTE: los visuales tienen que MOSTRAR el tema (barras que crecen, personitas, dados simulados, rectas, flujos, círculos), no solo repetir texto: usá 'texto_grande' como máximo 3 veces en todo el video, el resto tienen que ser ilustraciones del concepto que se está diciendo en esa escena. Poné 'reaccion' (sticker gritón de 1 a 2 palabras como BOOM, ¿QUÉ?, NOOO, PA!, CARAJO) en una de cada dos escenas, en las que caiga el remate del chiste.
NARRACIÓN: es texto para leer en voz alta. SIN símbolos matemáticos, sin ^, sin llaves, sin signos igual; escribí 'x al cuadrado', 'dos más tres', 'raíz de nueve'. Los números van con letras (en los visuales, en cambio, con cifras). Sin emojis ni hashtags.
QUÉ VISUAL USAR: el visual de cada escena tiene que ser lo que se está explicando, en lenguaje de imagen. Derivadas → 'tangente' y 'grafico'. Integrales → 'riemann' y 'grafico'. Funciones, ecuaciones y parábolas → 'grafico'. Sistemas de ecuaciones → 'grafico' (dos rectas, una escena por recta). Ecuaciones de despeje → 'ecuacion' paso a paso. Probabilidad → 'simulacion' y 'personas'. Estadística → 'barras' y 'recta'. Trigonometría → 'figura' (círculo/triángulo) y 'grafico' con sin/cos. Comparaciones de tamaño → 'circulos'. Procesos → 'flujo'. Que alguien que no sabe nada entienda mirando solo las imágenes.
MATEMÁTICA: 100% correcta. Verificá cada cuenta.
VISUALES (uno por escena, en "visual"):
- {{"tipo":"texto_grande","texto":"máx 6 palabras"}}
- {{"tipo":"ecuacion","lineas":["2x + 3 = 11","2x = 8","x = 4"]}}  (2 a 4 líneas de máx 22 caracteres, pasos de un ejemplo; usá ² ³ √ π × ÷ ∫ Σ →; la última es el resultado)
- {{"tipo":"grafico","expr":"x**2","xmin":-3,"xmax":3,"area":false}}  (solo x, sin, cos, tan, exp, log, sqrt, abs, pi; "area":true rellena bajo la curva)
- {{"tipo":"numero","desde":0,"hasta":5050,"etiqueta":"texto corto"}}  (cuenta de desde hasta, enteros)
- {{"tipo":"figura","forma":"triangulo|circulo|cuadrado","etiquetas":["3","4","5"]}}  (triángulo rectángulo: [base, altura, hipotenusa])
- {{"tipo":"lista","items":["..",".."]}}  (máx 4 ítems de máx 24 caracteres)
- {{"tipo":"barras","items":[{{"nombre":"Vos","valor":300}},{{"nombre":"El del yate","valor":3000000}}],"linea":{{"nombre":"Promedio","valor":300000}}}}  (2 a 5 barras que crecen, máx 18 caracteres de nombre; "linea" opcional: marca un valor, ej. el promedio; ideal para estadística y comparaciones)
- {{"tipo":"personas","total":10,"marcadas":9,"etiqueta":"no tienen ni un peso"}}  (hasta 100 personitas, algunas se marcan en rosa: probabilidades, proporciones, porcentajes)
- {{"tipo":"simulacion","que":"dado"}}  (o "moneda": se tiran cientos de veces y el histograma se va llenando; ideal para probabilidad y ley de los grandes números)
- {{"tipo":"recta","min":0,"max":100,"puntos":[{{"nombre":"mediana","x":20}},{{"nombre":"promedio","x":62}}]}}  (recta numérica con 2 a 4 puntos que caen: ubicar números, infinito, intervalos)
- {{"tipo":"flujo","pasos":["Elegí dos primos","Multiplicalos","Publicá el resultado"]}}  (2 a 4 pasos de máx 18 caracteres conectados por flechas: procesos y algoritmos)
- {{"tipo":"circulos","items":[{{"nombre":"Vos","valor":1}},{{"nombre":"Universo","valor":900}}]}}  (2 o 3 círculos con área proporcional al valor: escalas, números gigantes, comparaciones)
- {{"tipo":"tangente","expr":"x**2","xmin":-3,"xmax":3}}  (la curva con un punto que la recorre y su recta tangente con la PENDIENTE en vivo: obligatorio para explicar derivadas, velocidad instantánea, máximos y mínimos)
- {{"tipo":"riemann","expr":"x**2","xmin":0,"xmax":3,"a":0,"b":3}}  (el área bajo la curva entre a y b se llena de rectángulos cada vez más finos y muestra el área aproximada: obligatorio para explicar integrales)
- {{"tipo":"reddit","sub":"r/HistoriasZarpadas","titulo":"título de la publicación"}}  (tarjeta de publicación de foro; solo para el formato de historia)
Cada escena lleva "mood": feliz, enojado, loco o asombrado (la cara del profe), "narracion", y opcionalmente "reaccion".
Respondé SOLO JSON: {{"titulo":"título del video","descripcion":"descripción para TikTok, máx 80 caracteres: una pregunta o un dato incompleto que dé curiosidad, sin hashtags","resumen":"qué se enseñó, una frase","hashtags":["5 sin #, incluí matematica y argentina"],"escenas":[...]}}"""

EJEMPLO = open(__file__.replace("guion_mate.py", "ejemplo_guion.json.txt"), encoding="utf-8").read()

VERIFICAR = """Sos un profesor de matemática estricto. Te paso un guion de video en JSON. Revisá que TODA la matemática sea correcta (cuentas, fórmulas, resultados, expresiones de gráficos), que cada visual coincida con lo que dice la narración de su escena (si un visual no ilustra lo que se dice, reemplazalo por otro que sí, de los tipos disponibles, y dejá 'texto_grande' como máximo 3 veces) y que la narración no tenga símbolos matemáticos (deben estar escritos con palabras). Corregí lo que esté mal sin perder el humor ni el estilo y devolvé el JSON completo con el mismo formato. Solo JSON."""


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
            args = dict(model=config.GROQ_MODEL, temperature=temp, max_completion_tokens=7000,
                        extra_body={"reasoning_effort": esfuerzo},
                        messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}])
            if n % 2 == 0:
                args["response_format"] = {"type": "json_object"}
            r = cliente.chat.completions.create(**args)
            return _extraer(r.choices[0].message.content)
        except (APIError, ValueError, json.JSONDecodeError) as e:
            ultimo = e
            time.sleep(12 + n * 12 if "429" in str(e) else 2 + n * 2)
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


def _valido(v):
    """Los visuales nuevos traen datos: si faltan o están mal, se descartan y esa escena cae a texto."""
    t = v.get("tipo")
    items = v.get("items") if isinstance(v.get("items"), list) else []
    try:
        if t in ("barras", "circulos"):
            return len(items) >= 2 and all(isinstance(a, dict) and float(str(a.get("valor")).replace(",", ".")) >= 0 for a in items)
        if t == "personas":
            return 2 <= float(v.get("total")) <= 100 and 0 <= float(v.get("marcadas")) <= float(v.get("total"))
        if t == "simulacion":
            return v.get("que") in ("dado", "moneda")
        if t == "recta":
            pts = v.get("puntos") if isinstance(v.get("puntos"), list) else []
            return float(v.get("max")) > float(v.get("min")) and len(pts) >= 1 and all(isinstance(a, dict) and float(a.get("x")) == float(a.get("x")) for a in pts)
        if t in ("tangente", "riemann"):
            return isinstance(v.get("expr"), str) and 0 < len(v["expr"]) <= 40 and float(v.get("xmax", 1)) > float(v.get("xmin", 0))
        if t == "flujo":
            return isinstance(v.get("pasos"), list) and len(v["pasos"]) >= 2
        if t == "reddit":
            return bool(str(v.get("titulo", "")).strip())
    except (TypeError, ValueError):
        return False
    return True


def _normalizar(g):
    escenas = []
    for e in g["escenas"]:
        n = re.sub(r"\s+", " ", _texto(e["narracion"]))
        vis = e.get("visual") if isinstance(e.get("visual"), dict) else {k: v for k, v in e.items() if k not in ("narracion", "mood", "reaccion", "visual")}
        if vis.get("tipo") not in TIPOS or not _valido(vis):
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
    fmt = os.getenv("FORMATO") or random.choices(list(PESOS), weights=list(PESOS.values()))[0]
    _, regla = FORMATOS[fmt]
    for _ in range(3):
        try:
            g = _llamar(cliente, SISTEMA.format(idioma=config.IDIOMA, formato=regla) + EJEMPLO, json.dumps(contexto, ensure_ascii=False), 1.0, esfuerzo="medium")
            g = _llamar(cliente, VERIFICAR, json.dumps(g, ensure_ascii=False), 0.0)
            if not 7 <= len(g["escenas"]) <= 24:
                continue
            solo_texto = sum(1 for e in g["escenas"] if isinstance(e.get("visual"), dict) and e["visual"].get("tipo") == "texto_grande")
            if solo_texto > 4:  # tienen que ser ilustraciones del tema, no puro texto
                continue
            palabras = sum(len(_texto(e.get("narracion")).split()) for e in g["escenas"])
            if not 95 <= palabras <= 200:  # ni un video vacío ni uno que se pase del minuto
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
    g["formato"] = fmt
    from .render import clips_de_fondo
    g["fondo"] = "clip" if clips_de_fondo() else ("parkour" if fmt == "reddit_joda" or random.random() < 0.35 else "formulas")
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
