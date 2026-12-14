"""Biblioteca de videos escritos a mano (cursos completos con humor ácido), pensados para mezclarse con los que genera Groq.

    python main.py biblioteca          # renderiza el siguiente de la lista a la cola
    python main.py biblioteca todos    # renderiza todos los que falten

La granja (`correr`) también toma uno de acá cada tanto, así salen intercalados con los generados. El progreso queda en
state/biblioteca.json. Cada curso enseña el tema por caminos distintos: intuición, definición, tabla de reglas, trucos.
"""
import json
import random

from . import config, render
from .guion_mate import descripcion

ESTADO = config.ESTADO / "biblioteca.json"
CIELOS = ("dia", "noche", "rojo", "lluvia", "nieve")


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
        out.append({"id": f"{tema}-{k}", "titulo": titulo, "descripcion": descripcion(k, n, gancho), "hashtags": ["enestepueblo"] + tags + ["matematica", "aprendeentiktok"],
                    "parte": (k, n), "tema": tema, "hook": gancho, "formato": "biblioteca", "escenas": escenas,
                    "voz": ["es-AR-TomasNeural", "es-UY-MateoNeural", "es-CO-GonzaloNeural", "es-US-AlonsoNeural"][k % 4], "velocidad": "+20%", "tono": "+0Hz"})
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
            e("El comité cobra cien mil pesos por derivada. Y tarda un mes.", P3("dia", ["general", "orbita"], personajes=[{"x": 1.7, "z": 4, "accion": "saluda"}], comercios={"izq": "CONSULTORA COMITE", "der": "DERIVADAS AL PASO", "izq_n": [12, 12], "der_n": [1, 1]}), sfx_fin="huss"),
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
            e("Un monstruo viene al pueblo. Lo vamos a hacer explotar con una derivada.", P3("noche", ["monstruo", "hombro"], personajes=HERO, monstruo={"z0": 34, "z1": 16, "explota": True, "esc": 1.5}), sfx="huss"),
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
            e("El economista te cobra impuestos por cada metro cuadrado. Hasta los torcidos.", P3("dia", ["general", "primer"], personajes=[{"x": -2.4, "z": 1.5, "accion": "señala"}, {"x": 1.4, "z": 1, "accion": "parado"}], cartel="IMPUESTO POR M2", edificio="MUNICIPALIDAD"), sfx_fin="huss"),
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
            e("El abogado me hizo juicio por una integral incompleta.", P3("dia", ["general", "primer"], personajes=[{"x": -2.6, "z": 1.5, "accion": "señala"}, {"x": 1, "z": 1, "accion": "parado"}], edificio="TRIBUNAL"), sfx_fin="huss"),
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
        ("Logaritmos: el terremoto que el comité midió mal", "Hubo un terremoto de 6. El comité dijo que era el doble que uno de 3. No.", [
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
    curso("fracciones", ["fracciones", "secundaria"], [
        ("Fracciones: el concurso de tortas del comité", "El comité repartió una torta y al economista le tocó más. Siempre le toca más.", [
            e("En este pueblo el comité organizó un concurso de tortas. Y la ganadora se repartía entre los tres.", P3("dia", ["general", "orbita"], personajes=[{"x": -2.6, "z": 1.5, "accion": "baila"}, {"x": 0, "z": 2.5, "accion": "saluda"}, {"x": 2.6, "z": 1.5, "accion": "baila"}], cartel="CONCURSO DE TORTAS", edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("El economista propuso: la mitad para mí, un tercio para el abogado y el resto para el del seguro.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "señala"}])),
            e("Al del seguro le pareció justo. Al del seguro siempre le parece justo lo que no entiende.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("Para sumar fracciones con distinto denominador, buscás uno común. Entre dos y tres, seis.", ec("1/2 + 1/3", "= 3/6 + 2/6")),
            e("Tres sextos más dos sextos: cinco sextos.", ec("3/6 + 2/6 = 5/6")),
            e("Lo que queda es uno menos cinco sextos: un sexto. La porción más chica.", ec("1 − 5/6 = 1/6")),
            e("El economista se quedó con el triple que el del seguro. Y lo llamó distribución equitativa.", {"tipo": "barras", "items": [{"nombre": "Economista", "valor": 3}, {"nombre": "Abogado", "valor": 2}, {"nombre": "Seguro", "valor": 1}]}),
            e("Al año siguiente el del seguro vendió un seguro contra porciones chicas. Lo compró él mismo.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}, {"x": -2.8, "z": 2, "accion": "rie"}]), sfx_fin="fahhh"),
            e("Siete de cada diez suman numeradores y denominadores por separado. Mal.", pers(7, "suman arriba y abajo")),
            e("Desafío: un cuarto más un sexto. Comentá el resultado.", cuenta("1/4 + 1/6 = ?")),
        ]),
    ]),
    curso("regla de tres", ["regladetres", "secundaria"], [
        ("Regla de tres: el camión de cubos del economista", "Un camión repartía cubos entre los locales. El economista hizo la cuenta. Mal, a su favor.", [
            e("En este pueblo un camión reparte cubos a los locales según lo que vende cada uno.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "parado"}, {"x": -1.7, "z": 4, "accion": "parado"}], comercios={"izq": "ALMACEN ECONOMISTA", "der": "KIOSCO DEL PUENTE", "izq_n": [2, 2], "der_n": [2, 2]}), sfx_fin="huss"),
            e("El repartidor, obvio, era el economista.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "señala"}]), sfx_fin="bruh"),
            e("La regla: por cada cuatro ventas, seis cubos. El kiosco vendió diez. Le dio siete.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "baila"}, {"x": -1.7, "z": 4, "accion": "asusta"}], comercios={"izq": "ALMACEN ECONOMISTA", "der": "KIOSCO DEL PUENTE", "izq_n": [2, 20], "der_n": [2, 7]})),
            e("Esto es una regla de tres directa: si una cosa crece, la otra crece en la misma proporción.", ec("4 ventas → 6 cubos", "10 ventas → x")),
            e("Multiplicás cruzado y dividís: diez por seis, sobre cuatro.", ec("x = 10 · 6 / 4")),
            e("Sesenta sobre cuatro: quince cubos. No siete.", ec("x = 60 / 4 = 15")),
            e("Le fuimos a reclamar. Nos dio los ocho que faltaban y una factura por el reclamo.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "asusta"}, {"x": -1.7, "z": 4, "accion": "baila"}], comercios={"izq": "ALMACEN ECONOMISTA", "der": "KIOSCO DEL PUENTE", "izq_n": [20, 12], "der_n": [7, 15]}), sfx_fin="fahhh"),
            e("El error más común: dividir para el lado que te conviene.", pers(8, "cruzan al revés")),
            e("Desafío: tres litros cuestan nueve mil pesos. ¿Cuánto cuestan cinco litros?", cuenta("3 → 9000   5 → ?")),
        ]),
    ]),
    curso("notación científica", ["notacioncientifica", "secundaria"], [
        ("Notación científica: el economista quiso cobrar las estrellas", "El comité dijo que iba a contar las estrellas y cobrarlas de a una.", [
            e("En este pueblo, en el festival de verano, el comité anunció que iba a contar todas las estrellas.", P3("noche", ["grua", "general"], personajes=[{"x": -2.6, "z": 1.5, "accion": "señala"}, {"x": 0, "z": 2.5, "accion": "saluda"}, {"x": 2.6, "z": 1.5, "accion": "señala"}], edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("Y el economista, cobrarlas de a una. Como impuesto al brillo.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("En nuestra galaxia hay unos cien mil millones de estrellas. Un uno con once ceros.", ec("100.000.000.000")),
            e("Escribir tantos ceros es para gente con tiempo. Por eso existe la notación científica.", ec("1 · 10¹¹")),
            e("Un número entre uno y diez, por diez elevado a la cantidad de lugares que corriste la coma.", ec("a · 10ⁿ", "1 ≤ a < 10")),
            e("Si cuenta una estrella por segundo, sin dormir, ¿cuánto tarda?", ec("10¹¹ segundos = ?")),
            e("Un año tiene unos tres por diez a la siete segundos. Dividís.", ec("10¹¹ / (3 · 10⁷)", "≈ 3300 años")),
            e("Tres mil trescientos años. El comité aprobó el presupuesto igual.", P3("noche", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}], edificio="MUNICIPALIDAD", cartel="3300 AÑOS"), sfx_fin="fahhh"),
            e("El error clásico: contar mal los lugares de la coma.", pers(7, "cuentan mal los ceros")),
            e("Desafío: escribí cuatro millones quinientos mil en notación científica.", cuenta("4.500.000 = ?")),
        ]),
    ]),
    curso("sistemas de ecuaciones", ["sistemasdeecuaciones", "secundaria"], [
        ("Sistemas de ecuaciones: el cajero del banco del pueblo", "El cajero daba billetes con una regla absurda. Dos ecuaciones y se acabó el misterio.", [
            e("En este pueblo el banco te da billetes de mil y de dos mil, pero nunca te dice cuántos de cada uno.", P3("dia", "general", personajes=[{"x": -1.7, "z": 4, "accion": "parado"}], comercios={"izq": "BANCO DEL PUEBLO", "der": "KIOSCO DEL PUENTE", "izq_n": [8, 8], "der_n": [3, 3]}), sfx_fin="huss"),
            e("Me dio ocho billetes y en total diez mil pesos. ¿Cuántos de cada uno? Secreto bancario.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "asusta"}]), sfx_fin="bruh"),
            e("Dos incógnitas: x billetes de mil, y billetes de dos mil. Necesitás dos ecuaciones.", ec("x + y = 8", "1000x + 2000y = 10000")),
            e("Simplificás la segunda dividiendo por mil.", ec("x + 2y = 10")),
            e("Restás la primera a la segunda: las x se van.", ec("(x + 2y) − (x + y) = 10 − 8", "y = 2")),
            e("Si y es dos, x es seis. Seis de mil y dos de dos mil.", ec("x = 8 − 2 = 6")),
            e("Verificás: seis mil más cuatro mil, diez mil. Cierra.", ec("6 · 1000 + 2 · 2000 = 10000")),
            e("Le expliqué al cajero cómo lo descubrí. Me cobró comisión por la explicación.", P3("dia", "general", personajes=[{"x": -1.7, "z": 4, "accion": "parado"}, {"x": 1.7, "z": 4, "accion": "rie"}], comercios={"izq": "BANCO DEL PUEBLO", "der": "KIOSCO DEL PUENTE", "izq_n": [8, 9], "der_n": [3, 3]}), sfx_fin="fahhh"),
            e("Muchos intentan sacar dos incógnitas de una sola ecuación. No se puede.", pers(7, "usan una sola ecuación")),
            e("Desafío: diez billetes, veintiséis mil pesos, de mil y de cinco mil. ¿Cuántos de cada uno?", cuenta("x + y = 10")),
        ]),
    ]),
    curso("interés compuesto", ["interescompuesto", "finanzas"], [
        ("Interés compuesto: las cuotas sin interés del vendedor de seguros", "El del seguro vendía todo en cuotas. Sin interés, decía. El interés estaba en la letra chica.", [
            e("En este pueblo el vendedor de seguros abrió un local. Todo en cuotas.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "saluda"}], comercios={"izq": "CUOTAS DEL SEGURO", "der": "VERDULERIA", "izq_n": [10, 10], "der_n": [6, 6]}), sfx_fin="huss"),
            e("Te prestaba cien mil y le devolvías un diez por ciento más cada mes. Sobre lo que debías.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "señala"}])),
            e("El abogado firmó por un año. Leyó el contrato. Firmó igual. Profesional.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("Diez por ciento sobre lo que debés es interés compuesto: cada mes multiplicás por uno coma uno.", ec("100.000 · 1,1 = 110.000")),
            e("Al segundo mes no sumás diez mil: multiplicás de nuevo.", ec("110.000 · 1,1 = 121.000")),
            e("Después de doce meses: uno coma uno a la doce.", ec("100.000 · 1,1¹² ≈ 313.843")),
            e("Más del triple. Con interés simple habrían sido doscientos veinte mil.", {"tipo": "grafico", "expr": "1.1**x", "xmin": 0, "xmax": 12, "area": False}),
            e("El abogado hizo juicio. Lo perdió. El contrato lo había redactado él.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta"}], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("La mayoría calcula el diez por ciento una vez y lo multiplica por doce.", pers(8, "calculan interés simple")),
            e("Desafío: ¿cuánto debés después de dos meses al veinte por ciento, si pediste mil?", cuenta("1000 · 1,2² = ?")),
        ]),
    ]),
    curso("círculo", ["circulo", "secundaria"], [
        ("Área del círculo: una grande o dos medianas", "Pizza grande o dos medianas al mismo precio. El comité eligió dos medianas. Error.", [
            e("En este pueblo la pizzería tiene una promo: una grande o dos medianas, mismo precio.", P3("noche", "general", personajes=[{"x": 1.7, "z": 4, "accion": "parado"}, {"x": -1.7, "z": 4, "accion": "parado"}], comercios={"izq": "PIZZERIA", "der": "HELADERIA", "izq_n": [6, 6], "der_n": [4, 4]}), sfx_fin="huss"),
            e("El comité votó dos medianas. Porque dos es más que una. Unanimidad.", P3("noche", ["general", "primer"], personajes=[{"x": -2.6, "z": 1.5, "accion": "baila"}, {"x": 0, "z": 2.5, "accion": "señala"}, {"x": 2.6, "z": 1.5, "accion": "baila"}]), sfx_fin="bruh"),
            e("La grande mide cuarenta centímetros de diámetro. Cada mediana, veintiocho.", {"tipo": "figura", "forma": "circulo", "etiquetas": ["40 cm"]}),
            e("El área del círculo es pi por el radio al cuadrado. El radio es la mitad del diámetro.", ec("A = π · r²")),
            e("La grande: pi por veinte al cuadrado. Unos mil doscientos cincuenta y siete centímetros cuadrados.", ec("π · 20² ≈ 1257 cm²")),
            e("Una mediana: pi por catorce al cuadrado. Unos seiscientos dieciséis.", ec("π · 14² ≈ 616 cm²")),
            e("Las dos medianas juntas: mil doscientos treinta y dos. Menos que la grande.", ec("2 · 616 = 1232 < 1257")),
            e("El radio va al cuadrado: un poco más de radio es mucha más pizza.", {"tipo": "barras", "items": [{"nombre": "Grande", "valor": 1257}, {"nombre": "Dos medianas", "valor": 1232}]}),
            e("El economista ahora vende porciones de la grande al precio de la mediana.", P3("noche", "general", personajes=[{"x": 1.7, "z": 4, "accion": "rie"}], comercios={"izq": "PIZZERIA", "der": "HELADERIA", "izq_n": [6, 12], "der_n": [4, 4]}), sfx_fin="fahhh"),
            e("Desafío: ¿qué conviene, una de treinta o dos de veinte? Comentá.", cuenta("π·15²  vs  2·π·10²")),
        ]),
    ]),
    curso("combinatoria", ["combinatoria", "secundaria"], [
        ("Combinatoria: las ventanillas de la municipalidad", "Para un trámite hay que pasar por tres ventanillas. Hay muchísimos caminos. Todos terminan mal.", [
            e("En este pueblo cualquier trámite pasa por tres ventanillas de la municipalidad.", P3("dia", ["general", "grua"], personajes=[{"x": 0, "z": 2, "accion": "parado"}], edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("La primera tiene cuatro empleados. La segunda, tres. La tercera, dos. Y cada uno te dice algo distinto.", P3("dia", "general", personajes=[{"x": -2.6, "z": 1.5, "accion": "señala"}, {"x": 0, "z": 2.5, "accion": "saluda"}, {"x": 2.6, "z": 1.5, "accion": "rie"}], edificio="MUNICIPALIDAD")),
            e("El comité asegura que la experiencia es siempre la misma. Mienten, como siempre.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado"}]), sfx_fin="bruh"),
            e("Principio de multiplicación: si cada paso tiene opciones independientes, se multiplican.", ec("4 · 3 · 2")),
            e("Cuatro por tres por dos: veinticuatro caminos distintos para el mismo trámite.", ec("4 · 3 · 2 = 24")),
            e("Y si importa el orden de cuatro papeles que entregás, es un factorial.", ec("4! = 4 · 3 · 2 · 1 = 24")),
            e("Con diez papeles ya son más de tres millones de órdenes posibles.", ec("10! = 3.628.800")),
            e("Probé los veinticuatro caminos. En todos me faltaba el mismo sello.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta"}], edificio="MUNICIPALIDAD", cartel="FALTA SELLO"), sfx_fin="fahhh"),
            e("El error común: sumar las opciones en vez de multiplicarlas.", pers(7, "suman en vez de multiplicar")),
            e("Desafío: tres remeras, cuatro pantalones y dos zapatillas. ¿Cuántos conjuntos distintos?", cuenta("3 · 4 · 2 = ?")),
        ]),
    ]),
    curso("series", ["series", "analisis"], [
        ("Series geométricas: el pozo que no llegaba al centro de la Tierra", "El comité cavó un pozo: cada día la mitad que el anterior. Juraban que llegaban al centro de la Tierra.", [
            e("En este pueblo el comité decidió cavar un pozo para encontrar agua.", P3("dia", ["general", "grua"], personajes=[{"x": -2.6, "z": 1.5, "accion": "salta"}, {"x": 0, "z": 2.5, "accion": "señala"}, {"x": 2.6, "z": 1.5, "accion": "salta"}], cartel="POZO MUNICIPAL"), sfx_fin="huss"),
            e("El primer día cavaron un metro. Cada día siguiente, la mitad que el anterior.", P3("dia", "general", personajes=[{"x": 0, "z": 2, "accion": "salta"}], cartel="POZO MUNICIPAL")),
            e("Según el economista, si cavan para siempre, llegan al centro de la Tierra.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "señala"}]), sfx_fin="bruh"),
            e("Eso es una serie geométrica: uno más un medio más un cuarto más un octavo.", ec("1 + 1/2 + 1/4 + 1/8 + …")),
            e("Cada término es el anterior por un medio. Esa es la razón.", ec("r = 1/2")),
            e("Si la razón está entre menos uno y uno, la suma infinita tiene un límite: a sobre uno menos r.", ec("S = a / (1 − r)")),
            e("Uno sobre uno menos un medio: dos. Por más que caven para siempre, no pasan de dos metros.", ec("S = 1 / (1 − 1/2) = 2")),
            e("Dos metros. El agua estaba a tres. Y en la canilla.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "rie"}, {"x": -2.8, "z": 2, "accion": "asusta"}], cartel="POZO MUNICIPAL"), sfx_fin="fahhh"),
            e("Casi todos creen que sumar infinitas cosas siempre da infinito.", pers(8, "creen que da infinito")),
            e("Desafío: uno más un tercio más un noveno, para siempre. ¿Cuánto da?", cuenta("1 / (1 − 1/3) = ?")),
        ]),
    ]),
    curso("función lineal", ["funcionlineal", "secundaria"], [
        ("Función lineal: la emergencia por calor del comité", "El comité midió la temperatura en una escala inventada y declaró emergencia.", [
            e("En este pueblo el comité inventó su propio termómetro: grados municipales.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 2, "accion": "señala"}], edificio="MUNICIPALIDAD", cartel="72 GRADOS MUNICIPALES"), sfx_fin="huss"),
            e("Marcaba setenta y dos. Declararon emergencia, cerraron todo y cobraron una tasa de calor.", P3("rojo", "general", personajes=[{"x": -2.6, "z": 1.5, "accion": "asusta"}, {"x": 2.6, "z": 1.5, "accion": "asusta"}], edificio="MUNICIPALIDAD")),
            e("La regla del termómetro: el doble de los grados de verdad, más veintiocho.", ec("M = 2C + 28")),
            e("Eso es una función lineal: una pendiente y una ordenada al origen.", ec("y = m·x + b", "m = 2,  b = 28")),
            e("Su gráfico es una recta: por cada grado real, sube dos municipales.", {"tipo": "grafico", "expr": "2*x+28", "xmin": 0, "xmax": 40, "area": False}),
            e("Para volver a grados de verdad, despejás: restás veintiocho y dividís por dos.", ec("C = (M − 28) / 2")),
            e("Setenta y dos menos veintiocho, cuarenta y cuatro. Dividido dos: veintidós grados.", ec("C = (72 − 28) / 2 = 22")),
            e("Veintidós grados. Un día hermoso. La tasa de calor se cobró igual.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("El error clásico: despejar en el orden equivocado. Primero restás, después dividís.", pers(7, "dividen antes de restar")),
            e("Desafío: si marca cien grados municipales, ¿cuántos grados reales son?", cuenta("C = (100 − 28) / 2")),
        ]),
    ]),
    curso("optimización", ["derivadas", "optimizacion", "universidad"], [
        ("Optimización: el cerco de la plaza con la derivada", "El intendente compró cuarenta metros de alambre para cercar la plaza más grande posible. El comité la hizo flaquita.", [
            e("En este pueblo el intendente compró cuarenta metros de alambre para hacer la plaza más grande posible.", P3("dia", ["grua", "general"], personajes=[{"x": 0, "z": 2, "accion": "señala"}], edificio="MUNICIPALIDAD", cartel="40 M DE ALAMBRE"), sfx_fin="huss"),
            e("El comité la hizo de dieciocho por dos. Flaquita como un pasillo.", P3("dia", "general", personajes=[{"x": -2.6, "z": 1.5, "accion": "baila"}, {"x": 2.6, "z": 1.5, "accion": "baila"}], edificio="MUNICIPALIDAD")),
            e("Treinta y seis metros cuadrados. Ni para un asado.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie"}]), sfx_fin="bruh"),
            e("Si un lado mide x, el otro mide veinte menos x. Así el perímetro da cuarenta.", ec("2x + 2(20 − x) = 40")),
            e("El área es x por veinte menos x.", ec("A(x) = x(20 − x)", "= 20x − x²")),
            e("El área máxima está donde la derivada vale cero: la tangente está plana.", tg("20*x-x**2", 0, 20)),
            e("Derivás: veinte menos dos x. La igualás a cero.", ec("A'(x) = 20 − 2x = 0", "x = 10")),
            e("Un cuadrado de diez por diez: cien metros cuadrados. Casi el triple.", ec("A(10) = 10 · 10 = 100")),
            e("El intendente inauguró la plaza con una placa: idea del comité.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "parado"}, {"x": -2.8, "z": 2, "accion": "baila"}], edificio="MUNICIPALIDAD", cartel="IDEA DEL COMITE"), sfx_fin="fahhh"),
            e("Desafío: con sesenta metros de alambre, ¿cuál es la plaza más grande?", cuenta("A(x) = x(30 − x)")),
        ]),
    ]),
    curso("teorema de Bayes", ["bayes", "probabilidad", "universidad"], [
        ("Bayes: el test del vendedor de seguros", "El intendente dio positivo en un test que acierta el 99%. Igual tiene 91% de chances de estar sano.", [
            e("En este pueblo el vendedor de seguros vende un test que acierta el noventa y nueve por ciento de las veces.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1.5, "accion": "saluda", "quien": "seguro"}], cartel="TEST 99% SEGURO", edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("El intendente se lo hizo. Dio positivo para la fiebre del bloque, que tiene uno de cada mil.", P3("rojo", "primer", personajes=[{"x": 0, "z": 1, "accion": "asusta", "quien": "intendente"}]), sfx_fin="bruh"),
            e("El economista ya estaba repartiendo sus cargos. El abogado redactaba el testamento.", P3("rojo", "general", personajes=[{"x": -2.4, "z": 1.5, "accion": "baila", "quien": "economista"}, {"x": 2.4, "z": 1.5, "accion": "señala", "quien": "abogado"}], edificio="MUNICIPALIDAD")),
            e("Pensalo con diez mil personas. Diez tienen la fiebre y el test las detecta.", pers(1, "1 de cada 1000 enfermo")),
            e("Pero de los nueve mil novecientos noventa sanos, el uno por ciento da positivo igual: unos cien.", {"tipo": "barras", "items": [{"nombre": "Enfermos +", "valor": 10}, {"nombre": "Sanos +", "valor": 100}]}),
            e("Positivos hay ciento diez. Enfermos de verdad, diez. Diez sobre ciento diez.", ec("P(enfermo | +) = 10 / 110", "≈ 9 %")),
            e("Eso es el teorema de Bayes: lo que importa no es solo el test, es qué tan rara es la enfermedad.", ec("P(A|B) = P(B|A) · P(A) / P(B)")),
            e("El intendente tenía noventa y un por ciento de estar sano. El seguro no le devolvió la plata.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "rie", "quien": "intendente"}, {"x": -2.6, "z": 2, "accion": "rie", "quien": "seguro"}]), sfx_fin="fahhh"),
            e("Casi todos, médicos incluidos, contestan noventa y nueve por ciento.", pers(8, "dicen 99%")),
            e("Desafío: si la enfermedad fuera de uno cada cien, ¿cuánto daría? Comentá.", cuenta("P(enfermo | +) = ?")),
        ]),
    ]),
    curso("Monty Hall", ["montyhall", "probabilidad"], [
        ("Monty Hall: el concurso de las tres puertas del intendente", "Tres puertas, un auto, dos cabras. Cambiar de puerta te duplica las chances. Sí, en serio.", [
            e("En este pueblo el intendente hace un concurso: tres puertas, atrás de una hay un auto y en las otras dos, una cabra.", P3("noche", ["general", "grua"], personajes=[{"x": 0, "z": 2, "accion": "saluda", "quien": "intendente"}], edificio="MUNICIPALIDAD", cartel="3 PUERTAS 1 AUTO"), sfx_fin="huss"),
            e("Yo elegí la puerta uno. El intendente, que sabe dónde está el auto, abrió la tres: cabra.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "señala", "quien": "intendente"}])),
            e("Y me preguntó si quería cambiar a la dos. El economista me gritó que daba lo mismo, cincuenta y cincuenta.", P3("noche", "general", personajes=[{"x": -2.4, "z": 1.5, "accion": "señala", "quien": "economista"}, {"x": 2.4, "z": 1.5, "accion": "parado", "quien": "yo"}]), sfx_fin="bruh"),
            e("No da lo mismo. Cuando elegiste, tu puerta tenía un tercio. Las otras dos, juntas, dos tercios.", {"tipo": "barras", "items": [{"nombre": "Mi puerta", "valor": 1}, {"nombre": "Las otras dos", "valor": 2}]}),
            e("El intendente abrió una cabra a propósito. Esos dos tercios no desaparecen: se pasan enteros a la puerta que quedó.", ec("P(quedarse) = 1/3", "P(cambiar) = 2/3")),
            e("Si no te convence, jugalo mil veces. El que cambia gana unas seiscientas sesenta y siete.", {"tipo": "barras", "items": [{"nombre": "Cambia: gana", "valor": 667}, {"nombre": "Se queda: gana", "valor": 333}]}),
            e("Con cien puertas es obvio: elegís una, te abren noventa y ocho cabras. ¿No cambiarías?", ec("P(quedarse) = 1/100", "P(cambiar) = 99/100")),
            e("Cambié y me llevé el auto. El economista se quedó con la cabra. Dice que es una inversión.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "baila", "quien": "yo"}, {"x": -2.6, "z": 2, "accion": "asusta", "quien": "economista"}], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Hasta matemáticos famosos se equivocaron con esto. Le escribieron cartas furiosas a quien tenía razón.", pers(9, "dicen 50 y 50")),
            e("Desafío: con cuatro puertas y te abren dos cabras, ¿cuánto gana el que cambia?", cuenta("P(cambiar) = ?")),
        ]),
    ]),
    curso("infinito", ["infinito", "hilbert", "universidad"], [
        ("El hotel infinito: siempre lleno, siempre hay lugar", "El abogado abrió un hotel con infinitas habitaciones. Estaba lleno. Y aun así entró un colectivo infinito.", [
            e("En este pueblo el abogado abrió un hotel con infinitas habitaciones. Y lo llenó.", P3("noche", ["grua", "general"], personajes=[{"x": 0, "z": 2, "accion": "saluda", "quien": "abogado"}], edificio="HOTEL INFINITO", cartel="COMPLETO"), sfx_fin="huss"),
            e("Llegué yo a pedir una habitación. Me dijo que no había lugar. Le dije que se equivocaba.", P3("noche", "general", personajes=[{"x": -2, "z": 1.5, "accion": "señala", "quien": "yo"}, {"x": 2, "z": 1.5, "accion": "parado", "quien": "abogado"}], edificio="HOTEL INFINITO")),
            e("Si cada huésped se pasa a la habitación siguiente, la uno queda libre. Y nadie se queda afuera.", ec("habitación n → n + 1")),
            e("Después llegó un colectivo con infinitos pasajeros, manejado por el economista.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "baila", "quien": "economista"}]), sfx_fin="bruh"),
            e("Cada huésped se va a la habitación del doble: la uno a la dos, la dos a la cuatro. Quedan libres todas las impares.", ec("habitación n → 2n", "libres: 1, 3, 5, 7, …")),
            e("Infinitas impares para infinitos pasajeros. Entran todos.", {"tipo": "recta", "min": 0, "max": 10, "puntos": [{"nombre": "1", "x": 1}, {"nombre": "3", "x": 3}, {"nombre": "5", "x": 5}, {"nombre": "7", "x": 7}]}),
            e("Con el infinito, una parte puede ser tan grande como el todo. Hay tantos pares como números naturales.", ec("1, 2, 3, 4, …", "2, 4, 6, 8, …")),
            e("El abogado cobró infinitas noches. Nadie pagó. Ahora tiene infinitos juicios.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta", "quien": "abogado"}], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Casi todos piensan que infinito más uno es más que infinito. No.", pers(8, "creen que no entra")),
            e("Desafío: llegan dos colectivos infinitos. ¿Cómo los acomodás? Comentá.", cuenta("n → ?")),
        ]),
    ]),
    curso("series de Taylor", ["taylor", "analisis", "universidad"], [
        ("Taylor: la calculadora del economista que solo sabía sumar", "Al economista se le rompió la calculadora y solo sumaba y multiplicaba. Calculó el número e igual.", [
            e("En este pueblo el economista compró la calculadora más barata del mercado. Solo suma y multiplica.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1.5, "accion": "señala", "quien": "economista"}], edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("El abogado le pidió el número e para un contrato. El economista puso tres. Un genio.", P3("dia", "general", personajes=[{"x": -2.4, "z": 1.5, "accion": "rie", "quien": "economista"}, {"x": 2.4, "z": 1.5, "accion": "asusta", "quien": "abogado"}]), sfx_fin="bruh"),
            e("Con sumas y multiplicaciones alcanza. Cualquier función suave se puede imitar con un polinomio.", {"tipo": "grafico", "expr": "exp(x)", "xmin": -2, "xmax": 2, "area": False}),
            e("Para e a la x: uno, más x, más x al cuadrado sobre dos, más x al cubo sobre seis.", ec("eˣ ≈ 1 + x + x²/2 + x³/6 + x⁴/24")),
            e("Cerca del cero, el polinomio y la curva casi no se distinguen.", {"tipo": "grafico", "expr": "1+x+x**2/2+x**3/6+x**4/24", "xmin": -2, "xmax": 2, "area": False}),
            e("Ponés x igual a uno: uno más uno más un medio más un sexto más un veinticuatroavo.", ec("e ≈ 1 + 1 + 0,5 + 0,167 + 0,042", "≈ 2,708")),
            e("El de verdad es dos coma setecientos dieciocho. Con un término más, más cerca todavía.", ec("e = 2,71828…")),
            e("Así calcula tu calculadora el seno, el coseno y el logaritmo: con polinomios. Taylor es lo de adentro.", ec("sen x ≈ x − x³/6 + x⁵/120")),
            e("El economista igual firmó el contrato con tres. Perdió dos mil pesos por redondear.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta", "quien": "economista"}, {"x": 2.6, "z": 2, "accion": "rie", "quien": "abogado"}]), sfx_fin="fahhh"),
            e("Desafío: aproximá el seno de cero coma cinco con dos términos. Comentá.", cuenta("0,5 − 0,5³/6 = ?")),
        ]),
    ]),
    curso("ecuaciones diferenciales", ["ecuacionesdiferenciales", "universidad"], [
        ("Ecuaciones diferenciales: los conejos del intendente", "El intendente soltó dos conejos en la plaza para decorar. A los dos años había treinta millones.", [
            e("En este pueblo el intendente soltó dos conejos en la plaza. Para decorar.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1.5, "accion": "saluda", "quien": "intendente"}], edificio="MUNICIPALIDAD", cartel="PLAZA DECORADA"), sfx_fin="huss"),
            e("El economista calculó que por mes aparecían dos conejos más. Dos, cuatro, seis. Tranqui.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "señala", "quien": "economista"}]), sfx_fin="bruh"),
            e("Pero cuantos más conejos hay, más conejos nacen. La velocidad de crecimiento depende de cuántos hay.", ec("dP/dt = k · P")),
            e("Eso es una ecuación diferencial: no te dice cuánto vale algo, te dice cómo cambia.", ec("cambio = k · lo que hay")),
            e("La única función cuya derivada es proporcional a sí misma es la exponencial.", ec("P(t) = P₀ · eᵏᵗ")),
            e("Si se duplican cada mes, k es el logaritmo de dos: unos cero coma sesenta y nueve.", {"tipo": "grafico", "expr": "2*exp(0.69*x)", "xmin": 0, "xmax": 12, "area": False}),
            e("A los doce meses, más de ocho mil conejos. A los veinticuatro, más de treinta millones.", ec("P(12) = 2 · 2¹² = 8192", "P(24) ≈ 33.500.000")),
            e("La plaza quedó decorada. El pueblo también. Y la municipalidad.", P3("rojo", ["grua", "general"], personajes=[{"x": -2.6, "z": 1.5, "accion": "asusta", "quien": "intendente"}, {"x": 2.6, "z": 1.5, "accion": "corre", "quien": "economista"}], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Esto mismo modela virus, intereses y la población del mundo. Y por qué siempre nos agarra de sorpresa.", pers(8, "piensan lineal")),
            e("Desafío: si se triplican cada mes, ¿cuántos hay a los cuatro meses?", cuenta("2 · 3⁴ = ?")),
        ]),
    ]),
    curso("números complejos", ["numeroscomplejos", "universidad"], [
        ("Números complejos: la raíz de menos uno es ilegal", "El abogado prohibió la raíz de menos uno. Resulta que sin ella no funciona ni la luz.", [
            e("En este pueblo el abogado prohibió por ley la raíz cuadrada de menos uno.", P3("dia", ["general", "primer"], personajes=[{"x": 0, "z": 1.5, "accion": "señala", "quien": "abogado"}], edificio="TRIBUNAL", cartel="PROHIBIDO RAIZ DE -1"), sfx_fin="huss"),
            e("Ningún número al cuadrado da negativo, decía. Tenía razón. Con los números que él conocía.", P3("dia", "primer", personajes=[{"x": 0, "z": 1, "accion": "parado", "quien": "abogado"}]), sfx_fin="bruh"),
            e("Así que inventamos uno: i, el número que al cuadrado da menos uno.", ec("i² = −1", "i = √−1")),
            e("Multiplicar por menos uno es dar media vuelta en la recta.", {"tipo": "recta", "min": -3, "max": 3, "puntos": [{"nombre": "−2", "x": -2}, {"nombre": "2", "x": 2}]}),
            e("Multiplicar por i es un cuarto de vuelta. Dos cuartos de vuelta: media vuelta. Por eso i por i es menos uno.", ec("1 · i = i   (90°)", "i · i = −1   (180°)")),
            e("Ahora la ecuación x al cuadrado más uno, que no tenía solución, tiene dos.", ec("x² + 1 = 0", "x = ± i")),
            e("Los complejos manejan la corriente alterna, las señales de tu celular y la física cuántica.", lista("corriente alterna", "señales de radio", "física cuántica")),
            e("Le cortaron la luz a todo el pueblo hasta que el abogado derogó la ley. Apeló igual.", P3("noche", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta", "quien": "abogado"}, {"x": -2.6, "z": 2, "accion": "rie", "quien": "yo"}], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("El nombre imaginarios se lo puso alguien que se burlaba. Y se quedó.", pers(7, "creen que son de mentira")),
            e("Desafío: ¿cuánto da i a la cuarta? Comentá.", cuenta("i⁴ = ?")),
        ]),
    ]),
    curso("paradoja del cumpleaños", ["probabilidad", "cumpleaños"], [
        ("La paradoja del cumpleaños: la apuesta del vendedor de seguros", "El del seguro apostó que en la fiesta del pueblo nadie cumplía el mismo día. Había 23 personas. Perdió.", [
            e("En este pueblo hicieron una fiesta con veintitrés vecinos. El vendedor de seguros apostó su casa.", P3("noche", ["general", "orbita"], personajes=[{"x": 0, "z": 1.5, "accion": "baila", "quien": "seguro"}, {"x": -2.6, "z": 2, "accion": "baila"}, {"x": 2.6, "z": 2, "accion": "baila"}], cartel="FIESTA DEL PUEBLO"), sfx_fin="huss"),
            e("Apostó que no había dos personas con el mismo cumpleaños. Trescientos sesenta y cinco días, veintitrés personas. Fácil.", P3("noche", "primer", personajes=[{"x": 0, "z": 1, "accion": "rie", "quien": "seguro"}]), sfx_fin="bruh"),
            e("El truco: no se compara una persona con el resto. Se comparan todos los pares.", ec("23 · 22 / 2 = 253 pares")),
            e("Calculás al revés: la chance de que nadie coincida. El segundo esquiva al primero, el tercero a los dos…", ec("365/365 · 364/365 · 363/365 · …")),
            e("Con veintitrés personas, que nadie coincida da cuarenta y nueve por ciento.", ec("P(nadie coincide) ≈ 0,493")),
            e("O sea, cincuenta y uno por ciento de que dos cumplan el mismo día. Con setenta personas, casi seguro.", {"tipo": "barras", "items": [{"nombre": "23 personas", "valor": 51}, {"nombre": "50 personas", "valor": 97}, {"nombre": "70 personas", "valor": 99.9}]}),
            e("El economista y el abogado cumplen el catorce de diciembre. Ninguno de los dos lo dijo, para no regalarse nada.", P3("noche", "general", personajes=[{"x": -2.4, "z": 1.5, "accion": "asusta", "quien": "economista"}, {"x": 2.4, "z": 1.5, "accion": "asusta", "quien": "abogado"}])),
            e("El del seguro perdió la casa. No tenía seguro contra apuestas.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta", "quien": "seguro"}]), sfx_fin="fahhh"),
            e("Casi todos dicen que hacen falta como ciento ochenta personas.", pers(9, "dicen 180")),
            e("Desafío: ¿cuántos pares hay con treinta personas? Comentá.", cuenta("30 · 29 / 2 = ?")),
        ]),
    ]),
    curso("descenso por gradiente", ["inteligenciaartificial", "gradiente", "universidad"], [
        ("Descenso por gradiente: cómo aprende una inteligencia artificial", "El monstruo se perdió en la niebla en la cima de una montaña. Bajó con una derivada. Así aprende la IA.", [
            e("En este pueblo el monstruo quedó atrapado arriba de la montaña, con una niebla que no deja ver nada.", P3("noche", ["monstruo", "general"], personajes=[{"x": 0, "z": 1, "accion": "señala", "quien": "yo"}], monstruo={"z0": 60, "z1": 58, "ruge": True}), sfx_fin="huss"),
            e("El comité le gritó que bajara. No veía para dónde. El economista le dijo que siguiera su corazón.", P3("noche", "general", personajes=[{"x": -2.6, "z": 1.5, "accion": "señala", "quien": "economista"}, {"x": 0, "z": 2.5, "accion": "parado", "quien": "abogado"}, {"x": 2.6, "z": 1.5, "accion": "parado", "quien": "seguro"}]), sfx_fin="bruh"),
            e("Lo único que siente es la pendiente bajo sus pies. Con eso alcanza: das un paso para el lado que baja.", tg("(x-3)**2", 0, 6)),
            e("La pendiente es la derivada. Te movés al revés de la derivada, un pasito.", ec("x nuevo = x − paso · f'(x)")),
            e("Si la montaña es x menos tres al cuadrado y arranca en cero: uno coma cinco, dos coma veinticinco, dos coma seis.", ec("0 → 1,5 → 2,25 → 2,625 → …")),
            e("Cada paso lo acerca al fondo del valle, en x igual a tres.", {"tipo": "grafico", "expr": "(x-3)**2", "xmin": 0, "xmax": 6, "area": False}),
            e("Una inteligencia artificial hace esto con millones de perillas: mide el error y baja la montaña del error.", lista("medís el error", "calculás la pendiente", "das un pasito", "repetís mil millones de veces")),
            e("El monstruo llegó abajo. Directo al pueblo. Quizás no había que explicarle.", P3("rojo", ["hombro", "general"], personajes=[{"x": 0, "z": 1, "accion": "asusta", "quien": "yo"}], monstruo={"z0": 40, "z1": 20, "acelera": True, "ruge": True}), sfx_fin="fahhh"),
            e("Si el paso es muy grande, saltás de un lado al otro del valle y nunca llegás.", pers(6, "eligen un paso enorme")),
            e("Desafío: ¿cuál es el siguiente paso después de dos coma seis veinticinco? Comentá.", cuenta("2,625 − 0,25 · f'(2,625)")),
        ]),
    ]),
    curso("cero coma nueve periódico", ["infinito", "analisis"], [
        ("0,999… = 1: el juicio por el centavo infinito", "El economista cobraba 0,999… pesos para no cobrar un peso. Un juez le dijo que es exactamente lo mismo.", [
            e("En este pueblo el economista cobra todo cero coma nueve periódico. Dice que es más barato que uno.", P3("dia", "general", personajes=[{"x": 1.7, "z": 4, "accion": "saluda", "quien": "economista"}], comercios={"izq": "TODO A 0,999...", "der": "KIOSCO DEL PUENTE", "izq_n": [10, 10], "der_n": [4, 4]}), sfx_fin="huss"),
            e("Lo demandé por publicidad engañosa. El abogado lo defendió. Gratis no, claro.", P3("dia", ["general", "primer"], personajes=[{"x": -2.2, "z": 1.5, "accion": "señala", "quien": "yo"}, {"x": 2.2, "z": 1.5, "accion": "parado", "quien": "abogado"}], edificio="TRIBUNAL"), sfx_fin="bruh"),
            e("Prueba uno: un tercio es cero coma tres periódico. Multiplicás por tres.", ec("1/3 = 0,333…", "3 · 1/3 = 0,999…")),
            e("Pero tres tercios es uno. Entonces cero coma nueve periódico es uno.", ec("3/3 = 1 = 0,999…")),
            e("Prueba dos: llamás x al número y lo multiplicás por diez.", ec("x = 0,999…", "10x = 9,999…")),
            e("Restás: las colas infinitas de nueves se cancelan enteras.", ec("10x − x = 9", "9x = 9  →  x = 1")),
            e("Prueba tres: si fueran distintos, habría un número en el medio. Intentá escribir uno. No hay.", ec("0,999… < ¿? < 1", "no existe")),
            e("El juez falló: cobraba exactamente un peso. Y le hizo pagar las costas en cero coma nueve periódico.", P3("rojo", ["general", "primer"], personajes=[{"x": 0, "z": 1, "accion": "asusta", "quien": "economista"}, {"x": -2.6, "z": 2, "accion": "rie", "quien": "yo"}], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("La mayoría jura que siempre falta un poquito. El poquito es cero.", pers(8, "creen que falta algo")),
            e("Desafío: ¿cuánto da cero coma uno nueve periódico? Comentá.", cuenta("0,1999… = ?")),
        ]),
    ]),
)
LISTA = [g for c in GUIONES for g in c]
from .trucos import LISTA as _TRUCOS  # noqa: E402  (cursos de trucos para memorizar, ver granja/trucos.py)
LISTA += _TRUCOS
from .dilemas import LISTA as _DILEMAS  # noqa: E402  (dilemas con trampa, ver granja/dilemas.py)
LISTA += _DILEMAS
from .picantes import LISTA as _PICANTES  # noqa: E402  (historias de reddit picantes que giran a matemática)
LISTA += _PICANTES

PORTADAS = {  # el gancho de la portada de los guiones escritos a mano (ver granja/portadas.py): *lo resaltado*
    "trucos para integrar-1": "LA FÓRMULA DE PARTES *EN UNA FRASE*",
    "trucos para integrar-2": "CÓMO ELEGIR LA U *SIN PENSAR*",
    "trucos para integrar-3": "TRES PARTES EN *DIEZ SEGUNDOS*",
    "trucos para derivar-1": "DERIVÁ SENO Y COSENO *SIN PENSAR*",
    "trucos para derivar-2": "LA REGLA DEL COCIENTE *EN 5 SEGUNDOS*",
    "trucos para derivar-3": "LA REGLA DEL PRODUCTO *POR TURNOS*",
    "trucos de límites-1": "LÍMITES AL INFINITO *SIN CUENTAS*",
    "trucos de límites-2": "EL ERROR QUE TODOS HACEN CON *L'HÔPITAL*",
    "trucos de álgebra lineal-1": "DETERMINANTE 3X3 *EN 20 SEGUNDOS*",
    "trucos de trigonometría-1": "LOS SENOS NOTABLES *SIN CALCULADORA*",
    "exponenciales: el peso que se duplica-1": "¿UN MILLÓN O UN PESO QUE *SE DUPLICA?*",
    "series: el botón que paga la mitad-1": "¿LO TOCARÍAS *INFINITAS VECES?*",
    "esperanza: el botón del millón-1": "UN MILLÓN POR TOQUE. *1 EN 6 PERDÉS TODO*",
    "logaritmos: el papel hasta la Luna-1": "DOBLÁ UN PAPEL *HASTA LA LUNA*",
    "el número e: el banco del 100%-1": "EL BANCO QUE PAGA *100%*",
    "optimización: el terreno del intendente-1": "100 METROS DE ALAMBRE: *¿QUÉ FORMA?*",
    "probabilidad: la apuesta del cumpleaños-1": "23 PERSONAS. *¿APOSTÁS?*",
}
for _g in LISTA:
    if _g["id"] in PORTADAS:
        _g["portada"] = PORTADAS[_g["id"]]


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
    # de cada curso, solo la parte que sigue (el orden de las partes se respeta); la red elige entre esos cursos
    from . import red
    siguientes = list({g["tema"]: g for g in reversed(p)}.values())
    from .guion_mate import nivel, nivel_que_toca
    quiero = nivel_que_toca()  # mezcla: 2 de facu por cada 1 de secundario
    siguientes = [g for g in siguientes if nivel(g["tema"]) == quiero] or siguientes
    trucos = [g for g in siguientes if g["tema"].startswith("trucos")]
    picantes = [g for g in p if g.get("formato") == "reddit_picante"]
    if picantes and random.random() < 0.6:  # las historias picantes primero: el formato estrella del canal
        siguientes = picantes
    elif trucos and random.random() < 0.6:  # los trucos para memorizar: es lo que la gente se lleva al parcial
        siguientes = trucos
    g = dict(red.elegir(siguientes, lambda x: red.rasgos(x["escenas"], extra={"formato": "biblioteca", "origen": "biblioteca"})) or p[0])
    g["fondo"] = "clip" if render.clips_de_fondo() else "formulas"
    ruta = render.renderizar(g)
    ESTADO.write_text(json.dumps(sorted(_hechos() | {g["id"]})))
    print(f"[biblioteca] {g['id']} -> {ruta.name}")
    return ruta
