"""Galería de los tipos de escena del motor de animación (las imágenes del README). Corre en local (usa las fuentes del sistema):
    python -m granja.galeria  ->  docs/img/galeria.png
"""
from pathlib import Path

from PIL import Image, ImageDraw

from .animacion import Animador, W, H

SALIDA = Path(__file__).resolve().parent.parent / "docs" / "img" / "galeria.png"
EJEMPLOS = [
    ("texto_grande", {"tipo": "texto_grande", "texto": "Esto no es un promedio"}),
    ("ecuacion", {"tipo": "ecuacion", "lineas": ["2x + 3 = 11", "2x = 8", "x = 4"]}),
    ("grafico", {"tipo": "grafico", "expr": "sin(x)", "xmin": -3, "xmax": 6, "area": False}),
    ("tangente", {"tipo": "tangente", "expr": "x**2", "xmin": -3, "xmax": 3}),
    ("riemann", {"tipo": "riemann", "expr": "x**2", "xmin": 0, "xmax": 3, "a": 0, "b": 3}),
    ("barras", {"tipo": "barras", "items": [{"nombre": "Vos", "valor": 300}, {"nombre": "Yate", "valor": 3000000}], "linea": {"nombre": "Promedio", "valor": 1500000}}),
    ("personas", {"tipo": "personas", "total": 10, "marcadas": 9, "etiqueta": "no llegan a fin de mes"}),
    ("simulacion", {"tipo": "simulacion", "que": "dado"}),
    ("recta", {"tipo": "recta", "min": 0, "max": 100, "puntos": [{"nombre": "mediana", "x": 20}, {"nombre": "promedio", "x": 62}]}),
    ("flujo", {"tipo": "flujo", "pasos": ["Elegí dos primos", "Multiplicalos", "Publicá el resultado"]}),
    ("circulos", {"tipo": "circulos", "items": [{"nombre": "Vos", "valor": 1}, {"nombre": "Universo", "valor": 900}]}),
    ("aldea", {"tipo": "aldea", "casas": 10, "marcadas": 9, "etiqueta": "casas sin plata"}),
    ("pueblo3d", {"tipo": "pueblo3d", "cartel": "PROHIBIDO DIVIDIR POR CERO", "personajes": 3, "accion": "asusta", "texto": "÷ 0"}),
    ("cuenta", {"tipo": "cuenta", "desde": 5, "texto": "¿Cuánto da 7 × 8?"}),
    ("reddit", {"tipo": "reddit", "sub": "r/HistoriasZarpadas", "titulo": "Mi vecino alquiló mi balcón a un cardumen"}),
    ("numero", {"tipo": "numero", "desde": 0, "hasta": 1000000, "etiqueta": "pesos que no existen"}),
]


def generar(cols=8, ancho=200):
    alto = int(ancho * H / W)
    filas = (len(EJEMPLOS) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * ancho, filas * (alto + 26)), (11, 11, 18))
    d = ImageDraw.Draw(hoja)
    for k, (nombre, vis) in enumerate(EJEMPLOS):
        a = Animador([{"visual": vis}], [0.0], 6, [{"t": 0.3 * j, "fin": 0.3 * j + 0.2, "w": "hola"} for j in range(18)], "Tu Canal", (1, 4), "@tu_usuario", "parkour" if nombre == "pueblo3d" else "formulas")
        cuadro = a.cuadro(4.2).resize((ancho - 6, alto))
        x, y = (k % cols) * ancho + 3, (k // cols) * (alto + 26)
        hoja.paste(cuadro, (x, y))
        d.text((x + 4, y + alto + 6), nombre, fill=(190, 255, 0))
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    hoja.save(SALIDA)
    print(SALIDA)


if __name__ == "__main__":
    generar()
