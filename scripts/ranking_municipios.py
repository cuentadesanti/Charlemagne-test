#!/usr/bin/env python3
"""Ranking preliminar de municipios candidatos con la rúbrica del scorecard.

Combina:
- la base de ordenanzas investigada (investigacion/ordenanzas_municipios.md),
- el parque residencial y % de vacías del Censo INE 2021
  (investigacion/ine_censo2021_intensidad_uso_municipios.csv),
- la rúbrica computable `criterios_viabilidad_institucional` del paquete.

Cada dato de evidencia lleva su procedencia en EVIDENCIA_MUNICIPIOS; los
campos sin evidencia pública quedan como None -> DESCONOCIDO en el
scorecard (así el ranking es honesto sobre lo que falta por entrevistar).

Salida: investigacion/ranking_municipios.md + reports/scorecards/*.html

Uso: python scripts/ranking_municipios.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from vivienda_vacia.scorecard import (  # noqa: E402
    criterios_viabilidad_institucional, evaluar_scorecard, render_html,
)

# Evidencia pública por municipio. Procedencia:
#   [ord]  investigacion/ordenanzas_municipios.md (con nivel P/S/B)
#   [ine]  censo 2021 (se rellena automáticamente desde el CSV)
#   [gen]  conocimiento general a verificar en entrevista (confianza media)
# None = sin evidencia publica -> DESCONOCIDO
EVIDENCIA_MUNICIPIOS: dict[str, dict] = {
    "Vitoria-Gasteiz": dict(
        codigo_ine="01059",
        ordenanza_aprobada=True,        # [ord P] art. 16 bis OF IBI
        voluntad_politica=True,         # [ord S] liquidando 2025 y 2026
        datos_abiertos=True,            # [gen] open data municipal + Euskadi EVV/EMAL
        empresa_municipal_vivienda=True,  # [gen] Ensanche 21 Zabalgunea
        experiencia_previa=True,        # [ord S] 4.120 viviendas recargadas 2026
        capacidad_inspectora=None, colaboracion_academica=None,
        notas="Mejor evidencia de implementación real de España (foral)",
    ),
    "Terrassa": dict(
        codigo_ine="08279",
        ordenanza_aprobada=True,        # [ord P] OF 2.1 art. 7.5 desde 2023
        voluntad_politica=True,         # [ord P] pionera vía Ley 18/2007
        datos_abiertos=True,            # [gen] open data municipal + cédulas/IHB/VUT catalanes
        empresa_municipal_vivienda=True,  # [gen] Habitatge Terrassa
        experiencia_previa=True,        # [ord P] procedimiento reglado con inspección
        capacidad_inspectora=None, colaboracion_academica=None,
        notas="2º municipio catalán en viviendas IHB 2024 (730); linkage cédulas medido 92,3%",
    ),
    "Sabadell": dict(
        codigo_ine="08187",
        ordenanza_aprobada=True,        # [ord P] OF 2.1 2024 art. 9
        voluntad_politica=True,         # [ord B] Pla local d'habitatge 2025-2030
        datos_abiertos=True,            # [gen] portal + datasets catalanes
        empresa_municipal_vivienda=True,  # [gen] VIMUSA
        experiencia_previa=None,        # aplicación prevista 2027
        capacidad_inspectora=None, colaboracion_academica=None,
        notas="Ordenanza en vigor; aplicación efectiva prevista 2027",
    ),
    "Mataró": dict(
        codigo_ine="08121",
        ordenanza_aprobada=True,        # [ord P] OF 2.2 2026 cap. XI
        voluntad_politica=True,         # [ord P] ordenanza de verificación desde 2021
        datos_abiertos=True,            # [gen] datasets catalanes
        empresa_municipal_vivienda=True,  # [gen] PUMSA
        experiencia_previa=True,        # [ord P] ordenanza de verificación de viviendas vacías 2021
        capacidad_inspectora=None, colaboracion_academica=None,
        notas="Procedimiento de verificación reglado + padrón fiscal de desocupados",
    ),
    "Barcelona": dict(
        codigo_ine="08019",
        ordenanza_aprobada=True,        # [ord B] OF 1.1 2025 (confirmar manualmente)
        voluntad_politica=True,         # [ord S] censo 2019 con 103.864 visitas
        datos_abiertos=True,            # [gen] Open Data BCN
        empresa_municipal_vivienda=True,  # [gen] IMHAB
        experiencia_previa=True,        # [ord S] censo de viviendas vacías 2016-2019
        capacidad_inspectora=None,
        colaboracion_academica=True,    # [gen] OMHB (observatorio con universidades)
        notas="Único con censo de campo masivo documentado; ordenanza pendiente de confirmación primaria",
    ),
    "Donostia/San Sebastián": dict(
        codigo_ine="20069",
        ordenanza_aprobada=True,        # [ord P] régimen foral, 150%
        voluntad_politica=True,         # [ord P] elevado a 150% en 2024
        datos_abiertos=True,            # [gen] open data Donostia + Euskadi
        empresa_municipal_vivienda=True,  # [gen] Donostiako Etxegintza
        experiencia_previa=True,        # [ord B] aplicando desde hace años (~1.500 pisos)
        capacidad_inspectora=None, colaboracion_academica=None,
        notas="Régimen foral: grava no-residencia habitual (población objetivo distinta)",
    ),
    "Cuenca": dict(
        codigo_ine="16078",
        ordenanza_aprobada=True,        # [ord S] pleno 28/10/2024
        voluntad_politica=True,         # [ord S] finalidad disuasoria declarada
        datos_abiertos=None, empresa_municipal_vivienda=None,
        experiencia_previa=None, capacidad_inspectora=None,
        colaboracion_academica=None,
        notas="~549 propietarios estimados; prueba por consumos de luz y agua",
    ),
    "Santiago de Compostela": dict(
        codigo_ine="15078",
        ordenanza_aprobada=True,        # [ord S] en vigor dic. 2025
        voluntad_politica=True,         # [ord S] mayoría plenaria
        datos_abiertos=None,
        empresa_municipal_vivienda=None,
        experiencia_previa=False,       # [ord S] sin aplicar: falta declaración de Urbanismo
        capacidad_inspectora=None, colaboracion_academica=None,
        notas="Cuello de botella documentado: declaración previa pendiente en Urbanismo",
    ),
    "Soria": dict(
        codigo_ine="42173",
        ordenanza_aprobada=True,        # [ord S] BOP 29/12/2025
        voluntad_politica=True,
        datos_abiertos=None, empresa_municipal_vivienda=None,
        experiencia_previa=None, capacidad_inspectora=None,
        colaboracion_academica=None,
        notas="Criterios objetivados (padrón/contrato agua/consumo >8 meses); primer ejercicio 2026",
    ),
    "Vila-seca": dict(
        codigo_ine="43171",
        ordenanza_aprobada=True,        # [ord S] aprobación inicial nov. 2025
        voluntad_politica=True,
        datos_abiertos=None, empresa_municipal_vivienda=None,
        experiencia_previa=None, capacidad_inspectora=None,
        colaboracion_academica=None,
        notas="Vigor 2026; hasta 150% a grandes tenedores",
    ),
}


def cargar_ine() -> dict[str, dict]:
    ruta = RAIZ / "investigacion" / "ine_censo2021_intensidad_uso_municipios.csv"
    out = {}
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            out[fila["codigo_ine"]] = fila
    return out


def main() -> int:
    ine = cargar_ine()
    criterios = criterios_viabilidad_institucional()
    resultados = []
    destino_html = RAIZ / "reports" / "scorecards"
    destino_html.mkdir(parents=True, exist_ok=True)

    for nombre, datos in EVIDENCIA_MUNICIPIOS.items():
        d = dict(datos)
        fila_ine = ine.get(d.get("codigo_ine", ""))
        if fila_ine:
            d["parque_residencial"] = int(fila_ine["viviendas_totales"])
            d["pct_vacias_ine"] = fila_ine["pct_vacias"]
        r = evaluar_scorecard(d, criterios)
        r["municipio"] = nombre
        r["parque"] = d.get("parque_residencial")
        r["pct_vacias"] = d.get("pct_vacias_ine", "")
        r["notas"] = d.get("notas", "")
        resultados.append(r)
        (destino_html / f"{nombre.replace('/', '_').replace(' ', '_')}.html").write_text(
            render_html(r, f"Viabilidad institucional preliminar: {nombre}"))

    resultados.sort(key=lambda r: -r["score"])
    lineas = [
        "# Ranking preliminar de municipios candidatos",
        "",
        "**Generado por `scripts/ranking_municipios.py`** con la rúbrica",
        "computable `criterios_viabilidad_institucional` (8 criterios,",
        "score = verdes + 0,5·ámbar sobre 8). Evidencia y procedencia por",
        "campo en el propio script; los DESCONOCIDO son huecos que solo la",
        "auditoría de entrevistas (Fase 1) puede cerrar — el ranking ordena",
        "dónde empezar a entrevistar, no sustituye la auditoría.",
        "",
        "| # | Municipio | Score | V/A/R/? | Parque (INE 2021) | % vacías (INE) | Nota |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(resultados, 1):
        c = r["conteos"]
        lineas.append(
            f"| {i} | {r['municipio']} | {r['score']:.2f} | "
            f"{c['verde']}/{c['ambar']}/{c['rojo']}/{c['desconocido']} | "
            f"{r['parque'] or '—'} | {r['pct_vacias'] or '—'} | {r['notas']} |"
        )
    lineas += [
        "",
        "## Lectura",
        "",
        "1. **Vitoria-Gasteiz, Terrassa, Mataró y Barcelona** encabezan por",
        "   evidencia pública: ordenanza primaria + procedimiento reglado +",
        "   empresa municipal + experiencia real.",
        "2. El régimen foral vasco (Vitoria, Donostia) tiene la mayor",
        "   actividad liquidadora, pero grava una población distinta",
        "   (no-residencia habitual): para validar el flujo del art. 72.4",
        "   estatal, los candidatos naturales son los catalanes (Terrassa,",
        "   Mataró, Sabadell) con procedimiento de declaración reglado.",
        "3. Los DESCONOCIDO dominantes (capacidad inspectora, colaboración",
        "   académica, tolerancia de falsos positivos) son exactamente los",
        "   campos de la guía de entrevista — objetivo de la Fase 1.",
        "",
        "Scorecards HTML individuales en `reports/scorecards/` (regenerables).",
    ]
    salida = RAIZ / "investigacion" / "ranking_municipios.md"
    salida.write_text("\n".join(lineas) + "\n")
    print(f"escrito {salida}")
    for r in resultados:
        print(f"  {r['score']:.2f}  {r['municipio']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
