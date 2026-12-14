"""HISTORIAS DE REDDIT PICANTES QUE GIRAN A MATEMÁTICA (el formato estrella del canal).
La receta del primer video (la asíntota): una pareja adulta en una publicación de foro, una frase con doble sentido que
en realidad es un término de matemática, la historia escala con insinuaciones sobre gameplay de fondo, el giro revela
que estaban estudiando, una clase de verdad con visuales, un remate que vuelve a la historia con el concepto como doble
sentido, la invitación a seguir y un desafío para comentar. Un minuto y medio, voz rápida (+30%).
Límites fijos: adultos con edad (24 a 38), nada explícito (solo doble sentido), nada de escuela ni menores.
Hay guiones escritos a mano (LISTA, con la matemática verificada) y Groq escribe nuevos con la misma receta (generar)."""
import json
import random
import re

ELENA, VALENTINA, TOMAS, MATEO = "es-AR-ElenaNeural", "es-UY-ValentinaNeural", "es-AR-TomasNeural", "es-UY-MateoNeural"
CLIPS = ["mj2kk_PePxk", "FliAJIzVEBY", "mlvT-wCoGQ8", "DYxFa_ZFj_c"]  # los clips de fondo largos (el de 20 s se repite mucho)
PROBABILIDAD = 0.5  # de los videos que escribe Groq, la mitad son historias picantes
NADA = {"tipo": "nada"}


def e(narracion, visual, **extra):
    return {"narracion": narracion, "visual": visual, **extra}


def reddit(sub, titulo):
    return {"tipo": "reddit", "sub": sub, "titulo": titulo}


def tx(t):
    return {"tipo": "texto_grande", "texto": t}


def ec(*lineas):
    return {"tipo": "ecuacion", "lineas": list(lineas)}


def graf(expr, a, b, area=False, muestra=None):
    v = {"tipo": "grafico", "expr": expr, "xmin": a, "xmax": b, "area": area}
    if muestra:
        v["muestra"] = muestra
    return v


def tg(expr, a, b):
    return {"tipo": "tangente", "expr": expr, "xmin": a, "xmax": b}


def riemann(expr, a, b):
    return {"tipo": "riemann", "expr": expr, "xmin": a, "xmax": b, "a": a, "b": b}


def num(desde, hasta, etiqueta, **k):
    return {"tipo": "numero", "desde": desde, "hasta": hasta, "etiqueta": etiqueta, **k}


def barras(*pares, linea=None):
    v = {"tipo": "barras", "items": [{"nombre": n, "valor": x} for n, x in pares]}
    if linea:
        v["linea"] = {"nombre": linea[0], "valor": linea[1]}
    return v


def recta(mn, mx, *puntos):
    return {"tipo": "recta", "min": mn, "max": mx, "puntos": [{"nombre": n, "x": x} for n, x in puntos]}


def flujo(*pasos):
    return {"tipo": "flujo", "pasos": list(pasos)}


def desafio(texto):
    return {"tipo": "cuenta", "desde": 3, "texto": texto}


def picante(tema, tags, titulo, portada, descripcion, voz, clip, escenas):
    escenas[0]["mood"] = "intriga"
    return {"id": f"{tema}-1", "titulo": titulo, "portada": portada, "descripcion": descripcion,
            "hashtags": ["historiasdereddit", "storytime"] + tags + ["matematica"], "parte": (1, 1), "tema": tema,
            "hook": escenas[0]["narracion"][:140], "formato": "reddit_picante", "hook_propio": True, "clip": clip,
            "voz": voz, "velocidad": "+30%", "tono": "+0Hz", "escenas": escenas}


# El original (ya publicado): la vara de calidad que Groq recibe como ejemplo. No se vuelve a renderizar.
ASINTOTA = picante("límites: asíntotas", ["limites"], "Mi novio me dijo que esta noche me iba a hacer de todo",
                   "MI NOVIO ME IBA A HACER *DE TODO*", "storytime: mi ex era una asíntota 💀", ELENA, CLIPS[0], [
    e("Mi novio me dijo que esta noche me iba a hacer de todo. Terminamos a las cuatro de la mañana.",
      reddit("r/relaciones", "Mi novio (29) me dijo que esta noche me iba a hacer de todo. Terminamos a las 4 AM y todavía me tiemblan las piernas.")),
    e("Apagó la luz, cerró con llave y me dijo: ponete cómoda, que esto va para largo.", NADA),
    e("Hacía semanas que le pedía más acción. Por fin, pensé.", NADA),
    e("Se arrodilló al lado de la cama y sacó algo grande, largo y duro.", NADA, reaccion="UFF"),
    e("Me dijo: arrancamos despacito, y después lo hacemos por partes.", NADA),
    e("Estuvimos horas. Él arriba del escritorio, yo abajo, cambiando de variable cada diez minutos.", NADA),
    e("A las cuatro yo estaba toda transpirada, y me dijo:", NADA),
    e("Perdón, mi amor. Me acerco, me acerco, pero nunca llego, la puta madre. Soy una asíntota.", NADA, reaccion="¿QUÉ?", sfx_fin="vineboom"),
    e("Lo grande, largo y duro era la carpeta de Análisis. Doscientas hojas.", tx("LA CARPETA DE ANÁLISIS"), reaccion="JAJA"),
    e("Para entender por qué lo dejé, tenés que saber qué es una asíntota.", tx("¿QUÉ ES UNA ASÍNTOTA?")),
    e("Mirá la función uno sobre x.", graf("1/x", 0.2, 10)),
    e("Cuando x crece, se achica: un décimo, un centésimo, un milésimo.", ec("x = 10  →  0,1", "x = 100  →  0,01", "x = 1000  →  0,001")),
    e("Se acerca al cero cada vez más, pero nunca lo toca. Esa recta es la asíntota.", tx("SE ACERCA. NUNCA LLEGA.")),
    e("El límite da cero: llega en el límite. En la vida real, jamás.", ec("lím 1/x = 0", "x→∞", "pero 1/x nunca vale 0")),
    e("Y cerca del cero, al revés: se dispara al infinito. Explota.", ec("x = 0,001  →  1/x = 1000", "x = 0: asíntota vertical")),
    e("Mi ex anterior era así: asíntota vertical. Explotaba enseguida.", tx("ASÍNTOTA VERTICAL"), reaccion="JAJA"),
    e("Ahora salgo con un ingeniero. Función continua: sin saltos, sin cortes, y siempre llega.", NADA),
    e("Anoche llegó al límite. Tres veces. Si te pasó algo parecido, seguime.", NADA, reaccion="PA!", sfx_fin="fahhh"),
    e("Desafío: ¿a qué recta se acerca dos x más uno, sobre x? Comentá.", desafio("¿A qué recta se acerca (2x + 1)/x?")),
])

