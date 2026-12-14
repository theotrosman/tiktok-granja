"""Guiones de matemática con Groq. Cada tema es un CURSO de 3 a 5 videos (partes), uno por idea,
con humor argentino de situaciones cotidianas. Una segunda pasada revisa la matemática."""
import json
import os
import random
import re
import time

from groq import APIError, Groq

from . import config
from . import cerebro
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
    # más facu
    "regla de L'Hôpital: cero sobre cero e infinito sobre infinito",
    "definición épsilon-delta de límite: qué significa 'acercarse' de verdad",
    "teorema de Bolzano y del valor intermedio: por qué una ecuación tiene raíz sin resolverla",
    "teorema del valor medio de Lagrange: el radar que te multa sin verte pasar",
    "integrales impropias: áreas infinitas que dan un número (la trompeta de Gabriel)",
    "series infinitas: la serie armónica diverge y la geométrica converge",
    "autovalores y autovectores: las direcciones que una matriz no gira",
    "determinantes: cuánto estira el área una transformación lineal",
    "derivadas parciales y gradiente: hacia dónde sube más rápido una montaña",
    "multiplicadores de Lagrange: optimizar con una restricción",
    "integrales dobles: volumen bajo una superficie",
    "esperanza matemática y varianza: por qué el casino siempre gana",
    "distribución normal y teorema central del límite",
    "cadenas de Markov: predecir el clima con una matriz",
    "aritmética modular y RSA: cómo se encriptan los mensajes",
    "inducción matemática: el efecto dominó de las demostraciones",
    "conjuntos infinitos de Cantor: hay infinitos más grandes que otros",
    "series de Fourier: cualquier sonido es una suma de senos",
    "transformada de Laplace: convertir ecuaciones diferenciales en álgebra",
    "grafos: el problema de los puentes de Königsberg y el camino más corto",
]

# mezcla: de cada tres videos, dos de facu y uno de secundario (el de secundario también trae gente)
_SECUNDARIO = ("ecuaciones de primer grado", "ecuaciones cuadráticas", "sistemas de ecuaciones", "funciones:", "función lineal",
               "trigonometría", "logaritmos", "exponenciales", "estadística", "polinomios", "inecuaciones", "pitágoras",
               "probabilidad", "porcentajes", "cuadráticas", "fracciones", "regla de tres", "notación científica",
               "interés compuesto", "círculo", "combinatoria")


def nivel(tema):
    t = str(tema or "").strip().lower()
    if t == "ecuaciones" or any(t.startswith(s) for s in _SECUNDARIO):
        return "secundario"
    return "facu"


def nivel_que_toca():
    """'secundario' una de cada tres veces; el resto, facu."""
    return "secundario" if random.random() < 1 / 3 else "facu"
# voces del narrador (las del elenco quedan reservadas para los personajes: ver voz.ELENCO)
VOCES = ["es-AR-TomasNeural", "es-UY-MateoNeural", "es-AR-ElenaNeural", "es-UY-ValentinaNeural", "es-CO-GonzaloNeural", "es-US-AlonsoNeural"]
TIPOS = {"texto_grande", "ecuacion", "grafico", "numero", "figura", "lista", "barras", "personas", "simulacion", "recta", "flujo", "circulos", "reddit", "tangente", "riemann", "aldea", "cuenta", "pueblo3d", "mnemo", "ronda", "tabla_di", "sarrus", "escalera", "boton", "versus"}
ILUSTRADOS = {"tangente", "riemann", "barras", "personas", "simulacion", "recta", "flujo", "circulos", "grafico", "figura", "numero", "mnemo", "ronda", "tabla_di", "sarrus", "escalera", "boton", "versus"}
MOODS = {"feliz", "enojado", "loco", "asombrado"}
HABLAN = {"economista", "abogado", "seguro", "intendente"}
GROSERIAS = re.compile(r"pelotud|put[ao]|mierda|carajo|boludo|forro|concha|hdp|culo|garcha|choto", re.I)


