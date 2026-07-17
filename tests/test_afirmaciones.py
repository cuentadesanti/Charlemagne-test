"""Tests que fallan cuando una afirmación importante no tiene cita.

La comprobación de URLs vivas es un chequeo separado (requiere red):
    python scripts/comprobar_fuentes.py
"""

import csv
from pathlib import Path

RUTA = Path(__file__).resolve().parents[1] / "docs" / "afirmaciones.csv"


def _filas():
    with open(RUTA, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_toda_afirmacion_tiene_fuente_y_url():
    for fila in _filas():
        assert fila["fuente"].strip(), f"{fila['id']}: sin fuente"
        assert fila["url"].strip().startswith("http"), f"{fila['id']}: sin URL"


def test_niveles_de_confianza_validos():
    for fila in _filas():
        assert fila["confianza"] in {"alta", "media", "baja"}, fila["id"]


def test_ids_unicos_y_no_vacios():
    ids = [f["id"] for f in _filas()]
    assert len(ids) == len(set(ids)) and all(ids)
    assert len(ids) >= 10
