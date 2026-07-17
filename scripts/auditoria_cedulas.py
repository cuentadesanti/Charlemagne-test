#!/usr/bin/env python3
"""Auditoría de cardinalidad y linkage de las cédulas de habitabilidad.

Para cada municipio (cédulas JSON del portal catalán + ZIP INSPIRE BU):

A. Cardinalidad: filas vs identificadores únicos vs referencias catastrales
   únicas; nº de cédulas por referencia; distribución temporal; cédula más
   reciente y vigencia por vivienda. El objetivo es NO asumir que N filas
   equivalen a N viviendas.

B. Grafo de linkage público:
       cédula → referencia de bien inmueble (20c) → parcela (14c)
              → edificio INSPIRE (localId = parcela) → numberOfDwellings
   con métricas de match exacto, referencias no encontradas, parcelas
   sobrecubiertas (más cédulas únicas que viviendas declaradas) e
   infracubiertas (muchas viviendas, pocas cédulas).

Salida: investigacion/auditoria_cedulas.json (+ resumen por stdout).

Uso:
    python scripts/auditoria_cedulas.py
"""

from __future__ import annotations

import json
import re
import zipfile
from collections import Counter
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

RAIZ = Path(__file__).resolve().parents[1]
PAT20 = re.compile(r"^[0-9A-Z]{20}$")

MUNICIPIOS = {
    "Terrassa": dict(cedulas="data/catalunya/cedules_terrassa.json",
                     bu="data/catastro/A.ES.SDGC.BU.08279.zip", ine="08279"),
    "Mataró": dict(cedulas="data/catalunya/cedules_mataro.json",
                   bu="data/catastro/A.ES.SDGC.BU.08120.zip", ine="08121"),
    "Lleida (control)": dict(cedulas="data/catalunya/cedules_lleida.json",
                             bu="data/catastro/A.ES.SDGC.BU.25900.zip", ine="25120"),
}


def parse_bu(ruta_zip: str) -> dict[str, dict]:
    """parcela(14c) -> {dwellings, units, uso} desde el building.gml INSPIRE."""
    parcelas: dict[str, dict] = {}
    with zipfile.ZipFile(RAIZ / ruta_zip) as z:
        nombre = [n for n in z.namelist() if n.endswith(".building.gml")][0]
        with z.open(nombre) as f:
            ref = dwell = units = None
            uso = ""
            for _, el in ET.iterparse(f):
                tag = el.tag.split("}")[-1]
                if tag == "reference":
                    ref = (el.text or "").strip()
                elif tag == "numberOfDwellings":
                    dwell = int(el.text or 0)
                elif tag == "numberOfBuildingUnits":
                    units = int(el.text or 0)
                elif tag == "currentUse":
                    uso = (el.text or "").strip()
                elif tag == "Building":
                    if ref:
                        p = parcelas.setdefault(ref, {"dwellings": 0, "units": 0,
                                                      "edificios": 0, "usos": set()})
                        p["dwellings"] += dwell or 0
                        p["units"] += units or 0
                        p["edificios"] += 1
                        if uso:
                            p["usos"].add(uso)
                    ref = dwell = units = None
                    uso = ""
                    el.clear()
    return parcelas