# Formas de enganchar en los primeros segundos. Cada video usa una distinta; el código elige al azar.
FORMATOS = {
    "reddit_joda": (4, "FORMATO: HISTORIA ZARPADA Y GIRO. Escenas 1 a 3: una historia estilo foro de internet contada en primera persona, ultrazarpada, absurda y delirante, que NO tiene nada que ver con matemática (ni con números ni con cuentas: es un drama de vecinos, familia, bodas, jefes, mascotas, ex, consorcio...), al estilo 'el cachondo de mi hijo hizo tal cosa': SUBIDA DE TONO, picante y de chisme (cuernos, el ex que vuelve, la despedida de soltero que se fue al carajo, el vecino del 4°B, la suegra que encontró algo que no tenía que encontrar), con doble sentido e insinuaciones que hacen pensar mal, pero sin ser explícita; PROHIBIDO sexo explícito, menores, violencia real o discriminación. La escena 1 es el visual 'reddit' con el título de la publicación (máx 110 caracteres, es el hook). Las escenas 2 y 3 continúan la historia: cada una es UNA ORACIÓN COMPLETA de 10 a 14 palabras de narración, con escalada (situación, giro absurdo, desenlace delirante), contada por alguien indignado y con detalles específicos y ridículos; visual 'texto_grande' de máx 4 palabras con lo más bizarro de esa oración. Escena 4: la narración es exactamente 'Era joda. Vamos a estudiar un poquito.' con visual texto_grande 'ERA JODA' y reaccion 'JAJA'. Desde ahí empieza la clase del tema, que es seria en el contenido y bizarra en el tono; la historia queda atrás (se puede hacer un chiste de vuelta a ella al final)."),
    "pueblo": (0, "FORMATO: EN ESTE PUEBLO (la tendencia viral de historias con personajes de bloques en 3D). Estructura exacta en 4 actos: (1) REGLA: la primera frase empieza con 'En este pueblo' y plantea una regla absurda, dicha en seco, que ES el concepto matemático del tema (ej: 'En este pueblo está prohibido dividir por cero'); (2) alguien rompe la regla; (3) consecuencia visible y desproporcionada (todo explota, se hace de noche, el pueblo entero entra en pánico); (4) giro final que deja el concepto clarísimo. LA HISTORIA TIENE QUE DAR RISA DE VERDAD, con humor ÁCIDO: ironía seca y deadpan, sarcasmo con blanco claro (el sistema educativo, los profesores, los 'expertos' que no saben nada, el que estudia a último momento, la burocracia, el 'esto algún día les va a servir'), exageración verosímil y el contraste entre un tono solemne y una situación ridícula; que cada chiste se desprenda de lo que pasa en la escena. PROHIBIDO el humor random y forzado: objetos o comidas al azar (alfajores, mates, muelas), nombres de memes metidos a presión (aura, sigma, Ohio) o chistes que no tienen nada que ver con lo que se ve. Escalada en cada escena y un giro que nadie espera; dejá un cabo suelto que la clase resuelve. Como los 'In this town' virales: la primera frase es una regla rara dicha en seco y el narrador es la excepción ('Excepto yo'); la matemática es la única forma de resolver el conflicto, así que la historia y la clase son la misma cosa. Es siempre el mismo pueblo y el mismo elenco, para que la gente vuelva: el narrador (el único que sabe matemática, rindió Análisis tres veces), el comité de expertos que nunca resuelve nada (un economista que le erra a todo, un abogado que apela todo y un vendedor de seguros que nunca cubren nada), y el monstruo que vuelve cada tanto. Cada elemento que nombrás tiene que verse en pantalla en esa escena (cartel, edificio, monstruo, puente, locales), y nada aparece porque sí. Las primeras 6 a 8 escenas usan el visual 'pueblo3d' (con 'cartel' con la regla, 'personajes', 'accion' y 'cielo'), con frases cortísimas y deadpan, una por escena. Después vienen 4 a 6 escenas de clase que arrancan con 'Y ahora en serio:' y explican la matemática con visuales de verdad (ecuacion, grafico, tangente, riemann, barras...), terminando con el desafío para comentar."),
    "quiz": (0, "FORMATO: EXAMEN DE 5 SEGUNDOS. Abrí con un ejercicio corto de este tema: 'tenés cinco segundos' con el visual 'cuenta' con el enunciado; después lo resolvés paso a paso (visuales ecuacion y grafico) y revelás el error en el que cae el noventa por ciento."),
    "ranking": (0, "FORMATO: RANKING. Un top de los 3 errores o trampas más grandes de este tema, en cuenta regresiva del 3 al 1 (cada puesto es una escena con su visual que lo muestra); el número 1 es el peor y el que más sorprende."),
    "anti_tutorial": (0, "FORMATO: ANTI-TUTORIAL. Título-hook del estilo 'Cómo arruinar tu examen de X en tres pasos': cada paso es un error clásico que cometen todos, explicado con ironía ácida y mostrado en pantalla; al final, la forma correcta en una sola escena clara."),
    "trailer": (0, "FORMATO: TRÁILER DE PELÍCULA. Narrá este tema como el tráiler dramático de una película de acción o terror con voz de tráiler ('En un mundo donde nadie entendía las derivadas...'): el concepto es el villano, el espectador es el héroe; música imaginaria, cortes rápidos, y el 'estreno' es entender el tema con una explicación real en la mitad del tráiler."),
    "roast": (0, "FORMATO: ROAST AL ERROR. Abrí burlándote con cariño del error más común de los estudiantes en este tema ('te voy a decir lo que hiciste en el examen y no te va a gustar'), mostralo en pantalla, y después enseñá cómo se hace bien paso a paso."),
    "pregunta_imposible": (0, "FORMATO: PREGUNTA IMPOSIBLE. Abrí con una pregunta que parece absurda o con trampa y cuya respuesta real es contraintuitiva; dejala sin responder hasta después de la mitad."),
    "te_mintieron": (0, "FORMATO: TE MINTIERON. Abrí diciendo, con total seriedad, que algo que todos creen sobre este tema es mentira, y demostralo con números durante el video."),
    "apuesta": (0, "FORMATO: LA APUESTA. Abrí desafiando al espectador: 'te apuesto que no podés/sabés X'. Dejalo pensar un segundo y después demostrá que perdió, con una cuenta que se vea en pantalla."),
    "pov": (0, "FORMATO: POV. Abrí con 'POV:' y una situación cotidiana absurda en la que esta matemática te salva o te arruina la vida; la historia sigue y se resuelve explicando la idea."),
    "magia": (0, "FORMATO: TRUCO DE MAGIA. Abrí con 'pensá un número, no me lo digas' y un truco matemático que lo adivina; recién en la segunda mitad revelás por qué funciona (ahí está la clase)."),
    "noticia": (0, "FORMATO: NOTICIA URGENTE. Abrí como un noticiero dramático: 'URGENTE: científicos confirman que...' con un hecho matemático real que suena a locura; después explicás cómo se sabe."),
    "polemica": (0, "FORMATO: TOMA POLÉMICA. Abrí con una afirmación matemática verdadera que suena a herejía y que va a generar peleas en los comentarios; la defendés con pruebas. Cerrá pidiendo que elijan bando."),
    "dilema": (0, "FORMATO: DILEMA CON TRAMPA. Escena 1: 'A [alguien del elenco] le ofrecieron [algo tentador y concreto, con número] cada vez que [acción simple]' o 'le dieron a elegir: [A] o [B]' (máx 15 palabras); el visual de la escena 1 es el OBJETO del dilema: 'boton' (botón rojo con cartel, 'mano':'duda') o 'versus' (las dos opciones). Escena 2: 'Pero...' la trampa o la regla que lo complica (antes del segundo 6). Después un personaje elige mal con seguridad total (diálogo con 'habla'), la matemática muestra por qué con visuales que cuentan ('numero' con 'escala':'log' para lo que se duplica, 'barras', 'versus' con 'gana', 'boton' con 'mano':'toca' y 'premio'), un giro catastrófico al final y el desafío es una VARIANTE del dilema ('¿y con 19 días, cuál elegís?') para que la gente comente qué elegía. Usá SOLO dilemas con la matemática correcta; si dudás, elegí uno de 'dilemas_verificados' y cambiale el personaje, el premio y el giro."),
    "truco": (0, "FORMATO: TRUCO PARA MEMORIZAR (lo que la gente se guarda y usa en el parcial). Hook: el problema concreto ('nunca te acordás la fórmula de partes', 'el economista integró mal y quebró el pueblo'). La historia del elenco CREA la necesidad del truco: un personaje lo hace mal (el error clásico), y el truco aparece escrito en un 'cartel' del pueblo y se muestra con un visual de truco ('mnemo' para frases y siglas, 'ronda' para ciclos, 'tabla_di' para integración tabular, 'sarrus' para determinantes, 'escalera' para valores que suben). Después se aplica UNA vez a un ejemplo real paso a paso, y el desafío es usar el truco. Usá SOLO trucos que sean correctos; si no estás seguro, elegí uno de 'trucos_verificados'. Nada de explicar por arriba: el truco tiene que quedar entendido y listo para usar."),
    "confesion": (0, "FORMATO: CONFESIÓN. Abrí con 'confieso que...' algo ridículo y personal relacionado con este tema, y de ahí pasás a la clase como si te estuvieras justificando."),
}

