"""Catálogo de fuentes de datos y tabla de factibilidad.

Carga `catalogo/fuentes.yaml`, valida su esquema mínimo, exporta la tabla de
factibilidad (CSV/SQLite) y comprueba la disponibilidad de cada URL.
"""

from __future__ import annotations

import csv
import io
import sqlite3
import urllib.request
from pathlib import Path

import yaml

CAMPOS_FACTIBILIDAD = (
    "id", "nombre", "organismo", "url", "licencia",
    "unidad_espacial", "periodicidad", "cobertura_temporal",
    "cobertura_universo", "identificador", "restricciones_juridicas",
    "pct_faltantes", "enlazable_padron_ibi", "historico_disponible",
    "categoria_juridica",  # publico | interno | convenio | eipd | problematico
)


def cargar_catalogo(ruta: str | Path) -> list[dict]:
    with open(ruta, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    fuentes = data["fuentes"]
    for fu in fuentes:
        faltan = [c for c in ("id", "nombre", "url", "unidad_espacial", "categoria_juridica")
                  if not fu.get(c)]
        if faltan:
            raise ValueError(f"fuente {fu.get('id', '?')} sin campos obligatorios: {faltan}")
    return fuentes


def tabla_factibilidad_csv(fuentes: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CAMPOS_FACTIBILIDAD, extrasaction="ignore")
    w.writeheader()
    for fu in fuentes:
        w.writerow({c: fu.get(c, "") for c in CAMPOS_FACTIBILIDAD})
    return buf.getvalue()


def tabla_factibilidad_sqlite(fuentes: list[dict], ruta_db: str | Path) -> None:
    cols = ", ".join(f"{c} TEXT" for c in CAMPOS_FACTIBILIDAD)
    con = sqlite3.connect(ruta_db)
    try:
        con.execute(f"CREATE TABLE IF NOT EXISTS factibilidad ({cols})")
        con.execute("DELETE FROM factibilidad")
        marcas = ", ".join("?" for _ in CAMPOS_FACTIBILIDAD)
        con.executemany(
            f"INSERT INTO factibilidad VALUES ({marcas})",
            [tuple(str(fu.get(c, "")) for c in CAMPOS_FACTIBILIDAD) for fu in fuentes],
        )
        con.commit()
    finally:
        con.close()


def comprobar_disponibilidad(fuentes: list[dict], timeout: float = 15.0) -> list[dict]:
    """HEAD/GET a cada URL del catálogo; devuelve estado por fuente.

    Pensado para ejecutarse periódicamente (CI) y fallar cuando una fuente
    citada deja de estar disponible.
    """
    resultados = []
    for fu in fuentes:
        url = fu["url"]
        estado: dict = {"id": fu["id"], "url": url}
        try:
            req = urllib.request.Request(url, method="HEAD",
                                         headers={"User-Agent": "vivienda-vacia/0.1"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                estado.update(ok=True, http=r.status)
        except Exception as e:  # noqa: BLE001 - queremos registrar cualquier fallo
            estado.update(ok=False, error=f"{type(e).__name__}: {e}")
        resultados.append(estado)
    return resultados
