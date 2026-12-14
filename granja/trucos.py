"""Cursos de TRUCOS para memorizar y resolver rápido (lo que la gente se lleva al parcial), contados como historias del
pueblo: el elenco hace la burrada, el truco aparece escrito en un cartel y se aplica en un ejemplo de verdad.
Cada guion: primera frase corta con el conflicto, diálogo con voz de cada personaje ("habla"), escenas 3D intercaladas
con la matemática, un remate catastrófico (lo usa el adelanto del arranque) y un desafío para comentar."""
from .biblioteca import P3, cuenta, curso, e, ec, pers


def yo(acc="señala", x=0, z=1):
    return {"x": x, "z": z, "accion": acc, "quien": "yo"}


def eco(acc="señala", x=-2.4, z=1.5):
    return {"x": x, "z": z, "accion": acc, "quien": "economista"}


def abo(acc="señala", x=2.4, z=1.5):
    return {"x": x, "z": z, "accion": acc, "quien": "abogado"}


def seg(acc="saluda", x=-2.4, z=1.5):
    return {"x": x, "z": z, "accion": acc, "quien": "seguro"}


def inte(acc="parado", x=0, z=2):
    return {"x": x, "z": z, "accion": acc, "quien": "intendente"}


def flujo(*pasos):
    return {"tipo": "flujo", "pasos": list(pasos)}


def mnemo(formula, *pares):
    return {"tipo": "mnemo", "pares": [list(x) for x in pares], "formula": formula}


def ronda(items, etiqueta):
    return {"tipo": "ronda", "items": items, "etiqueta": etiqueta, "centro": "↻ 4 pasos"}


def grados(arriba, abajo):
    return {"tipo": "barras", "items": [{"nombre": "Grado arriba", "valor": arriba}, {"nombre": "Grado abajo", "valor": abajo}]}


SARRUS = {"tipo": "sarrus", "m": [[1, 2, 3], [0, 1, 4], [5, 6, 0]]}