def auditar(nombre: str, cfg: dict) -> dict:
    cedulas = json.loads((RAIZ / cfg["cedulas"]).read_text())
    hoy = date.today().isoformat()

    # --- A. cardinalidad -----------------------------------------------------
    n = len(cedulas)
    ids = {c.get("id_cedula") for c in cedulas}
    numeros = {c.get("numero_cedula") for c in cedulas}
    refs20 = [c.get("referencia_cadastral", "").strip().upper() for c in cedulas]
    validas = [r for r in refs20 if PAT20.match(r)]
    refs_unicas = set(validas)
    por_ref = Counter(validas)
    dist_por_ref = Counter(min(k, 4) for k in por_ref.values())
    anios = Counter((c.get("data_resolucio") or "")[:4] for c in cedulas)
    decadas = Counter((a[:3] + "0s") for a in anios.elements() if a.isdigit())

    # cédula más reciente y vigencia por referencia única
    reciente: dict[str, dict] = {}
    for c in cedulas:
        r = (c.get("referencia_cadastral") or "").strip().upper()
        if not PAT20.match(r):
            continue
        fecha = c.get("data_resolucio") or ""
        if r not in reciente or fecha > (reciente[r].get("data_resolucio") or ""):
            reciente[r] = c
    vigentes = sum(1 for c in reciente.values()
                   if (c.get("data_fi_vigencia") or "") >= hoy
                   and c.get("estat_cedula") == "Atorgada")

    # --- B. linkage con INSPIRE ---------------------------------------------
    parcelas_bu = parse_bu(cfg["bu"])
    dwellings_total = sum(p["dwellings"] for p in parcelas_bu.values())
    cedulas_por_parcela: dict[str, set] = {}
    for r in refs_unicas:
        cedulas_por_parcela.setdefault(r[:14], set()).add(r)

    match = {p: u for p, u in cedulas_por_parcela.items() if p in parcelas_bu}
    no_encontradas = len(cedulas_por_parcela) - len(match)
    refs_matched = sum(len(u) for u in match.values())

    sobre = infra = 0
    viviendas_en_parcelas_match = 0
    for p, unidades in match.items():
        dw = parcelas_bu[p]["dwellings"]
        viviendas_en_parcelas_match += dw
        if len(unidades) > max(dw, 0):
            sobre += 1
        if dw >= 10 and len(unidades) < 0.2 * dw:
            infra += 1

    return {
        "municipio": nombre,
        "cardinalidad": {
            "filas": n,
            "id_cedula_unicos": len(ids),
            "numero_cedula_unicos": len(numeros),
            "refs_informadas": sum(1 for r in refs20 if r),
            "refs_20c_validas": len(validas),
            "refs_unicas": len(refs_unicas),
            "ratio_filas_por_ref_unica": round(len(validas) / max(len(refs_unicas), 1), 2),
            "dist_cedulas_por_ref": {f"{k if k < 4 else '4+'}": v
                                     for k, v in sorted(dist_por_ref.items())},
            "max_cedulas_una_ref": max(por_ref.values()) if por_ref else 0,
            "por_decada_resolucio": dict(sorted(decadas.items())),
            "refs_con_cedula_vigente": vigentes,
            "pct_refs_vigentes": round(100 * vigentes / max(len(refs_unicas), 1), 1),
        },
        "linkage": {
            "parcelas_bu_inspire": len(parcelas_bu),
            "viviendas_inspire_total": dwellings_total,
            "parcelas_con_cedulas": len(cedulas_por_parcela),
            "parcelas_match_exacto": len(match),
            "parcelas_no_encontradas": no_encontradas,
            "pct_parcelas_match": round(100 * len(match) / max(len(cedulas_por_parcela), 1), 1),
            "refs_unicas_enlazadas": refs_matched,
            "cobertura_refs_sobre_viviendas_inspire":
                round(100 * refs_matched / max(dwellings_total, 1), 1),
            "viviendas_inspire_en_parcelas_con_cedula": viviendas_en_parcelas_match,
            "cobertura_parque_alcanzado":
                round(100 * viviendas_en_parcelas_match / max(dwellings_total, 1), 1),
            "parcelas_sobrecubiertas_cedulas_gt_viviendas": sobre,
            "parcelas_infracubiertas_10mas_viv_lt20pct": infra,
        },
    }


def main() -> int:
    resultados = [auditar(n, cfg) for n, cfg in MUNICIPIOS.items()]
    salida = RAIZ / "investigacion" / "auditoria_cedulas.json"
    salida.write_text(json.dumps(resultados, indent=2, ensure_ascii=False))
    for r in resultados:
        c, l = r["cardinalidad"], r["linkage"]
        print(f"\n== {r['municipio']} ==")
        print(f"  filas {c['filas']} -> refs únicas {c['refs_unicas']} "
              f"(x{c['ratio_filas_por_ref_unica']} cédulas/ref; vigentes {c['pct_refs_vigentes']}%)")
        print(f"  INSPIRE: {l['viviendas_inspire_total']} viviendas en {l['parcelas_bu_inspire']} parcelas")
        print(f"  match parcelas {l['pct_parcelas_match']}% | refs enlazadas "
              f"{l['refs_unicas_enlazadas']} ({l['cobertura_refs_sobre_viviendas_inspire']}% del parque) | "
              f"parque alcanzado {l['cobertura_parque_alcanzado']}%")
        print(f"  sobrecubiertas {l['parcelas_sobrecubiertas_cedulas_gt_viviendas']} | "
              f"infracubiertas {l['parcelas_infracubiertas_10mas_viv_lt20pct']}")
    print(f"\nescrito {salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
