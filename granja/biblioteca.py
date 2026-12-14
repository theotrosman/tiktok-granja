"""Biblioteca de videos escritos a mano (cursos completos con humor ácido), pensados para mezclarse con los que genera Groq.

    python main.py biblioteca          # renderiza el siguiente de la lista a la cola
    python main.py biblioteca todos    # renderiza todos los que falten

La granja (`correr`) también toma uno de acá cada tanto, así salen intercalados con los generados. El progreso queda en
state/biblioteca.json. Cada curso enseña el tema por caminos distintos: intuición, definición, tabla de reglas, trucos.
"""
import json
import random

from . import config, render

ESTADO = config.ESTADO / "biblioteca.json"
CIELOS = ("dia", "noche", "rojo")


def e(narracion, visual, **extra):
    return {"narracion": narracion, "visual": visual, **extra}


def P3(cielo="dia", camara="frente", acc="saluda", n=3, **k):
    return {"tipo": "pueblo3d", "cielo": cielo, "camara": camara, "accion": acc, "personajes": n, **k}


def ec(*lineas):
    return {"tipo": "ecuacion", "lineas": list(lineas)}


def tg(expr, a=-1, b=4):
    return {"tipo": "tangente", "expr": expr, "xmin": a, "xmax": b}


def rie(expr, a, b):
    return {"tipo": "riemann", "expr": expr, "xmin": a, "xmax": b, "a": a, "b": b}


def tx(t):
    return {"tipo": "texto_grande", "texto": t}


def pers(m, etiqueta):
    return {"tipo": "personas", "total": 10, "marcadas": m, "etiqueta": etiqueta}


def lista(*items):
    return {"tipo": "lista", "items": list(items)}


def cuenta(txt):
    return {"tipo": "cuenta", "desde": 5, "texto": txt}


HERO = [{"x": -1.6, "z": 0.5, "accion": "señala"}, {"x": 3.0, "z": 0.5, "accion": "asusta"}, {"x": -4.2, "z": 1.5, "accion": "asusta"}]
B0 = {"izq": 3, "caja_x": True, "der": 11, "peso_izq": 11, "peso_der": 11}
B1 = {"izq": 0, "caja_x": True, "der": 11, "peso_izq": 8, "peso_der": 11, "antes": B0}
B2 = {"izq": 0, "caja_x": True, "der": 8, "peso_izq": 8, "peso_der": 8, "antes": B1, "izq_txt": "x", "der_txt": "8"}


def curso(tema, tags, partes):
    n = len(partes)
    out = []
    for k, (titulo, gancho, escenas) in enumerate(partes, 1):
        out.append({"id": f"{tema}-{k}", "titulo": titulo, "descripcion": f"Parte {k}/{n} · {gancho}"[:100], "hashtags": tags + ["matematica", "aprendeentiktok"],
                    "parte": (k, n), "tema": tema, "hook": gancho, "formato": "biblioteca", "escenas": escenas,
                    "voz": ["es-MX-JorgeNeural", "es-UY-MateoNeural", "es-ES-AlvaroNeural", "es-CO-GonzaloNeural"][k % 4], "velocidad": "+12%", "tono": "+0Hz"})
    return out


