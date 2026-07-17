"""Métricas del experimento.

Métrica primaria:
    casos legalmente accionables por cada 100 inspecciones iniciadas
    (`accionables_por_100`).

Secundarias: precision@k, recall bajo presupuesto, tasa de falsos positivos,
coste por caso confirmado, Brier score, curva de calibración, y utilidades
de inferencia: bootstrap por bloques (barrio/municipio) y test de
permutación para comparar políticas bajo presupuesto fijo.
"""

from __future__ import annotations

import numpy as np


# --- métricas puntuales ----------------------------------------------------

def accionables_por_100(y_sel: np.ndarray) -> float:
    """Métrica primaria: positivos entre las viviendas seleccionadas, por 100 inspecciones."""
    if len(y_sel) == 0:
        return 0.0
    return 100.0 * float(np.mean(y_sel))


def precision_at_k(y: np.ndarray, scores: np.ndarray, k: int) -> float:
    orden = np.argsort(-scores)[:k]
    return float(np.mean(y[orden])) if k > 0 else 0.0


def recall_at_budget(y: np.ndarray, scores: np.ndarray, presupuesto: int) -> float:
    total = y.sum()
    if total == 0:
        return 0.0
    orden = np.argsort(-scores)[:presupuesto]
    return float(y[orden].sum() / total)


def tasa_falsos_positivos(y_sel: np.ndarray) -> float:
    """Proporción de inspecciones iniciadas sobre viviendas no accionables."""
    if len(y_sel) == 0:
        return 0.0
    return float(np.mean(~y_sel.astype(bool)))


def coste_por_confirmado(y_sel: np.ndarray, coste_inspeccion: float = 350.0) -> float:
    tp = y_sel.sum()
    if tp == 0:
        return float("inf")
    return float(len(y_sel) * coste_inspeccion / tp)


def brier(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.mean((p - y) ** 2))


def curva_calibracion(y: np.ndarray, p: np.ndarray, bins: int = 10) -> list[dict]:
    """Puntos (p_media, frecuencia observada, n) por bin de probabilidad."""
    bordes = np.linspace(0, 1, bins + 1)
    out = []
    for lo, hi in zip(bordes[:-1], bordes[1:]):
        m = (p >= lo) & (p < hi if hi < 1 else p <= hi)
        if m.sum() > 0:
            out.append({"p_media": float(p[m].mean()),
                        "observado": float(y[m].mean()),
                        "n": int(m.sum())})
    return out


def curva_rendimiento_presupuesto(y: np.ndarray, scores: np.ndarray,
                                  presupuestos: list[int]) -> list[dict]:
    """Métrica primaria y recall a lo largo de distintos presupuestos."""
    orden = np.argsort(-scores)
    return [
        {
            "presupuesto": k,
            "accionables_por_100": accionables_por_100(y[orden[:k]]),
            "recall": recall_at_budget(y, scores, k),
        }
        for k in presupuestos
    ]


# --- inferencia -------------------------------------------------------------

def bootstrap_bloques(
    y_sel: np.ndarray,
    bloques_sel: np.ndarray,
    stat=accionables_por_100,
    n_boot: int = 2000,
    alpha: float = 0.05,
    seed: int = 0,
) -> dict:
    """IC por bootstrap remuestreando bloques (barrios/edificios) completos.

    Respeta la dependencia territorial: los resultados de un mismo barrio no
    son independientes, así que se remuestrean bloques, no viviendas.
    """
    rng = np.random.default_rng(seed)
    unicos = np.unique(bloques_sel)
    por_bloque = {b: y_sel[bloques_sel == b] for b in unicos}
    stats = np.empty(n_boot)
    for i in range(n_boot):
        eleccion = rng.choice(unicos, size=len(unicos), replace=True)
        muestra = np.concatenate([por_bloque[b] for b in eleccion])
        stats[i] = stat(muestra)
    lo, hi = np.quantile(stats, [alpha / 2, 1 - alpha / 2])
    return {"estimacion": stat(y_sel), "ic_bajo": float(lo), "ic_alto": float(hi),
            "alpha": alpha, "n_boot": n_boot}


def test_permutacion(
    y_sel_a: np.ndarray,
    y_sel_b: np.ndarray,
    n_perm: int = 5000,
    seed: int = 0,
) -> dict:
    """Test de permutación para H0: ambas políticas rinden igual bajo presupuesto fijo.

    Estadístico: diferencia en accionables_por_100 entre las dos selecciones.
    """
    rng = np.random.default_rng(seed)
    obs = accionables_por_100(y_sel_a) - accionables_por_100(y_sel_b)
    juntos = np.concatenate([y_sel_a, y_sel_b])
    na = len(y_sel_a)
    cnt = 0
    for _ in range(n_perm):
        perm = rng.permutation(juntos)
        d = accionables_por_100(perm[:na]) - accionables_por_100(perm[na:])
        if abs(d) >= abs(obs):
            cnt += 1
    return {"diferencia": float(obs), "p_valor": (cnt + 1) / (n_perm + 1), "n_perm": n_perm}


def evaluar_politica(
    y: np.ndarray,
    scores: np.ndarray,
    bloques: np.ndarray,
    presupuesto: int,
    coste_inspeccion: float = 350.0,
    p_prob: np.ndarray | None = None,
) -> dict:
    """Informe completo de una política sobre un conjunto de evaluación."""
    orden = np.argsort(-scores)[:presupuesto]
    y_sel = y[orden]
    out = {
        "presupuesto": presupuesto,
        "accionables_por_100": accionables_por_100(y_sel),
        "ic": bootstrap_bloques(y_sel, bloques[orden]),
        "precision_at_25": precision_at_k(y, scores, 25),
        "precision_at_50": precision_at_k(y, scores, 50),
        "recall_presupuesto": recall_at_budget(y, scores, presupuesto),
        "tasa_falsos_positivos": tasa_falsos_positivos(y_sel),
        "coste_por_confirmado": coste_por_confirmado(y_sel, coste_inspeccion),
    }
    if p_prob is not None:
        out["brier"] = brier(y, p_prob)
        out["calibracion"] = curva_calibracion(y, p_prob)
    return out
