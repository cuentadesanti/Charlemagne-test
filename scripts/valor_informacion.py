#!/usr/bin/env python3
"""Simulador del valor incremental de cada fuente administrativa.

Responde a la pregunta que justifica el convenio municipal: ¿cuánto mejora
la priorización al añadir cada fuente, bajo presupuesto fijo?

Escenarios acumulativos (sobre el universo sintético, evaluación
leave-one-municipality-out):

  E1 solo datos abiertos          -> superficie, antigüedad, licencias
  E2 + padrón del IBI             -> cartera del titular, cambios de titularidad
  E3 + padrón de habitantes       -> meses sin empadronados
  E4 + agua y suministros         -> consumo, contratos, notificaciones
  E5 + expedientes históricos     -> mismas señales, pero AHORA entrenables
  E6 + reglas de accionabilidad   -> cribado legal (titular >= 4 viviendas)

E1-E4 usan una regla transparente (suma de z-scores con signo fijado a
priori) porque sin resultados históricos no hay nada que entrenar; E5
entrena la logística con IPW; E6 añade el cribado legal que solo el padrón
del IBI permite aplicar. La diferencia E4->E5 es el valor de los
expedientes; E5->E6 el de codificar la ley.

Salida: investigacion/valor_informacion.md

Uso: python scripts/valor_informacion.py [--presupuesto 100] [--seed 20260717]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from vivienda_vacia import synth  # noqa: E402
from vivienda_vacia.metrics import bootstrap_bloques  # noqa: E402
from vivienda_vacia.policies import LogisticPolicy, pesos_ipw  # noqa: E402

F = synth.FEATURE_NAMES

# (feature, signo) por escenario; el signo codifica la dirección esperada
# del indicio ANTES de ver datos (regla transparente, defendible en audiencia)
SENALES = {
    "E1_abiertos": [("antiguedad_anios", +1), ("superficie_m2", -1),
                    ("licencia_turistica", -1), ("licencia_obras", -1)],
    "E2_ibi": [("viviendas_titular", +1), ("cambio_titular_reciente", +1)],
    "E3_padron": [("meses_sin_padron", +1)],
    "E4_agua": [("agua_meses_bajo", +1), ("agua_media_m3", -1),
                ("contrato_luz_activo", -1), ("notif_devueltas", +1)],
}
ESCENARIOS_REGLA = ["E1_abiertos", "E2_ibi", "E3_padron", "E4_agua"]

DESCRIPCION = {
    "E1_abiertos": "Solo datos abiertos (catastro, licencias)",
    "E2_ibi": "+ padrón del IBI (cartera y cambios de titular)",
    "E3_padron": "+ padrón de habitantes",
    "E4_agua": "+ agua, contratos y notificaciones",
    "E5_expedientes": "+ expedientes históricos (modelo entrenado)",
    "E6_legal": "+ reglas jurídicas de accionabilidad (cribado titular ≥4)",
}


def z(x: np.ndarray) -> np.ndarray:
    return (x - x.mean()) / (x.std() + 1e-9)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--presupuesto", type=int, default=100)
    p.add_argument("--seed", type=int, default=20260717)
    a = p.parse_args()

    u = synth.generar_universo(seed=a.seed)
    muni_eval = int(u.municipio.max())
    ev = np.where(u.municipio == muni_eval)[0]
    X_ev, y_ev, bloques = u.X[ev], u.accionable[ev].astype(float), u.barrio[ev]

    tr = np.where(u.municipio[u.exp_idx] != muni_eval)[0]
    X_tr = u.X[u.exp_idx[tr]]
    y_tr = u.exp_confirmado[tr].astype(float)
    ipw = pesos_ipw(u.exp_p_seleccion[tr])

    def evaluar(score: np.ndarray) -> dict:
        top = np.argsort(-score)[:a.presupuesto]
        ic = bootstrap_bloques(y_ev[top], bloques[top], seed=a.seed)
        return {"accionables_100": 100 * y_ev[top].mean(),
                "ic": (ic["ic_bajo"], ic["ic_alto"])}

    resultados = {}
    # E1-E4: reglas transparentes acumulativas
    activos: list[tuple[str, int]] = []
    for esc in ESCENARIOS_REGLA:
        activos += SENALES[esc]
        score = sum(s * z(X_ev[:, F.index(f)]) for f, s in activos)
        resultados[esc] = evaluar(score)

    # E5: modelo entrenado con expedientes (todas las señales)
    modelo = LogisticPolicy().fit(X_tr, y_tr, sample_weight=ipw)
    p_ev = modelo.predict_proba(X_ev)
    resultados["E5_expedientes"] = evaluar(p_ev)

    # E6: cribado legal con el dato del IBI (titular >= 4 viviendas)
    score_legal = np.where(X_ev[:, F.index("viviendas_titular")] >= 4, p_ev, -np.inf)
    resultados["E6_legal"] = evaluar(score_legal)

    filas = [
        "# Valor incremental de cada fuente administrativa (simulación)",
        "",
        f"**Generado por `scripts/valor_informacion.py`** (universo sintético,",
        f"evaluación leave-one-municipality-out, presupuesto {a.presupuesto}",
        f"inspecciones, semilla {a.seed}, IC bootstrap por barrios). Los",
        "escenarios E1-E4 usan reglas transparentes (sin outcomes no hay nada",
        "que entrenar); E5 entrena con expedientes; E6 añade el cribado legal",
        "que solo el padrón del IBI hace posible.",
        "",
        "| Escenario | Accionables/100 | IC 95% |",
        "|---|---|---|",
    ]
    for esc, r in resultados.items():
        filas.append(f"| {DESCRIPCION[esc]} | {r['accionables_100']:.1f} | "
                     f"[{r['ic'][0]:.1f}, {r['ic'][1]:.1f}] |")
    filas += [
        "",
        "## Lectura",
        "",
        "1. Los datos abiertos solos (E1) no ordenan: el ranking es",
        "   indistinguible del azar. La espina dorsal pública construye el",
        "   *universo*, no la *señal*.",
        "2. Los saltos grandes llegan con los datos municipales internos",
        "   (padrón, agua) y con los expedientes que permiten entrenar y",
        "   calibrar (E5).",
        "3. El cribado legal explícito (E6) no añade ganancia de ranking",
        "   sobre E5 en esta simulación: el modelo entrenado ya aprende el",
        "   umbral de titularidad de los datos. Su valor es de otra clase —",
        "   garantía jurídica y explicabilidad (ninguna vivienda no accionable",
        "   puede colarse en la lista) — y se volvería ganancia de ranking",
        "   si el modelo fuera peor o la señal de titularidad más débil.",
        "4. Esto es una simulación con datos sintéticos: su función es",
        "   estructurar la petición al municipio como una intervención",
        "   incremental y medible (cada convenio de datos tiene un valor",
        "   esperado concreto), no estimar los números reales.",
        "",
    ]
    salida = RAIZ / "investigacion" / "valor_informacion.md"
    salida.write_text("\n".join(filas))
    for esc, r in resultados.items():
        print(f"{esc:18s} {r['accionables_100']:5.1f} [{r['ic'][0]:.1f}, {r['ic'][1]:.1f}]")
    print(f"escrito {salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