GUIONES = (
    curso("derivadas", ["derivadas", "universidad"], [
        ("En este pueblo nadie sabe derivar, excepto yo", "Nadie sabía derivar. Un puente y un monstruo lo cambiaron todo.", [
            e("En este pueblo nadie sabe derivar. Excepto yo.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "señala"}, {"x": 3.4, "z": 2.5, "accion": "rie"}, {"x": -3.4, "z": 2.5, "accion": "rie"}], cartel="NADIE SABE DERIVAR"), sfx_fin="huss"),
            e("Por eso me dicen el boludo de las fórmulas.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado"}, {"x": 3.2, "z": 3, "accion": "rie"}, {"x": -3.2, "z": 3, "accion": "rie"}])),
            e("Un martes apareció un monstruo. Cada segundo venía más rápido.", P3("rojo", ["monstruo", "hombro"], personajes=HERO, monstruo={"z0": 64, "z1": 44, "acelera": True, "ruge": True})),
            e("Nos separaba un puente que aguantaba hasta cinco metros por segundo.", P3("rojo", ["general", "puente"], personajes=HERO, cartel="PUENTE MAX 5 M/S")),
            e("El intendente llamó a expertos: un economista, un abogado y un vendedor de seguros.", P3("rojo", ["general", "primer"], personajes=[{"x": -2.8, "z": 1.5, "accion": "parado"}, {"x": 0, "z": 2.5, "accion": "señala"}, {"x": 2.8, "z": 1.5, "accion": "saluda"}], cartel="COMITE DE EXPERTOS")),
            e("El economista dijo que se frenaba solo. El abogado no opinó. El otro nos vendió un seguro. Pelotudos.", P3("rojo", "orbita", personajes=[{"x": -2.8, "z": 1.5, "accion": "rie"}, {"x": 0, "z": 2.5, "accion": "parado"}, {"x": 2.8, "z": 1.5, "accion": "saluda"}]), sfx_fin="bruh"),
            e("Rendí Análisis tres veces. El profe decía que algún día me iba a servir. Qué bronca.", P3("rojo", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado"}])),
            e("Su posición sigue x al cuadrado: cada segundo avanza más.", {"tipo": "grafico", "expr": "x**2", "xmin": 0, "xmax": 4, "area": False}),
            e("La velocidad es la derivada: la pendiente de la tangente.", tg("x**2", 0, 4)),
            e("Bajás el exponente y multiplicás: dos x.", ec("f(x) = x²", "f'(x) = 2x")),
            e("En el puente, x vale tres: seis metros por segundo. Más de cinco.", ec("f'(3) = 2·3 = 6", "6 > 5  →  se rompe")),
            e("Así que lo esperamos del otro lado.", P3("rojo", ["puente", "hombro"], personajes=HERO, monstruo={"z0": 44, "z1": 33})),
            e("El puente se partió y el monstruo se fue al río.", P3("rojo", ["puente", "rio"], personajes=HERO, monstruo={"z0": 33, "z1": 28, "cae": True, "ruge": True}, puente="rompe"), sfx="hook_vineboom"),
            e("El comité se llevó el crédito. El seguro no cubría ríos.", P3("dia", ["general", "primer"], personajes=[{"x": -2.8, "z": 1.5, "accion": "baila"}, {"x": 0, "z": 1, "accion": "parado"}, {"x": 2.8, "z": 1.5, "accion": "baila"}]), sfx_fin="fahhh"),
            e("El noventa por ciento olvida bajar el exponente. Y después lloran.", pers(9, "se olvidan del exponente")),
            e("Derivá x al cubo y comentá. Si fallás, el próximo puente lo cruzás vos, boludo.", cuenta("f(x) = x³  f'(x) = ?")),
        ]),
        ("Derivar por definición: el radar que no sabía derivar", "Pusieron un radar en la calle principal. Medía mal. Y el abogado lo aprovechó.", [
            e("En este pueblo pusieron un radar. Multa si pasás a más de cuarenta.", P3("dia", ["general", "orbita"], personajes=[{"x": 0, "z": 2, "accion": "parado"}], cartel="RADAR MAX 40"), sfx_fin="huss"),
            e("El radar medía la velocidad media: dos fotos, cien metros, y dividía.", P3("dia", ["lateral", "general"], personajes=[{"x": -1.5, "z": 2, "accion": "llega"}])),
            e("El abogado lo descubrió y empezó a ir a ochenta entre foto y foto. Frenaba justo para la segunda.", P3("dia", ["general", "bajo"], personajes=[{"x": 0, "z": 1, "accion": "llega"}, {"x": 3.4, "z": 2, "accion": "asusta"}])),
            e("Promedio: treinta y ocho. Legal. Hijo de puta.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("El problema es medir entre dos puntos lejanos: eso es la pendiente de una recta secante.", tg("x**2", 0, 4)),
            e("Su pendiente es lo que cambió dividido el tiempo que pasó.", ec("f(x+h) − f(x)", "─────────────", "h")),
            e("Si achicás h, los puntos se acercan y la medida se vuelve exacta.", ec("(x+h)² − x²", "= 2xh + h²")),
            e("Dividís por h: dos x más h. Y con h tendiendo a cero, queda dos x.", ec("lim h→0 (2x + h)", "= 2x")),
            e("Eso es la derivada por definición: la velocidad en un instante, no en promedio.", ec("f'(x) = lim h→0", "[f(x+h) − f(x)] / h")),
            e("Le pusimos al radar fotos cada milésima de segundo. Velocidad instantánea.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "señala"}], cartel="RADAR MAX 40")),
            e("Al abogado le llegaron catorce multas. Apeló las catorce.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta"}], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Desafío: derivá x al cubo por definición y comentá qué te queda.", cuenta("(x+h)³ − x³ = ?")),
        ]),
        ("Derivar por tabla: la consultora del comité quebró", "El comité abrió una consultora de derivadas. Yo abrí un puesto enfrente con una tabla.", [
            e("Después del monstruo, el comité abrió una consultora: cien mil pesos por derivada, un mes de demora.", P3("dia", ["general", "orbita"], personajes=[{"x": 1.7, "z": 4, "accion": "saluda"}], comercios={"izq": "CONSULTORA COMITE", "der": "DERIVADAS AL PASO", "izq_n": [12, 12], "der_n": [1, 1]}), sfx_fin="huss"),
            e("Yo abrí un puesto enfrente. Derivadas al paso, con una tabla pegada en la pared.", P3("dia", ["primer", "general"], personajes=[{"x": -1.7, "z": 4, "accion": "señala"}], comercios={"izq": "CONSULTORA COMITE", "der": "DERIVADAS AL PASO", "izq_n": [12, 10], "der_n": [1, 4]})),
            e("Regla uno: x a la n. Bajás la n y le restás uno al exponente.", ec("(xⁿ)' = n·xⁿ⁻¹")),
            e("Regla dos: seno pasa a coseno. Coseno pasa a menos seno.", ec("(sen x)' = cos x", "(cos x)' = −sen x")),
            e("Regla tres: e a la x se deriva y queda igual. Ni se inmuta.", ec("(eˣ)' = eˣ")),
            e("Regla cuatro: logaritmo natural de x pasa a uno sobre x.", ec("(ln x)' = 1/x")),
            e("Y las constantes dan cero. Como la consultora, a fin de mes.", ec("(5)' = 0")),
            e("Ejemplo: tres x a la cuarta más seno. Una regla para cada parte.", ec("f(x) = 3x⁴ + sen x", "f'(x) = 12x³ + cos x")),
            e("En una semana tenía la fila hasta la esquina. La consultora, al economista.", P3("dia", ["orbita", "general"], personajes=[{"x": -1.7, "z": 4, "accion": "baila"}, {"x": 1.7, "z": 4, "accion": "parado"}], comercios={"izq": "CONSULTORA COMITE", "der": "DERIVADAS AL PASO", "izq_n": [4, 0], "der_n": [10, 40]})),
            e("Quebraron. El del seguro les vendió un seguro contra quiebras. No cubría quiebras.", P3("rojo", "primer", personajes=[{"x": -2.6, "z": 1.5, "accion": "asusta"}, {"x": 0.4, "z": 1, "accion": "rie"}]), sfx_fin="fahhh"),
            e("Desafío: derivá e a la x más tres x al cuadrado. Comentá.", cuenta("f(x) = eˣ + 3x²")),
        ]),
        ("Regla de la cadena: el monstruo tenía otro adentro", "Le ganamos al monstruo. Y de adentro salió otro más chico.", [
            e("Una noche el monstruo volvió. Esta vez lo hicimos explotar en la entrada del pueblo.", P3("noche", ["monstruo", "hombro"], personajes=HERO, monstruo={"z0": 34, "z1": 16, "explota": True, "esc": 1.5}), sfx="huss"),
            e("Festejamos tres segundos. Del humo salió otro, más chico. Adentro tenía otro monstruo.", P3("noche", ["monstruo", "primer"], personajes=HERO, monstruo={"z0": 18, "z1": 12, "esc": 0.8, "ruge": True})),
            e("Era una muñeca rusa con dientes. La puta madre.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "asusta"}]), sfx_fin="bruh"),
            e("Para estos casos está la regla de la cadena: una función adentro de otra.", ec("f(x) = sen(x²)")),
            e("Primero derivás la de afuera, sin tocar la de adentro.", ec("[sen( ▢ )]' = cos( ▢ )")),
            e("Después multiplicás por la derivada de la de adentro.", ec("(x²)' = 2x")),
            e("Junto: coseno de x al cuadrado por dos x. De afuera hacia adentro, capa por capa.", ec("f'(x) = cos(x²)·2x")),
            e("Le aplicamos lo mismo al chiquito, capa por capa, y explotó también. Adentro ya no había nada.", P3("noche", ["monstruo", "orbita"], personajes=HERO, monstruo={"z0": 12, "z1": 10, "explota": True, "esc": 0.8})),
            e("El comité declaró la victoria. No estaban, pero la declararon.", P3("dia", ["general", "primer"], personajes=[{"x": -2.6, "z": 1.5, "accion": "baila"}, {"x": 0, "z": 1, "accion": "parado"}, {"x": 2.6, "z": 1.5, "accion": "baila"}], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Ocho de cada diez se olvidan de multiplicar por la de adentro.", pers(8, "olvidan la derivada de adentro")),
            e("Desafío: derivá e a la dos x. Si te da e a la dos x, volvé a ver el video.", cuenta("f(x) = e²ˣ  f'(x) = ?")),
        ]),
    ]),
    curso("integrales", ["integrales", "universidad"], [
        ("El pueblo cobra impuestos por área y nadie sabe integrar", "Ahora el economista es recaudador y cobra por metro cuadrado. Mi terreno es curvo.", [
            e("El economista del comité ahora es recaudador. Cobra impuestos por metro cuadrado.", P3("dia", ["general", "primer"], personajes=[{"x": -2.4, "z": 1.5, "accion": "señala"}, {"x": 1.4, "z": 1, "accion": "parado"}], cartel="IMPUESTO POR M2", edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("Mi terreno tiene un borde curvo. Él lo midió con una regla y me cobró doce.", P3("rojo", ["orbita", "primer"], personajes=[{"x": -2.4, "z": 1.5, "accion": "rie"}, {"x": 1.4, "z": 1, "accion": "asusta"}])),
            e("Doce. Por un terreno que yo sabía que era más chico. Hijo de puta.", P3("rojo", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado"}]), sfx_fin="bruh"),
            e("El borde sigue x al cuadrado, de cero a tres. Lo que pago es el área de abajo.", {"tipo": "grafico", "expr": "x**2", "xmin": 0, "xmax": 3, "area": True}),
            e("Idea: lo llenás de rectángulos. Base por altura, fácil.", rie("x**2", 0, 3)),
            e("Mientras más finos, menos sobra. Con infinitos rectángulos, el error es cero.", rie("x**2", 0, 3)),
            e("Esa suma infinita es la integral. Y da nueve, no doce.", ec("∫₀³ x² dx = 9")),
            e("Fui con la cuenta a la municipalidad. Me devolvieron tres pesos y un sermón.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "baila"}, {"x": -3, "z": 2.5, "accion": "rie"}], edificio="MUNICIPALIDAD")),
            e("Al resto del pueblo le siguen cobrando doce. Nadie sabe integrar.", pers(9, "pagan de más")),
            e("Desafío: calculá el área bajo x, de cero a cuatro. Comentá cuánto te cobran.", cuenta("∫₀⁴ x dx = ?")),
        ]),
        ("La inundación: integrar por definición", "El río se desbordó y el comité quería saber cuánta agua entró. Tenían el caudal de cada hora.", [
            e("Llovió tres días. El río se desbordó y entró agua al pueblo.", P3("noche", ["rio", "puente"], personajes=HERO), sfx_fin="huss"),
            e("El comité quería saber cuánta agua entró. Tenían una planilla: el caudal de cada hora.", P3("noche", ["general", "primer"], personajes=[{"x": -2.6, "z": 1.5, "accion": "parado"}, {"x": 0, "z": 2.5, "accion": "señala"}, {"x": 2.6, "z": 1.5, "accion": "parado"}], cartel="COMITE DE CRISIS", edificio="MUNICIPALIDAD")),
            e("El economista sumó los caudales. Le dio cualquier cosa, como siempre.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("Cada hora es una tira: caudal por tiempo da el agua de esa hora.", rie("x**2", 0, 3)),
            e("Sumás las tiras. Es una aproximación: dentro de cada hora el caudal cambia.", ec("S(n) = Σ f(x)·Δx")),
            e("Si medís cada minuto, cada segundo, las tiras se afinan y el error se achica.", rie("x**2", 0, 3)),
            e("Cuando n tiende a infinito, la suma se vuelve exacta. Eso es la integral, por definición.", ec("∫ f(x) dx =", "lim n→∞  S(n)")),
            e("Resultado: entraron nueve millones de litros. El comité pidió una segunda opinión. A mí.", P3("dia", ["orbita", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}, {"x": -3, "z": 2.5, "accion": "asusta"}])),
            e("Casi nadie lo hace a mano: para eso está la tabla. Pero la idea es esta.", pers(8, "no saben de dónde sale")),
            e("Desafío: si medís cada hora durante un día, ¿cuántos rectángulos sumás? Comentá.", cuenta("n = ?")),
        ]),
        ("El juicio de la constante C", "Me hicieron juicio por una integral. Decían que estaba incompleta.", [
            e("El abogado del comité me hizo juicio. Decía que mi integral estaba incompleta.", P3("dia", ["general", "primer"], personajes=[{"x": -2.6, "z": 1.5, "accion": "señala"}, {"x": 1, "z": 1, "accion": "parado"}], edificio="TRIBUNAL"), sfx_fin="huss"),
            e("Por una vez, el pelotudo tenía razón: me había olvidado la C.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "asusta"}]), sfx_fin="bruh"),
            e("Integrar por tabla es derivar al revés. x a la n: subís el exponente y dividís.", ec("∫ xⁿ dx =", "xⁿ⁺¹/(n+1) + C")),
            e("Coseno se integra en seno. Y e a la x, otra vez, queda igual.", ec("∫ cos x dx = sen x + C", "∫ eˣ dx = eˣ + C")),
            e("Ejemplo: tres x al cuadrado. Subís a tres, dividís por tres: x al cubo.", ec("∫ 3x² dx = x³ + C")),
            e("¿Y la C? x al cubo más siete y x al cubo menos dos tienen la misma derivada.", ec("(x³ + 7)' = 3x²", "(x³ − 2)' = 3x²")),
            e("Al derivar, la constante se pierde. Al integrar no sabés cuál era, así que ponés C.", ec("∫ 3x² dx = x³ + C")),
            e("Perdí el juicio. Me condenaron a escribir más C mil veces.", P3("rojo", ["orbita", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}, {"x": -2.8, "z": 2, "accion": "baila"}], cartel="CULPABLE", edificio="TRIBUNAL")),
            e("Ocho de cada diez la olvidan en el parcial. Y el profe la cobra con gusto.", pers(8, "se olvidan de la C")),
            e("Desafío: integrá cuatro x al cubo. Sin la C no vale.", cuenta("∫ 4x³ dx = ?")),
        ]),
        ("Integral por sustitución: la fiesta de disfraces", "El comité organizó una fiesta de disfraces. El del seguro vino disfrazado de persona honesta.", [
            e("En este pueblo el comité organizó una fiesta de disfraces.", P3("noche", ["general", "orbita"], personajes=[{"x": -2.6, "z": 1.5, "accion": "baila"}, {"x": 0, "z": 2.5, "accion": "baila"}, {"x": 2.6, "z": 1.5, "accion": "baila"}], cartel="FIESTA DE DISFRACES", edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("El del seguro vino disfrazado de persona honesta. Nadie lo reconoció.", P3("noche", ["primer", "general"], personajes=[{"x": 0, "z": 1, "accion": "saluda"}, {"x": -3, "z": 2.5, "accion": "rie"}])),
            e("Vendió cuarenta pólizas antes del postre. La puta madre.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "baila"}]), sfx_fin="bruh"),
            e("Las integrales también se disfrazan. Mirá esta: dos x por coseno de x al cuadrado.", ec("∫ 2x·cos(x²) dx")),
            e("El truco es ponerle nombre a lo de adentro. u igual x al cuadrado.", ec("u = x²")),
            e("Derivás: du es dos x dx. Justo lo que sobraba afuera.", ec("du = 2x dx")),
            e("Reemplazás y queda coseno de u, que se integra en seno de u.", ec("∫ cos u du = sen u + C")),
            e("Y le sacás el disfraz: u vuelve a ser x al cuadrado.", ec("= sen(x²) + C")),
            e("Hicimos lo mismo con el del seguro: le sacamos la máscara delante de todos.", P3("noche", ["orbita", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta"}, {"x": -2.8, "z": 2, "accion": "señala"}, {"x": 2.8, "z": 2, "accion": "señala"}])),
            e("Debajo tenía otra máscara. Y un seguro contra desenmascaramientos.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="fahhh"),
            e("Desafío: integrá tres x al cuadrado por e a la x al cubo. Elegí bien la u.", cuenta("∫ 3x²·e^(x³) dx")),
        ]),
    ]),
    curso("exponenciales", ["exponenciales", "universidad"], [
        ("Dos comercios se pelean y gana el que sabe exponenciales", "El kiosco sumaba un cliente por día. El almacén los duplicaba. Adiviná quién ganó.", [
            e("En este pueblo había dos comercios enfrentados. Y una guerra a muerte.", P3("dia", "general", "asusta", n=3, comercios={"izq": "KIOSCO DON BETO", "der": "ALMACÉN SIGMA", "izq_n": [3, 3], "der_n": [1, 1]}, cartel="GUERRA COMERCIAL"), sfx_fin="huss"),
            e("Don Beto, del kiosco, sumaba un cliente nuevo por día. Se sentía un genio del marketing.", P3("dia", "primer", "baila", n=2, comercios={"izq": "KIOSCO DON BETO", "der": "ALMACÉN SIGMA", "izq_n": [3, 8], "der_n": [1, 2]})),
            e("El almacén Sigma, en cambio, duplicaba sus clientes cada día. Uno, dos, cuatro, ocho.", P3("dia", "orbita", "salta", n=3, comercios={"izq": "KIOSCO DON BETO", "der": "ALMACÉN SIGMA", "izq_n": [8, 9], "der_n": [2, 16]})),
            e("A la semana, el kiosco tenía diez clientes. El almacén, ciento veintiocho. Beto casi se desmaya.", P3("rojo", "crash", "asusta", n=4, comercios={"izq": "KIOSCO DON BETO", "der": "ALMACÉN SIGMA", "izq_n": [9, 10], "der_n": [16, 40]})),
            e("El pueblo entero se mudó al almacén. Beto quedó de decoración.", P3("rojo", "inclinado", "corre", n=4, comercios={"izq": "KIOSCO DON BETO", "der": "ALMACÉN SIGMA", "izq_n": [10, 2], "der_n": [40, 40]})),
            e("Y ahora en serio: lo de Beto es una función lineal. Suma lo mismo cada día.", ec("Beto: y = 3 + x")),
            e("Lo del almacén es exponencial. Multiplica por lo mismo cada día.", ec("Sigma: y = 2ˣ")),
            e("Al principio parece igual. Pero después, el exponencial despega y no vuelve más.", {"tipo": "grafico", "expr": "2**x", "xmin": 0, "xmax": 6, "area": False}),
            e("La clave: en el exponente está la variable. Eso es todo el truco.", ec("f(x) = aˣ", "a > 1  →  crece")),
            e("El noventa por ciento cree que crece parejo, como el kiosco.", pers(9, "creen que crece parejo")),
            e("Desafío: si el almacén duplica cada día, ¿cuántos clientes hay el día diez? Comentá.", cuenta("2¹⁰ = ?")),
        ]),
        ("Logaritmos: el truco para deshacer un exponente", "El logaritmo es el pedido de devolución de un exponente.", [
            e("Un logaritmo es el servicio de devoluciones de los exponentes.", P3("noche", "orbita", "rie", cartel="DEVOLUCIONES"), sfx_fin="huss"),
            e("Tenés dos a la x igual a ocho. ¿Cuánto vale x? Nadie sabe. Panico.", P3("rojo", "crash", "asusta", n=4)),
            e("La pregunta es: ¿a qué número hay que elevar el dos para llegar a ocho?", ec("2ˣ = 8", "x = ?")),
            e("Esa pregunta tiene nombre: logaritmo en base dos de ocho.", ec("x = log₂ 8")),
            e("Dos al cubo da ocho. Entonces el logaritmo es tres.", ec("2³ = 8", "log₂ 8 = 3")),
            e("Es la operación inversa: el logaritmo deshace el exponente, como un ctrl z.", P3("dia", "primer", "baila")),
            e("El logaritmo de uno siempre es cero, en cualquier base. Anotalo.", ec("log a 1 = 0")),
            e("Se usa para terremotos, decibeles y el pH. Cada punto, diez veces más.", pers(8, "se confunden la escala")),
            e("Desafío: calculá logaritmo en base diez de mil. Comentá.", cuenta("log₁₀ 1000 = ?")),
        ]),
    ]),
    curso("límites", ["limites", "analisis"], [
        ("En este pueblo el límite de velocidad es acercarse sin tocar", "En este pueblo está prohibido tocar el cero. Solo se puede acercar.", [
            e("En este pueblo está prohibido tocar el cero. Solo podés acercarte.", P3("dia", "frente", "salta", cartel="PROHIBIDO TOCAR EL CERO"), sfx="huss"),
            e("Beto se acercó a la pared cada vez más. Medio metro, un cuarto, un octavo.", P3("dia", "cerca", "corre", n=2)),
            e("Nunca la tocó, pero se acercó tanto que el pueblo dijo: llegó.", P3("noche", "alto", "baila", n=4)),
            e("Eso es un límite: a dónde va una función cuando te acercás, sin tocar.", {"tipo": "grafico", "expr": "x**2", "xmin": -2, "xmax": 3, "area": False}),
            e("Ejemplo: tomá x cuadrado menos cuatro, sobre x menos dos. En x igual a dos, cero sobre cero. Error.", ec("(x² − 4)/(x − 2)", "x = 2 → 0/0 ¡BOOM!")),
            e("Pero acercándote, factorizás: x menos dos se cancela.", ec("(x−2)(x+2)/(x−2)", "= x + 2")),
            e("Entonces el límite cuando x tiende a dos es cuatro.", ec("lim x→2  = 4")),
            e("El agujero está ahí, pero la función apunta al cuatro igual.", pers(8, "dicen que no existe")),
            e("Desafío: límite de x cuadrado menos nueve sobre x menos tres. Comentá.", cuenta("lim x→3 (x²−9)/(x−3)")),
        ]),
    ]),
    curso("ecuaciones", ["ecuaciones", "secundaria"], [
        ("En este pueblo la balanza manda", "En este pueblo, la balanza siempre tiene que estar equilibrada.", [
            e("En este pueblo, la balanza siempre tiene que estar equilibrada.", P3("dia", "orbita", "saluda", balanza=B0, cartel="SIEMPRE EQUILIBRADA")),
            e("De un lado, una caja x y tres cubos. Del otro, once. Está perfecta.", P3("dia", "frente", "baila", n=2, balanza=B0)),
            e("Hasta que el pelotudo de Beto sacó tres cubos de un solo lado.", P3("dia", "cerca", "rie", balanza=B1)),
            e("La balanza se rompió y el pueblo entró en pánico.", P3("noche", "alto", "asusta", n=5, balanza=B1)),
            e("Beto explotó. Mierda, qué desastre.", P3("rojo", "frente", "explota")),
            e("Era joda. Vamos a estudiar un poquito.", tx("Era joda")),
            e("Tenés x más tres igual a once. ¿Cuánto vale x?", ec("x + 3 = 11", "x = ?")),
            e("La ley: lo que le hacés a un lado, se lo hacés al otro. Sacá tres de los dos.", P3("dia", "orbita", "salta", n=2, balanza=B2)),
            e("Quedó equilibrada. La caja pesa ocho.", ec("x + 3 − 3 = 11 − 3", "x = 8")),
            e("El error del noventa por ciento: tocar un solo lado.", pers(9, "tocan un solo lado")),
            e("Desafío: x más siete igual a veinte. Comentá cuánto vale x.", cuenta("x + 7 = 20  ¿x?")),
        ]),
    ]),
    curso("Pitágoras", ["pitagoras", "secundaria"], [
        ("Pitágoras: el teorema que usan los albañiles desde hace 4000 años", "Pitágoras no inventó el teorema. Se lo robó a los albañiles y le puso su nombre.", [
            e("Pitágoras no inventó el teorema. Se lo robó a los albañiles y le puso su nombre.", P3("dia", "orbita", "rie", cartel="TEOREMA ROBADO"), sfx="huss"),
            e("Solo vale para triángulos con un ángulo recto: la esquina de una mesa.", {"tipo": "figura", "forma": "triangulo", "etiquetas": ["3", "4", "?"]}),
            e("Los dos lados cortos son los catetos. El largo, enfrente del ángulo recto, es la hipotenusa.", {"tipo": "figura", "forma": "triangulo", "etiquetas": ["cateto", "cateto", "hipotenusa"]}),
            e("La regla: cateto al cuadrado más cateto al cuadrado es hipotenusa al cuadrado.", ec("a² + b² = c²")),
            e("Con tres y cuatro: nueve más dieciséis son veinticinco.", ec("3² + 4² = 25")),
            e("La raíz de veinticinco es cinco. La hipotenusa mide cinco.", ec("c = √25 = 5")),
            e("Así los albañiles chequean que una pared esté derecha sin escuadra.", P3("dia", "frente", "baila", n=3, cartel="3 - 4 - 5")),
            e("El error clásico: sumar los lados sin elevarlos al cuadrado.", pers(7, "suman sin elevar al cuadrado")),
            e("Desafío: catetos cinco y doce. Comentá cuánto mide la hipotenusa.", cuenta("5² + 12² = c²  ¿c?")),
        ]),
    ]),
    curso("probabilidad", ["probabilidad", "secundaria"], [
        ("Por qué perdés siempre: la probabilidad explicada con un dado", "Si tirás un dado seis veces, no sale un seis. Matemáticamente, sos un ingenuo.", [
            e("Si tirás un dado seis veces, no te sale un seis. Matemáticamente, sos un ingenuo.", P3("noche", "orbita", "rie", cartel="EL DADO MIENTE"), sfx="huss"),
            e("La probabilidad es casos favorables sobre casos posibles.", ec("P = favorables / posibles")),
            e("En un dado hay seis casos. Un solo seis. Entonces un sexto.", {"tipo": "simulacion", "que": "dado"}),
            e("Un sexto es dieciséis por ciento. No es tan alto como creías.", ec("1/6 ≈ 16,7%")),
            e("Tirá dos veces: la chance de al menos un seis es la resta de perder dos veces.", ec("1 − (5/6)² ≈ 30,6%")),
            e("Y cada tirada es independiente. El dado no se acuerda de nada, a diferencia de tu ex.", P3("rojo", "frente", "asusta", n=2)),
            e("Falacia del apostador: pensar que después de cinco rojos toca negro.", pers(9, "creen que ya le toca")),
            e("Desafío: la chance de sacar dos seises seguidos. Comentá tu cuenta.", cuenta("(1/6)·(1/6) = ?")),
        ]),
    ]),
)
LISTA = [g for c in GUIONES for g in c]


def _hechos():
    return set(json.loads(ESTADO.read_text())) if ESTADO.exists() else set()


def pendientes():
    hechos = _hechos()
    return [g for g in LISTA if g["id"] not in hechos]


def siguiente():
    """Renderiza el siguiente guion de la biblioteca (respeta el orden de las partes). Devuelve la ruta o None."""
    p = pendientes()
    if not p:
        return None
    g = dict(p[0])
    g["fondo"] = "clip" if render.clips_de_fondo() else "formulas"
    ruta = render.renderizar(g)
    ESTADO.write_text(json.dumps(sorted(_hechos() | {g["id"]})))
    print(f"[biblioteca] {g['id']} -> {ruta.name}")
    return ruta