LISTA = [
    picante("derivadas: la tangente", ["derivadas"], "Mi novio me dijo que me iba a tocar en un solo punto",
            "ME IBA A TOCAR EN *UN SOLO PUNTO*", "storytime: mi ex era una secante 💀", ELENA, CLIPS[1], [
        e("Mi novio me dijo que esta noche me iba a tocar en un solo punto. Pero justo en el que es.",
          reddit("r/relaciones", "Mi novio (31) me dijo que esta noche me iba a tocar en un solo punto. Pero justo en el que es.")),
        e("Tengo treinta años y no sabía si emocionarme o preocuparme.", NADA),
        e("Llegó con una regla larguísima y me dijo: acostate, que te voy a medir las curvas.", NADA, reaccion="UFF"),
        e("Me recorrió entera, despacito, de izquierda a derecha, sin despegarse ni un milímetro.", NADA),
        e("De golpe se frenó, apoyó la regla y me dijo: acá.", NADA),
        e("Le pregunté si eso era todo. Y me dijo: sí, boluda, la tangente toca en un solo punto.", NADA, reaccion="¿QUÉ?", sfx_fin="vineboom"),
        e("Mis curvas eran la parábola del parcial de Análisis. La regla era la tangente.", tx("LA TANGENTE"), reaccion="JAJA"),
        e("Ahora te lo explico a vos.", tx("¿QUÉ ES LA TANGENTE?")),
        e("Mirá la parábola x al cuadrado. La tangente la toca en un punto, con la misma inclinación que la curva.", tg("x**2", -3, 3)),
        e("Esa inclinación es la pendiente. Y la pendiente de la tangente es la derivada.", ec("f(x) = x²", "f'(x) = 2x")),
        e("En x igual a uno, la derivada vale dos: la recta sube dos por cada paso.", ec("f'(1) = 2·1 = 2", "sube 2 por cada 1")),
        e("La recta es y igual a dos x menos uno. Toca la parábola en el uno, uno, y en ningún otro lado.", ec("y = 2x − 1", "toca en (1, 1)", "y en ningún otro")),
        e("Y donde la tangente queda acostada, con pendiente cero, está el mínimo.", ec("f'(0) = 0", "mínimo en x = 0")),
        e("Mi ex era una secante: me cortaba en dos puntos y se iba.", tx("MI EX: SECANTE"), reaccion="JAJA"),
        e("Este es una tangente: un solo punto, pero con la pendiente exacta.", NADA),
        e("Anoche encontró mi mínimo. Y mi máximo. Si a vos también te tocaron así, seguime.", NADA, reaccion="PA!", sfx_fin="fahhh"),
        e("Desafío: ¿cuánto vale la pendiente de la tangente a x al cuadrado en x igual a tres? Comentá.", desafio("Pendiente de x² en x = 3")),
    ]),
    picante("exponenciales: el doble cada noche", ["exponencial"], "Mi novia me dijo que cada noche íbamos a duplicar",
            "CADA NOCHE *EL DOBLE*", "storytime: lo exponencial no se aguanta 💀", TOMAS, CLIPS[2], [
        e("Mi novia me dijo que cada noche íbamos a duplicar. A la semana, los vecinos me aplaudían en el ascensor.",
          reddit("r/confesiones", "Mi novia (27) me dijo que cada noche íbamos a duplicar. A la semana los vecinos me aplaudían en el ascensor.")),
        e("La primera noche, una. Tranqui, romántico, con velitas.", NADA),
        e("La segunda, dos. Yo me sentía un atleta olímpico.", NADA),
        e("La tercera, cuatro. La cuarta, ocho. Dormía de día, como un murciélago.", NADA, reaccion="UFF"),
        e("La quinta noche me esperó en la puerta y me dijo: hoy tocan dieciséis. Elongá.", NADA),
        e("A la séptima me dijo sesenta y cuatro, y le confesé que no daba más.", NADA),
        e("Me miró con lástima: si todavía no arrancamos con la segunda hoja, pelotudo.", NADA, reaccion="¿QUÉ?", sfx_fin="vineboom"),
        e("Eran ejercicios. De la guía de exponenciales. Sesenta y cuatro ejercicios.", tx("EJERCICIOS DE LA GUÍA"), reaccion="JAJA"),
        e("Y acá está la trampa: cada noche no suma, multiplica por dos.", ec("noche 1 → 1", "noche 2 → 2", "noche 3 → 4", "noche n → 2ⁿ⁻¹")),
        e("Eso es crecimiento exponencial: al principio parece nada, y de golpe se te viene encima.", graf("2**x", 0, 10)),
        e("A la noche diez tocaban quinientos doce. A la noche veinte, más de medio millón.", num(1, 524288, "ejercicios la noche 20", escala="log")),
        e("Y la noche treinta, quinientos treinta y seis millones. Más ejercicios que gente en toda Sudamérica.", num(1, 536870912, "ejercicios la noche 30", escala="log")),
        e("¿Y qué noche pasás los mil? Lo dice el logaritmo, que es la cuenta al revés de la potencia.", ec("2ⁿ⁻¹ ≥ 1000", "n − 1 ≥ log₂ 1000 ≈ 9,97", "n = 11")),
        e("Sumando de a uno, en un mes serían treinta. Duplicando, quinientos millones.", barras(("SUMANDO 1", 30), ("DUPLICANDO", 536870912))),
        e("Al final la dejé yo. Tanto crecimiento exponencial y nunca llegamos a la parte de los límites.", NADA, reaccion="JAJA"),
        e("Ahora salgo con una de Letras. Lineal: una por noche, y sin ejercicios.", NADA),
        e("Si a vos también te pidieron el doble, seguime.", NADA, reaccion="PA!", sfx_fin="fahhh"),
        e("Desafío: ¿qué noche pasa el millón? Comentá.", desafio("Noche n → 2ⁿ⁻¹: ¿qué noche pasa el millón?")),
    ]),
    picante("límites: los laterales", ["limites"], "Mi novia me dijo que esta noche era por los dos lados",
            "ESTA NOCHE *POR LOS DOS LADOS*", "storytime: el límite no existe 💀", MATEO, CLIPS[3], [
        e("Mi novia me dijo que esta noche lo hacíamos por los dos lados. Y que si no llegaba al mismo lugar, no existía.",
          reddit("r/relaciones", "Mi novia (26) me dijo: esta noche, por los dos lados. Y si no llegás al mismo lugar, no existís.")),
        e("Tengo veintinueve años y nunca me habían hablado así.", NADA),
        e("Me sentó en la cama, me miró fijo y me dijo: primero, por la izquierda.", NADA, reaccion="UFF"),
        e("Arranqué despacito, acercándome, acercándome, y ella: bien, vas llegando a uno.", NADA),
        e("Después me dijo: ahora por la derecha. Y yo, todo transpirado, me acerqué igual.", NADA),
        e("Y me frenó en seco: no, mi amor. Por la derecha llegaste a tres.", NADA),
        e("Si por los dos lados no llegás al mismo lugar, el límite no existe. Andá a estudiar, boludo.", NADA, reaccion="¿QUÉ?", sfx_fin="vineboom"),
        e("Mi novia estudia ingeniería. Me estaba tomando el parcial de límites.", tx("LÍMITES LATERALES"), reaccion="JAJA"),
        e("Mirá esta función: por la izquierda viene pegada al uno, y por la derecha, pegada al tres.", graf("2 + abs(x)/x", -3, 3, muestra="y = 2 + |x|/x")),
        e("Por la izquierda, el límite da uno. Por la derecha, da tres.", ec("x → 0⁻ :  f(x) → 1", "x → 0⁺ :  f(x) → 3")),
        e("Como no coinciden, el límite en cero no existe. Punto. No hay negociación.", tx("EL LÍMITE NO EXISTE")),
        e("Con x al cuadrado sí: por la izquierda y por la derecha llega a cero. Ahí el límite existe.", graf("x**2", -2, 2)),
        e("Y ojo: no importa cuánto vale la función justo en el punto. Importa a dónde se acerca.", ec("el límite no mira", "cuánto vale f(0):", "mira a dónde se acerca")),
        e("Ahora estudiamos todas las noches. Por la izquierda, por la derecha.", NADA),
        e("Y anoche, por fin, llegamos los dos al mismo lugar. El límite existe.", NADA, reaccion="PA!"),
        e("Si a vos también te bocharon por un lado, seguime.", NADA, sfx_fin="fahhh"),
        e("Desafío: ¿existe el límite de valor absoluto de x, sobre x, en cero? Sí o no. Comentá.", desafio("¿Existe el límite de |x|/x en x → 0?")),
    ]),
    picante("función lineal: perpendiculares", ["funcionlineal"], "Mi novio me pidió que lo hagamos perpendicular",
            "ME PIDIÓ QUE LO HAGAMOS *PERPENDICULAR*", "storytime: ahora somos secantes 💀", VALENTINA, CLIPS[0], [
        e("Hace tres años que con mi novio somos paralelos. Anoche me pidió que lo hagamos perpendicular.",
          reddit("r/relaciones", "Hace 3 años que con mi novio (32) somos paralelos. Anoche me pidió que lo hagamos perpendicular.")),
        e("Paralelos: misma dirección, mismo ritmo, y nunca, nunca nos cruzábamos.", NADA),
        e("Yo no sabía si buscarlo en Google o llamar a mi hermana.", NADA),
        e("Apagó la luz, sacó una escuadra y me dijo: noventa grados, ni uno más.", NADA, reaccion="UFF"),
        e("Me dijo que si no estábamos bien inclinados, no iba a funcionar.", NADA),
        e("Estuvimos dos horas buscando la inclinación justa. Yo arriba de la mesa, él con la calculadora.", NADA),
        e("Y cuando por fin lo logramos, gritó: ¡menos uno! ¡Da menos uno, la puta madre!", NADA, reaccion="¿QUÉ?", sfx_fin="vineboom"),
        e("Era el trabajo práctico de función lineal. Lo entregábamos a las ocho.", tx("FUNCIÓN LINEAL"), reaccion="JAJA"),
        e("Te lo explico porque me costó una noche entera. Toda recta tiene pendiente: cuánto sube por cada paso.", graf("2*x + 1", -3, 3)),
        e("Dos rectas con la misma pendiente son paralelas: van iguales para siempre y no se cruzan nunca.", ec("y = 2x + 1", "y = 2x + 5", "misma pendiente:", "paralelas")),
        e("Perpendiculares se cruzan en ángulo recto, y sus pendientes multiplicadas dan menos uno.", ec("y = 2x + 1", "y = −½x + 1", "2 · (−½) = −1  ✓")),
        e("O sea: das vuelta la pendiente y le cambiás el signo. Dos se vuelve menos un medio.", flujo("Pendiente 2", "Dar vuelta: ½", "Cambiar signo: −½")),
        e("El error clásico es cambiar solo el signo. Menos dos no es perpendicular.", ec("2 · (−2) = −4", "−4 ≠ −1  ✗")),
        e("Ahora no somos paralelos. Somos secantes: nos cruzamos en un punto. Pero qué punto.", NADA, reaccion="PA!"),
        e("Mi mamá no entiende por qué estoy tan contenta con la función lineal.", NADA, reaccion="JAJA"),
        e("Si vos también vivís en paralelo, seguime.", NADA, sfx_fin="fahhh"),
        e("Desafío: ¿qué pendiente tiene la perpendicular a y igual a tres x más dos? Comentá.", desafio("Perpendicular a y = 3x + 2: ¿pendiente?")),
    ]),
    picante("integrales: el área bajo la curva", ["integrales"], "Mi novio me dijo que iba a cubrir cada centímetro de mis curvas",
            "IBA A CUBRIR *CADA CENTÍMETRO*", "storytime: mi ex lo hacía con dos rectángulos 💀", ELENA, CLIPS[2], [
        e("Mi novio me dijo que le encantan mis curvas, y que esta noche iba a cubrir cada centímetro.",
          reddit("r/relaciones", "Mi novio (30) me dijo que le encantan mis curvas y que esta noche iba a cubrir cada centímetro.")),
        e("Tengo veintiocho años y nadie me había hablado nunca con tanta seguridad.", NADA),
        e("Me dijo: acostate, que vamos de a poquito, de abajo hacia arriba.", NADA, reaccion="UFF"),
        e("Y empezó. Primero con cosas grandes, toscas. Quedaban huecos por todos lados.", NADA),
        e("Después, cada vez más finito, más chiquito, más preciso. No dejaba nada afuera.", NADA),
        e("A las tres de la mañana me dijo: ya casi, ya casi, me falta un poquito.", NADA),
        e("Y gritó: ¡dos coma sesenta y siete! ¡Ocho tercios, la concha de la lora!", NADA, reaccion="¿QUÉ?", sfx_fin="vineboom"),
        e("Estaba calculando el área bajo la curva de mi trabajo práctico. Con rectangulitos.", tx("EL ÁREA BAJO LA CURVA"), reaccion="JAJA"),
        e("Para que entiendas lo que viví: la integral es el área que queda abajo de una curva.", graf("x**2", 0, 2, area=True)),
        e("Como un área curva no se mide directo, la llenás de rectángulos, cada vez más finitos.", riemann("x**2", 0, 2)),
        e("Con dos rectángulos te da uno. Con cuatro, uno coma setenta y cinco. Te vas acercando.", ec("2 rectángulos → 1", "4 rectángulos → 1,75", "∞ rectángulos → 2,67")),
        e("Con infinitos, el error desaparece. Eso es la integral: ocho tercios.", ec("∫₀² x² dx = 8/3", "≈ 2,67")),
        e("Y la cuenta rápida: le sumás uno al exponente y dividís por el nuevo.", ec("∫ x² dx = x³/3", "2³/3 − 0³/3 = 8/3")),
        e("Mi ex lo hacía con dos rectángulos y se creía un genio. Le faltaba más de la mitad.", tx("MI EX: DOS RECTÁNGULOS"), reaccion="JAJA"),
        e("Este usa infinitos. Infinitos rectangulitos. No se le escapa ni un centímetro.", NADA, reaccion="PA!"),
        e("Si a vos también te dejaron huecos, seguime.", NADA, sfx_fin="fahhh"),
        e("Desafío: ¿cuánto da el área bajo y igual a x, entre cero y cuatro? Comentá.", desafio("Área bajo y = x entre 0 y 4")),
    ]),
    picante("estadística: media y mediana", ["estadistica"], "Mi novia me dejó porque en promedio cumplía pero la mediana daba cero",
            "EN PROMEDIO CUMPLÍA. *LA MEDIANA: CERO*", "storytime: me dejaron por estadística 💀", TOMAS, CLIPS[3], [
        e("Mi novia me dejó porque, en promedio, yo cumplía. Pero la mediana daba cero.",
          reddit("r/relaciones", "Mi novia (30) me dejó porque 'en promedio cumplías, pero la mediana da cero'. ¿Soy el problema?")),
        e("Tengo treinta y dos años y no entendí nada. Así que le pedí que me explique.", NADA),
        e("Sacó un cuaderno. Tenía anotadas todas nuestras noches del último mes.", NADA, reaccion="UFF"),
        e("Me dijo: diez noches. En nueve te dormiste a las once mirando un documental de trenes.", NADA),
        e("Y una sola noche, la de tu cumpleaños: diez. Diez veces.", NADA, reaccion="¿QUÉ?"),
        e("Yo, orgulloso: o sea que en promedio cumplo una vez por noche, mi amor.", NADA),
        e("Y ella: el promedio te lo salva una sola noche. La mediana es cero, pelotudo.", NADA, reaccion="JAJA", sfx_fin="vineboom"),
        e("Ella es estadística. Y yo, un dato atípico.", tx("DATO ATÍPICO")),
        e("Te lo explico para que no te pase. El promedio es sumar todo y dividir por la cantidad.", ec("0+0+0+0+0+0+0+0+0+10", "= 10", "10 ÷ 10 noches = 1")),
        e("La mediana es la del medio: ordenás todo y mirás el centro. Acá el centro es cero.", recta(0, 10, ("mediana", 0), ("promedio", 1), ("cumpleaños", 10))),
        e("Un solo valor gigante arrastra el promedio, pero a la mediana no la mueve nadie.", barras(("NUEVE NOCHES", 0), ("CUMPLEAÑOS", 10), linea=("PROMEDIO", 1))),
        e("Por eso los sueldos se miden con mediana: si entra un millonario a un bar, en promedio son todos ricos.",
          barras(("NUEVE PERSONAS", 300), ("EL MILLONARIO", 3000000), linea=("PROMEDIO", 300270))),
        e("Ahora salgo con una de estadística también. No le importa la media ni la mediana.", NADA),
        e("Le importa la moda: lo que más se repite. Y se repite todas las noches.", NADA, reaccion="PA!"),
        e("Si a vos también te arruinó un dato atípico, seguime.", NADA, sfx_fin="fahhh"),
        e("Desafío: notas cuatro, cinco, cinco, seis y diez. ¿Cuál es la mediana? Comentá.", desafio("Mediana de 4, 5, 5, 6 y 10")),
    ]),
    picante("series: la mitad cada vez", ["series"], "Mi novio me avisó que cada vez iba a dar la mitad",
            "CADA VEZ *LA MITAD*. Y IGUAL LLEGÓ", "storytime: mi ex era la serie armónica 💀", VALENTINA, CLIPS[1], [
        e("Mi novio me avisó que cada vez iba a dar la mitad que la anterior. Y que igual iba a llegar.",
          reddit("r/relaciones", "Mi novio (33) me avisó que cada vez iba a dar la mitad que la anterior. Y que igual iba a llegar.")),
        e("Tengo treinta y uno. Pensé: este se está atajando.", NADA),
        e("La primera vez dio todo. Media hora a fondo, sin respirar.", NADA, reaccion="UFF"),
        e("La segunda, la mitad: quince minutos. Bueno, pensé, está cansado.", NADA),
        e("La tercera, siete minutos y medio. La cuarta, menos de cuatro.", NADA),
        e("Yo ya estaba por llamar a mi mamá para que me venga a buscar.", NADA),
        e("Y me dijo: tranquila, si seguimos así para siempre, llegamos justo a una hora. Ni un segundo más.", NADA, reaccion="¿QUÉ?", sfx_fin="vineboom"),
        e("Me estaba explicando series. Para el final de Análisis dos. A las tres de la mañana.", tx("SERIES GEOMÉTRICAS"), reaccion="JAJA"),
        e("Y tenía razón, la puta madre. Mirá: un medio, más un cuarto, más un octavo...", ec("½ + ¼ + ⅛ + 1/16 + …", "= 1")),
        e("Cada término es la mitad del anterior. Sumás infinitos, pero nunca pasás de uno.",
          barras(("30 MIN", 30), ("+ 15", 45), ("+ 7,5", 52.5), ("+ 3,75", 56.25), linea=("1 HORA", 60))),
        e("La fórmula: el primer término, sobre uno menos la razón. Treinta minutos sobre un medio: sesenta.", ec("a / (1 − r)", "30 / (1 − ½) = 60 min")),
        e("Ojo: no toda serie que achica llega. Uno, más un medio, más un tercio, más un cuarto... no tiene techo.", ec("1 + ½ + ⅓ + ¼ + …", "= ∞  (la armónica)")),
        e("Para sumar diez necesitás doce mil trescientos sesenta y siete términos. Y sigue, y sigue.", num(1, 12367, "términos para sumar 10")),
        e("Mi ex era la armónica: cada vez daba menos, pero no terminaba nunca.", tx("MI EX: LA ARMÓNICA"), reaccion="JAJA"),
        e("Este es geométrico: cada vez menos, pero converge. Llega justo a la hora.", NADA, reaccion="PA!"),
        e("Si a vos también te prometieron infinito y te dieron una hora, seguime.", NADA, sfx_fin="fahhh"),
        e("Desafío: ¿cuánto da diez, más cinco, más dos y medio, y así para siempre? Comentá.", desafio("10 + 5 + 2,5 + … = ?")),
    ]),
    picante("funciones: el dominio", ["funciones"], "Mi novia me dijo que esta noche el dominio era de ella",
            "ESTA NOCHE *EL DOMINIO* ES DE ELLA", "storytime: soy el cero de su dominio 💀", MATEO, CLIPS[0], [
        e("Mi novia me dijo que esta noche el dominio era de ella. Y que yo no iba a entrar.",
          reddit("r/confesiones", "Mi novia (29) me dijo que esta noche el dominio era de ella. Al final aceptó a todos menos a mí.")),
        e("Tengo treinta años. Escuché la palabra dominio y me bañé dos veces. Con perfume.", NADA, reaccion="UFF"),
        e("Ella apagó la luz, se sentó en el sillón y me dijo: vos quedate ahí, quietito.", NADA),
        e("Acá entran todos, me dijo. Los positivos, los negativos, las fracciones. Todos.", NADA),
        e("Yo pensé: ¿todos? ¿Qué clase de fiesta es esta?", NADA, reaccion="¿QUÉ?"),
        e("Me acerqué despacito y me paró con la mano: vos no. Vos sos el cero.", NADA),
        e("Si entrás vos, dividimos por cero y explota todo, pelotudo.", NADA, reaccion="BOOM", sfx_fin="vineboom"),
        e("Estaba estudiando funciones. Y yo, literalmente, era el cero del denominador.", tx("EL DOMINIO"), reaccion="JAJA"),
        e("Te lo explico para que no te pase: el dominio son los valores que la función acepta.", flujo("Entra un x", "La función opera", "Sale un y")),
        e("Uno sobre x acepta a todos, menos al cero: no se puede dividir por cero.", graf("1/x", -4, 4)),
        e("Raíz de x es más exigente: no acepta negativos. Raíz de menos cuatro no existe en los reales.", graf("sqrt(x)", 0, 9, muestra="y = √x")),
        e("Y si hay una raíz abajo, lo de adentro tiene que ser mayor que cero. Estricto.", ec("f(x) = 1/√(x − 2)", "x − 2 > 0", "x > 2")),
        e("El error de todos: poner mayor o igual. Con el igual dividís por cero, y explota.", ec("x ≥ 2  ✗", "x > 2  ✓")),
        e("Nos separamos. Ahora sale con un tal x igual a tres. Entra perfecto.", NADA, reaccion="JAJA"),
        e("Yo sigo siendo el cero de su dominio. Si vos también, seguime.", NADA, reaccion="PA!", sfx_fin="fahhh"),
        e("Desafío: ¿cuál es el dominio de uno sobre x menos cinco? Comentá.", desafio("Dominio de 1/(x − 5)")),
    ]),
    picante("optimización: el punto máximo", ["derivadas"], "Mi novio me prometió que me iba a llevar al punto máximo",
            "ME IBA A LLEVAR *AL PUNTO MÁXIMO*", "storytime: la derivada me cambió la vida 💀", ELENA, CLIPS[3], [
        e("Mi novio me prometió que esta noche me iba a llevar al punto máximo. Lo logramos a las tres de la mañana.",
          reddit("r/relaciones", "Mi novio (28) me prometió que esta noche me iba a llevar al punto máximo. Lo logramos a las 3 AM.")),
        e("Llegó con una botella de vino y una carpeta. La carpeta me tendría que haber avisado.", NADA),
        e("Me dijo: vamos a subir despacito, y cuando estemos arriba de todo, nos frenamos.", NADA, reaccion="UFF"),
        e("Y subimos. Y bajamos. Y subimos. Toda la noche así.", NADA),
        e("Cada vez que yo sentía que estábamos llegando, él decía: no, todavía sube.", NADA),
        e("Hasta que a las tres se quedó quieto y me susurró: acá. Acá la pendiente es cero.", NADA, reaccion="¿QUÉ?", sfx_fin="vineboom"),
        e("Estábamos buscando el máximo de una función. Para el recuperatorio de Análisis. Con vino.", tx("EL PUNTO MÁXIMO"), reaccion="JAJA"),
        e("Y la verdad, aprendí. Agarrá una función que sube y después baja: menos x al cuadrado, más cuatro x.", graf("-x**2 + 4*x", -1, 5, muestra="y = −x² + 4x")),
        e("Mientras sube, la tangente apunta para arriba. Cuando baja, para abajo.", tg("-x**2 + 4*x", -1, 5)),
        e("Arriba de todo, justo en el pico, la tangente queda acostada: pendiente cero.", ec("en el pico:", "pendiente = 0", "f'(x) = 0")),
        e("Entonces derivás, igualás a cero y despejás. Te queda x igual a dos.", ec("f'(x) = −2x + 4", "−2x + 4 = 0", "x = 2")),
        e("Y el máximo es f de dos: menos cuatro, más ocho. Cuatro.", ec("f(2) = −4 + 8", "= 4  → máximo")),
        e("Ojo: pendiente cero también puede ser un mínimo. Si la derivada segunda es negativa, es máximo.", ec("f''(x) = −2 < 0", "→ máximo  ∩")),
        e("Mi ex nunca encontraba el máximo. Derivaba mal y se quedaba en un mínimo local.", tx("MI EX: MÍNIMO LOCAL"), reaccion="JAJA"),
        e("Este deriva perfecto. Anoche llegamos al máximo dos veces, y eso que es una parábola.", NADA, reaccion="PA!"),
        e("Si a vos también te dejaron en un mínimo local, seguime.", NADA, sfx_fin="fahhh"),
        e("Desafío: ¿dónde está el máximo de menos x al cuadrado, más seis x? Comentá.", desafio("Máximo de f(x) = −x² + 6x")),
    ]),
]

