"""Acuerdo entre inspectores.

Si dos inspectores no pueden ponerse de acuerdo con la misma evidencia, el
problema no se arregla con un modelo más sofisticado. Umbral orientativo:
kappa de Cohen > 0.7 para la clasificación preliminar.

Incluye kappa de Cohen (con pesos lineales/cuadráticos para categorías
ordinales), kappa de Fleiss para más de dos evaluadores y análisis de
sensibilidad a la prevalencia.
"""

from __future__ import annotations

import numpy as np


def cohen_kappa(a: np.ndarray, b: np.ndarray, weights: str | None = None) -> float:
    """Kappa de Cohen. `weights`: None, 'linear' o 'quadratic' (ordinal)."""
    a = np.asarray(a)
    b = np.asarray(b)
    cats = np.unique(np.concatenate([a, b]))
    k = len(cats)
    lut = {c: i for i, c in enumerate(cats)}
    conf = np.zeros((k, k))
    for x, y in zip(a, b):
        conf[lut[x], lut[y]] += 1
    n = conf.sum()
    if weights is None:
        w = 1 - np.eye(k)
    else:
        i, j = np.indices((k, k))
        d = np.abs(i - j) / max(k - 1, 1)
        w = d if weights == "linear" else d**2
    fila = conf.sum(axis=1) / n
    col = conf.sum(axis=0) / n
    esperada = np.outer(fila, col)
    po_desac = (w * conf / n).sum()
    pe_desac = (w * esperada).sum()
    if pe_desac == 0:
        return 1.0
    return float(1 - po_desac / pe_desac)


def fleiss_kappa(conteos: np.ndarray) -> float:
    """Kappa de Fleiss. `conteos`: matriz (n_items, n_categorías) con nº de
    evaluadores que asignó cada categoría a cada ítem (mismo nº por ítem)."""
    conteos = np.asarray(conteos, dtype=float)
    n_items, _ = conteos.shape
    r = conteos.sum(axis=1)[0]
    assert np.all(conteos.sum(axis=1) == r), "todos los ítems deben tener el mismo nº de evaluadores"
    p_cat = conteos.sum(axis=0) / (n_items * r)
    p_item = ((conteos**2).sum(axis=1) - r) / (r * (r - 1))
    p_bar = p_item.mean()
    p_e = (p_cat**2).sum()
    if p_e == 1:
        return 1.0
    return float((p_bar - p_e) / (1 - p_e))


def sensibilidad_prevalencia(
    acuerdo_observado: float = 0.9,
    prevalencias: tuple[float, ...] = (0.02, 0.05, 0.1, 0.2, 0.3, 0.5),
    n: int = 2000,
    seed: int = 0,
) -> list[dict]:
    """Kappa esperado a distintos niveles de prevalencia con acuerdo bruto fijo.

    Ilustra la paradoja del kappa: con prevalencia muy baja, un acuerdo bruto
    alto puede producir kappas mediocres. Útil para fijar expectativas antes
    del levantamiento de ground truth.
    """
    rng = np.random.default_rng(seed)
    filas = []
    for prev in prevalencias:
        verdad = rng.random(n) < prev
        def observar():
            correcto = rng.random(n) < acuerdo_observado
            return np.where(correcto, verdad, ~verdad)
        k = cohen_kappa(observar().astype(int), observar().astype(int))
        filas.append({"prevalencia": prev, "acuerdo_bruto": acuerdo_observado,
                      "kappa_esperado": round(k, 3)})
    return filas


def reporte_desacuerdo(a: np.ndarray, b: np.ndarray) -> dict:
    """Resumen de desacuerdo entre dos inspectores para el dashboard."""
    a = np.asarray(a)
    b = np.asarray(b)
    desac = a != b
    pares: dict[str, int] = {}
    for x, y in zip(a[desac], b[desac]):
        clave = f"{x} vs {y}"
        pares[clave] = pares.get(clave, 0) + 1
    return {
        "n": int(len(a)),
        "acuerdo_bruto": float(np.mean(~desac)),
        "kappa": cohen_kappa(a, b),
        "pares_mas_frecuentes": dict(sorted(pares.items(), key=lambda kv: -kv[1])[:10]),
    }
