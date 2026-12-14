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
        ("Dos comercios en guerra: gana el que sabe exponenciales", "El economista abrió un kiosco que crecía de a uno. Yo abrí uno que duplicaba.", [
            e("En este pueblo hay dos comercios enfrentados. Y se odian.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "parado"}, {"x": -1.7, "z": 4, "accion": "parado"}], comercios={"izq": "KIOSCO ECONOMISTA", "der": "ALMACEN DE LA ESQUINA", "izq_n": [3, 3], "der_n": [1, 1]}), sfx_fin="huss"),
            e("El economista prometió crecimiento sostenido: un cliente nuevo por día.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "señala"}], comercios={"izq": "KIOSCO ECONOMISTA", "der": "ALMACEN DE LA ESQUINA", "izq_n": [3, 8], "der_n": [1, 2]})),
            e("Yo puse una regla: cada cliente trae a otro. Uno, dos, cuatro, ocho.", P3("dia", "general", personajes=[{"x": -1.7, "z": 4, "accion": "señala"}], comercios={"izq": "KIOSCO ECONOMISTA", "der": "ALMACEN DE LA ESQUINA", "izq_n": [8, 9], "der_n": [2, 16]})),
            e("A la semana él tenía diez clientes. Yo, ciento veintiocho.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "asusta"}, {"x": -1.7, "z": 4, "accion": "baila"}], comercios={"izq": "KIOSCO ECONOMISTA", "der": "ALMACEN DE LA ESQUINA", "izq_n": [9, 10], "der_n": [16, 40]})),
            e("Dijo que era una burbuja. La burbuja le compró el kiosco.", P3("rojo", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("Lo del economista es lineal: suma lo mismo cada día.", ec("kiosco: y = 3 + x")),
            e("Lo mío es exponencial: multiplica por lo mismo cada día.", ec("almacén: y = 2ˣ")),
            e("Al principio parecen iguales. Después la exponencial despega y no vuelve.", {"tipo": "grafico", "expr": "2**x", "xmin": 0, "xmax": 7, "area": False}),
            e("La clave: la variable está en el exponente.", ec("f(x) = aˣ", "a > 1  →  crece")),
            e("Nueve de cada diez creen que todo crece parejo. Por eso el economista tiene trabajo.", pers(9, "creen que crece parejo")),
            e("Desafío: si duplicás cada día, ¿cuántos clientes tenés el día diez?", cuenta("2¹⁰ = ?")),
        ]),
        ("Logaritmos: el terremoto que el comité midió mal", "Hubo un terremoto de 6. El comité dijo que era el doble que uno de 3. Pelotudos.", [
            e("En este pueblo hubo un terremoto. Magnitud seis.", P3("rojo", ["general", "grua"], personajes=[{"x": -2.6, "z": 1.5, "accion": "asusta"}, {"x": 0, "z": 2.5, "accion": "cae"}, {"x": 2.6, "z": 1.5, "accion": "asusta"}]), sfx_fin="huss"),
            e("El comité tranquilizó a todos: el del año pasado fue de tres, así que este es el doble.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1.5, "accion": "señala"}], edificio="MUNICIPALIDAD", cartel="SOLO EL DOBLE")),
            e("Los pelotudos no saben que la escala es logarítmica.", P3("rojo", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado"}]), sfx_fin="bruh"),
            e("Cada punto de la escala es diez veces más. De tres a seis hay tres puntos.", ec("10 · 10 · 10 = 1000")),
            e("Fue mil veces más fuerte. No el doble.", ec("10³ = 1000")),
            e("El logaritmo responde: ¿a qué número elevo el diez para llegar a mil?", ec("10ˣ = 1000", "x = log₁₀ 1000")),
            e("Diez al cubo es mil. El logaritmo es tres.", ec("log₁₀ 1000 = 3")),
            e("El logaritmo deshace el exponente, como un control zeta.", ec("log₂ 8 = 3", "porque 2³ = 8")),
            e("El abogado demandó al terremoto. Perdió: el terremoto tenía mejor abogado.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "señala"}], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Desafío: logaritmo en base dos de treinta y dos. Comentá.", cuenta("log₂ 32 = ?")),
        ]),
    ]),
    curso("límites", ["limites", "analisis"], [
        ("Límites: el puente nuevo tenía un agujero", "La constructora del abogado hizo un puente nuevo. Le faltaba una tabla. Justo una.", [
            e("En este pueblo la constructora del abogado hizo un puente nuevo.", P3("dia", ["puente", "general"], personajes=HERO, puente="hueco"), sfx_fin="huss"),
            e("Le faltaba una tabla. Una sola, justo en el medio.", P3("dia", ["puente_alto", "puente"], personajes=HERO, puente="hueco", cartel="PUENTE NUEVO")),
            e("El abogado dijo que era un puente con mucha personalidad.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("Las funciones también tienen agujeros. Mirá: x cuadrado menos cuatro, sobre x menos dos.", ec("f(x) = (x² − 4) / (x − 2)")),
            e("En x igual a dos da cero sobre cero. Ahí falta la tabla.", ec("f(2) = 0/0  →  no existe")),
            e("Pero el límite pregunta otra cosa: a dónde va el camino si te acercás al agujero.", ec("lim x→2  f(x) = ?")),
            e("Factorizás arriba: x menos dos por x más dos. Y se cancela el x menos dos.", ec("(x − 2)(x + 2) / (x − 2)", "= x + 2")),
            e("Ahora reemplazás: dos más dos, cuatro. El camino sigue a altura cuatro, aunque falte la tabla.", ec("lim x→2  = 2 + 2 = 4")),
            e("Le llevé la cuenta al abogado. Me facturó la consulta.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Desafío: límite de x cuadrado menos nueve sobre x menos tres, con x tendiendo a tres.", cuenta("lim x→3 (x²−9)/(x−3)")),
        ]),
    ]),
    curso("ecuaciones", ["ecuaciones", "secundaria"], [
        ("Ecuaciones: la caja sorpresa del vendedor de seguros", "El del seguro vendía cajas sorpresa en la feria. Una balanza descubrió qué había adentro.", [
            e("En este pueblo el vendedor de seguros puso un puesto en la feria. Cajas sorpresa.", P3("dia", ["general", "orbita"], personajes=[{"x": 0, "z": 1, "accion": "saluda"}], balanza=B0), sfx_fin="huss"),
            e("No decía qué tenían. Solo que la caja y tres pesas equilibraban once.", P3("dia", "general", personajes=[{"x": 0, "z": 1, "accion": "señala"}], balanza=B0)),
            e("Desconfiar del del seguro es la primera regla de este pueblo.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado"}]), sfx_fin="bruh"),
            e("Eso es una ecuación: x más tres igual a once.", ec("x + 3 = 11")),
            e("La ley de la balanza: lo que le hacés a un lado, se lo hacés al otro.", P3("dia", "general", personajes=[{"x": 0, "z": 1, "accion": "asusta"}], balanza=B1)),
            e("Saco tres de los dos lados. La balanza sigue equilibrada.", P3("dia", "general", personajes=[{"x": 0, "z": 1, "accion": "parado"}], balanza=B2)),
            e("Queda x igual a ocho. La caja pesaba ocho kilos.", ec("x + 3 − 3 = 11 − 3", "x = 8")),
            e("La abrimos: ocho kilos de pólizas. Ninguna cubría nada.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "rie"}, {"x": -3, "z": 2, "accion": "asusta"}]), sfx_fin="fahhh"),
            e("El error clásico: tocar un solo lado de la balanza.", pers(8, "tocan un solo lado")),
            e("Desafío: dos x más cinco igual a diecisiete. ¿Cuánto vale x?", cuenta("2x + 5 = 17")),
        ]),
    ]),
    curso("Pitágoras", ["pitagoras", "secundaria"], [
        ("Pitágoras: la municipalidad está torcida", "Con una soga y tres números descubrí que la municipalidad está torcida desde 1987.", [
            e("En este pueblo la municipalidad la construyó la empresa del abogado.", P3("dia", ["general", "grua"], personajes=[{"x": 0, "z": 2, "accion": "parado"}], edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("Yo sospechaba que estaba torcida. Me dijeron que era un estilo.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado"}]), sfx_fin="bruh"),
            e("Para saber si una esquina es recta solo hace falta Pitágoras.", {"tipo": "figura", "forma": "triangulo", "etiquetas": ["3", "4", "5"]}),
            e("Los lados cortos son los catetos. El largo, enfrente del ángulo recto, es la hipotenusa.", {"tipo": "figura", "forma": "triangulo", "etiquetas": ["cateto", "cateto", "hipotenusa"]}),
            e("Cateto al cuadrado más cateto al cuadrado es igual a hipotenusa al cuadrado.", ec("a² + b² = c²")),
            e("Marcás tres metros en una pared y cuatro en la otra. Nueve más dieciséis, veinticinco.", ec("3² + 4² = 9 + 16 = 25")),
            e("La raíz de veinticinco es cinco. Si la diagonal no mide cinco, la esquina está torcida.", ec("c = √25 = 5")),
            e("Medí: cinco metros con treinta. Torcida desde mil novecientos ochenta y siete.", P3("rojo", ["general", "primer"], personajes=[{"x": -2.4, "z": 1.5, "accion": "señala"}, {"x": 1.4, "z": 1, "accion": "asusta"}], edificio="MUNICIPALIDAD", cartel="5,30 M")),
            e("El abogado dijo que era una hipotenusa de autor. Y la cobró aparte.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="fahhh"),
            e("Desafío: catetos cinco y doce. ¿Cuánto mide la hipotenusa?", cuenta("5² + 12² = ?")),
        ]),
    ]),
    curso("probabilidad", ["probabilidad", "secundaria"], [
        ("Probabilidad: la lotería municipal", "El comité lanzó una lotería con un dado. Adiviná quién gana siempre.", [
            e("En este pueblo el comité lanzó la lotería municipal. Con un dado.", P3("noche", ["general", "orbita"], personajes=[{"x": -2.6, "z": 1.5, "accion": "baila"}, {"x": 0, "z": 2.5, "accion": "señala"}, {"x": 2.6, "z": 1.5, "accion": "baila"}], edificio="MUNICIPALIDAD", cartel="LOTERIA MUNICIPAL"), sfx_fin="huss"),
            e("Si sale seis, ganás el doble de lo que apostaste. Todo el pueblo hizo fila.", P3("noche", "general", personajes=[{"x": -2.6, "z": 2, "accion": "salta"}, {"x": 0, "z": 1, "accion": "salta"}, {"x": 2.6, "z": 2, "accion": "salta"}])),
            e("Yo hice la cuenta y me quedé en casa, como un amargo.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado"}]), sfx_fin="bruh"),
            e("Probabilidad: casos favorables sobre casos posibles.", ec("P = favorables / posibles")),
            e("Un dado tiene seis caras y un solo seis. Un sexto.", {"tipo": "simulacion", "que": "dado"}),
            e("Un sexto es dieciséis por ciento. Perdés cinco de cada seis veces.", ec("1/6 ≈ 16,7 %")),
            e("Si apostás seis veces, ganás una sola: cobrás dos y pusiste seis. Perdés cuatro.", ec("gano 2 − pago 6 = −4")),
            e("Y el dado no tiene memoria: que hayan salido cinco unos no hace más probable el seis.", pers(8, "creen que ya le toca")),
            e("La municipalidad recaudó para tres años. Y el economista lo llamó crecimiento.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "rie"}], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Desafío: ¿qué chance hay de sacar dos seis seguidos? Comentá.", cuenta("1/6 · 1/6 = ?")),
        ]),
    ]),
    curso("porcentajes", ["porcentajes", "secundaria"], [
        ("Porcentajes: la oferta del cincuenta por ciento", "El economista subió todo 50% y después anunció una rebaja del 50%. Quedó más barato que antes. Mentira.", [
            e("En este pueblo el economista abrió un almacén. Y anunció una oferta histórica.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "señala"}], comercios={"izq": "ALMACEN ECONOMISTA", "der": "VERDULERIA", "izq_n": [6, 6], "der_n": [6, 6]}), sfx_fin="huss"),
            e("El lunes subió todo un cincuenta por ciento. El martes lo rebajó un cincuenta por ciento.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "baila"}], comercios={"izq": "OFERTA -50%", "der": "VERDULERIA", "izq_n": [6, 9], "der_n": [6, 6]})),
            e("La gente festejó que volvió al precio de antes. No volvió.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("Un aumento del cincuenta por ciento es multiplicar por uno coma cinco.", ec("100 · 1,5 = 150")),
            e("Una rebaja del cincuenta por ciento es multiplicar por cero coma cinco. Pero sobre el precio nuevo.", ec("150 · 0,5 = 75")),
            e("Terminó en setenta y cinco: un veinticinco por ciento menos que al principio.", ec("1,5 · 0,5 = 0,75")),
            e("Los porcentajes no se suman ni se restan: se multiplican.", ec("+50% y −50%  ≠  0%")),
            e("El economista perdió un cuarto de la plata en cada venta. Lo llamó estrategia.", P3("rojo", "general", personajes=[{"x": 1.7, "z": 4, "accion": "asusta"}], comercios={"izq": "ALMACEN ECONOMISTA", "der": "VERDULERIA", "izq_n": [9, 1], "der_n": [6, 6]}), sfx_fin="fahhh"),
            e("Siete de cada diez creen que subir y bajar lo mismo te deja igual.", pers(7, "creen que se compensa")),
            e("Desafío: subís veinte por ciento y bajás veinte por ciento. ¿Dónde quedás?", cuenta("100 · 1,2 · 0,8 = ?")),
        ]),
    ]),
    curso("cuadráticas", ["funcioncuadratica", "secundaria"], [
        ("Función cuadrática: los fuegos artificiales del comité", "El comité tiró fuegos artificiales a ojo. Cayeron en el tribunal.", [
            e("En este pueblo, para el aniversario, el comité tiró fuegos artificiales.", P3("noche", ["general", "grua"], personajes=[{"x": -2.6, "z": 1.5, "accion": "salta"}, {"x": 0, "z": 2.5, "accion": "señala"}, {"x": 2.6, "z": 1.5, "accion": "salta"}], edificio="TRIBUNAL"), sfx_fin="huss"),
            e("Los apuntaron a ojo. Subieron, bajaron y cayeron arriba del tribunal.", P3("noche", "general", personajes=[{"x": -2.6, "z": 1.5, "accion": "asusta"}, {"x": 2.6, "z": 1.5, "accion": "asusta"}], edificio="TRIBUNAL", fuegos=True)),
            e("El abogado demandó a la pólvora. Y a la gravedad, por las dudas.", P3("rojo", "primer", personajes=[{"x": 0, "z": 1, "accion": "señala"}]), sfx_fin="bruh"),
            e("Todo lo que tirás para arriba sigue una parábola.", {"tipo": "grafico", "expr": "-x**2+4*x", "xmin": 0, "xmax": 4, "area": False}),
            e("Su fórmula es una cuadrática: menos x al cuadrado más cuatro x.", ec("h(x) = −x² + 4x")),
            e("El punto más alto es el vértice. Está en x igual a menos b sobre dos a.", ec("x = −b / 2a", "= −4 / (2·(−1)) = 2")),
            e("En x igual a dos llega a cuatro metros de altura. Ahí explota.", ec("h(2) = −4 + 8 = 4")),
            e("Y cae donde h vale cero: en x igual a cuatro. Justo donde estaba el tribunal.", ec("−x² + 4x = 0", "x = 0  o  x = 4")),
            e("El año que viene me pidieron que calcule yo. Les cobré como el abogado.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "baila"}], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Desafío: ¿dónde está el vértice de x al cuadrado menos seis x?", cuenta("x = −b/2a = ?")),
        ]),
    ]),
    curso("trigonometría", ["trigonometria", "secundaria"], [
        ("Trigonometría: cuánto mide el mástil sin subirse", "El economista se subió al mástil con una cinta métrica. Yo medí la sombra.", [
            e("En este pueblo el intendente quería la bandera más alta de la provincia.", P3("dia", ["grua", "general"], personajes=[{"x": 0, "z": 2, "accion": "señala"}], edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("Para medir el mástil, el economista se subió con una cinta métrica.", P3("dia", "general", personajes=[{"x": -2.4, "z": 1.5, "accion": "salta"}], edificio="MUNICIPALIDAD")),
            e("Se cayó desde cuatro metros. Anotó cuatro metros.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "cae"}]), sfx_fin="bruh"),
            e("Yo medí la sombra: doce metros. Y el ángulo del sol: treinta y siete grados.", {"tipo": "figura", "forma": "triangulo", "etiquetas": ["12 m", "?", ""]}),
            e("Mástil, sombra y rayo de sol forman un triángulo rectángulo.", {"tipo": "figura", "forma": "triangulo", "etiquetas": ["adyacente", "opuesto", "hipotenusa"]}),
            e("La tangente de un ángulo es el lado opuesto sobre el adyacente.", ec("tan α = opuesto / adyacente")),
            e("La tangente de treinta y siete grados es más o menos cero coma setenta y cinco.", ec("tan 37° ≈ 0,75")),
            e("Despejás: altura igual a doce por cero coma setenta y cinco. Nueve metros.", ec("h = 12 · 0,75 = 9 m")),
            e("Nueve metros, sin subirme a nada. El economista sigue enyesado.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}, {"x": -3, "z": 2.5, "accion": "asusta"}], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Desafío: sombra de veinte metros, ángulo de cuarenta y cinco grados. ¿Altura?", cuenta("tan 45° = 1  →  h = ?")),
        ]),
    ]),
    curso("estadística", ["estadistica", "secundaria"], [
        ("Promedio vs mediana: el sueldo promedio del pueblo", "El intendente anunció que el sueldo promedio del pueblo es altísimo. Gracias a su sueldo.", [
            e("En este pueblo el intendente anunció que el sueldo promedio es de dos millones.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 2, "accion": "señala"}], edificio="MUNICIPALIDAD", cartel="SUELDO PROMEDIO 2M"), sfx_fin="huss"),
            e("Nadie cobraba dos millones. Nadie excepto él.", P3("dia", ["general", "primer"], personajes=[{"x": -2.6, "z": 1.5, "accion": "asusta"}, {"x": 0, "z": 2.5, "accion": "asusta"}, {"x": 2.6, "z": 1.5, "accion": "asusta"}]), sfx_fin="bruh"),
            e("Cuatro vecinos ganan quinientos mil. Él gana ocho millones.", {"tipo": "barras", "items": [{"nombre": "Vecino", "valor": 500000}, {"nombre": "Vecino", "valor": 500000}, {"nombre": "Vecino", "valor": 500000}, {"nombre": "Vecino", "valor": 500000}, {"nombre": "Intendente", "valor": 8000000}]}),
            e("El promedio suma todo y divide: el sueldo del intendente tira todo para arriba.", {"tipo": "barras", "items": [{"nombre": "Vecino", "valor": 500000}, {"nombre": "Vecino", "valor": 500000}, {"nombre": "Vecino", "valor": 500000}, {"nombre": "Vecino", "valor": 500000}, {"nombre": "Intendente", "valor": 8000000}], "linea": {"nombre": "Promedio", "valor": 2000000}}),
            e("La mediana es otra cosa: ordenás los sueldos y te quedás con el del medio.", ec("500k, 500k, 500k,", "500k, 8M")),
            e("La del medio es quinientos mil. Eso cobra un vecino de verdad.", ec("mediana = 500.000")),
            e("Cuando hay un valor muy extremo, el promedio miente. La mediana, no.", ec("promedio = 2M", "mediana = 0,5M")),
            e("Publiqué la mediana en la plaza. El intendente me declaró enemigo del crecimiento.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Ocho de cada diez creen que el promedio es lo que gana la mayoría.", pers(8, "confunden promedio con mediana")),
            e("Desafío: sueldos de uno, dos, dos, tres y cien. ¿Cuál es la mediana?", cuenta("1, 2, 2, 3, 100")),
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