# ---------------------------------------------------------------- Groq escribe nuevas con la misma receta
IDEAS = [
    "asíntota: se acerca y nunca llega (1/x → 0 cuando x → ∞; en x = 0, asíntota vertical)",
    "tangente: toca la curva en un solo punto con su misma pendiente (a x² en x = 1: y = 2x − 1); la secante corta en dos",
    "límites laterales: por izquierda y por derecha; si no coinciden no hay límite (2 + |x|/x en 0: 1 y 3)",
    "función continua: se dibuja sin levantar el lápiz; una discontinuidad es un salto o un agujero",
    "máximo y mínimo: derivada cero; derivada segunda negativa → máximo (−x² + 4x: máximo 4 en x = 2)",
    "derivada como velocidad: posición t² → velocidad 2t; la aceleración es la derivada de la velocidad",
    "concavidad y punto de inflexión: x³ cambia de ∩ a ∪ en x = 0 (derivada segunda 6x)",
    "crecimiento exponencial: duplicar cada vez (2¹⁰ = 1024; 2²⁰ = 1.048.576; 2³⁰ ≈ mil millones)",
    "logaritmo: cuántas veces hay que multiplicar (log₂ 1024 = 10; log₁₀ 1000 = 3)",
    "integral: área bajo la curva con rectángulos cada vez más finos (∫₀² x² dx = 8/3 ≈ 2,67)",
    "integración por partes: ∫u dv = u·v − ∫v du ('lo hacemos por partes')",
    "serie geométrica: cada vez la mitad suma algo finito (½ + ¼ + ⅛ + … = 1; a/(1 − r))",
    "serie armónica: 1 + ½ + ⅓ + … cada vez menos pero no para nunca (para pasar 10 hacen falta 12.367 términos)",
    "rectas paralelas (misma pendiente, no se cruzan) y perpendiculares (pendientes que multiplicadas dan −1)",
    "dominio: los valores que la función acepta (1/x no acepta el 0; √x no acepta negativos)",
    "media, mediana y moda: un valor atípico arrastra el promedio pero no la mediana",
    "valor absoluto: la distancia al cero, siempre positiva (|−5| = 5)",
    "números complejos: parte real y parte imaginaria, i² = −1",
    "probabilidad: eventos independientes se multiplican (dos seis seguidos: 1/36)",
    "vértice de la parábola: x = −b/(2a) (x² − 6x + 5: vértice en x = 3)",
    "regla de la cadena: se deriva de afuera hacia adentro ((x² + 1)³ → 3(x² + 1)²·2x)",
    "Bolzano: si una función continua pasa de negativa a positiva, en algún momento vale cero",
]

