"""Plantillas de trama para las historias 3D ("En este pueblo..."). Cada video usa una distinta (no se repiten hasta agotar la lista),
así el canal parece tener cientos de historias aunque el motor sea el mismo.

Cada trama dice QUÉ pasa y CÓMO se ve, para que la narración describa exactamente lo que hay en pantalla: el LLM debe poner en cada
escena el visual (cielo, camara, accion, monstruo, balanza, cartel, personajes) que muestra lo que la frase dice.
"""
import json
import random

from . import config

ESTADO = config.ESTADO / "tramas.json"

TRAMAS = {
    "monstruo": "EL MONSTRUO SIGMA: cartel 'HOY SE ACABA EL MUNDO' (noche, asusta); llega un monstruo gigante (monstruo z0 34 a z1 12, cielo rojo, camara cerca); el pueblo corre en círculos sin saber qué tan rápido viene; el héroe (único que sabe el tema) calcula con el concepto de la clase; el monstruo explota (monstruo explota:true, accion explota); el cabo suelto: Beto llora porque era su amigo.",
    "juicio_sombra": "EL JUICIO DE LA SOMBRA: Beto denuncia a su propia sombra (cartel 'JUZGADO'); juicio absurdo con personajes que gritan (asusta/rie); la sombra 'huye' (corre) y el pueblo la persigue; la persecución obliga a usar el concepto de la clase para predecir dónde la sombra va a estar; la atrapan y el giro es que la sombra era el juez.",
    "impuesto": "IMPUESTO POR METRO CUADRADO: cartel 'IMPUESTO POR ÁREA'; el recaudador mide terrenos curvos con una regla y todos pierden plata (asusta); el héroe sabe calcular el área de verdad; el recaudador cobra una fortuna ridícula y se va ofendido (baila).",
    "balanza": "LA BALANZA SAGRADA: una balanza gigante en la plaza (balanza con cubos y caja x) que nunca puede desequilibrarse; Beto saca cubos de un solo lado (la balanza se inclina, asusta) y el pueblo entra en pánico (cielo noche); el héroe restaura el equilibrio tocando los dos lados.",
    "concurso_aura": "EL CONCURSO DE AURA: el pueblo compite por quién tiene más aura (puntajes positivos y negativos con numeros grandes en 'texto'); Beto tiene aura menos mil y pierde con dignidad; el héroe gana por una cuenta que nadie entiende (la clase la explica); el giro: el premio es otro concurso.",
    "contar": "EL PUEBLO QUE NO SABÍA CONTAR: todos los habitantes pelean por ser el primero en la fila (varios personajes corren/asustan); el héroe explica que hay muchas formas de ordenar (el concepto de conteo); el caos se arregla pero el último de la fila era un monstruo educado.",
    "cartero": "EL CARTERO DE OHIO: el cartero debe llegar a una casa en diagonal pero camina por las calles (corre en la calle, camara orbita); tarda una hora; el héroe le muestra el camino más corto con el concepto de la clase y el cartero llega antes de salir (salta).",
    "cero": "LA FIESTA Y EL CERO: cartel 'PROHIBIDO DIVIDIR POR CERO'; en una fiesta alguien reparte una torta entre cero personas (baila, rie); el cielo se pone rojo, el pueblo tiembla (asusta) y todo explota (explota); era broma: el héroe explica por qué no se puede.",
    "banco": "EL BANCO DE LOS CUBOS: el banco promete duplicar los cubos cada día; Beto deposita uno y al mes el pueblo no cabe de cubos (balanza o muchos personajes bailando, camara alto); la clase explica el crecimiento exponencial; el giro: la deuda también crecía.",
    "aquiles": "LA CARRERA IMPOSIBLE: el más rápido del pueblo corre contra una tortuga que sale con ventaja (corre); cada vez que llega a donde estaba ella, ella ya avanzó un poco (camara cerca); nunca la alcanza según Beto; la clase resuelve con límites/series; el rápido gana de casualidad.",
    "mago": "EL MAGO DE LAS POTENCIAS: un mago multiplica un cubo por sí mismo y se llena el pueblo (rie, baila, cielo noche); cada truco usa el concepto de la clase; el último truco falla (explota) y el mago desaparece con la caja.",
    "apagon": "EL APAGÓN: se corta la luz (cielo noche, asusta) y los vecinos adivinan quién cortó el interruptor; pruebas y azar (dados, texto con porcentajes); el héroe calcula las chances reales; el culpable era el monstruo que estaba aburrido.",
    "elecciones": "LAS ELECCIONES: el pueblo vota entre dos candidatos que son cubos; gana el voto nulo; la clase explica porcentajes/estadística para entender cómo fue posible (personas, barras); Beto pide recuento.",
    "espejo": "EL ESPEJO MALDITO: cada habitante tiene un gemelo reflejado que hace lo contrario (baila vs asusta); el héroe usa la simetría del concepto de la clase para saber qué hará el gemelo; el reflejo se escapa (corre) y el pueblo lo atrapa.",
    "torre": "LA TORRE INFINITA: el alcalde construye una torre sumando pisos cada vez más chicos (camara alto, personajes miran); todos juran que sube para siempre pero nunca pasa de cierta altura; la clase explica series; el alcalde cobra igual.",
    "detective": "EL DETECTIVE BETO: robaron el alfajor del pueblo (cartel 'SE ROBARON EL ALFAJOR'); cada sospechoso da una pista con un número; Beto no entiende; el héroe arma la ecuación con las pistas y descubre al ladrón (el monstruo, otra vez).",
    "dragon": "EL DRAGÓN DE LAS PENDIENTES: un dragón vive en una cuesta cada vez más empinada (monstruo se acerca desde arriba, camara cerca); la pendiente decide si el pueblo sube o huye; la clase explica pendiente; el dragón se cansa y pide un taxi.",
    "gimnasio": "EL GIMNASIO DE LOS EXPONENTES: los vecinos levantan pesas con números chiquitos arriba (baila, salta); los exponentes se vuelven musculosos y el pueblo no entra por la puerta; la clase explica potencias o logaritmos como la forma de deshacerlo.",
    "zombies": "EL VIRUS DE LA RISA: un personaje contagia risa (rie) a dos, ellos a dos más y en pocos días ríe todo el pueblo (muchos personajes, camara alto, cielo rojo); la clase explica crecimiento exponencial con números; el último en reír es el monstruo.",
    "pizza": "LA PIZZA INJUSTA: se corta una pizza en partes desiguales y el pueblo se pelea (asusta, corre); el héroe usa fracciones para repartir justo; sobra una porción y aparece el monstruo hambriento.",
    "tiempo": "EL VIAJE EN EL TIEMPO: Beto entra en una máquina y sale ayer; todo lo que hizo hoy hay que deshacerlo en orden inverso (baila, asusta); la clase explica funciones inversas; vuelve pero con los zapatos cambiados.",
    "baile": "EL CONCURSO DE BAILE: el ritmo del pueblo sube y baja como una ola (baila con camara orbita y cielo cambiante); un juez exige saber en qué momento exacto están en el punto más alto; la clase explica trigonometría o máximos; gana el que bailó con la cuenta bien hecha.",
    "robo": "EL ROBO DEL SIGLO: dos testigos dan dos pistas distintas sobre el ladrón (dos carteles); nadie las puede combinar; el héroe resuelve un sistema de ecuaciones con ambas pistas; el ladrón era el narrador.",
    "volcan": "EL VOLCÁN QUE SUBE Y BAJA: un volcán lanza rocas (explota, cielo rojo) con un ritmo raro; el pueblo quiere saber cuándo la roca llega a lo más alto para esquivarla; la clase explica máximos y mínimos con la derivada; Beto esquiva todo menos el alfajor.",
}


def _usadas():
    return json.loads(ESTADO.read_text()) if ESTADO.exists() else []


def elegir():
    """Una trama que no se haya usado recién (hasta recorrer toda la lista; después se reinicia)."""
    usadas = _usadas()
    libres = [k for k in TRAMAS if k not in usadas] or list(TRAMAS)
    if len(libres) == len(TRAMAS):
        usadas = []
    k = random.choice(libres)
    ESTADO.write_text(json.dumps(usadas + [k]))
    return k, TRAMAS[k]
