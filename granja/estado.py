"""Memoria mínima: títulos ya usados, para no repetir historias."""
import json

from . import config

_ARCHIVO = config.ESTADO / "usadas.json"


def _leer() -> list:
    try:
        return json.loads(_ARCHIVO.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def ya_usada(titulo: str) -> bool:
    return titulo.lower() in (t.lower() for t in _leer())


def registrar(titulo: str) -> None:
    usadas = _leer()
    usadas.append(titulo)
    _ARCHIVO.write_text(json.dumps(usadas[-2000:], ensure_ascii=False, indent=1))
