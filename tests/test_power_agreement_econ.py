import numpy as np

from vivienda_vacia import agreement, economics, power, scorecard


def test_potencia_crece_con_n():
    p_chico = power.potencia(100, 0.2, 0.2, n_sim=800, seed=1)
    p_grande = power.potencia(1000, 0.2, 0.2, n_sim=800, seed=1)
    assert p_grande > p_chico


def test_dependencia_reduce_potencia():
    sin = power.potencia(500, 0.2, 0.2, icc=0.0, n_sim=800, seed=2)
    con = power.potencia(500, 0.2, 0.2, icc=0.15, n_sim=800, seed=2)
    assert con < sin


def test_tabla_escenarios_estructura():
    filas = power.tabla_escenarios(ns=(250,), tasas=(0.2,), mejoras=(0.2,),
                                   iccs=(0.0,), n_sim=200)
    assert len(filas) == 1 and 0 <= filas[0]["potencia"] <= 1


def test_cohen_kappa_extremos():
    a = np.array([0, 1, 0, 1, 1, 0])
    assert agreement.cohen_kappa(a, a) == 1.0
    assert agreement.cohen_kappa(a, 1 - a) < 0


def test_kappa_ponderado_ordinal():
    a = np.array([0, 1, 2, 2, 1, 0, 2])
    b = np.array([0, 2, 2, 1, 1, 0, 2])
    assert agreement.cohen_kappa(a, b, weights="quadratic") >= agreement.cohen_kappa(a, b)


def test_fleiss_kappa_acuerdo_total():
    conteos = np.array([[3, 0], [0, 3], [3, 0]])
    assert agreement.fleiss_kappa(conteos) == 1.0


def test_sensibilidad_prevalencia_paradoja():
    filas = agreement.sensibilidad_prevalencia(prevalencias=(0.02, 0.5), n=5000)
    assert filas[0]["kappa_esperado"] < filas[1]["kappa_esperado"]


def test_reporte_desacuerdo():
    a = np.array(["ocupada", "vacia", "vacia", "dudosa"])
    b = np.array(["ocupada", "vacia", "ocupada", "dudosa"])
    r = agreement.reporte_desacuerdo(a, b)
    assert r["acuerdo_bruto"] == 0.75
    assert "vacia vs ocupada" in r["pares_mas_frecuentes"]


def test_economia_escenarios_y_breakeven():
    esc = economics.escenarios_estandar()
    assert {e["nombre"] for e in esc} == {"conservador", "central", "optimista"}
    be = economics.break_even_coste_sistema()
    assert be == 300 * 0.20 * 0.20 * 3000


def test_monte_carlo_rangos():
    mc = economics.monte_carlo(n_sim=2000, seed=3)
    assert 0 <= mc["p_rentable"] <= 1
    assert mc["quantiles"]["q05"] <= mc["quantiles"]["q95"]


def test_scorecard_estados_y_veredictos():
    datos_go = dict(acceso_expedientes=True, tasa_linkage=0.9,
                    cobertura_indicadores=0.8, n_expedientes=600, n_positivos=120,
                    baseline_supera_aleatoria=True, tolerancia_fp_definida=True,
                    ranking_accionable=True)
    r = scorecard.evaluar_scorecard(datos_go)
    assert r["veredicto"].startswith("GO:")
    r2 = scorecard.evaluar_scorecard({**datos_go, "tasa_linkage": 0.4})
    assert "NO-GO" in r2["veredicto"]
    r3 = scorecard.evaluar_scorecard({})
    assert "INSUFICIENTE" in r3["veredicto"]
    html = scorecard.render_html(r)
    assert "VERDE" in html and "<table>" in html
