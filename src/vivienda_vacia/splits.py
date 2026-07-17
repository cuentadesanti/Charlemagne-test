"""Particiones de evaluación y pruebas contra leakage.

El experimento nunca usa partición aleatoria simple:
- `temporal_split`: entrena en periodos anteriores, evalúa en posteriores.
- `grouped_kfold`: validación cruzada dejando fuera grupos completos
  (barrio, edificio o municipio).
- `leave_one_municipality_out`: cada municipio se evalúa con un modelo
  entrenado exclusivamente en los demás.
- `verificar_sin_leakage`: aserciones automáticas de que ningún grupo ni
  periodo de evaluación aparece en entrenamiento.
"""

from __future__ import annotations

import numpy as np


def temporal_split(anios: np.ndarray, anio_corte: int) -> tuple[np.ndarray, np.ndarray]:
    """(train, test): train estrictamente antes de `anio_corte`, test desde él."""
    train = np.where(anios < anio_corte)[0]
    test = np.where(anios >= anio_corte)[0]
    return train, test


def grouped_kfold(groups: np.ndarray, k: int = 5, seed: int = 0):
    """Genera (train_idx, test_idx) dejando fuera grupos completos en cada fold."""
    rng = np.random.default_rng(seed)
    unicos = rng.permutation(np.unique(groups))
    folds = np.array_split(unicos, k)
    for fold in folds:
        mask = np.isin(groups, fold)
        yield np.where(~mask)[0], np.where(mask)[0]


def leave_one_municipality_out(municipios: np.ndarray):
    """Un fold por municipio: prueba de transferencia entre administraciones."""
    for m in np.unique(municipios):
        mask = municipios == m
        yield np.where(~mask)[0], np.where(mask)[0], int(m)


def verificar_sin_leakage(
    train_idx: np.ndarray,
    test_idx: np.ndarray,
    groups: np.ndarray | None = None,
    anios: np.ndarray | None = None,
) -> None:
    """Lanza AssertionError si hay leakage de índices, grupos o tiempo."""
    inter = np.intersect1d(train_idx, test_idx)
    assert len(inter) == 0, f"leakage de índices: {len(inter)} compartidos"
    if groups is not None:
        g_train = set(np.unique(groups[train_idx]))
        g_test = set(np.unique(groups[test_idx]))
        compartidos = g_train & g_test
        assert not compartidos, f"leakage de grupos: {sorted(compartidos)[:5]}…"
    if anios is not None:
        assert anios[train_idx].max() < anios[test_idx].min(), (
            "leakage temporal: el entrenamiento alcanza periodos de evaluación"
        )
