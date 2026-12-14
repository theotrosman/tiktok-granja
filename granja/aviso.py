"""Avisos de la granja a la Mac (centro de notificaciones) cuando algo necesita que la mires.
Cada tipo de aviso sale como mucho una vez cada 6 horas, para no llenarte de notificaciones."""
import subprocess
import sys
import time

from .estado import guardar, leer

CADA = 6 * 3600


def avisar(clave, texto, titulo="Granja de TikTok"):
    print(f"[aviso] {texto}")
    vistos = leer("avisos.json", {})
    if time.time() - vistos.get(clave, 0) < CADA:
        return
    vistos[clave] = time.time()
    guardar("avisos.json", vistos)
    if sys.platform == "darwin":
        t = str(texto).replace("\\", "").replace('"', "'")[:180]
        h = str(titulo).replace('"', "'")[:60]
        subprocess.run(["osascript", "-e", f'display notification "{t}" with title "{h}" sound name "Glass"'],
                       capture_output=True, timeout=10)
