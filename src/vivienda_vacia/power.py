"""Simulación de potencia estadística para el diseño retrospectivo.

Responde: con N expedientes, prevalencia p y una mejora relativa esperada
de la política candidata sobre el baseline, ¿qué probabilidad hay de
detectar la mejora (test de dos proporciones, alfa 0.05)? Incluye
dependencia intra-bloque (barrio/inspector) vía un modelo beta-binomial,
porque los expedientes de un mismo barrio o inspector no son independientes
y la dependencia reduce la potencia efectiva.

Uso típico:
    >>> from vivienda_vacia.power import potencia, tabla_escenarios
    >>> potencia(n_expedientes=500, tasa_base=0.20, mejora_relativa=0.20)
"""

from __future__ import annotations

import numpy as np


def potencia(
    n_expedientes: int,
    tasa_base: float,
    mejora_relativa: float,
    icc: float = 0.0,
    tam_bloque: int = 10,
    alpha: float = 0.05,
    n_sim: int = 3000,
    seed: int = 0,
) -> float:
    """Potencia de detectar que la política nueva supera al baseline.

    Ambas políticas gastan el mismo presupuesto (`n_expedientes` cada una).
    `tasa_base` es la tasa de confirmación del baseline (positivos por
    inspección). `icc` es la correlación intra-bloque; con icc=0 el modelo
    es binomial simple.
    """
    rng = np.random.default_rng(seed)
    tasa_alt = min(tasa_base * (1 + mejora_relativa), 0.99)
    n_bloques = max(n_expedientes // tam_bloque, 2)
    z_crit = _z_alpha(alpha)
    rechazos = 0
    for _ in range(n_sim):
        # proporciones por bloque; el test usa error estándar robusto a nivel
        # de bloque (comparar medias de bloque), no el binomial ingenuo, que
        # sería anticonservador bajo dependencia.
        pa = _proporciones_bloques(rng, n_bloques, tam_bloque, tasa_base, icc)
        pb = _proporciones_bloques(rng, n_bloques, tam_bloque, tasa_alt, icc)
        se = np.sqrt(pa.var(ddof=1) / n_bloques + pb.var(ddof=1) / n_bloques)
        if se == 0:
            continue
        z = (pb.mean() - pa.mean()) / se
        if z > z_crit:
            rechazos += 1
    return rechazos / n_sim


def _z_alpha(alpha: float) -> float:
    from statistics import NormalDist
    return NormalDist().inv_cdf(1 - alpha)


def _proporciones_bloques(rng, n_bloques: int, tam: int, p: float, icc: float) -> np.ndarray:
    """Proporción de éxitos por bloque con dependencia beta-binomial de ICC dado."""
    if icc <= 0:
        return rng.binomial(tam, p, n_bloques) / tam
    # beta-binomial: icc = 1/(a+b+1)  =>  a+b = 1/icc - 1
    s = 1 / icc - 1
    a, b = max(p * s, 1e-3), max((1 - p) * s, 1e-3)
    ps = rng.beta(a, b, n_bloques)
    return rng.binomial(tam, ps) / tam


def n_minimo(
    tasa_base: float,
    mejora_relativa: float,
    objetivo: float = 0.8,
    icc: float = 0.0,
    candidatos: tuple[int, ...] = (100, 200, 300, 500, 750, 1000, 1500, 2000, 3000),
    **kw,
) -> int | None:
    """Menor N de la rejilla que alcanza la potencia objetivo, o None."""
    for n in candidatos:
        if potencia(n, tasa_base, mejora_relativa, icc=icc, **kw) >= objetivo:
            return n
    return None


def tabla_escenarios(
    ns: tuple[int, ...] = (250, 500, 1000),
    tasas: tuple[float, ...] = (0.10, 0.20, 0.30),
    mejoras: tuple[float, ...] = (0.10, 0.20, 0.30),
    iccs: tuple[float, ...] = (0.0, 0.05),
    n_sim: int = 1500,
) -> list[dict]:
    """Rejilla de potencia para el memorándum: ¿bastan 500 expedientes y 100 positivos?"""
    filas = []
    for n in ns:
        for t in tasas:
            for m in mejoras:
                for icc in iccs:
                    filas.append({
                        "n_expedientes": n,
                        "tasa_base": t,
                        "positivos_esperados_base": round(n * t),
                        "mejora_relativa": m,
                        "icc": icc,
                        "potencia": round(potencia(n, t, m, icc=icc, n_sim=n_sim), 3),
                    })
    return filas


def ic_precision_at_k(k: int, tasa: float, n_sim: int = 5000, alpha: float = 0.05,
                      seed: int = 0) -> dict:
    """IC de la precisión en las primeras k inspecciones bajo tasa dada (binomial)."""
    rng = np.random.default_rng(seed)
    sims = rng.binomial(k, tasa, n_sim) / k
    lo, hi = np.quantile(sims, [alpha / 2, 1 - alpha / 2])
    return {"k": k, "tasa": tasa, "ic_bajo": float(lo), "ic_alto": float(hi)}