SISTEMA = """Sos el guionista estrella de un canal argentino de TikTok de matemática. Escribís HISTORIAS DE REDDIT PICANTES QUE GIRAN A MATEMÁTICA, el formato que mejor le funciona al canal. Español rioplatense, natural, como habla la gente; frases cortas.
Recibís 'guion_real_del_canal' (el mejor video del canal: igualá ese nivel y esa estructura, NO copies su historia ni su tema), 'ideas' (conceptos con la matemática verificada) y 'ya_usadas' (temas que no se repiten).
RECETA, escena por escena:
1. Visual 'reddit' con la publicación: primera persona, pareja ADULTA con la edad entre paréntesis (24 a 38 años: 'Mi novio (31) me dijo que...') y una frase con DOBLE SENTIDO picante que hace pensar mal pero que es un término de matemática ('me iba a tocar en un solo punto', 'cada noche íbamos a duplicar', 'por los dos lados'). Máximo 105 caracteres. La narración es esa misma frase dicha natural, sin la edad.
2. Seis o siete escenas con visual 'nada' (se ve el gameplay de fondo y la voz cuenta): la historia escala con insinuaciones cada vez más zarpadas, todas con doble sentido matemático (curvas, llegar, despacito, por partes, más rápido, el punto, arriba, abajo), detalles concretos y ridículos. 'reaccion' UFF o ¿QUÉ? en las más picantes.
3. El giro (visual 'nada', "reaccion":"¿QUÉ?", "sfx_fin":"vineboom"): una frase en lenguaje matemático que lo revela todo, con una puteada de remate.
4. La revelación (visual 'texto_grande' con el concepto, "reaccion":"JAJA"): estaban ESTUDIANDO (el parcial, la carpeta, el trabajo práctico, la guía).
5. Cinco a siete escenas de CLASE DE VERDAD: definición clara, un ejemplo con números chicos paso a paso y el error común, con visuales que lo MUESTRAN (grafico, tangente, riemann, ecuacion, numero, barras, recta, flujo). La clase usa las palabras de la historia.
6. Dos escenas de remate ('nada' o 'texto_grande'): vuelve a la historia con el concepto como doble sentido ('Mi ex era una secante: me cortaba en dos puntos y se iba'; 'ahora salgo con un ingeniero: función continua, siempre llega'), "reaccion":"PA!" o "JAJA".
7. Penúltima: una variante ingeniosa de 'Si a vos también te pasó, seguime.' con "sfx_fin":"fahhh".
8. Última: visual 'cuenta' con "desde":3 y un desafío chico del mismo tema para comentar.
LÍMITES (si no se cumplen, el guion se tira): adultos de 24 a 38 años (novio, novia, marido, esposa, cita); NADA explícito: ni palabras sexuales, ni partes íntimas, ni descripciones de sexo, todo es insinuación (un chico lo lee como 'estudiaban' y un adulto se ríe); prohibido escuela, colegio, alumnos, profesores, menores, hijos, familiares en lo picante, alcohol en exceso, violencia, celos, humillar a alguien, gente real.
MATEMÁTICA 100% correcta: verificá cada cuenta, cada expresión de gráfico y el desafío. Elegí UNA idea de 'ideas' (o una igual de segura) y explicala bien.
LARGO: 16 a 20 escenas y entre 200 y 245 palabras de narración en total.
NARRACIÓN para leer en voz alta: sin símbolos ('x al cuadrado', 'uno sobre x'), números con letras. En los visuales, con cifras y símbolos. Una a tres groserías de remate (la puta madre, boludo, pelotudo, carajo, la concha de la lora).
VISUALES: {"tipo":"nada"} | {"tipo":"reddit","sub":"r/relaciones","titulo":"..."} | {"tipo":"texto_grande","texto":"máx 5 palabras"} | {"tipo":"ecuacion","lineas":["2 a 4 líneas de máx 22 caracteres"]} | {"tipo":"grafico","expr":"x**2","xmin":-3,"xmax":3,"area":false,"muestra":"y = x²"} (expr solo con x, sin, cos, tan, exp, log, sqrt, abs, pi y ** para potencias) | {"tipo":"tangente","expr":"x**2","xmin":-3,"xmax":3} | {"tipo":"riemann","expr":"x**2","xmin":0,"xmax":2,"a":0,"b":2} | {"tipo":"numero","desde":1,"hasta":1024,"etiqueta":"texto corto","escala":"log"} | {"tipo":"barras","items":[{"nombre":"máx 18 letras","valor":10}],"linea":{"nombre":"PROMEDIO","valor":1}} | {"tipo":"recta","min":0,"max":10,"puntos":[{"nombre":"mediana","x":0}]} | {"tipo":"flujo","pasos":["2 a 4 pasos de máx 18 letras"]} | {"tipo":"cuenta","desde":3,"texto":"el desafío"}
Cada escena: {"narracion":"...","visual":{...}} y opcionalmente "reaccion" y "sfx_fin" ("vineboom" o "fahhh").
Respondé SOLO JSON: {"titulo":"la frase del hook, sin la edad","portada":"4 a 7 palabras del hook con *una o dos palabras* entre asteriscos","descripcion":"storytime: ... 💀 (máx 60 caracteres)","tema":"concepto: la historia (ej 'derivadas: la tangente')","cuenta":"ella" o "el" (quién cuenta la historia),"escenas":[...]}"""

