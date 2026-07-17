import numpy as np
import pytest

from vivienda_vacia import synth
from vivienda_vacia.policies import (
    BaselineRule, CostSensitivePolicy, CurrentRulePolicy, LogisticPolicy, RandomPolicy,
)


@pytest.fixture(scope="module")
def universo():
    return synth.generar_universo(n_municipios=2, viviendas_por_municipio=1500,
                                  expedientes_por_anio=80, seed=7)


def test_universo_reproducible(universo):
    u2 = synth.generar_universo(n_municipios=2, viviendas_por_municipio=1500,
                                expedientes_por_anio=80, seed=7)
    assert np.array_equal(universo.X, u2.X)
    assert np.array_equal(universo.exp_idx, u2.exp_idx)


def test_universo_forma(universo):
    assert universo.n == 3000
    assert universo.X.shape == (3000, len(synth.FEATURE_NAMES))
    assert 0.005 < universo.accionable.mean() < 0.15
    assert len(universo.exp_idx) == 240
    assert np.all(universo.exp_p_seleccion > 0)


def test_accionable_exige_umbral_titular(universo):
    vt = universo.feature("viviendas_titular")
    assert not np.any(universo.accionable & (vt < 4))


def test_expedientes_sin_repeticion(universo):
    assert len(np.unique(universo.exp_idx)) == len(universo.exp_idx)


def test_politicas_interfaz(universo):
    X = universo.X
    for pol in [RandomPolicy(seed=1), CurrentRulePolicy(), BaselineRule()]:
        s = pol.score(X)
        assert s.shape == (len(X),)
        sel = pol.seleccionar(X, 50)
        assert len(sel) == 50


def test_logistica_aprende_y_supera_al_azar(universo):
    u = universo
    X_tr, y_tr = u.X[u.exp_idx], u.exp_confirmado.astype(float)
    pol = LogisticPolicy().fit(X_tr, y_tr)
    p = pol.predict_proba(u.X)
    assert np.all((p >= 0) & (p <= 1))
    presupuesto = 100
    top = np.argsort(-p)[:presupuesto]
    azar = np.random.default_rng(0).choice(u.n, presupuesto, replace=False)
    assert u.accionable[top].mean() > u.accionable[azar].mean()


def test_calibracion_isotonica_monotona(universo):
    u = universo
    X_tr, y_tr = u.X[u.exp_idx], u.exp_confirmado.astype(float)
    pol = LogisticPolicy().fit(X_tr, y_tr)
    Z = (u.X[:500] - pol._mu) / pol._sd
    raw = 1 / (1 + np.exp(-(Z @ pol.w + pol.b)))
    pol.calibrate_isotonic(X_tr, y_tr)
    p = pol.predict_proba(u.X[:500])
    assert np.all((p >= 0) & (p <= 1))
    orden_raw = np.argsort(raw)
    assert np.all(np.diff(p[orden_raw]) >= -1e-9)


def test_coste_sensible_abstencion_y_explicacion(universo):
    u = universo
    modelo = CostSensitivePolicy(base=LogisticPolicy())
    modelo.fit(u.X[u.exp_idx], u.exp_confirmado.astype(float))
    abst = modelo.abstenerse(u.X[:200])
    assert abst.dtype == bool
    exp = modelo.explicar(u.X, 0)
    assert len(exp) == len(synth.FEATURE_NAMES)
    assert abs(exp[0][1]) >= abs(exp[-1][1])
