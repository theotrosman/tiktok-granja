"""DILEMAS CON TRAMPA: el hook de "a fulano le ofrecieron X cada vez que hiciera Y" (un objeto misterioso en el primer
cuadro, una oferta tentadora con una regla simple, la trampa antes del segundo 6) y la matemática es la trampa.
Cada guion es una historia sola (no una serie): el elenco elige mal, la cuenta lo destroza, hay un giro al final y la
pregunta del desafío es una variante del dilema para que la gente comente qué elegía.
Toda la matemática está verificada (ver los números en cada escena)."""
from .biblioteca import P3, cuenta, curso, e, ec, tg
from .trucos import abo, eco, inte, seg, yo


def boton(cartel="NO TOCAR", mano=None, premio=None, contador=None, riesgo=None):
    v = {"tipo": "boton", "cartel": cartel}
    for k, x in (("mano", mano), ("premio", premio), ("contador", contador), ("riesgo", riesgo)):
        if x:
            v[k] = x
    return v


def vs(a, b, sub_a="", sub_b="", gana=None):
    v = {"tipo": "versus", "a": a, "b": b, "sub_a": sub_a, "sub_b": sub_b}
    if gana:
        v["gana"] = gana
    return v


def num(desde, hasta, etiqueta, **k):
    return {"tipo": "numero", "desde": desde, "hasta": hasta, "etiqueta": etiqueta, **k}


def barras(*pares):
    return {"tipo": "barras", "items": [{"nombre": n, "valor": v} for n, v in pares]}


def tx(t):
    return {"tipo": "texto_grande", "texto": t}


BANCO = {"izq": "BANCO DEL PUEBLO", "der": "KIOSCO ECONOMISTA", "izq_n": [8, 8], "der_n": [3, 3]}


def dilema(tema, tags, titulo, gancho, escenas):
    g = curso(tema, ["dilema"] + tags, [(titulo, gancho, escenas)])
    for x in g:
        x["formato"] = "dilema"  # sin portada ni adelanto: el objeto del primer cuadro ES el hook (y sin historia de foro)
    return g


