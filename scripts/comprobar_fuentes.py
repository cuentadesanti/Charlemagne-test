#!/usr/bin/env python3
"""Comprueba la disponibilidad de cada fuente del catálogo.

Pensado para ejecutarse periódicamente (cron o CI). Sale con código != 0 si
alguna fuente marcada como crítica no responde, de modo que una afirmación
del memorándum que dependa de una URL caída haga fallar el pipeline.

Uso:
    python scripts/comprobar_fuentes.py [--catalogo catalogo/fuentes.yaml] [--salida informe.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from vivienda_vacia.catalog import cargar_catalogo, comprobar_disponibilidad  # noqa: E402

NO_CRITICAS = {"consumo_agua_municipal"}  # URL de ejemplo, se define por municipio


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalogo", type=Path, default=Path("catalogo/fuentes.yaml"))
    p.add_argument("--salida", type=Path, default=None)
    a = p.parse_args(argv)

    fuentes = cargar_catalogo(a.catalogo)
    resultados = comprobar_disponibilidad(fuentes)
    fallos = [r for r in resultados if not r.get("ok") and r["id"] not in NO_CRITICAS]

    informe = {"total": len(resultados), "fallos": len(fallos), "resultados": resultados}
    texto = json.dumps(informe, indent=2, ensure_ascii=False)
    if a.salida:
        a.salida.write_text(texto)
    print(texto)
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
