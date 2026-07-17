#!/usr/bin/env python3
"""Experimento mínimo end-to-end sobre datos sintéticos.

Compara las cuatro políticas de selección bajo presupuesto fijo:
1. selección aleatoria
2. regla municipal actual (simulada)
3. baseline transparente (sin padrón + consumo bajo)
4. modelo probabilístico sensible a costes (logística L2 calibrada)

Diseño de evaluación:
- entrena con expedientes de años anteriores (temporal split),
- evalúa sobre el universo de un municipio NUNCA visto en entrenamiento
  (leave-one-municipality-out), con verificación automática de leakage,
- métrica primaria: casos legalmente accionables por cada 100 inspecciones,
  con IC bootstrap por bloques (barrios) y test de permutación frente a la
  regla municipal,
- hipótesis nula preregistrable: bajo presupuesto fijo, la política
  probabilística no identifica más viviendas accionables que la regla
  municipal actual.

Salida: reports/experimento.md, reports/experimento.json,
reports/scorecard_sintetico.html

Uso:
    python scripts/ejecutar_experimento.py [--presupuesto 100] [--seed 20260717]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from vivienda_vacia import economics, metrics, power, scorecard, splits, synth  # noqa: E402
from vivienda_vacia.policies import (  # noqa: E402
    BaselineRule, CostSensitivePolicy, CurrentRulePolicy, LogisticPolicy,
    RandomPolicy, pesos_ipw,
)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--presupuesto", type=int, default=100)
    p.add_argument("--seed", type=int, default=20260717)
    p.add_argument("--reports", type=Path, default=Path("reports"))
    a = p.parse_args(argv)
    a.reports.mkdir(exist_ok=True)

    # --- datos sintéticos ---------------------------------------------------
    u = synth.generar_universo(seed=a.seed)
    print(f"universo: {u.n} viviendas | prevalencia accionable: {u.accionable.mean():.3f} | "
          f"expedientes históricos: {len(u.exp_idx)} "
          f"(positivos: {int(u.exp_confirmado.sum())})")

    # --- split: entrenar con expedientes de municipios 0-1, evaluar municipio 2
    muni_eval = int(u.municipio.max())
    exp_muni = u.municipio[u.exp_idx]
    train_exp = np.where(exp_muni != muni_eval)[0]
    X_train = u.X[u.exp_idx[train_exp]]
    y_train = u.exp_confirmado[train_exp].astype(float)
    ipw = pesos_ipw(u.exp_p_seleccion[train_exp])

    eval_mask = u.municipio == muni_eval
    eval_idx = np.where(eval_mask)[0]
    splits.verificar_sin_leakage(u.exp_idx[train_exp], eval_idx, groups=u.municipio)

    X_eval = u.X[eval_idx]
    y_eval = u.accionable[eval_idx]
    bloques_eval = u.barrio[eval_idx]
    rng = np.random.default_rng(a.seed)

    # --- políticas ------------------------------------------------------------
    logistica = LogisticPolicy()
    logistica.fit(X_train, y_train, sample_weight=ipw)
    # calibración isotónica con un pliegue interno del propio entrenamiento
    n_cal = max(len(y_train) // 4, 20)
    logistica.calibrate_isotonic(X_train[-n_cal:], y_train[-n_cal:])
    modelo = CostSensitivePolicy(base=logistica)

    politicas = [RandomPolicy(seed=a.seed), CurrentRulePolicy(), BaselineRule(), modelo]

    resultados = {}
    selecciones = {}
    for pol in politicas:
        sel = pol.seleccionar(X_eval, a.presupuesto, rng=rng)
        selecciones[pol.name] = sel
        p_prob = logistica.predict_proba(X_eval) if pol is modelo else None
        resultados[pol.name] = metrics.evaluar_politica(
            y_eval.astype(float), pol.score(X_eval), bloques_eval,
            a.presupuesto, p_prob=p_prob,
        )
        r = resultados[pol.name]
        print(f"{pol.name:24s} accionables/100 = {r['accionables_por_100']:5.1f} "
              f"[{r['ic']['ic_bajo']:.1f}, {r['ic']['ic_alto']:.1f}]  "
              f"P@25 = {r['precision_at_25']:.2f}")

    # --- test de la hipótesis nula: modelo vs regla municipal ------------------
    contraste = metrics.test_permutacion(
        y_eval[selecciones[modelo.name]].astype(float),
        y_eval[selecciones["regla_municipal"]].astype(float),
        seed=a.seed,
    )
    print(f"\nH0 (modelo == regla municipal): diferencia = {contraste['diferencia']:.1f} "
          f"accionables/100, p = {contraste['p_valor']:.4f}")

    abstenciones = modelo.abstenerse(X_eval[selecciones[modelo.name]])
    explicacion = modelo.explicar(X_eval, int(selecciones[modelo.name][0]))[:4]

    # --- potencia y economía ----------------------------------------------------
    tasa_base = resultados["regla_municipal"]["accionables_por_100"] / 100 or 0.1
    pot = power.potencia(n_expedientes=500, tasa_base=max(tasa_base, 0.05),
                         mejora_relativa=0.20, icc=0.05, n_sim=1000, seed=a.seed)
    eco = economics.escenarios_estandar()
    mc = economics.monte_carlo(seed=a.seed)

    # --- scorecard con los resultados sintéticos ---------------------------------
    datos_scorecard = {
        "acceso_expedientes": True,  # sintético: simula el escenario con acceso
        "tasa_linkage": 1.0,
        "cobertura_indicadores": 1.0,
        "n_expedientes": int(len(u.exp_idx)),
        "n_positivos": int(u.exp_confirmado.sum()),
        "baseline_supera_aleatoria": resultados["baseline_padron_agua"]["accionables_por_100"]
        > resultados["aleatoria"]["ic"]["ic_alto"],
        "tolerancia_fp_definida": None,
        "ranking_accionable": None,
    }
    sc = scorecard.evaluar_scorecard(datos_scorecard)
    (a.reports / "scorecard_sintetico.html").write_text(
        scorecard.render_html(sc, "Scorecard (datos sintéticos, escenario con acceso)"))

    # --- reporte -----------------------------------------------------------------
    salida = {
        "config": {"presupuesto": a.presupuesto, "seed": a.seed,
                   "municipio_evaluacion": muni_eval},
        "universo": {"n": int(u.n), "prevalencia_accionable": float(u.accionable.mean()),
                     "expedientes": int(len(u.exp_idx))},
        "politicas": resultados,
        "contraste_h0": contraste,
        "tasa_abstencion_modelo": float(abstenciones.mean()),
        "explicacion_caso_top": explicacion,
        "potencia_500exp_mejora20pct_icc005": pot,
        "economia_escenarios": eco,
        "economia_monte_carlo": mc,
        "scorecard": sc,
    }
    (a.reports / "experimento.json").write_text(
        json.dumps(salida, indent=2, ensure_ascii=False, default=str))
    (a.reports / "experimento.md").write_text(_markdown(salida))
    print(f"\nreportes escritos en {a.reports}/")
    return 0


def _markdown(s: dict) -> str:
    filas = "\n".join(
        f"| {n} | {r['accionables_por_100']:.1f} | [{r['ic']['ic_bajo']:.1f}, "
        f"{r['ic']['ic_alto']:.1f}] | {r['precision_at_25']:.2f} | "
        f"{r['recall_presupuesto']:.2f} | {r['tasa_falsos_positivos']:.2f} |"
        for n, r in s["politicas"].items()
    )
    eco = "\n".join(
        f"| {e['nombre']} | {e['delta_tp']} | {e['delta_beneficio']:,.0f} € | "
        f"{'sí' if e['rentable'] else 'no'} |"
        for e in s["economia_escenarios"]
    )
    return f"""# Experimento mínimo (datos sintéticos)