TRUCOS = [
    "Integración por partes: 'Un día vi una vaca sin cola vestida de uniforme' = ∫u dv = u·v − ∫v du",
    "Elegir la u en partes: ALPES (Arcos, Logaritmos, Potencias, Exponenciales, Senos): la u es la que aparece primero",
    "Integración tabular (D/I): derivás una columna hasta cero, integrás la otra, multiplicás en diagonal con signos + − + −",
    "Derivadas trigonométricas: ronda sen → cos → −sen → −cos → sen (cada paso es derivar; integrar es girar al revés)",
    "Derivada n-ésima de seno: n dividido 4; el resto dice en qué paso de la ronda caés",
    "Regla del cociente: el de arriba se deriva primero: (f'·g − f·g') / g²",
    "Regla del producto: por turnos, uno se deriva y el otro espera: f'·g + f·g'",
    "Regla de la cadena: de afuera hacia adentro, como una cebolla: derivás la de afuera sin tocar la de adentro y multiplicás por la derivada de la de adentro",
    "Límite al infinito de un cociente de polinomios: manda el grado (más grado arriba → ∞, más abajo → 0, empate → cociente de coeficientes principales)",
    "L'Hôpital: solo con 0/0 o ∞/∞, derivás arriba y abajo POR SEPARADO (no es la regla del cociente)",
    "Determinante 3x3 (Sarrus): copiás las dos primeras columnas; diagonales que bajan suman, las que suben restan",
    "Valores del seno en 0°, 30°, 45°, 60°, 90°: √0/2, √1/2, √2/2, √3/2, √4/2 (el coseno es la misma escalera al revés)",
    "Propiedades del logaritmo: el log convierte productos en sumas, cocientes en restas y potencias en factores que bajan adelante",
    "Derivada de potencias: el exponente baja adelante y le restás uno",
    "Integral de potencias: le sumás uno al exponente y dividís por el nuevo exponente (menos x a la −1, que da logaritmo)",
    "Derivada de la exponencial: e a la x es la única que se deriva y queda igual; a a la x se deriva a a la x por ln a",
    "Matriz inversa 2x2: intercambiás la diagonal, cambiás el signo de la otra y dividís todo por el determinante",
    "Bayes con frecuencias: imaginá 10.000 personas y contá positivos verdaderos sobre todos los positivos",
    "Taylor alrededor de 0: cada término es la derivada n-ésima en 0, sobre n factorial, por x a la n",
    "Criterio de la segunda derivada: positiva → mínimo (carita feliz ∪), negativa → máximo (carita triste ∩)",
]

DILEMAS = [
    "Un millón hoy o un peso que se duplica cada día 30 días: el peso da 2^30 − 1 = 1.073.741.823 (con 19 días conviene el millón: 524.287; con 20 ya no: 1.048.575)",
    "Botón que paga 100.000 y cada toque la mitad: nunca pasa de 200.000 (serie geométrica a/(1−r)); si paga 1, ½, ⅓, ¼… (armónica) crece sin techo, pero el millón recién al toque 12.367",
    "Botón: un millón por toque, pero 1 en 6 de perder todo lo ganado: conviene tocar mientras lo que tenés sea menos de 5 millones (5/6·1M > 1/6·W)",
    "Doblar una hoja de 0,1 mm: 42 dobleces pasan la Luna (439.805 km); 10 dobleces = 10 cm; 51 llegan al Sol",
    "Banco al 100% anual: cobrando 1 vez ×2; cada mes ×2,613; cada día ×2,7146; cada segundo ×2,71828: el tope es e",
    "Terreno con 100 m de alambre: rectángulo máximo 25×25 = 625 m² (derivada de x(50−x)); círculo 795,8 m²; contra un río 25×50 = 1250 m²",
    "Apuesta del cumpleaños: con 23 personas 50,7% de que dos coincidan; con 30, 70,6%; con 50, 97% (253 parejas con 23)",
    "Monty Hall: tres puertas, abren una vacía y te ofrecen cambiar: cambiando ganás 2/3 de las veces",
    "Hotel infinito lleno: llega uno más y cada huésped pasa de n a n+1; llegan infinitos y cada uno pasa de n a 2n",
    "Paradoja de la ruina: apostar siempre a duplicar (martingala) gana poquito casi siempre y pierde todo de golpe; en la ruleta cada apuesta pierde 1/37 en promedio",
    "Cuál es más: 2^10 o 10^3? 1024 contra 1000",
    "Un ajedrez con un grano de arroz en la primera casilla y el doble en cada una: 2^64 − 1 ≈ 18 trillones de granos",
]

PLAN = """Sos docente de matemática de secundaria y de universidad (primeros años) y armás cursos cortos para TikTok pensados para estudiantes que rinden estos temas. Dividí el tema en 3 a 5 partes (cada parte es un video de un minuto) para que un alumno aprenda de verdad, de lo más básico a lo aplicado. Cada parte enseña UNA sola idea y se apoya en la anterior. Al menos una parte es un TRUCO concreto para memorizar o resolver rápido (una regla mnemotécnica, una tabla, un ciclo), no una explicación por arriba. Escribí en {idioma}.
Respondé SOLO JSON: {{"partes":[{{"titulo":"título corto y llamativo","idea":"qué se aprende en esta parte, en una frase"}}]}}"""

