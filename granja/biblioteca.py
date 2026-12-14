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
        ("En este pueblo nadie sabe derivar, excepto yo", "En este pueblo nadie sabe derivar. Excepto yo. Y hoy llegó un monstruo.", [
            e("En este pueblo nadie sabe derivar. Excepto yo.", P3(personajes=[HERO[0], {"x": 3, "z": 1, "accion": "rie"}, {"x": -4.5, "z": 2, "accion": "rie"}], cartel="NADIE SABE DERIVAR"), sfx_fin="huss"),
            e("Mi vecino Beto tiene tanta aura negativa que una vez tropezó con su sombra y la denunció.", P3("dia", "cerca", "rie", personajes=[{"x": 0.5, "z": 1, "accion": "baila"}, {"x": 3.5, "z": 2.5, "accion": "rie"}])),
            e("Hasta que un martes apareció un cartel: hoy se acaba el mundo. Firma, el Monstruo Sigma.", P3("noche", "frente", "asusta", n=4, cartel="HOY SE ACABA EL MUNDO")),
            e("Llegó. Tres pisos de alto, olía a Ohio y le faltaba una muela.", P3("rojo", "cerca", personajes=HERO, monstruo={"z0": 34, "z1": 22})),
            e("Beto intentó sobornarlo con un alfajor. El monstruo lo escupió. Ni siquiera tenía hambre.", P3("rojo", "frente", "asusta", personajes=[{"x": 0.2, "z": 3, "accion": "saluda"}, HERO[1], HERO[2]], monstruo={"z0": 22, "z1": 14})),
            e("El pueblo entero corría en círculos gritando: ¿a qué velocidad viene? Nadie sabía. Pelotudos.", P3("rojo", "orbita", "corre", personajes=[{"x": -2, "z": 1, "accion": "corre"}, {"x": 2.5, "z": 2, "accion": "asusta"}, {"x": -4, "z": 3, "accion": "corre"}, {"x": 4.5, "z": 4, "accion": "asusta"}], monstruo={"z0": 14, "z1": 11})),
            e("Entonces me tocó a mí. Saqué la calculadora y dije: dejame derivar.", P3("rojo", "frente", "señala", personajes=[HERO[0], HERO[1]], monstruo={"z0": 12, "z1": 12})),
            e("Su posición sigue una curva: x al cuadrado.", {"tipo": "grafico", "expr": "x**2", "xmin": -1, "xmax": 4, "area": False}),
            e("La derivada es qué tan rápido cambia: la pendiente de esta recta tangente.", tg("x**2")),
            e("Bajás el exponente y multiplicás. Dos x. Fin.", ec("f(x) = x²", "f'(x) = 2x")),
            e("A los tres metros viene a seis por segundo. Puse la trampa justo a tiempo.", ec("x = 3", "f'(3) = 2·3 = 6")),
            e("Y el monstruo explotó. Beto lloró. Era su mejor amigo, no pregunten.", P3("rojo", "orbita", "salta", personajes=[{"x": -2.5, "z": -1, "accion": "salta"}, {"x": 3, "z": 0, "accion": "baila"}], monstruo={"z0": 14, "z1": 9, "explota": True})),
            e("El noventa por ciento se olvida de bajar el exponente.", pers(9, "se olvidan del exponente")),
            e("Desafío: derivá x al cubo, o te come el próximo. Comentá.", cuenta("f(x) = x³  f'(x) = ?")),
        ]),
        ("Derivar por definición: el método que tu profe usa para torturarte", "Derivar por definición es como lavar los platos a mano: se puede, pero por qué.", [
            e("Derivar por definición es lavar los platos a mano. Se puede, pero por qué.", P3("dia", "orbita", "rie", cartel="POR DEFINICIÓN")),
            e("Primero la idea: dos puntos de la curva, una recta que los une.", tg("x**2")),
            e("Su pendiente es la diferencia de alturas sobre la diferencia de x.", ec("f(x+h) − f(x)", "─────────────", "h")),
            e("Ahora acercá los puntos: h tiende a cero. Eso es el límite.", ec("f'(x) = lim  h→0", "[f(x+h) − f(x)] / h")),
            e("Probemos con x al cuadrado. Reemplazás y desarrollás el binomio.", ec("(x+h)² − x²", "= 2xh + h²")),
            e("Dividís por h y queda dos x más h.", ec("(2xh + h²) / h", "= 2x + h")),
            e("Si h se hace cero, ya está. La derivada es dos x.", ec("h → 0", "f'(x) = 2x")),
            e("Fíjate: te da lo mismo que bajar el exponente. Ahorrate el sufrimiento.", P3("dia", "frente", "baila")),
            e("Pero ojo: en el parcial a veces te piden este camino largo.", pers(7, "pierden puntos por no usarlo")),
            e("Desafío: derivá x al cubo por definición. Comentá el truco.", cuenta("(x+h)³ − x³ = ?")),
        ]),
        ("Derivar por tabla: la fórmula que te salva el parcial", "La tabla de derivadas es el cuaderno secreto de los que aprueban.", [
            e("La tabla de derivadas es el acordeón legal de los que aprueban.", P3("dia", "frente", "salta", cartel="TABLA DE DERIVADAS")),
            e("Regla uno: x a la n pasa a ser n por x a la n menos uno.", ec("(xⁿ)' = n·xⁿ⁻¹")),
            e("Regla dos: seno de x pasa a coseno. Coseno pasa a menos seno.", ec("(sen x)' = cos x", "(cos x)' = −sen x")),
            e("Regla tres: e a la x es tan vanidosa que se deriva en sí misma.", ec("(eˣ)' = eˣ")),
            e("Regla cuatro: el logaritmo natural pasa a uno sobre x.", ec("(ln x)' = 1/x")),
            e("Probemos. Tres x a la cuarta: bajás el cuatro y multiplicás.", ec("f(x) = 3x⁴", "f'(x) = 12x³")),
            e("Una suma se deriva por partes. Cada uno a su casa.", ec("f(x) = x² + sen x", "f'(x) = 2x + cos x")),
            e("Las constantes desaparecen. Como tu plata a fin de mes.", ec("f(x) = 5", "f'(x) = 0")),
            e("Si te la aprendés, resolvés el cincuenta por ciento del parcial.", pers(5, "aprueban por saberse la tabla")),
            e("Desafío: derivá eᵡ más tres x. Comentá tu respuesta.", cuenta("f(x) = eˣ + 3x")),
        ]),
        ("Regla de la cadena: derivadas como muñecas rusas", "La regla de la cadena: abrir la muñeca rusa de afuera para adentro.", [
            e("La regla de la cadena es abrir muñecas rusas: de afuera hacia adentro.", P3("noche", "orbita", "asusta", cartel="CADENA")),
            e("Tenés una función dentro de otra. Seno de x al cuadrado.", ec("f(x) = sen(x²)")),
            e("Primero derivás la de afuera, dejando la de adentro quieta.", ec("[sen( ▢ )]' = cos( ▢ )")),
            e("Después multiplicás por la derivada de lo de adentro.", ec("(x²)' = 2x")),
            e("Todo junto: coseno de x al cuadrado, por dos x.", ec("f'(x) = cos(x²)·2x")),
            e("Para productos, usás otra regla: derivada del primero por el segundo, más al revés.", ec("(u·v)' = u'v + uv'")),
            e("Ejemplo: x por seno de x. Se derivan los dos.", ec("(x·sen x)'", "= sen x + x·cos x")),
            e("Si te olvidás de multiplicar por la de adentro, te sacan puntos y la dignidad.", pers(8, "se olvidan la derivada de adentro")),
            e("Desafío: derivá e a la dos x. Comentá qué te dio.", cuenta("f(x) = e²ˣ  f'(x) = ?")),
        ]),
    ]),
    curso("integrales", ["integrales", "universidad"], [
        ("En este pueblo cobran impuestos por área", "En este pueblo te cobran impuestos por metro cuadrado de terreno. Y nadie sabe integrar.", [
            e("En este pueblo te cobran impuestos por metro cuadrado. Y nadie sabe integrar.", P3("dia", "orbita", "asusta", cartel="IMPUESTO POR ÁREA"), sfx="huss"),
            e("Mi terreno tiene un borde curvo. El recaudador usa una regla. Pobre.", P3("rojo", "frente", "rie", personajes=[HERO[0], {"x": 3, "z": 1, "accion": "asusta"}])),
            e("Yo sí sé: la integral es el área bajo la curva.", {"tipo": "grafico", "expr": "x**2", "xmin": 0, "xmax": 3, "area": True}),
            e("La idea: llenás el terreno con rectángulos finitos.", rie("x**2", 0, 3)),
            e("Mientras más finos, menos error. Con infinitos, ninguno.", rie("x**2", 0, 3)),
            e("Eso es integrar: sumar infinitos pedacitos de ancho casi cero.", ec("∫₀³ x² dx", "= 9")),
            e("El recaudador cobró nueve pesos. Se ofendió y se fue.", P3("dia", "frente", "baila", n=2)),
            e("Y los pelotudos que usan promedio se equivocan por un montón.", pers(8, "calculan áreas curvas con regla")),
            e("Desafío: calculá el área bajo x de cero a cuatro. Comentá.", cuenta("∫₀⁴ x dx = ?")),
        ]),
        ("Integrar por definición: sumar rectángulos hasta el infinito", "La integral por definición es sumar rectángulos hasta quedarte sin vida social.", [
            e("La integral por definición es sumar rectángulos hasta quedarte sin vida social.", P3("noche", "alto", "rie", cartel="SUMA DE RIEMANN")),
            e("Dividís el intervalo en n tiras iguales, cada una de ancho delta x.", rie("x**2", 0, 3)),
            e("Cada rectángulo tiene altura f de x i. El área es base por altura.", ec("Aᵢ = f(xᵢ)·Δx")),
            e("Sumás todas las áreas. Esa suma es una aproximación.", ec("Sₙ = Σ f(xᵢ)·Δx")),
            e("Ahora hacé que n tienda a infinito. Los rectángulos se vuelven finísimos.", rie("x**2", 0, 3)),
            e("Ese límite es la integral definida. Fin del misterio.", ec("∫ f(x) dx =", "lim n→∞  Sₙ")),
            e("En la práctica nadie lo hace a mano. Para eso inventaron la tabla.", pers(9, "dudan al usar la definición")),
            e("Pero en el parcial te piden entenderlo. Ya sabés, sufrí.", P3("rojo", "frente", "asusta")),
            e("Desafío: ¿qué pasa con la suma si n vale diez? Comentá.", cuenta("n = 10  ¿Sₙ ≈ ?")),
        ]),
        ("Integrar por tabla: la derivada al revés", "La integral por tabla es la derivada hecha al revés. Y tiene un vecino misterioso llamado C.", [
            e("Integrar por tabla es derivar al revés. Y siempre aparece un vecino misterioso: la C.", P3("dia", "frente", "salta", cartel="TABLA DE INTEGRALES")),
            e("Regla uno: x a la n se integra como x a la n más uno, dividido n más uno.", ec("∫ xⁿ dx =", "xⁿ⁺¹/(n+1) + C")),
            e("Regla dos: coseno se integra en seno. Seno, en menos coseno.", ec("∫ cos x dx = sen x + C")),
            e("Regla tres: e a la x sigue siendo vanidosa.", ec("∫ eˣ dx = eˣ + C")),
            e("Ejemplo: integral de tres x al cuadrado. Subís el exponente y dividís.", ec("∫ 3x² dx", "= x³ + C")),
            e("¿Por qué la C? Porque las constantes se pierden al derivar. Ahora vuelven, vengativas.", ec("(x³ + 7)' = 3x²", "(x³ − 2)' = 3x²")),
            e("Y si es definida, la C se cancela. Restás los extremos y listo.", ec("[x³]₀² = 8 − 0 = 8")),
            e("Si te olvidás la C, el profe te baja un punto con alegría.", pers(8, "se olvidan de la C")),
            e("Desafío: integrá cuatro x al cubo. Comentá tu resultado.", cuenta("∫ 4x³ dx = ?")),
        ]),
        ("Integral por sustitución: el truco del disfraz", "La sustitución es el truco de ponerle un disfraz a la integral para que se deje integrar.", [
            e("La sustitución es ponerle un disfraz a la integral para que se deje integrar.", P3("noche", "orbita", "baila", cartel="SUSTITUCIÓN")),
            e("Tenés dos x por coseno de x al cuadrado. Parece imposible.", ec("∫ 2x·cos(x²) dx")),
            e("Llamá u a lo de adentro: u es x al cuadrado.", ec("u = x²")),
            e("Su derivada es dos x dx. ¡Justo lo que sobraba!", ec("du = 2x dx")),
            e("Reemplazás todo y queda una integral de coseno de u. Facilísimo.", ec("∫ cos u du", "= sen u + C")),
            e("Ahora le sacás el disfraz: u vuelve a ser x al cuadrado.", ec("= sen(x²) + C")),
            e("Si la derivada de lo de adentro no aparece, cambiá de truco.", pers(7, "eligen mal la u")),
            e("Desafío: integrá tres x al cuadrado por e a la x al cubo. Comentá.", cuenta("∫ 3x²·e^(x³) dx")),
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