VERIFICADOR = """Sos un profesor de matemática estricto y el editor de contenido de un canal de TikTok. Te paso un guion en JSON (una historia picante de doble sentido que gira a una clase de matemática). Revisá: (1) que TODA la matemática sea correcta: cuentas, fórmulas, expresiones de los gráficos, lo que dice cada visual y la respuesta del desafío; (2) que lo picante sea solo doble sentido entre adultos, sin nada explícito, sin menores ni escuela. Respondé SOLO JSON: {"nota": 1 a 10 (5 o menos si hay un error matemático o un problema de contenido), "consejo": "qué corregir, concreto y corto"}"""

EDAD = re.compile(r"\((2[4-9]|3[0-8])\)")
PROHIBIDO = re.compile(
    r"\b(sexo|sexual\w*|desnud\w*|pene|vagina|tetas?|pija|verga|cog[eií]\w*|garch\w*|orgasm\w*|porno\w*|cond[oó]n\w*|"
    r"preservativ\w*|chup\w*|mamada|acab[aéoá]\w*|virgen|tr[ií]o|pete|cachond\w*|colegio|escuela|liceo|secundari[oa]|"
    r"alumn[oa]s?|menor(es)?|nen[ae]s?|adolescente\w*|sobrin[oa]s?|hij[oa]s?|profesor\w*|profe|borrach\w*|violaci\w*)\b"
    r"|\b(1\d|20) años\b|\((1\d|20)\)", re.I)