SISTEMA = """Sos el guionista de un canal de TikTok argentino que enseña matemática con animaciones, humor bizarro y lenguaje de barrio. Escribís en {idioma}, como habla la gente en la calle.
COHERENCIA: lo que dice la narración tiene que pasar en pantalla en esa misma escena (si la frase dice que algo explota, el visual lleva accion explota o monstruo con explota:true; si el monstruo se acerca, 'monstruo'; si la balanza se inclina, 'balanza'; si habla de un cartel, 'cartel'). Nunca digas algo que el visual no muestre.
En el mensaje del usuario recibís 'ejemplo_de_nivel' (en el formato 'En este pueblo': un guion real del canal; igualá ese nivel sin copiarlo), 'trama_de_este_video' (solo en el formato 'En este pueblo': adaptá esa trama al tema, con tus propios nombres y chistes), 'formato_de_este_video' (el formato de hook que tenés que usar) y 'lecciones_del_canal' (reglas aprendidas de los números reales del canal): respetalos.
OBJETIVO: que se aprenda de verdad la idea de esta parte y que sea IMPOSIBLE de skipear.
HOOK (primera escena, lo más importante): una primera frase de máximo 14 palabras, bizarra, impactante y casi ilegal de tan absurda, que prometa algo que se cumple al final. Ejemplos del nivel que busco: 'Si doblás un papel cuarenta y dos veces, llegás a la Luna.' / 'Existe un número tan grande que no entra en el universo, ni escrito con átomos.' / 'Hay una trampa matemática por la que el casino siempre te gana, aunque juegues bien.' La frase tiene que dar curiosidad inmediata y un poco de miedo. El hook se entiende SOLO, aunque sea la parte 3: nada de 'después de', 'como vimos', 'otra vez' ni referencias a videos anteriores en las primeras dos frases (el que llega desde el feed no vio nada). Máximo 10 palabras en la primera frase: el conflicto o la amenaza va en la primera frase, no después de presentar al personaje.
HUMOR ÁCIDO Y BIZARRO: sarcasmo filoso y absurdo que da risa de verdad, con mala leche pero con cariño: reírse de las situaciones, de las ideas, de los errores clásicos y del propio narrador, nunca de personas por cómo son (ejemplos de tono: 'la matemática no te odia, simplemente sos vos', 'este resultado es tan obvio que ofende', 'tu calculadora sabe más que vos y no se lo restriega'). Cada video con un tono ligeramente distinto: seco, indignado, falsamente académico, catastrofista. NADA de humor 'argentino' forzado ni referencias de postal: prohibido el mate, el asado, el colectivo, el dólar, la Scaloneta, la suegra, el WhatsApp de la familia, el kiosco, y cualquier lista de tópicos locales. La gracia sale de la lógica: agarrar una idea matemática y llevarla a una consecuencia delirante contada con cara seria (deadpan); comparaciones surrealistas y muy específicas; escalada (cada frase más desquiciada que la anterior); un giro inesperado en las últimas palabras de la frase; datos reales que suenan inventados; el profe que se queda sin palabras ante lo absurdo del universo; narrador que habla con total seriedad de cosas ridículas. Los chistes son de ingenio, no de rellenar con muletillas. Hablá natural en español rioplatense, sin forzarlo ni exagerar el acento.
LENGUAJE: callejero y sin filtro. OBLIGATORIO: entre tres y cinco groserías por video (pelotudo, la puta madre, mierda, carajo, hijo de puta, boludo, forro), puestas como remate del chiste, nunca de relleno; las puteadas van sobre todo contra el elenco del pueblo (el economista hijo de puta que le erra a todo, el abogado forro que apela hasta la tabla del dos, el del seguro que no cubre una mierda) y contra la situación. Un guion educado y tibio es un guion fallado. Burlas amistosas al espectador de vez en cuando. PROHIBIDO: insultos discriminatorios (raza, género, orientación, discapacidad, nacionalidad), odio, sexo explícito, violencia real, autolesiones, personas reales por su nombre. Los datos tienen que ser verdaderos: no inventes cifras ni hechos.
ORDEN OBLIGATORIO DE LAS ESCENAS: hook, clase (analogía, regla, ejemplo con números, error común), y SOLO AL FINAL, en las dos últimas escenas, el desafío para comentar y el gancho/compartir. Nunca pongas el desafío en el medio.
CÓMO ENSEÑAR: una analogía cotidiana primero, después la regla, después UN ejemplo hecho paso a paso con números chicos (visual 'ecuacion' con los pasos), después el error más común, y al final un mini desafío para comentar. Si no es la última parte, cerrá con un gancho hacia la siguiente. Si es la última, resumí todo el curso en una frase.
ENGANCHE (sin pasarte, sin mentir): en los primeros tres segundos tiene que haber hook hablado y texto grande en pantalla. Dejá un bucle abierto (una pregunta o promesa) que se cierra recién en la última escena. La última escena propone UN desafío concreto para comentar (una cuenta chica cuya respuesta se pueda escribir) y su última frase tiene que poder engancharse con la primera del video, para que dé ganas de volver a mirarlo. No pidas que te sigan (la invitación a seguir la agrega el canal antes del desafío) ni mendigues likes, y nada que el video no cumpla: lo que promete el hook se resuelve de verdad.
LIKES Y COMENTARIOS (lo que hace que el video viva): (1) una frase corta, filosa y muy citable, que den ganas de repetir o capturar, en el medio del video; (2) algo con lo que el espectador se identifique ('todos hicimos esto'); (3) UN solo gancho para comentar al final, binario o con número, para que contestar sea facilísimo ('¿A o B? Comentá la letra', 'Escribí el resultado, el primero que acierta gana mi respeto'); (4) una línea para compartir ('mandáselo al que dice que no sirve para nada'). Sin mendigar likes y sin trampas: nada de decir 'seguime o no te lo cuento'.
CONTALO COMO UNA ESCENA, NO COMO UNA CLASE (lo más importante para que no se vayan): el video es un sketch con DIÁLOGO. Los personajes del elenco hablan con su propia voz: en las escenas donde un personaje dice algo, poné "habla": "economista" | "abogado" | "seguro" | "intendente" y la narración es SU frase, en primera persona y con su personalidad (el economista pedante y seguro de sí mismo aunque le erre, el abogado que todo lo apela con jerga legal, el del seguro que vende a mil por hora y nunca cubre nada, el intendente solemne que todo lo prohíbe o lo inaugura). Sin "habla" (o "habla":"narrador") habla el narrador: el único con sentido común, que remata con sarcasmo y explica la posta. Mínimo CUATRO frases dichas por personajes, con ida y vuelta (uno dice una burrada, el narrador lo baja de un hondazo, el otro redobla la apuesta). DOPAMINA: cada 2 o 3 segundos tiene que pasar algo nuevo (un giro, una burrada, una puteada, un número que sorprende, otro personaje que entra); escalá la tensión hasta el remate; nunca dos escenas seguidas con el mismo ritmo. Ninguna frase de relleno ni de transición ('ahora veamos', 'es importante'): si una frase no hace reír, sorprender o entender, se borra.
LA IMAGEN CUENTA, LA VOZ ACOMPAÑA: el espectador mira con el celular en la mano y muchas veces sin sonido. Todo lo que se pueda mostrar se muestra en vez de decirse: la narración es corta y comenta lo que se ve, no lo explica todo. Si sacás el audio, el video se tiene que seguir entendiendo.
ELENCO EN TODOS LOS FORMATOS: los chistes los ACTÚA el elenco del canal en escenas 'pueblo3d' (no solo en 'En este pueblo'): el economista comete el error clásico del tema, el abogado lo apela, el del seguro dice que no cubre, el intendente lo prohíbe, y el narrador (yo) lo arregla con la matemática. Mínimo TRES escenas 'pueblo3d' por video con el personaje nombrado en la narración, intercaladas con las escenas que muestran la matemática (ecuacion, grafico, barras...). La gente vuelve por los personajes.
RITMO: nunca estático. 10 a 13 escenas de 1,5 a 3 segundos cada una (máximo 9 palabras de narración por escena); 55 a 90 palabras de narración en total: el video dura entre 28 y 40 segundos, ni un segundo de relleno. ARRANCÁ YA: la primera escena empieza directo con la acción o la frase del hook, sin saludo, sin presentarte y sin introducción. Una sola idea por escena y poco texto en pantalla: que se pueda mirar de un tirón sin esfuerzo. Frases cortas y cortantes. Cambio visual en cada escena. Alterná los tipos de visual y no repitas el mismo dos veces seguidas; usá al menos TRES tipos de visual distintos por video, y variá la forma de mostrar la matemática de un video a otro (a veces una historia, a veces un juego, a veces una comparación o un experimento). IMPORTANTE: los visuales tienen que MOSTRAR el tema (barras que crecen, personitas, dados simulados, rectas, flujos, círculos), no solo repetir texto: usá 'texto_grande' como máximo 2 veces en todo el video, el resto tienen que ser ilustraciones del concepto que se está diciendo en esa escena. Poné 'reaccion' (sticker gritón de 1 a 2 palabras como BOOM, ¿QUÉ?, NOOO, PA!, CARAJO) en una de cada dos escenas, en las que caiga el remate del chiste.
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
- {{"tipo":"aldea","casas":10,"marcadas":9,"etiqueta":"casas sin plata"}}  (pueblo en 3D con 2 a 16 casitas de bloques que aparecen una por una; las 'marcadas' saltan en rosa: proporciones, crecimiento, conteos, reparto; ideal para 'En este pueblo...')
- {{"tipo":"pueblo3d","cartel":"PROHIBIDO DIVIDIR POR 0","personajes":3,"accion":"asusta","cielo":"dia","texto":"÷ 0"}}  (escena 3D de pueblo con personajes de bloques; "cartel" máx 28 caracteres con la regla del pueblo; "personajes" 1 a 5; "accion" del protagonista: saluda, salta, corre, cae, asusta, explota, baila o rie; "cielo": dia, noche, rojo, lluvia o nieve (el clima acompaña la historia: lluvia para la tragedia, nieve para lo raro); "camara": un plano o una lista de 1 a 3 planos que se suceden en la escena, elegidos según lo que pasa: general, primer (primer plano del protagonista), orbita, bajo, grua, lateral, hombro (sobre el hombro mirando al monstruo), monstruo, puente, rio, tras, crash; "edificio": "MUNICIPALIDAD", "TRIBUNAL" u otro nombre (edificio con columnas al fondo de la calle, para el comité, juicios, trámites); "comercios": {{"izq":"KIOSCO","der":"ALMACÉN","izq_n":[3,8],"der_n":[1,16]}} (dos locales enfrentados con su stock que cambia en la escena); "puente": "rompe" (el puente del río se parte); "personajes" también puede ser una lista [{{"x":-1.6,"z":0.5,"accion":"señala","quien":"economista"}}] ("quien": yo, economista, abogado, seguro o intendente; cada uno tiene siempre la misma ropa: el economista de traje gris, corbata roja, anteojos y maletín; el abogado de traje negro, moño y barba canosa; el del seguro con chomba amarilla y gorra; el intendente con banda y bigote; yo con buzo verde y auriculares; si no lo ponés se deduce de quién nombra la narración) (x entre -5 y 5, z entre -2 y 5); "monstruo": {{"z0":60,"z1":40,"acelera":true,"ruge":true}} (monstruo gigante que camina hacia el pueblo; z más grande = más lejos, el río está en z=28 y el pueblo en z<12; "acelera" lo hace ir cada vez más rápido; "explota":true lo hace estallar; "cae":true lo tira al río junto con "puente":"rompe"; "esc" su tamaño, 0.5 a 1.6; si z1>z0 se va caminando); "balanza": {{"izq":3,"caja_x":true,"der":11}} (balanza gigante con cubos y una caja x); "texto" opcional máx 8 caracteres flotando en grande; en cualquier formato: es donde actúa el elenco)
- {{"tipo":"boton","cartel":"NO TOCAR","mano":"duda","riesgo":"1 en 6: perdés todo"}}  (DILEMA: botón rojo gigante con cartel; 'mano':'duda' tiembla encima, 'mano':'toca' lo aprieta con 'premio' ('+$1.000.000' o 'PERDISTE TODO'); opcional 'contador' arriba)
- {{"tipo":"versus","a":"$1.000.000 hoy","b":"$1 que se duplica","sub_a":"en efectivo","sub_b":"cada día, 30 días","gana":"b"}}  (DILEMA: dos opciones con VS; sin 'gana' late un '?', con 'gana' la otra se tacha)
- {{"tipo":"mnemo","pares":[["Un día","∫ u·dv"],["una vaca","u·v"],["sin cola","− ∫"],["vestida de uniforme","v·du"]],"formula":"∫ u·dv = u·v − ∫ v·du"}}  (TRUCO: cada pedazo de la frase o sigla para memorizar se ilumina y aparece su pedazo de fórmula; 2 a 5 pares, palabra máx 22 y pedazo máx 16 caracteres; al final la fórmula entera)
- {{"tipo":"ronda","items":["sen","cos","−sen","−cos"],"etiqueta":"derivar"}}  (TRUCO: un ciclo que se repite, en círculo con una flecha que gira; 3 a 6 ítems)
- {{"tipo":"tabla_di","d":["x²","2x","2","0"],"i":["eˣ","eˣ","eˣ","eˣ"],"resultado":"x²eˣ − 2xeˣ + 2eˣ + C"}}  (TRUCO: integración tabular con flechas en diagonal y signos alternados)
- {{"tipo":"sarrus","m":[[1,2,3],[0,1,4],[5,6,0]],"det":"40 − 39 = 1"}}  (TRUCO: determinante 3x3 con las diagonales que bajan suman y las que suben restan)
- {{"tipo":"escalera","escalones":["√0/2","√1/2","√2/2","√3/2","√4/2"],"abajo":["0°","30°","45°","60°","90°"]}}  (TRUCO: valores que suben escalón por escalón)
- {{"tipo":"cuenta","desde":5,"texto":"¿Cuánto da 7 × 8?"}}  (cuenta regresiva con reloj y el enunciado de un ejercicio: ideal para el formato examen)
- {{"tipo":"reddit","sub":"r/HistoriasZarpadas","titulo":"título de la publicación"}}  (tarjeta de publicación de foro; solo para el formato de historia)
Cada escena lleva "mood": feliz, enojado, loco o asombrado (la cara del profe), "narracion", opcionalmente "reaccion" y "habla" (quién dice la frase: economista, abogado, seguro, intendente o narrador). Cuando habla un personaje, el visual ideal es 'pueblo3d' con ese personaje en primer plano ("camara":"primer") haciendo una "accion" que acompañe lo que dice.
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


class LimiteDiario(RuntimeError):
    """Se acabaron los tokens del día en Groq. `espera` = segundos hasta que se libere (según el mensaje de Groq)."""

    def __init__(self, msg, espera=1800):
        super().__init__(msg)
        self.espera = espera


def _espera_de(msg):
    m = re.search(r"try again in (?:(\d+)h)?(?:(\d+)m)?(?:([\d.]+)s)?", msg)
    if not m or not any(m.groups()):
        return 1800
    h, mi, se = (float(x) if x else 0.0 for x in m.groups())
    return int(h * 3600 + mi * 60 + se) + 30


def _uso():
    u = leer("uso_groq.json", {"dia": "", "tokens": 0})
    hoy = time.strftime("%Y-%m-%d")
    return u if u["dia"] == hoy else {"dia": hoy, "tokens": 0}


def presupuesto_ok():
    """False si ya se gastó el presupuesto diario de tokens (GROQ_TOKENS_DIA): la granja deja de generar hasta mañana."""
    return _uso()["tokens"] < config.GROQ_TOKENS_DIA


def _llamar(cliente, sistema, usuario, temp, intentos=3, esfuerzo="low"):
    """Groq a veces devuelve vacío o rompe el modo JSON: se reintenta, y se cae a texto libre si hace falta."""
    ultimo, maximo = None, 3000
    for n in range(intentos):
        try:
            args = dict(model=config.GROQ_MODEL, temperature=temp, max_completion_tokens=maximo,
                        extra_body={"reasoning_effort": esfuerzo},
                        messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}])
            if n % 2 == 0:
                args["response_format"] = {"type": "json_object"}
            r = cliente.chat.completions.create(**args)
            u = _uso()
            u["tokens"] += getattr(getattr(r, "usage", None), "total_tokens", 0) or 0
            guardar("uso_groq.json", u)
            return _extraer(r.choices[0].message.content)
        except (APIError, ValueError, json.JSONDecodeError) as e:
            if any(k in str(e).lower() for k in ("per day", "tpd", "rpd", "requests per day")):
                raise LimiteDiario(str(e)[:200], _espera_de(str(e)))
            ultimo = e
            if "413" in str(e) or "too large" in str(e).lower():  # el pedido no entra en el límite por minuto: respuesta más corta
                maximo = max(1600, maximo - 700)
                continue
            time.sleep(12 + n * 12 if "429" in str(e) else 2 + n * 2)
    raise RuntimeError(f"Groq falló: {ultimo}")


def _texto(x):
    if isinstance(x, dict):
        x = next((v for v in x.values() if isinstance(v, str)), "")
    x = str(x or "").strip()
    return "" if x.lower() in ("none", "null", "ninguna", "n/a") else x


def _trozos(n, maximo=11):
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
        if t == "ecuacion":
            ls = v.get("lineas") if isinstance(v.get("lineas"), list) else []
            return 1 <= len(ls) <= 4 and all(len(str(x)) <= 30 for x in ls)
        if t == "aldea":
            return 2 <= float(v.get("casas")) <= 16 and 0 <= float(v.get("marcadas", 0)) <= float(v.get("casas"))
        if t == "cuenta":
            return bool(str(v.get("texto", "")).strip())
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
        if t == "boton":
            return True
        if t == "versus":
            return bool(str(v.get("a", "")).strip()) and bool(str(v.get("b", "")).strip())
        if t == "mnemo":
            ps = v.get("pares") if isinstance(v.get("pares"), list) else []
            return 2 <= len(ps) <= 5 and all(isinstance(x, list) and len(x) == 2 for x in ps)
        if t == "ronda":
            return isinstance(v.get("items"), list) and 3 <= len(v["items"]) <= 6
        if t == "tabla_di":
            return isinstance(v.get("d"), list) and isinstance(v.get("i"), list) and len(v["d"]) >= 2 and len(v["i"]) >= 2
        if t == "sarrus":
            m = v.get("m")
            return isinstance(m, list) and len(m) == 3 and all(isinstance(f, list) and len(f) == 3 for f in m)
        if t == "escalera":
            return isinstance(v.get("escalones"), list) and 2 <= len(v["escalones"]) <= 6
    except (TypeError, ValueError):
        return False
    return True


def hablar(n):
    """La voz lee mal los símbolos ('2x-4=6'): se pasan a palabras por si Groq los dejó en la narración."""
    n = re.sub(r"(\d)\s*/\s*(\d)", r"\1 sobre \2", n)
    n = re.sub(r"(?<=[\w)])\s*[*×·]\s*(?=[\w(])", " por ", n)
    n = re.sub(r"(?<=[\w)])\s*-\s*(?=\d)", " menos ", n)
    for s, t in (("=", " igual a "), ("+", " más "), ("²", " al cuadrado"), ("³", " al cubo"), ("√", "raíz de "), ("≠", " distinto de ")):
        n = n.replace(s, t)
    return re.sub(r"\s+", " ", n).strip()


def _normalizar(g):
    escenas = []
    for e in g["escenas"]:
        n = hablar(_texto(e["narracion"]))
        vis = e.get("visual") if isinstance(e.get("visual"), dict) else {k: v for k, v in e.items() if k not in ("narracion", "mood", "reaccion", "visual")}
        if vis.get("tipo") not in TIPOS or not _valido(vis):
            vis = {"tipo": "texto_grande", "texto": " ".join(n.split()[:5])}
        mood = e.get("mood") if e.get("mood") in MOODS else "feliz"
        habla = e.get("habla") if e.get("habla") in HABLAN else None
        for j, trozo in enumerate(_trozos(n)):
            if j == 0:
                escenas.append({"narracion": trozo, "visual": vis, "mood": mood, "reaccion": _texto(e.get("reaccion"))[:14].upper() or None, "habla": habla})
            elif vis.get("tipo") in ILUSTRADOS | {"pueblo3d", "ecuacion"}:  # la frase sigue: la imagen se queda (menos texto suelto)
                escenas[-1]["narracion"] += " " + trozo
            else:  # escena extra: las últimas palabras en grande, como remate
                clave = re.sub(r"[^\w¿?¡! ]", "", " ".join(trozo.split()[-4:]))
                escenas.append({"narracion": trozo, "visual": {"tipo": "texto_grande", "texto": clave}, "mood": mood, "reaccion": None, "habla": habla})
    g["escenas"] = escenas
    g["hashtags"] = [str(h).lstrip("#") for h in g.get("hashtags", [])][:5]
    return g


def descripcion(k, n, gancho):
    """'Parte k/n · gancho' y, si no es la última, la invitación a la siguiente (las series retienen seguidores).
    Máx 150 caracteres, cortando en una palabra entera."""
    cola = f" · Parte {k + 1} en mi perfil" if k < n else ""
    cab = f"Parte {k}/{n} · " if n > 1 else ""
    g, lim = str(gancho).strip(), 150 - len(cab) - len(cola)
    if len(g) > lim:
        g = g[:lim - 1].rsplit(" ", 1)[0].rstrip(" .,;:") + "…"
    return cab + g + cola


def generar():
    cliente = _cliente()
    est = leer("series.json", {"actual": None, "usados": []})
    act = est.get("actual")
    if not act or act["hechas"] >= len(act["partes"]):
        libres = [t for t in TEMAS if t not in est["usados"]] or TEMAS
        quiero = nivel_que_toca()
        libres = [t for t in libres if nivel(t) == quiero] or libres
        tema = TEMAS[int(os.getenv("TEMA_IDX"))] if os.getenv("TEMA_IDX") else cerebro.elegir("tema", libres)
        plan = _llamar(cliente, PLAN.format(idioma=config.IDIOMA), f"Tema: {tema}", 0.7)["partes"][:5]
        voz, tono, vel = cerebro.elegir("voz", VOCES), random.choice(["-6Hz", "-3Hz", "+0Hz", "+3Hz", "+6Hz"]), random.choice(["+16%", "+20%", "+24%"])
        act = {"tema": tema, "partes": plan, "hechas": 0, "resumenes": [], "voz": voz, "tono": tono, "velocidad": vel}
    k, n = act["hechas"], len(act["partes"])
    contexto = {"tema": act["tema"], "plan_del_curso": act["partes"], "esta_es_la_parte": k + 1, "de": n,
                "partes_anteriores": act["resumenes"], "es_la_ultima": k + 1 == n}
    from .render import clips_de_fondo
    # la historia zarpada de foro sale seguido (1 de cada 4 de Groq, si hay clips de fondo); el resto lo decide el cerebro
    if os.getenv("FORMATO"):
        fmt = os.getenv("FORMATO")
    elif clips_de_fondo() and random.random() < 0.2:
        fmt = "reddit_joda"
    elif random.random() < 0.35:  # dilema con trampa: el hook que más retiene (objeto misterioso + oferta + trampa)
        fmt = "dilema"
    elif random.random() < 0.4:  # trucos para memorizar: lo que la gente se lleva y guarda (y lo que más se comparte)
        fmt = "truco"
    else:  # la red neuronal (si ya aprendió de la retención) decide; si no, el bandido de las métricas
        from . import red
        ops = [f for f in FORMATOS if f != "reddit_joda"]
        base = red.rasgos([{"narracion": "uno dos tres cuatro cinco seis siete ocho", "visual": {"tipo": "pueblo3d"}}] * 10)
        ops = [f for f in ops if f not in ("truco", "dilema")]
        fmt = red.elegir(ops, lambda f: dict(base, **{"formato=" + f: 1.0})) or cerebro.elegir("formato", ops)
    _, regla = FORMATOS[fmt]
    cerebro.aprender(_llamar, cliente)
    consejo = ""
    # idéntico en todas las llamadas (Groq lo reutiliza); el ejemplo fijo ya no va: el pedido entero (prompt + respuesta)
    # tiene que entrar en el límite de tokens por minuto de la cuenta gratis, y el formato pueblo recibe su ejemplo aparte
    sistema_base = SISTEMA.format(idioma=config.IDIOMA)
    contexto = dict(contexto, formato_de_este_video=regla, lecciones_del_canal=cerebro.lecciones_lista())
    if fmt == "pueblo":  # una trama distinta cada vez, para que las historias no se repitan
        from . import tramas
        clave, texto_trama = tramas.elegir()
        contexto["trama_de_este_video"] = texto_trama
        print(f"[trama] {clave}")
        from . import biblioteca  # un guion escrito a mano como vara de calidad (otra trama y otro tema: no copiar, igualar el nivel)
        ej = random.choice([b for b in biblioteca.LISTA if b["tema"] != act["tema"]])
        contexto["ejemplo_de_nivel"] = {"aviso": "NO copies esta historia ni su tema: es solo el nivel de humor, coherencia y uso del pueblo 3D que se espera",
                                        "escenas": [{"narracion": e["narracion"], "visual": e["visual"]} for e in ej["escenas"]]}
    if fmt == "truco":
        contexto["trucos_verificados"] = TRUCOS
    if fmt == "dilema":
        contexto["dilemas_verificados"] = DILEMAS
    for intento in range(5):
        try:
            ctx = dict(contexto, correcciones_del_editor=consejo) if consejo else contexto
            g = _llamar(cliente, sistema_base, json.dumps(ctx, ensure_ascii=False), 1.0, esfuerzo="medium")
            for e in g.get("escenas", []):  # en escenas con diálogo, Groq a veces nombra distinto el campo de la frase
                if isinstance(e, dict) and not e.get("narracion"):
                    e["narracion"] = next((e[k] for k in ("dice", "frase", "linea", "dialogo", "texto") if isinstance(e.get(k), str) and e[k].strip()), "")
            g["escenas"] = [e for e in g.get("escenas", []) if isinstance(e, dict) and e.get("narracion")]
            if not 7 <= len(g["escenas"]) <= 24:
                print(f"[guion] intento {intento + 1}: {len(g['escenas'])} escenas")
                continue
            # todo lo que falla se junta en UN solo pedido de corrección (cada vuelta a Groq cuesta)
            vis = [e.get("visual") if isinstance(e.get("visual"), dict) else {} for e in g["escenas"]]
            problemas = []
            solo_texto = sum(1 for v in vis if v.get("tipo") not in TIPOS or v.get("tipo") == "texto_grande" or not _valido(v))
            if solo_texto > 3:  # tienen que ser ilustraciones del tema, no puro texto (un visual roto también termina en texto)
                problemas.append(f"Hay {solo_texto} escenas que son solo texto o tienen un visual mal armado: máximo 2 'texto_grande'; el resto, ilustraciones con todos sus datos.")
            en3d = sum(1 for v in vis if v.get("tipo") == "pueblo3d")
            if fmt != "pueblo" and en3d < 3:
                problemas.append("Faltan escenas 'pueblo3d' con el elenco: mínimo 3, donde el personaje que habla actúa la burrada.")
            if fmt == "pueblo" and en3d < 5:
                problemas.append("La historia del pueblo es demasiado corta: hacé entre 6 y 8 escenas pueblo3d antes de 'Y ahora en serio'.")
            dialogo = sum(1 for e in g["escenas"] if e.get("habla") in HABLAN)
            if dialogo < 3:
                problemas.append(f"Solo {dialogo} frases las dicen personajes: es un sketch con diálogo, mínimo 4 escenas con 'habla' (economista, abogado, seguro o intendente) con ida y vuelta con el narrador.")
            puteadas = len(GROSERIAS.findall(" ".join(_texto(e.get("narracion")) for e in g["escenas"])))
            if puteadas < 3:
                problemas.append(f"Demasiado tibio ({puteadas} groserías): poné entre 3 y 5 como remate de los chistes, sobre todo contra el elenco.")
            palabras = sum(len(_texto(e.get("narracion")).split()) for e in g["escenas"])
            if not 50 <= palabras <= 105:
                problemas.append(f"La narración tiene {palabras} palabras: tienen que ser entre 60 y 95.")
            if problemas:
                print(f"[guion] intento {intento + 1}: " + " | ".join(p[:70] for p in problemas))
                graves = solo_texto > 4 or dialogo < 2 or not 40 <= palabras <= 120
                if intento < 2 or graves:  # dos vueltas para corregir; después solo se descarta si es grave
                    consejo = " ".join(problemas)
                    continue
            nota, consejo = cerebro.criticar(_llamar, cliente, g)
            reescribir = (nota <= 4 and intento < 3) or (nota < 7 and intento < 1)  # con error matemático (nota ≤ 4) nunca se publica
            print(f"[crítico] nota {nota:.1f}" + (f" -> reescribir: {consejo[:90]}" if reescribir else ""))
            if reescribir:
                continue
            if nota <= 4:  # matemática mal: no se publica nunca
                continue
            g = _normalizar(g)
            break
        except LimiteDiario:
            raise
        except (KeyError, TypeError, RuntimeError) as e:
            print(f"[guion] intento {intento + 1} falló: {type(e).__name__}: {str(e)[:120]}")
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
    g["fondo"] = "clip" if clips_de_fondo() else "formulas"
    g["hook"] = g["escenas"][0]["narracion"][:140]
    gancho = _texto(g.get("descripcion")) or titulo
    g["descripcion"] = descripcion(k + 1, n, gancho)
    fijos = (["enestepueblo"] if fmt == "pueblo" else []) + ["matematica", "aprendeentiktok"]
    g["hashtags"] = ([h for h in g.get("hashtags", []) if h.lower() not in fijos][:3] + fijos)[:5]
    guardar("ultimo_guion.json", g)
    act["hechas"] = k + 1
    act["resumenes"].append(str(g.get("resumen", act["partes"][k]["idea"])))
    if act["hechas"] >= n:
        est["usados"].append(act["tema"])
    est["actual"] = act
    guardar("series.json", est)
    return g
