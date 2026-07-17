"""Generador de datos sintéticos con el esquema administrativo propuesto.

Genera, con semilla reproducible:
- un universo de viviendas (municipio > barrio > edificio > vivienda) con
  titular seudonimizado y tamaño de cartera,
- un estado latente de ocupación (ocupada / vacía con causa justificada /
  vacía sin causa),
- señales administrativas ruidosas (padrón, agua, contratos, licencias,
  notificaciones devueltas),
- expedientes históricos producidos por una regla municipal simulada, con
  probabilidad de selección registrada (para inverse probability weighting),
  visitas, horas de personal, resultado administrativo y recursos.

El generador sirve para desarrollar y probar todo el pipeline (políticas,
métricas, splits, potencia, scorecard) antes de disponer de datos
administrativos reales. No pretende ser realista a nivel de municipio
concreto: pretende tener la MISMA FORMA que los datos reales.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

# Estados latentes
OCUPADA, VACIA_JUSTIFICADA, VACIA_SIN_CAUSA = 0, 1, 2

FEATURE_NAMES = (
    "meses_sin_padron",        # de los últimos 24 meses, meses sin nadie empadronado
    "agua_media_m3",           # consumo medio mensual de agua
    "agua_meses_bajo",         # meses con consumo < umbral de actividad
    "contrato_luz_activo",     # 0/1
    "cambio_titular_reciente", # 0/1 en los últimos 24 meses
    "licencia_turistica",      # 0/1
    "licencia_obras",          # 0/1 vigente
    "notif_devueltas",         # nº de notificaciones devueltas
    "superficie_m2",
    "antiguedad_anios",
    "viviendas_titular",       # tamaño de cartera del titular seudonimizado
)


@dataclass
class Universo:
    """Universo de viviendas + expedientes históricos, en arrays columnares."""

    municipio: np.ndarray          # int, id de municipio
    barrio: np.ndarray             # int, id global de barrio
    edificio: np.ndarray           # int, id global de edificio
    titular: np.ndarray            # int, id seudónimo de titular
    X: np.ndarray                  # (n, len(FEATURE_NAMES)) features observables
    latente: np.ndarray            # estado latente {0,1,2}
    meses_desocupacion: np.ndarray # meses reales de desocupación (0 si ocupada)
    accionable: np.ndarray         # bool: legalmente susceptible de recargo
    # Expedientes históricos (índices sobre el universo)
    exp_idx: np.ndarray = field(default=None)          # vivienda inspeccionada
    exp_anio: np.ndarray = field(default=None)         # año de apertura
    exp_p_seleccion: np.ndarray = field(default=None)  # P(selección) bajo la regla municipal
    exp_confirmado: np.ndarray = field(default=None)   # resultado observado (con ruido de inspección)
    exp_visitas: np.ndarray = field(default=None)
    exp_horas: np.ndarray = field(default=None)
    exp_estado: np.ndarray = field(default=None)       # código de estado administrativo
    exp_inspector: np.ndarray = field(default=None)

    @property
    def n(self) -> int:
        return len(self.latente)

    def feature(self, name: str) -> np.ndarray:
        return self.X[:, FEATURE_NAMES.index(name)]


# Estados administrativos (ver schemas/expediente_estados.yaml)
ESTADOS = (
    "confirmado",
    "descartado",
    "dudoso",
    "causa_justificada",
    "no_accionable_titularidad",
    "no_resuelto",
    "anulado",
    "recurrido_confirmado",
)


def _carteras_titulares(rng: np.random.Generator, n_viviendas: int) -> np.ndarray:
    """Asigna cada vivienda a un titular con cartera de tamaño ~ power-law."""
    titulares: list[int] = []
    tid = 0
    while len(titulares) < n_viviendas:
        # 82% titulares de 1 vivienda, resto cartera Zipf truncada
        k = 1 if rng.random() < 0.82 else int(min(rng.zipf(1.6) + 1, 60))
        titulares.extend([tid] * k)
        tid += 1
    arr = np.array(titulares[:n_viviendas])
    return rng.permutation(arr)


def generar_universo(
    n_municipios: int = 3,
    viviendas_por_municipio: int = 4000,
    anios_expedientes: tuple[int, ...] = (2022, 2023, 2024),
    expedientes_por_anio: int = 120,
    prevalencia_objetivo: float = 0.045,
    ruido_inspector: float = 0.08,
    n_inspectores: int = 6,
    seed: int = 20260717,
) -> Universo:
    """Genera el universo completo y sus expedientes históricos."""
    rng = np.random.default_rng(seed)
    n = n_municipios * viviendas_por_municipio

    municipio = np.repeat(np.arange(n_municipios), viviendas_por_municipio)
    barrios_por_muni = 12
    barrio_local = rng.integers(0, barrios_por_muni, n)
    barrio = municipio * barrios_por_muni + barrio_local
    # ~15 viviendas por edificio de media
    edificio = barrio * 1000 + rng.integers(0, viviendas_por_municipio // (barrios_por_muni * 15) + 1, n)
    titular = _carteras_titulares(rng, n)
    _, cartera = np.unique(titular, return_counts=True)
    viviendas_titular = cartera[titular]

    superficie = np.clip(rng.normal(85, 30, n), 25, 400)
    antiguedad = np.clip(rng.gamma(3.0, 15.0, n), 0, 130)

    # --- Estado latente ---------------------------------------------------
    # Riesgo de vacancia: efecto barrio + antigüedad + cartera del titular.
    efecto_barrio = rng.normal(0, 0.55, n_municipios * barrios_por_muni)
    efecto_muni = rng.normal(0, 0.25, n_municipios)
    logit = (
        -3.6
        + efecto_barrio[barrio]
        + efecto_muni[municipio]
        + 0.010 * (antiguedad - 40)
        + 0.28 * np.log(viviendas_titular)
    )
    p_vacia = 1 / (1 + np.exp(-logit))
    p_vacia *= prevalencia_objetivo * 2.2 / p_vacia.mean()  # calibra prevalencia total de vacancia
    vacia = rng.random(n) < np.clip(p_vacia, 0, 0.9)
    # De las vacías, ~45% tienen causa justificada (obras, segunda residencia, litigio…)
    justificada = vacia & (rng.random(n) < 0.45)
    latente = np.where(vacia & ~justificada, VACIA_SIN_CAUSA, np.where(vacia, VACIA_JUSTIFICADA, OCUPADA))

    meses_desoc = np.zeros(n)
    meses_desoc[vacia] = rng.gamma(2.2, 16.0, vacia.sum())  # media ~35 meses

    # --- Señales observables ----------------------------------------------
    inactiva = vacia  # ambas clases de vacía reducen actividad observable
    meses_sin_padron = np.where(
        inactiva, rng.binomial(24, 0.86, n), rng.binomial(24, 0.07, n)
    ).astype(float)
    agua_media = np.where(inactiva, rng.gamma(1.2, 0.5, n), rng.gamma(6.0, 1.5, n))
    agua_meses_bajo = np.where(inactiva, rng.binomial(24, 0.88, n), rng.binomial(24, 0.10, n)).astype(float)
    contrato_luz = np.where(inactiva, rng.random(n) < 0.45, rng.random(n) < 0.985).astype(float)
    cambio_titular = (rng.random(n) < np.where(inactiva, 0.10, 0.05)).astype(float)
    lic_turistica = (rng.random(n) < np.where(latente == VACIA_JUSTIFICADA, 0.08, 0.015)).astype(float)
    lic_obras = (rng.random(n) < np.where(latente == VACIA_JUSTIFICADA, 0.22, 0.02)).astype(float)
    notif_devueltas = np.where(inactiva, rng.poisson(1.6, n), rng.poisson(0.08, n)).astype(float)

    X = np.column_stack([
        meses_sin_padron, agua_media, agua_meses_bajo, contrato_luz,
        cambio_titular, lic_turistica, lic_obras, notif_devueltas,
        superficie, antiguedad, viviendas_titular.astype(float),
    ])

    accionable = (
        (latente == VACIA_SIN_CAUSA)
        & (meses_desoc >= 24)
        & (viviendas_titular >= 4)
    )

    u = Universo(
        municipio=municipio, barrio=barrio, edificio=edificio, titular=titular,
        X=X, latente=latente, meses_desocupacion=meses_desoc, accionable=accionable,
    )
    _generar_expedientes(u, rng, anios_expedientes, expedientes_por_anio,
                         ruido_inspector, n_inspectores)
    return u


def regla_municipal_score(X: np.ndarray) -> np.ndarray:
    """Regla municipal simulada: sin padrón + denuncias/notificaciones + azar burocrático.

    Deliberadamente ignora consumo de agua y titularidad: deja señal
    incremental que una política mejor puede explotar.
    """
    idx = {f: i for i, f in enumerate(FEATURE_NAMES)}
    return 0.6 * (X[:, idx["meses_sin_padron"]] / 24.0) + 0.4 * np.minimum(
        X[:, idx["notif_devueltas"]] / 3.0, 1.0
    )


def _generar_expedientes(
    u: Universo,
    rng: np.random.Generator,
    anios: tuple[int, ...],
    por_anio: int,
    ruido_inspector: float,
    n_inspectores: int,
) -> None:
    """Simula la selección municipal histórica y el resultado de cada expediente."""
    score = regla_municipal_score(u.X) + rng.normal(0, 0.15, u.n)
    # Probabilidad de selección proporcional al score (softmax templado), sin reemplazo por año
    idx_all, anio_all, psel_all = [], [], []
    disponibles = np.ones(u.n, dtype=bool)
    for anio in anios:
        s = np.where(disponibles, score, -np.inf)
        p = np.exp(4.0 * (s - np.nanmax(s[np.isfinite(s)])))
        p[~disponibles] = 0.0
        p = p / p.sum()
        elegidos = rng.choice(u.n, size=por_anio, replace=False, p=p)
        disponibles[elegidos] = False
        idx_all.append(elegidos)
        anio_all.append(np.full(por_anio, anio))
        psel_all.append(p[elegidos] * por_anio)  # aprox. prob. de inclusión

    idx = np.concatenate(idx_all)
    m = len(idx)
    inspector = rng.integers(0, n_inspectores, m)
    sesgo_inspector = rng.normal(0, ruido_inspector, n_inspectores)

    verdad = u.accionable[idx]
    p_confirmar = np.where(verdad, 0.88, 0.06) + sesgo_inspector[inspector]
    confirmado = rng.random(m) < np.clip(p_confirmar, 0.01, 0.99)

    estado = np.empty(m, dtype=object)
    for i in range(m):
        v = idx[i]
        if confirmado[i]:
            estado[i] = "recurrido_confirmado" if rng.random() < 0.12 else "confirmado"
        elif u.latente[v] == VACIA_JUSTIFICADA:
            estado[i] = "causa_justificada"
        elif u.latente[v] == VACIA_SIN_CAUSA and not u.accionable[v]:
            estado[i] = "no_accionable_titularidad"
        elif rng.random() < 0.10:
            estado[i] = "dudoso" if rng.random() < 0.6 else "no_resuelto"
        else:
            estado[i] = "descartado"

    dudoso = (estado == "dudoso") | (estado == "no_resuelto")
    visitas = np.where(dudoso, rng.integers(3, 6, m), rng.integers(1, 4, m))
    horas = visitas * rng.gamma(2.0, 2.0, m) + np.where(confirmado, 8.0, 2.0)

    u.exp_idx = idx
    u.exp_anio = np.concatenate(anio_all)
    u.exp_p_seleccion = np.concatenate(psel_all)
    u.exp_confirmado = confirmado
    u.exp_visitas = visitas.astype(float)
    u.exp_horas = horas
    u.exp_estado = estado
    u.exp_inspector = inspector