MATE = {"grafico", "tangente", "riemann", "ecuacion", "numero", "barras", "recta", "flujo", "circulos", "figura", "personas", "simulacion"}
SFX = {"vineboom", "fahhh", "huss", "bruh"}


def _compacto(g):
    return [{"narracion": x["narracion"], "visual": x["visual"], **{k: x[k] for k in ("reaccion", "sfx_fin") if x.get(k)}} for x in g["escenas"]]


def revisar(g, texto=str):
    """Lo que el código exige antes de gastar otra llamada en verificar: estructura, largo y límites de contenido."""
    p = []
    es = [x for x in g.get("escenas", []) if isinstance(x, dict) and texto(x.get("narracion"))]
    g["escenas"] = es
    if not 14 <= len(es) <= 22:
        p.append(f"Tiene {len(es)} escenas: tienen que ser entre 16 y 20.")
    pal = sum(len(texto(x["narracion"]).split()) for x in es)
    if not 185 <= pal <= 265:
        p.append(f"La narración tiene {pal} palabras: tienen que ser entre 200 y 245.")
    vis = [x.get("visual") if isinstance(x.get("visual"), dict) else {} for x in es]
    if not vis or vis[0].get("tipo") != "reddit" or not EDAD.search(str(vis[0].get("titulo", ""))):
        p.append("La escena 1 es el visual 'reddit' con la edad adulta entre paréntesis en el título ('Mi novio (31) me dijo...').")
    if sum(1 for v in vis if v.get("tipo") == "nada") < 4:
        p.append("La historia necesita al menos 5 escenas con visual 'nada' (solo el gameplay de fondo).")
    if sum(1 for v in vis if v.get("tipo") in MATE) < 4:
        p.append("La clase necesita al menos 4 escenas con visuales que muestren la matemática (grafico, tangente, riemann, ecuacion, numero, barras, recta).")
    if vis and vis[-1].get("tipo") != "cuenta":
        p.append("La última escena es el desafío con el visual 'cuenta'.")
    if not any("seguime" in texto(x["narracion"]).lower() for x in es[-3:]):
        p.append("Falta el 'seguime' en la penúltima escena.")
    todo = " ".join([texto(g.get("titulo")), str(vis[0].get("titulo", "")) if vis else ""] + [texto(x["narracion"]) for x in es])
    malas = sorted({m.group(0).lower() for m in PROHIBIDO.finditer(todo)})
    if malas:
        p.append("Palabras prohibidas (explícito, menores o escuela): " + ", ".join(malas) + ". Todo es doble sentido entre adultos.")
    return p


