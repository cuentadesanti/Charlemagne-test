import sqlite3
from pathlib import Path

from vivienda_vacia.catalog import (
    cargar_catalogo, tabla_factibilidad_csv, tabla_factibilidad_sqlite,
)

RAIZ = Path(__file__).resolve().parents[1]


def test_catalogo_valida_y_carga():
    fuentes = cargar_catalogo(RAIZ / "catalogo" / "fuentes.yaml")
    assert len(fuentes) >= 8
    ids = [f["id"] for f in fuentes]
    assert "catastro_inspire_bu" in ids and "padron_municipal" in ids
    categorias = {f["categoria_juridica"] for f in fuentes}
    assert categorias <= {"publico", "interno", "convenio", "eipd", "problematico"}


def test_tabla_factibilidad_csv():
    import csv
    import io

    fuentes = cargar_catalogo(RAIZ / "catalogo" / "fuentes.yaml")
    csv_text = tabla_factibilidad_csv(fuentes)
    filas = list(csv.reader(io.StringIO(csv_text)))
    assert filas[0][:2] == ["id", "nombre"]
    assert len(filas) == len(fuentes) + 1


def test_tabla_factibilidad_sqlite(tmp_path):
    fuentes = cargar_catalogo(RAIZ / "catalogo" / "fuentes.yaml")
    db = tmp_path / "factibilidad.db"
    tabla_factibilidad_sqlite(fuentes, db)
    con = sqlite3.connect(db)
    n = con.execute("SELECT COUNT(*) FROM factibilidad").fetchone()[0]
    con.close()
    assert n == len(fuentes)


def test_modelo_canonico_sql_valido(tmp_path):
    sql = (RAIZ / "schemas" / "modelo_canonico.sql").read_text()
    con = sqlite3.connect(tmp_path / "modelo.db")
    con.executescript(sql)
    tablas = {r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table','view')")}
    con.close()
    assert {"municipio", "parcela", "edificio", "unidad_construida", "vivienda",
            "titular", "expediente", "inspeccion", "evidencia", "resolucion"} <= tablas
