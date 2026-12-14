"""Hook de historia de foro subida de tono para los guiones escritos a mano: el video arranca con un chisme zarpado
(cuernos, ex, suegras, vecinos; con doble sentido pero nada explícito), corta con "Era joda" y entra en la clase.
Sale en 1 de cada 5 videos de la biblioteca (siempre el mismo para el mismo guion, así un re-render no cambia)."""
import random

PROBABILIDAD = 0.2

# (subforo, título de la publicación, oración 2, cartel 2, oración 3, cartel 3)
HISTORIAS = [
    ("r/Infieles", "Mi novia me dijo que se quedaba a estudiar cálculo con un compañero. Hasta las 4 de la mañana.",
     "Cuando volvió, le pregunté qué habían derivado y se puso colorada.", "SE PUSO COLORADA",
     "Al otro día el compañero me saludó con un guiño y una caja de bombones.", "UN GUIÑO"),
    ("r/Suegras", "Mi suegra encontró algo en el cajón de mi mesa de luz y ahora me trata distinto.",
     "No era lo que piensan: era peor, era mi examen de álgebra con un dos.", "UN DOS",
     "Desde ese día le dice a todo el barrio que su hija se casó con un burro.", "UN BURRO"),
    ("r/Consorcio", "El vecino del 4°B hace ruidos raros todas las noches y el consorcio me eligió para ir a ver.",
     "Toqué el timbre a la una de la mañana y me abrió en bata, transpirado.", "EN BATA",
     "Adentro estaba la del 2°A, también transpirada, con un pizarrón lleno de integrales.", "LA DEL 2°A"),
    ("r/Despedidas", "La despedida de soltero de mi hermano terminó con la policía y un caballo en el ascensor.",
     "El novio apareció al otro día en Rosario, sin pantalones y con un tatuaje nuevo.", "EN CALZONES",
     "El tatuaje dice el nombre de la stripper, y no es el de la novia.", "NO ES LA NOVIA"),
    ("r/Ex", "Mi ex me escribió a las 3 de la mañana: '¿estás despierto?'. Le contesté que sí.",
     "Me mandó una foto que no voy a describir, pero tenía mucha curva.", "MUCHA CURVA",
     "Era una parábola. Quería que le resolviera el parcial de mañana.", "UNA PARÁBOLA"),
    ("r/Trabajo", "Mi jefe me llamó a su oficina, cerró la puerta y bajó las persianas.",
     "Me dijo que lo que pasara ahí adentro quedaba entre nosotros dos.", "SOLO NOSOTROS",
     "Me mostró el balance de la empresa: hace tres años que no le cierran las cuentas.", "NO CIERRAN"),
    ("r/Familia", "Mi viejo dejó la computadora abierta y vi su historial. No duermo hace tres días.",
     "Había búsquedas que un hijo no debería leer nunca, a cualquier hora.", "NO SE LEE",
     "'Cómo se resuelve una regla de tres', cuarenta y siete veces. Es contador.", "ES CONTADOR"),
    ("r/Citas", "Primera cita de Tinder: a los diez minutos me preguntó si quería ir a su casa.",
     "Fui. Prendió una vela, puso música y se sacó el buzo despacito.", "SE SACÓ EL BUZO",
     "Abajo tenía una remera de la facultad de exactas y me hizo hacer un final.", "UN FINAL"),
    ("r/Vecinos", "Mi vecina se mete en mi pileta todas las noches cuando cree que estoy durmiendo.",
     "Anoche salí con la linterna y la encontré flotando, muy relajada y con compañía.", "CON COMPAÑÍA",
     "Era el marido de la del tercero. Los dos me pidieron que no le contara a nadie.", "EL DEL TERCERO"),
    ("r/Casamientos", "En mi casamiento el padrino agarró el micrófono y dijo algo que arruinó todo.",
     "Contó, delante de mi suegro, qué hice en el viaje de egresados en Bariloche.", "EL VIAJE",
     "Mi suegro se rió, se paró y dijo que él estuvo ahí. Con mi vieja.", "CON MI VIEJA"),
    ("r/Roomies", "Mi compañero de departamento trae una chica distinta cada noche y todas salen llorando.",
     "Ayer me animé a preguntarle a una qué le había hecho ese degenerado.", "ESE TURRO",
     "Me dijo que le explicó límites durante tres horas y que al final no le dio cero.", "NO LE DIO CERO"),
    ("r/Gimnasio", "El personal trainer de mi novia le manda audios a las 11 de la noche.",
     "Le revisé el celular y había uno de cuatro minutos, con la voz agitada.", "LA VOZ AGITADA",
     "Le estaba dictando las calorías de la semana y no le daba la suma.", "NO SUMABA"),
    ("r/Herencias", "Mi abuela dejó en el testamento que la herencia es para el que resuelva su acertijo.",
     "Mi tío lo intentó borracho en el velorio, delante del cura, y quedó en ridículo.", "EN EL VELORIO",
     "El acertijo era una integral. Ahora la casa es del cura.", "LA CASA ES DEL CURA"),
]

CORTE = "Era joda. Vamos a estudiar un poquito."


def toca(g):
    """¿Este guion de la biblioteca arranca con historia de foro? (fijo por guion)."""
    return random.Random("reddit:" + str(g.get("id"))).random() < PROBABILIDAD


def escenas(g):
    """Las cuatro escenas del hook: el post, dos oraciones que escalan y el corte 'Era joda'."""
    sub, tit, o2, c2, o3, c3 = random.Random("historia:" + str(g.get("id"))).choice(HISTORIAS)
    return [
        {"narracion": tit, "visual": {"tipo": "reddit", "sub": sub, "titulo": tit}, "mood": "intriga"},
        {"narracion": o2, "visual": {"tipo": "texto_grande", "texto": c2}, "mood": "intriga"},
        {"narracion": o3, "visual": {"tipo": "texto_grande", "texto": c3}, "mood": "sorpresa", "reaccion": "¿QUÉ?", "sfx_fin": "vineboom"},
        {"narracion": CORTE, "visual": {"tipo": "texto_grande", "texto": "ERA JODA"}, "mood": "feliz", "reaccion": "JAJA"},
    ]