GUIONES = (
    curso("trucos para integrar", ["integrales", "trucos", "universidad"], [
        ("Integración por partes: la vaca vestida de uniforme",
         "La fórmula de integración por partes en una frase que no te olvidás más.", [
            e("El intendente le puso uniforme a una vaca.", P3("dia", ["crash", "primer"], personajes=[inte("saluda")], cartel="VACA MUNICIPAL", edificio="MUNICIPALIDAD"), sfx_fin="huss"),
            e("Desde hoy la vaca es empleada municipal. Y no se toca.", P3("dia", "primer", personajes=[inte("señala")], cartel="VACA MUNICIPAL"), habla="intendente"),
            e("Esa vaca te salva el parcial. Un día vi una vaca sin cola vestida de uniforme.", P3("dia", ["general", "orbita"], personajes=[yo("señala")], cartel="LA VACA DE PARTES"), sfx_fin="bruh"),
            e("Un día: u por d v. Una vaca: u por v. Sin cola: menos la integral. Vestida de uniforme: v por d u.", mnemo("∫ u·dv = u·v − ∫ v·du", ("Un día", "∫ u·dv"), ("vi", "="), ("una vaca", "u·v"), ("sin cola", "− ∫"), ("vestida de uniforme", "v·du"))),
            e("Yo integro x por e a la x de memoria. Da x al cuadrado medios por e a la x.", P3("dia", "primer", personajes=[eco("baila")]), habla="economista", reaccion="NOOO"),
            e("No, pelotudo. Usá la vaca. La u es x, el d v es e a la x.", ec("u = x      dv = eˣ dx", "du = dx    v = eˣ")),
            e("Una vaca: x por e a la x. Sin cola, menos la integral de e a la x.", ec("∫ x·eˣ dx = x·eˣ − ∫ eˣ dx")),
            e("Y esa integral es facilísima: e a la x. Listo.", ec("= x·eˣ − eˣ + C")),
            e("Objeción. La vaca no tiene título habilitante. Apelo la integral.", P3("rojo", ["primer", "general"], personajes=[abo("señala"), eco("asusta")], edificio="TRIBUNAL"), habla="abogado", sfx_fin="fahhh"),
            e("Desafío: integrá x por seno de x con la vaca. Comentá el resultado.", cuenta("∫ x·sen x dx = ?")),
        ]),
        ("ALPES: cómo elegir la u sin pensar",
         "El orden para elegir la u en integración por partes. Cinco letras.", [
            e("El economista eligió mal la u. Y la integral creció.", P3("rojo", ["crash", "primer"], personajes=[eco("asusta")], cartel="ERROR DE CALCULO"), sfx_fin="huss"),
            e("Elegí u igual x. Es lo más simple. ¿Qué puede salir mal?", P3("rojo", "primer", personajes=[eco("señala")]), habla="economista"),
            e("Integraba x por logaritmo de x. Y le quedó una integral peor que la que tenía.", ec("u = x  →  v = ∫ ln x dx", "= x·ln x − x  (peor)")),
            e("Para elegir la u hay una palabra: ALPES. Arcos, logaritmos, potencias, exponenciales, senos.", mnemo("u = la primera de ALPES", ("A", "Arcos"), ("L", "Logaritmos"), ("P", "Potencias"), ("E", "Exponenciales"), ("S", "Senos"))),
            e("La u es la que aparece primero en ALPES. El resto es d v.", P3("dia", ["general", "orbita"], personajes=[yo("señala")], cartel="A L P E S"), sfx_fin="bruh"),
            e("Logaritmo le gana a potencia. Entonces u es logaritmo de x y d v es x.", ec("u = ln x     dv = x dx", "du = dx/x   v = x²/2")),
            e("La vaca: x al cuadrado medios por logaritmo, menos la integral de x medios.", ec("= (x²/2)·ln x − ∫ x/2 dx", "= (x²/2)·ln x − x²/4 + C")),
            e("Le vendo un seguro contra integrales que crecen. No cubre integrales.", P3("dia", "primer", personajes=[seg("baila", 0, 1)]), habla="seguro"),
            e("El economista quiso patentar ALPES. Ya existía. Le hicieron juicio por plagio.", P3("rojo", ["general", "primer"], personajes=[eco("asusta"), abo("rie")], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Desafío: en x por coseno de x, ¿cuál es la u según ALPES? Comentá.", cuenta("∫ x·cos x dx  →  u = ?")),
        ]),
        ("Integración tabular: tres partes en diez segundos",
         "Cuando hay que hacer partes tres veces, hay una tabla que lo hace sola.", [
            e("El abogado tenía que integrar por partes tres veces.", P3("noche", ["crash", "primer"], personajes=[abo("asusta", 0, 1)], edificio="TRIBUNAL"), sfx_fin="huss"),
            e("Tres veces por partes. Pido una prórroga de seis meses.", P3("noche", "primer", personajes=[abo("señala", 0, 1)], edificio="TRIBUNAL"), habla="abogado"),
            e("Era x al cuadrado por e a la x. Yo lo hago con una tabla en diez segundos.", ec("∫ x²·eˣ dx")),
            e("A la izquierda, derivás hasta llegar a cero. A la derecha, integrás.", {"tipo": "tabla_di", "d": ["x²", "2x", "2", "0"], "i": ["eˣ", "eˣ", "eˣ", "eˣ"]}),
            e("Multiplicás en diagonal, alternando más, menos, más. Y se termina sola.", {"tipo": "tabla_di", "d": ["x²", "2x", "2", "0"], "i": ["eˣ", "eˣ", "eˣ", "eˣ"], "resultado": "x²eˣ − 2xeˣ + 2eˣ + C"}),
            e("Derivar la de arriba hasta el cero. Integrar la de abajo. Signos alternados. Eso es todo.", P3("noche", ["general", "orbita"], personajes=[yo("señala")], cartel="LA TABLA D-I"), sfx_fin="bruh"),
            e("Esto es ilegal. Si fuera tan fácil, no existiría mi consultora.", P3("noche", "primer", personajes=[eco("asusta", 0, 1)]), habla="economista"),
            e("Sirve siempre que una de las dos se haga cero derivando: polinomios por exponenciales o por senos.", pers(9, "lo hacen a mano 3 veces")),
            e("El abogado presentó la prórroga igual. Se la rechazaron en diez segundos.", P3("rojo", ["general", "primer"], personajes=[abo("asusta"), yo("rie", -2.4)], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Desafío: integrá x al cubo por e a la x con la tabla. Comentá.", cuenta("∫ x³·eˣ dx = ?")),
        ]),
    ]),
    curso("trucos para derivar", ["derivadas", "trucos", "universidad"], [
        ("La ronda del seno: derivar seno y coseno sin pensar",
         "Seno, coseno, menos seno, menos coseno. Una ronda que se repite para siempre.", [
            e("En la plaza hay una ronda que nunca termina.", P3("noche", ["crash", "orbita"], personajes=[yo("baila", 0, 1), eco("baila"), abo("baila")], cartel="LA RONDA DEL SENO"), sfx_fin="huss"),
            e("Seno pasa a coseno. Coseno pasa a menos seno. Menos seno a menos coseno. Y vuelve.", ronda(["sen", "cos", "−sen", "−cos"], "derivar")),
            e("Cada paso de la ronda es derivar una vez. Cuatro pasos y volvés a empezar.", ec("(sen x)' = cos x", "(cos x)' = −sen x")),
            e("La derivada de coseno es seno. Lo dice mi maletín.", P3("noche", "primer", personajes=[eco("señala", 0, 1)]), habla="economista", reaccion="FALSO"),
            e("Te comiste el menos, hijo de puta. Coseno da menos seno. La ronda no perdona.", ec("(cos x)' = −sen x  ✓", "(cos x)' = sen x   ✗")),
            e("Para integrar, la ronda gira al revés. Integral de coseno, seno.", ronda(["sen", "−cos", "−sen", "cos"], "integrar")),
            e("¿Y la derivada número cien? La ronda tiene cuatro pasos: cien dividido cuatro da justo. Volvés a seno.", ec("100 ÷ 4 = 25, resto 0", "derivada 100 = sen x")),
            e("Declaro la ronda patrimonio municipal. Prohibido girar al revés.", P3("rojo", "primer", personajes=[inte("señala")], edificio="MUNICIPALIDAD"), habla="intendente"),
            e("Y así quedó prohibido integrar en el pueblo. El economista lo celebró.", P3("rojo", ["general", "primer"], personajes=[eco("baila", 0, 1), yo("asusta", 2.4)], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Desafío: ¿cuál es la derivada número dos mil veintiséis de seno de x? Comentá.", cuenta("derivada 2026 de sen x = ?")),
        ]),
        ("Regla del cociente: el de arriba siempre primero",
         "La regla del cociente en una frase que no se te mezcla más.", [
            e("En la municipalidad, el de arriba siempre va primero.", P3("dia", ["crash", "grua"], personajes=[inte("saluda")], edificio="MUNICIPALIDAD", cartel="EL DE ARRIBA PRIMERO"), sfx_fin="huss"),
            e("Con la regla del cociente es igual. Derivás el de arriba y dejás el de abajo.", mnemo("(f/g)' = (f'g − fg') / g²", ("arriba derivado", "f'·g"), ("menos", "−"), ("abajo derivado", "f·g'"), ("sobre abajo²", "/ g²"))),
            e("Menos: dejás el de arriba y derivás el de abajo. Todo sobre el de abajo al cuadrado.", ec("(f/g)' = (f'·g − f·g') / g²")),
            e("Yo empiezo por el de abajo. Total, el orden de los factores no altera nada.", P3("dia", "primer", personajes=[eco("señala", 0, 1)]), habla="economista", reaccion="NOOO"),
            e("En una resta sí lo altera, pelotudo. Te da el resultado con el signo cambiado.", ec("f·g' − f'·g = −(f'·g − f·g')")),
            e("Ejemplo: x al cuadrado sobre x más uno. Arriba derivado, dos x, por el de abajo.", ec("f = x²   f' = 2x", "g = x + 1   g' = 1")),
            e("Menos x al cuadrado por uno. Todo sobre x más uno al cuadrado.", ec("= (2x(x+1) − x²) / (x+1)²", "= (x² + 2x) / (x+1)²")),
            e("Le vendo un seguro contra signos cambiados. Cubre todo menos los signos.", P3("dia", "primer", personajes=[seg("baila", 0, 1)]), habla="seguro"),
            e("El economista firmó el presupuesto con el signo al revés. El pueblo ahora debe plata.", P3("rojo", ["general", "primer"], personajes=[eco("asusta"), inte("asusta", 2.4)], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Desafío: derivá seno de x sobre x con el de arriba primero. Comentá.", cuenta("(sen x / x)' = ?")),
        ]),
        ("Regla del producto: cada uno se deriva por turno",
         "Derivar un producto es por turnos: uno se deriva, el otro espera.", [
            e("El abogado y el economista tenían que derivar juntos.", P3("dia", ["crash", "general"], personajes=[eco("señala"), abo("señala")], cartel="DERIVAR POR TURNOS"), sfx_fin="huss"),
            e("Derivamos los dos a la vez y listo. Es más eficiente.", P3("dia", "primer", personajes=[eco("baila", 0, 1)]), habla="economista"),
            e("Derivar los dos a la vez es el error más común. La derivada del producto no es el producto de las derivadas.", ec("(f·g)' ≠ f'·g'")),
            e("Es por turnos. Primero se deriva uno y el otro espera. Después al revés. Y sumás.", mnemo("(f·g)' = f'·g + f·g'", ("turno 1", "f'·g"), ("más", "+"), ("turno 2", "f·g'"))),
            e("Ejemplo: x al cuadrado por seno. Turno uno: dos x por seno.", ec("f = x²   f' = 2x", "g = sen x   g' = cos x")),
            e("Turno dos: x al cuadrado por coseno. Sumás los dos turnos.", ec("(x²·sen x)' =", "2x·sen x + x²·cos x")),
            e("Apelo. Mi cliente esperó su turno y exige daños y perjuicios.", P3("rojo", "primer", personajes=[abo("señala", 0, 1)], edificio="TRIBUNAL"), habla="abogado"),
            e("Con tres factores es igual: tres turnos, en cada uno se deriva uno solo.", ec("(f·g·h)' = f'gh + fg'h + fgh'")),
            e("El juez falló por turnos: primero condenó al economista. Después al abogado.", P3("rojo", ["general", "primer"], personajes=[eco("asusta"), abo("asusta")], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Desafío: derivá x por e a la x por turnos. Comentá.", cuenta("(x·eˣ)' = ?")),
        ]),
    ]),
    curso("trucos de límites", ["limites", "trucos", "universidad"], [
        ("Límites al infinito: la pelea de grados",
         "Un límite al infinito se resuelve mirando quién tiene el grado más alto.", [
            e("En el pueblo se organizó una pelea de polinomios.", P3("noche", ["crash", "grua"], personajes=[eco("baila"), abo("baila")], cartel="PELEA DE GRADOS"), sfx_fin="huss"),
            e("Cuando x se va a infinito, solo importa el término de grado más alto. El resto es relleno.", ec("3x² + 5x + 1  ≈  3x²")),
            e("Regla uno: si arriba tiene más grado, gana arriba y el límite es infinito.", grados(3, 2)),
            e("Regla dos: si abajo tiene más grado, gana abajo y da cero.", grados(1, 2)),
            e("Mi polinomio tiene el número más grande: un millón por x. Gano yo.", P3("noche", "primer", personajes=[eco("señala", 0, 1)]), habla="economista", reaccion="JAJA"),
            e("Pierde contra cualquier x al cuadrado, boludo. Manda el grado, no el número.", ec("x² / (1000000·x)  →  ∞")),
            e("Regla tres: si empatan en grado, el límite es el cociente de los números de adelante.", grados(2, 2)),
            e("Empate en grado. Pido revisión del VAR.", P3("noche", "primer", personajes=[abo("señala", 0, 1)]), habla="abogado"),
            e("Mientras el abogado apelaba, el polinomio de grado tres se comió a los dos.", P3("rojo", ["monstruo", "hombro"], personajes=[eco("asusta"), abo("asusta")], monstruo={"z0": 30, "z1": 12, "acelera": True, "ruge": True}), sfx_fin="fahhh"),
            e("Desafío: ¿cuánto da cuatro x al cubo menos x sobre dos x al cubo más siete? Comentá.", cuenta("(4x³ − x) / (2x³ + 7)  →  ?")),
        ]),
        ("L'Hôpital: cero sobre cero se deriva por separado",
         "Cuando un límite da cero sobre cero, derivás arriba y abajo por separado.", [
            e("El economista dividió cero por cero y le dio uno.", P3("rojo", ["crash", "primer"], personajes=[eco("baila", 0, 1)], cartel="0 / 0 = 1"), sfx_fin="huss"),
            e("Cero sobre cero es uno. Todo número dividido por sí mismo da uno.", P3("rojo", "primer", personajes=[eco("señala", 0, 1)]), habla="economista", reaccion="NOOO"),
            e("Cero sobre cero no es un número, es una indeterminación. Puede dar cualquier cosa.", ec("lím  sen x / x  =  0/0  ¿?", "x→0")),
            e("Truco: derivás el de arriba y el de abajo, cada uno por su lado. No es la regla del cociente.", mnemo("lím f/g = lím f'/g'", ("derivo arriba", "f'"), ("derivo abajo", "g'"), ("NO cociente", "✗ (f/g)'"))),
            e("Seno de x sobre x. Arriba, coseno. Abajo, uno. En cero da uno.", ec("lím sen x / x = lím cos x / 1", "= cos 0 = 1")),
            e("Otro: x al cuadrado menos uno sobre x menos uno, en uno. Derivás: dos x sobre uno. Da dos.", ec("lím (x² − 1)/(x − 1)", "= lím 2x / 1 = 2")),
            e("Entonces lo aplico a todo. Uno sobre dos, derivo, cero sobre cero.", P3("dia", "primer", personajes=[abo("señala", 0, 1)]), habla="abogado"),
            e("Solo vale si da cero sobre cero o infinito sobre infinito. Si no, inventás cualquier cosa, carajo.", ec("solo si:  0/0   o   ∞/∞")),
            e("El abogado aplicó L'Hôpital a su sueldo. Ahora cobra cero.", P3("rojo", ["general", "primer"], personajes=[abo("asusta"), yo("rie", -2.4)], edificio="TRIBUNAL"), sfx_fin="fahhh"),
            e("Desafío: e a la x menos uno sobre x, cuando x va a cero. Comentá.", cuenta("lím (eˣ − 1)/x = ?")),
        ]),
    ]),
    curso("trucos de álgebra lineal", ["algebra", "matrices", "trucos", "universidad"], [
        ("Determinante 3x3: las diagonales de Sarrus",
         "El determinante de una matriz de tres por tres con diagonales que bajan y suben.", [
            e("El intendente mandó a calcular un determinante de tres por tres.", P3("dia", ["crash", "grua"], personajes=[inte("señala")], edificio="MUNICIPALIDAD", cartel="DETERMINANTE 3X3"), sfx_fin="huss"),
            e("Lo necesito para mañana. Y sin calculadora.", P3("dia", "primer", personajes=[inte("señala")], edificio="MUNICIPALIDAD"), habla="intendente"),
            e("Copiás las dos primeras columnas a la derecha. Quedan diagonales largas.", SARRUS),
            e("Las diagonales que bajan suman. Las que suben restan.", ec("baja: 1·1·0 + 2·4·5 + 3·0·6", "= 0 + 40 + 0 = 40")),
            e("Ahora las que suben, y las restás.", ec("sube: 3·1·5 + 1·4·6 + 2·0·0", "= 15 + 24 + 0 = 39")),
            e("Cuarenta menos treinta y nueve. Da uno.", dict(SARRUS, det="40 − 39 = 1")),
            e("Yo sumé todas las diagonales. Me dio setenta y nueve. Más es mejor.", P3("dia", "primer", personajes=[eco("baila", 0, 1)]), habla="economista", reaccion="JAJA"),
            e("Las que bajan suman, las que suben restan. Como tus acciones, la puta madre.", P3("dia", ["general", "orbita"], personajes=[yo("señala")], cartel="BAJAN SUMAN"), sfx_fin="bruh"),
            e("Solo sirve para tres por tres. En cuatro por cuatro, el economista lo intentó y quebró.", P3("rojo", ["general", "primer"], personajes=[eco("asusta"), inte("asusta", 2.4)], edificio="MUNICIPALIDAD"), sfx_fin="fahhh"),
            e("Desafío: calculá el determinante con Sarrus y comentá.", cuenta("|2 0 1 ; 1 3 0 ; 0 1 1| = ?")),
        ]),
    ]),
    curso("trucos de trigonometría", ["trigonometria", "trucos", "universidad"], [
        ("Los valores del seno: la escalera de raíces",
         "Los senos de 0, 30, 45, 60 y 90 grados con una escalera de raíces.", [
            e("El intendente quería una escalera hasta la luna.", P3("noche", ["crash", "grua"], personajes=[inte("señala")], cartel="ESCALERA MUNICIPAL"), sfx_fin="huss"),
            e("Cinco escalones, y cada uno tiene que ser un seno famoso.", P3("noche", "primer", personajes=[inte("saluda")]), habla="intendente"),
            e("Escribí raíz de cero, de uno, de dos, de tres y de cuatro. Todo sobre dos.", {"tipo": "escalera", "escalones": ["√0/2", "√1/2", "√2/2", "√3/2", "√4/2"], "abajo": ["0°", "30°", "45°", "60°", "90°"]}),
            e("Eso son los senos de cero, treinta, cuarenta y cinco, sesenta y noventa grados.", ec("sen: 0   1/2   √2/2   √3/2   1")),
            e("Para el coseno, la misma escalera pero bajando.", ec("cos: 1   √3/2   √2/2   1/2   0")),
            e("Seno de treinta es raíz de tres sobre dos. Lo estudié en una universidad privada.", P3("noche", "primer", personajes=[eco("señala", 0, 1)]), habla="economista", reaccion="FALSO"),
            e("Ese es el de sesenta, boludo. Contá los escalones: treinta es el segundo, raíz de uno sobre dos.", ec("sen 30° = √1/2 = 1/2")),
            e("Y la tangente sale dividiendo: seno sobre coseno en cada escalón.", ec("tg 45° = (√2/2)/(√2/2) = 1")),
            e("Construyeron la escalera con los valores del economista. Se cayó en el escalón dos.", P3("rojo", ["general", "primer"], personajes=[eco("cae"), inte("asusta", 2.4)]), sfx_fin="fahhh"),
            e("Desafío: ¿cuánto da seno de sesenta por coseno de treinta? Comentá.", cuenta("sen 60° · cos 30° = ?")),
        ]),
    ]),
)
LISTA = [g for c in GUIONES for g in c]