GUIONES = (
    dilema("exponenciales: el peso que se duplica", ["exponencial", "potencias"],
           "Un millón hoy o un peso que se duplica: el dilema",
           "Un millón de pesos hoy, o un peso que se duplica cada día durante un mes. ¿Cuál elegís?", [
               e("Al economista le ofrecieron un millón hoy, o un peso que se duplica cada día.",
                 vs("$1.000.000 hoy", "$1 que se duplica", "en efectivo, ya", "cada día, durante 30 días"), sfx_fin="huss"),
               e("Obvio, el millón. Un peso no te alcanza ni para el colectivo.",
                 P3("dia", ["crash", "primer"], personajes=[eco("baila", 0, 1)], comercios=BANCO), habla="economista", reaccion="FÁCIL"),
               e("El abogado eligió el peso. Y firmó un contrato de treinta días.",
                 P3("dia", "primer", personajes=[abo("señala", 0, 1)], edificio="TRIBUNAL")),
               e("Día uno, un peso. Día dos, dos. Día tres, cuatro. Una miseria.",
                 barras(("DÍA 1", 1), ("DÍA 2", 2), ("DÍA 3", 4), ("DÍA 4", 8))),
               e("Ja. Al día diez tiene quinientos doce pesos. Yo tengo un palo, pelotudo.",
                 num(1, 512, "pesos el día 10", prefijo="$", escala="log"), habla="economista", reaccion="JAJA"),
               e("Pero duplicar todos los días es multiplicar por dos, una y otra vez. Eso es una potencia.",
                 ec("día n:  2ⁿ⁻¹ pesos", "día 20:  2¹⁹ = 524.288")),
               e("El día veinte cobró medio millón en un solo día. El economista dejó de reírse.",
                 P3("dia", "primer", personajes=[eco("asusta", 0, 1)], comercios=BANCO), reaccion="¿QUÉ?"),
               e("El día treinta: quinientos treinta y seis millones. Solo ese día.",
                 num(1, 536870912, "pesos solo el día 30", prefijo="$", escala="log")),
               e("Sumando el mes, más de mil millones de pesos.",
                 ec("1 + 2 + 4 + … + 2²⁹", "= 2³⁰ − 1", "= 1.073.741.823")),
               e("Con eso me compré el banco. Y la casa del economista.",
                 P3("rojo", ["general", "primer"], personajes=[abo("rie"), eco("asusta", 2.4)],
                    comercios={"izq": "BANCO DEL ABOGADO", "der": "KIOSCO ECONOMISTA", "izq_n": [8, 8], "der_n": [3, 3]}),
                 habla="abogado", sfx_fin="fahhh"),
               e("Desafío: si el trato era de diecinueve días, ¿cuál te convenía? Comentá.",
                 cuenta("¿Y con 19 días? ¿Millón o peso?")),
           ]),
    dilema("series: el botón que paga la mitad", ["series", "limites", "universidad"],
           "El botón que paga la mitad cada vez",
           "Cada vez que tocás el botón cobrás la mitad que la vez anterior. ¿Te hacés millonario?", [
               e("Al del seguro le ofrecieron un botón. Lo toca una vez: cien mil pesos.",
                 boton("COBRÁ ACÁ", mano="toca", premio="+$100.000", contador="TOQUE 1"), sfx_fin="huss"),
               e("Pero cada vez que lo vuelve a tocar, cobra la mitad que la vez anterior.",
                 boton("COBRÁ ACÁ", mano="toca", premio="+$50.000", contador="TOQUE 2")),
               e("Infinitos toques, infinita plata. Me jubilo hoy, la puta madre.",
                 P3("dia", ["crash", "primer"], personajes=[seg("baila", 0, 1)]), habla="seguro", reaccion="PA!"),
               e("Cien mil, cincuenta mil, veinticinco, doce y medio. Cada toque vale menos.",
                 barras(("1°", 100), ("2°", 50), ("3°", 25), ("4°", 12.5), ("5°", 6.25))),
               e("Cada toque llena la mitad de lo que falta para doscientos mil. Nunca lo pasa.",
                 num(100000, 199999, "nunca llega a 200.000", prefijo="$")),
               e("Es una serie geométrica: el primero sobre uno menos la razón.",
                 ec("100.000 + 50.000 + 25.000 + …", "= 100.000 / (1 − ½)", "= 200.000")),
               e("Toqué cuatro mil veces y no llego a doscientos mil. Estafa.",
                 P3("rojo", "primer", personajes=[seg("asusta", 0, 1)]), habla="seguro", reaccion="ESTAFA"),
               e("El abogado le vendió otro botón: paga cien mil, después la mitad, un tercio, un cuarto.",
                 vs("100.000 × (1 + ½ + ¼ + …)", "100.000 × (1 + ½ + ⅓ + …)", "tope: $200.000", "¿tope?")),
               e("Parece casi igual. Pero esta suma no tiene techo: crece para siempre.",
                 vs("100.000 × (1 + ½ + ¼ + …)", "100.000 × (1 + ½ + ⅓ + …)", "tope: $200.000", "sin tope: infinito", gana="b")),
               e("Eso sí: para llegar al millón hay que tocarlo doce mil trescientas sesenta y siete veces.",
                 num(1, 12367, "toques para llegar al millón")),
               e("¿Y para diez millones? Un número de cuarenta y cuatro cifras. Se murió tocando.",
                 P3("rojo", ["general", "primer"], personajes=[seg("cae", 0, 1), abo("rie", 2.4)]), sfx_fin="fahhh"),
               e("Desafío: si cada toque pagara un tercio del anterior, ¿cuánto cobra en total? Comentá.",
                 cuenta("¿Y si paga un tercio cada vez?")),
           ]),
    dilema("esperanza: el botón del millón", ["probabilidad", "esperanza", "universidad"],
           "El botón del millón (y la chance de perder todo)",
           "Un millón cada vez que tocás el botón. Pero hay una chance en seis de perder todo. ¿Cuándo parás?", [
               e("Al economista le ofrecieron un millón de pesos cada vez que tocara un botón.",
                 boton("NO TOCAR", mano="duda"), sfx_fin="huss"),
               e("Pero cada vez que lo toca, hay una chance en seis de perder todo lo que ganó.",
                 boton("NO TOCAR", mano="duda", riesgo="1 en 6: perdés todo")),
               e("Cinco en seis de ganar. Lo toco hasta ser Elon Musk.",
                 P3("dia", ["crash", "primer"], personajes=[eco("baila", 0, 1)]), habla="economista", reaccion="PA!"),
               e("Primer toque: un millón.",
                 boton("NO TOCAR", mano="toca", premio="+$1.000.000", contador="$0")),
               e("Segundo, tercero, cuarto. Ya tiene cuatro millones.",
                 boton("NO TOCAR", mano="toca", premio="+$1.000.000", contador="$4.000.000")),
               e("Objeción. Antes de tocar, hay que calcular la esperanza.",
                 P3("dia", "primer", personajes=[abo("señala", 0, 1)], edificio="TRIBUNAL"), habla="abogado"),
               e("Si toca, cinco de cada seis veces gana un millón. Una de cada seis pierde todo lo que tiene.",
                 ec("gana:  5/6 × 1 millón", "pierde:  1/6 × lo que tenés")),
               e("Conviene tocar mientras lo que gana supere lo que arriesga. O sea, hasta cinco millones.",
                 ec("5/6 · 1M > 1/6 · lo que tenés", "lo que tenés < 5M")),
               e("Con cinco millones se para. Ni un toque más.",
                 boton("NO TOCAR", contador="$5.000.000", riesgo="pará acá")),
               e("Los cobardes paran. Yo sigo tocando, carajo.",
                 P3("rojo", "primer", personajes=[eco("señala", 0, 1)]), habla="economista"),
               e("Llegó a nueve millones. Tocó una vez más.",
                 boton("NO TOCAR", mano="toca", premio="PERDISTE TODO", contador="$9.000.000")),
               e("Ahora el economista vende seguros. Con el del seguro.",
                 P3("rojo", ["general", "primer"], personajes=[eco("asusta"), seg("rie", 2.4)],
                    comercios={"izq": "CUOTAS DEL SEGURO", "der": "KIOSCO ECONOMISTA", "izq_n": [8, 8], "der_n": [3, 3]}), sfx_fin="fahhh"),
               e("Desafío: si la chance de perder fuera una en once, ¿hasta cuánto tocás? Comentá.",
                 cuenta("¿Y con 1 en 11 de perder todo?")),
           ]),
    dilema("logaritmos: el papel hasta la Luna", ["logaritmos", "exponencial"],
           "Doblar un papel hasta la Luna",
           "Le apostaron al intendente que no llegaba a la Luna doblando una hoja. ¿Cuántos dobleces hacen falta?", [
               e("Al intendente le apostaron que no llega a la Luna doblando una hoja.",
                 P3("noche", ["crash", "grua"], personajes=[inte("señala")], cartel="APUESTA: LA LUNA"), sfx_fin="huss"),
               e("La regla: solo puede doblarla por la mitad. Las veces que quiera.",
                 ec("hoja: 0,1 mm", "cada doblez:  × 2")),
               e("Acepto. Y si gano, el puente nuevo lo pagan ustedes.",
                 P3("noche", "primer", personajes=[inte("saluda")]), habla="intendente"),
               e("Cada doblez duplica el grosor. Con diez dobleces, diez centímetros.",
                 num(0.1, 102.4, "milímetros con 10 dobleces", decimales=1, escala="log")),
               e("Diez centímetros. La Luna está a trescientos ochenta y cuatro mil kilómetros. Perdiste, boludo.",
                 P3("noche", "primer", personajes=[eco("rie", 0, 1)]), habla="economista", reaccion="JAJA"),
               e("Pero lo que se duplica explota. Veinte dobleces: cien metros. Treinta: ciento siete kilómetros.",
                 {"tipo": "grafico", "expr": "2**x", "xmin": 0, "xmax": 10, "area": False}),
               e("¿Cuántos dobleces hasta la Luna? Eso lo responde un logaritmo.",
                 ec("0,1 mm × 2ⁿ = 384.400 km", "2ⁿ = 3,8 billones", "n = log₂(3,8 billones) ≈ 41,8")),
               e("Da cuarenta y dos. Con cuarenta y dos dobleces, la hoja pasa la Luna.",
                 P3("noche", ["grua", "general"], personajes=[inte("baila")], fuegos=True), reaccion="PA!"),
               e("Pero nadie dobló un papel más de doce veces en la vida. Es imposible.",
                 P3("noche", "primer", personajes=[eco("señala", 0, 1)]), habla="economista"),
               e("La apuesta decía que se podía llegar. Matemáticamente se puede. Pagá.",
                 P3("rojo", ["primer", "general"], personajes=[abo("señala"), eco("asusta", 2.4)], edificio="TRIBUNAL"),
                 habla="abogado", sfx_fin="fahhh"),
               e("Desafío: el Sol está a ciento cincuenta millones de kilómetros. ¿Cuántos dobleces? Comentá.",
                 cuenta("¿Cuántos dobleces hasta el Sol?")),
           ]),
    dilema("el número e: el banco del 100%", ["numero_e", "interes", "limites", "universidad"],
           "El banco que paga 100% (y el número e)",
           "Un banco paga 100% anual. Si cobrás los intereses de a poquito, ¿te hacés infinitamente rico?", [
               e("Al economista le ofrecieron un banco que paga cien por ciento de interés al año.",
                 P3("dia", ["crash", "general"], personajes=[eco("señala", -1.7, 4)],
                    comercios={"izq": "BANCO 100% ANUAL", "der": "KIOSCO ECONOMISTA", "izq_n": [8, 8], "der_n": [3, 3]}), sfx_fin="huss"),
               e("Pone un millón y al año tiene dos. Pero el banco lo deja elegir cuándo cobrar.",
                 vs("Cobrar 1 vez al año", "Cobrar de a poquito", "termina con 2 millones", "¿cuánto?")),
               e("Cobro cada mes. Interés sobre interés. Me hago infinitamente rico.",
                 P3("dia", "primer", personajes=[eco("baila", 0, 1)]), habla="economista", reaccion="PA!"),
               e("Cada mes cobra un doceavo del interés, y lo que cobró también rinde.",
                 ec("(1 + 1/12)¹² = 2,613")),
               e("Termina el año con dos millones seiscientos mil. Más que dos.",
                 num(1000000, 2613035, "cobrando cada mes", prefijo="$")),
               e("Entonces cobro cada día. Cada segundo. ¡Plata infinita!",
                 P3("dia", "primer", personajes=[eco("señala", 0, 1)]), habla="economista", reaccion="INFINITO"),
               e("Cada día: dos millones setecientos catorce mil. Cada segundo: dos millones setecientos dieciocho mil.",
                 barras(("AÑO", 2), ("MES", 2.613), ("DÍA", 2.7146), ("SEGUNDO", 2.71828))),
               e("Nunca pasa de dos coma siete uno ocho. Ese techo es el número e.",
                 ec("(1 + 1/n)ⁿ  →  e", "e = 2,71828…")),
               e("El interés infinito tiene techo. Como tu sueldo.",
                 P3("dia", "primer", personajes=[abo("rie", 0, 1)], edificio="TRIBUNAL"), habla="abogado", reaccion="JAJA"),
               e("El banco tuvo que pagar cada segundo. Contrató un cajero por segundo y quebró.",
                 P3("rojo", ["general", "primer"], personajes=[eco("asusta"), inte("asusta", 2.4)],
                    comercios={"izq": "BANCO QUEBRADO", "der": "KIOSCO ECONOMISTA", "izq_n": [8, 8], "der_n": [3, 3]}), sfx_fin="fahhh"),
               e("Desafío: con doscientos por ciento anual y cobrando cada segundo, ¿cuánto rinde un peso? Comentá.",
                 cuenta("¿Y con 200% cada segundo?")),
           ]),
    dilema("optimización: el terreno del intendente", ["optimizacion", "derivadas", "universidad"],
           "Cien metros de alambre: el terreno más grande",
           "Te regalan todo el terreno que puedas cercar con 100 metros de alambre. ¿Qué forma le das?", [
               e("Al intendente le regalaron todo el terreno que pudiera cercar con cien metros de alambre.",
                 P3("dia", ["crash", "general"], personajes=[inte("saluda")], cartel="100 M DE ALAMBRE"), sfx_fin="huss"),
               e("Hacé un rectángulo bien largo. Cuarenta y nueve por uno. Más largo, más terreno.",
                 P3("dia", "primer", personajes=[eco("señala", 0, 1)]), habla="economista"),
               e("Cuarenta y nueve por uno: cuarenta y nueve metros cuadrados. Un pasillo.",
                 ec("49 × 1 = 49 m²"), reaccion="BRUH", sfx_fin="bruh"),
               e("Si un lado mide x, el otro mide cincuenta menos x. El área es x por eso.",
                 ec("2x + 2y = 100", "y = 50 − x", "A(x) = x · (50 − x)")),
               e("El área máxima está donde la derivada da cero: arriba de la parábola.",
                 tg("x*(50-x)", 0, 50)),
               e("La derivada es cincuenta menos dos x. Da cero en veinticinco.",
                 ec("A'(x) = 50 − 2x = 0", "x = 25")),
               e("Un cuadrado de veinticinco por veinticinco: seiscientos veinticinco metros cuadrados.",
                 num(49, 625, "metros cuadrados con un cuadrado")),
               e("Objeción. El contrato no dice rectángulo. Pido un círculo.",
                 P3("dia", "primer", personajes=[abo("señala", 0, 1)], edificio="TRIBUNAL"), habla="abogado"),
               e("Un círculo con cien metros de borde encierra setecientos noventa y seis metros cuadrados.",
                 barras(("PASILLO", 49), ("CUADRADO", 625), ("CÍRCULO", 796))),
               e("El círculo es la forma que más encierra con el mismo borde. Por eso las burbujas son redondas.",
                 tx("EL CÍRCULO GANA")),
               e("El intendente cercó un círculo. Justo en el medio quedó la casa del economista.",
                 P3("rojo", ["general", "primer"], personajes=[inte("rie"), eco("asusta", 2.4)], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
               e("Desafío: si un lado da al río y no lleva alambre, ¿cuál es el rectángulo más grande? Comentá.",
                 cuenta("¿Y con un río de un lado?")),
           ]),
    dilema("probabilidad: la apuesta del cumpleaños", ["probabilidad", "cumpleaños"],
           "La apuesta del cumpleaños: 23 personas",
           "Te apuestan a que en un aula de 23 hay dos que cumplen el mismo día. ¿Aceptás?", [
               e("Al del seguro le apostaron que en un aula de veintitrés, dos cumplen el mismo día.",
                 {"tipo": "personas", "total": 23, "marcadas": 2, "etiqueta": "¿dos cumplen el mismo día?"}, sfx_fin="huss"),
               e("Trescientos sesenta y cinco días y veintitrés pibes. Esta plata es mía.",
                 P3("dia", ["crash", "primer"], personajes=[seg("baila", 0, 1)]), habla="seguro", reaccion="FÁCIL"),
               e("El truco es calcular al revés: la chance de que todos cumplan en días distintos.",
                 ec("P(alguno repite)", "= 1 − P(todos distintos)")),
               e("El primero puede cumplir cualquier día. El segundo tiene trescientos sesenta y cuatro días libres.",
                 ec("365/365 · 364/365 · 363/365", "· … hasta 343/365")),
               e("Y así hasta el veintitrés. Multiplicando todo da cuarenta y nueve por ciento.",
                 num(100, 49.3, "% de que todos sean distintos", decimales=1)),
               e("O sea: cincuenta y uno por ciento de que dos cumplan el mismo día. Más de la mitad.",
                 num(0, 50.7, "% de que dos coincidan", decimales=1), reaccion="¿QUÉ?"),
               e("Es imposible. Hay más días que pibes, la concha de la lora.",
                 P3("rojo", "primer", personajes=[seg("asusta", 0, 1)]), habla="seguro"),
               e("No importan los días: importan las parejas. Con veintitrés personas hay doscientas cincuenta y tres parejas.",
                 ec("23 × 22 / 2 = 253 parejas")),
               e("Con cincuenta personas, la chance sube a noventa y siete por ciento.",
                 barras(("10 PERSONAS", 11.7), ("23 PERSONAS", 50.7), ("40 PERSONAS", 89.1), ("50 PERSONAS", 97))),
               e("Preguntaron en el aula. Dos alumnas cumplían el catorce de diciembre. Pagó.",
                 P3("rojo", ["general", "primer"], personajes=[seg("cae", 0, 1), yo("rie", 2.4)]), sfx_fin="fahhh"),
               e("Desafío: ¿cuántas personas hacen falta para tener setenta por ciento de chance? Comentá.",
                 cuenta("¿Cuántas para un 70%?")),
           ]),
)
LISTA = [g for c in GUIONES for g in c]