def generar():
    """Una historia picante nueva escrita por Groq (2 llamadas si sale bien: escribir y verificar)."""
    from . import guion_mate as gm
    from .estado import guardar, leer
    from .render import clips_de_fondo

    cliente = gm._cliente()
    hechas = leer("picantes.json", {"temas": []})
    ya = [g["tema"] for g in LISTA] + [ASINTOTA["tema"]] + hechas["temas"][-40:]
    pedido = {"ideas": IDEAS, "ya_usadas": ya, "guion_real_del_canal": _compacto(ASINTOTA)}
    consejo = ""
    for intento in range(4):
        g = gm._llamar(cliente, SISTEMA, json.dumps(dict(pedido, correcciones=consejo) if consejo else pedido, ensure_ascii=False), 0.95, esfuerzo="medium")
        problemas = revisar(g, gm._texto)
        if problemas:
            print(f"[picante] intento {intento + 1}: " + " | ".join(x[:60] for x in problemas))
            consejo = " ".join(problemas)
            continue
        try:
            r = gm._llamar(cliente, VERIFICADOR, json.dumps({"titulo": g.get("titulo"), "escenas": _compacto(g)}, ensure_ascii=False), 0.2)
            nota, motivo = float(r.get("nota", 7)), str(r.get("consejo", ""))[:500]
        except (RuntimeError, ValueError, TypeError):
            nota, motivo = 7.0, ""
        print(f"[picante] verificador: {nota:.0f}")
        if nota <= 5:
            consejo = "El verificador encontró esto, corregilo: " + motivo
            continue
        break
    else:
        raise RuntimeError("Groq no devolvió una historia picante válida")
    escenas = []
    for k, x in enumerate(g["escenas"]):
        v = x["visual"] if isinstance(x.get("visual"), dict) else {}
        if v.get("tipo") != "nada" and (v.get("tipo") not in gm.TIPOS or not gm._valido(v)):
            v = NADA if k < 9 else tx(" ".join(gm._texto(x["narracion"]).split()[:4]).upper())
        if v.get("tipo") == "cuenta":
            v["desde"] = 3
        esc = {"narracion": gm.hablar(gm._texto(x["narracion"])), "visual": v}
        if gm._texto(x.get("reaccion")):
            esc["reaccion"] = gm._texto(x["reaccion"])[:14].upper()
        if x.get("sfx_fin") in SFX:
            esc["sfx_fin"] = x["sfx_fin"]
        escenas.append(esc)
    ella = str(g.get("cuenta", "")).strip().lower().startswith("ella")
    largos = [c for c in clips_de_fondo() if c.stem in CLIPS] or clips_de_fondo()
    tema = gm._texto(g.get("tema"))[:60] or "matemática: historia"
    titulo = gm._texto(g.get("titulo"))[:110] or escenas[0]["narracion"][:110]
    out = picante(tema, [], titulo, gm._texto(g.get("portada"))[:60], gm._texto(g.get("descripcion"))[:80] or "storytime 💀",
                  random.choice([ELENA, VALENTINA] if ella else [TOMAS, MATEO]), random.choice(largos).stem if largos else None, escenas)
    out.pop("id")
    out["fondo"] = "clip" if largos else "formulas"
    hechas["temas"].append(tema)
    guardar("picantes.json", hechas)
    guardar("ultimo_guion.json", out)
    return out
