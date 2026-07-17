import numpy as np
import pytest

from vivienda_vacia import metrics, splits


def test_accionables_por_100():
    assert metrics.accionables_por_100(np.array([1, 0, 1, 0])) == 50.0
    assert metrics.accionables_por_100(np.array([])) == 0.0


def test_precision_recall():
    y = np.array([1, 1, 0, 0, 0, 1])
    s = np.array([0.9, 0.8, 0.7, 0.2, 0.1, 0.05])
    assert metrics.precision_at_k(y, s, 2) == 1.0
    assert metrics.recall_at_budget(y, s, 3) == pytest.approx(2 / 3)


def test_brier_y_calibracion():
    y = np.array([1, 0, 1, 0])
    p = np.array([0.9, 0.1, 0.8, 0.2])
    assert metrics.brier(y, p) == pytest.approx(0.025)
    curva = metrics.curva_calibracion(y, p, bins=5)
    assert sum(pt["n"] for pt in curva) == 4


def test_bootstrap_bloques_cubre_estimacion():
    rng = np.random.default_rng(0)
    y = (rng.random(400) < 0.3).astype(float)
    bloques = rng.integers(0, 20, 400)
    r = metrics.bootstrap_bloques(y, bloques, n_boot=500)
    assert r["ic_bajo"] <= r["estimacion"] <= r["ic_alto"]


def test_permutacion_detecta_diferencia_clara():
    a = np.ones(80)
    b = np.zeros(80)
    r = metrics.test_permutacion(a, b, n_perm=500)
    assert r["p_valor"] < 0.01


def test_permutacion_no_detecta_igualdad():
    rng = np.random.default_rng(1)
    a = (rng.random(80) < 0.3).astype(float)
    b = (rng.random(80) < 0.3).astype(float)
    r = metrics.test_permutacion(a, b, n_perm=500, seed=2)
    assert r["p_valor"] > 0.05


def test_temporal_split_y_leakage():
    anios = np.array([2021, 2021, 2022, 2023, 2023])
    tr, te = splits.temporal_split(anios, 2023)
    assert list(te) == [3, 4]
    splits.verificar_sin_leakage(tr, te, anios=anios)
    with pytest.raises(AssertionError):
        splits.verificar_sin_leakage(np.array([0, 3]), te, anios=anios)


def test_grouped_kfold_sin_solape():
    groups = np.repeat(np.arange(10), 5)
    for tr, te in splits.grouped_kfold(groups, k=5, seed=0):
        splits.verificar_sin_leakage(tr, te, groups=groups)


def test_leave_one_municipality_out():
    munis = np.array([0, 0, 1, 1, 2])
    folds = list(splits.leave_one_municipality_out(munis))
    assert len(folds) == 3
    for tr, te, m in folds:
        assert set(munis[te]) == {m}
        assert m not in set(munis[tr])
