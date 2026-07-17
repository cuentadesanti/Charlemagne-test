"""Calculadora de valor esperado del sistema de priorización.

    Δbeneficio = ΔTP · V_caso − ΔFP · C_error − C_sistema

Donde V_caso no tiene que ser solo la recaudación del IBI: puede incorporar
vivienda movilizada, capacidad inspectora liberada, reducción de tiempos y
valor público de una aplicación más consistente de la norma.

Incluye escenarios conservador/central/optimista, Monte Carlo sobre
parámetros inciertos y cálculo de break-even.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np


@dataclass
class Escenario:
    nombre: str
    inspecciones_anuales: int          # presupuesto de inspección del municipio
    tasa_base: float                   # confirmados por inspección con la regla actual
    mejora_relativa: float             # mejora esperada de la política candidata
    valor_caso: float                  # € por caso confirmado (IBI + valor público)
    coste_error: float                 # € por expediente incorrecto (recurso, horas, reputación)
    coste_sistema_anual: float         # € desarrollo prorrateado + mantenimiento
    delta_fp_por_100: float = 0.0      # cambio en falsos positivos por 100 inspecciones


def delta_beneficio(e: Escenario) -> dict:
    """Beneficio incremental anual del sistema frente a la regla actual."""
    tp_base = e.inspecciones_anuales * e.tasa_base
    tp_nueva = e.inspecciones_anuales * min(e.tasa_base * (1 + e.mejora_relativa), 1.0)
    delta_tp = tp_nueva - tp_base
    delta_fp = e.inspecciones_anuales * e.delta_fp_por_100 / 100.0
    beneficio = delta_tp * e.valor_caso - delta_fp * e.coste_error - e.coste_sistema_anual
    return {
        **asdict(e),
        "delta_tp": round(delta_tp, 1),
        "delta_fp": round(delta_fp, 1),
        "delta_beneficio": round(beneficio, 0),
        "rentable": bool(beneficio > 0),
    }


def escenarios_estandar(
    inspecciones_anuales: int = 300,
    coste_sistema_anual: float = 60_000.0,
) -> list[dict]:
    """Escenarios conservador, central y optimista con valores por defecto documentados.

    Los valores por defecto son órdenes de magnitud plausibles para un
    municipio mediano español; deben sustituirse por los del municipio real
    (ver docs/plantillas/memorandum_factibilidad.md).
    """
    base = dict(inspecciones_anuales=inspecciones_anuales,
                coste_sistema_anual=coste_sistema_anual)
    escenarios = [
        Escenario(nombre="conservador", tasa_base=0.15, mejora_relativa=0.10,
                  valor_caso=1_500, coste_error=1_200, delta_fp_por_100=1.0, **base),
        Escenario(nombre="central", tasa_base=0.20, mejora_relativa=0.20,
                  valor_caso=3_000, coste_error=900, delta_fp_por_100=0.0, **base),
        Escenario(nombre="optimista", tasa_base=0.25, mejora_relativa=0.30,
                  valor_caso=5_000, coste_error=700, delta_fp_por_100=-1.0, **base),
    ]
    return [delta_beneficio(e) for e in escenarios]


def monte_carlo(
    inspecciones_anuales: int = 300,
    coste_sistema_anual: float = 60_000.0,
    n_sim: int = 10_000,
    seed: int = 0,
) -> dict:
    """Propaga incertidumbre sobre tasa base, mejora, valor y coste de error."""
    rng = np.random.default_rng(seed)
    tasa = rng.beta(4, 16, n_sim)                        # media ~0.20
    mejora = rng.normal(0.18, 0.10, n_sim)               # puede ser negativa
    valor = rng.lognormal(np.log(3000), 0.5, n_sim)
    coste_err = rng.lognormal(np.log(900), 0.4, n_sim)
    delta_fp = rng.normal(0.0, 1.0, n_sim)

    tp_delta = inspecciones_anuales * tasa * mejora
    fp_delta = inspecciones_anuales * delta_fp / 100.0
    beneficio = tp_delta * valor - fp_delta * coste_err - coste_sistema_anual

    q = np.quantile(beneficio, [0.05, 0.25, 0.5, 0.75, 0.95])
    return {
        "n_sim": n_sim,
        "p_rentable": float(np.mean(beneficio > 0)),
        "beneficio_mediano": float(q[2]),
        "quantiles": {"q05": float(q[0]), "q25": float(q[1]), "q50": float(q[2]),
                      "q75": float(q[3]), "q95": float(q[4])},
    }


def break_even_coste_sistema(
    inspecciones_anuales: int = 300,
    tasa_base: float = 0.20,
    mejora_relativa: float = 0.20,
    valor_caso: float = 3_000.0,
) -> float:
    """Coste anual máximo del sistema para que Δbeneficio = 0 (sin cambio en FP)."""
    return inspecciones_anuales * tasa_base * mejora_relativa * valor_caso
