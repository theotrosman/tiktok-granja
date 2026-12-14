"""Memoria mínima en state/: cursos en curso y temas ya hechos."""
import json

from . import config


def leer(nombre, defecto):
    try:
        return json.loads((config.ESTADO / nombre).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return defecto


def guardar(nombre, dato):
    (config.ESTADO / nombre).write_text(json.dumps(dato, ensure_ascii=False, indent=1))