Universo: {s['universo']['n']} viviendas, prevalencia accionable
{s['universo']['prevalencia_accionable']:.1%}, {s['universo']['expedientes']} expedientes
históricos. Evaluación leave-one-municipality-out (municipio
{s['config']['municipio_evaluacion']}), presupuesto {s['config']['presupuesto']}
inspecciones, semilla {s['config']['seed']}.

## Métrica primaria: accionables por 100 inspecciones

| Política | Accionables/100 | IC 95% (bootstrap por barrios) | P@25 | Recall | Tasa FP |
|---|---|---|---|---|---|
{filas}

## Hipótesis nula

H0: bajo presupuesto fijo, la política probabilística no identifica más
viviendas accionables que la regla municipal actual.

Diferencia observada: **{s['contraste_h0']['diferencia']:.1f} accionables/100**,
p-valor (permutación) = **{s['contraste_h0']['p_valor']:.4f}**.

Tasa de abstención del modelo (casos a revisión humana):
{s['tasa_abstencion_modelo']:.1%}.

Explicación del caso mejor puntuado (contribuciones por indicio):
{chr(10).join(f"- {f}: {v:+.2f}" for f, v in s['explicacion_caso_top'])}

## Potencia

Con 500 expedientes, tasa base igual a la de la regla municipal, mejora
relativa del 20% e ICC 0.05: potencia ≈ **{s['potencia_500exp_mejora20pct_icc005']:.2f}**.

## Economía (Δbeneficio = ΔTP·V − ΔFP·C − C_sistema)

| Escenario | ΔTP/año | Δbeneficio | Rentable |
|---|---|---|---|
{eco}

Monte Carlo ({s['economia_monte_carlo']['n_sim']} sim.): P(rentable) =
{s['economia_monte_carlo']['p_rentable']:.2f}, mediana =
{s['economia_monte_carlo']['beneficio_mediano']:,.0f} €.

## Scorecard

Veredicto: **{s['scorecard']['veredicto']}**

> Datos sintéticos: este reporte valida el *pipeline*, no la señal real.
> Con datos municipales reales, el mismo script produce la evidencia del
> memorándum de factibilidad.
"""


if __name__ == "__main__":
    sys.exit(main())
