"""Políticas de selección de inspecciones con una interfaz común.

Las cuatro políticas del experimento mínimo:
1. `RandomPolicy`      - selección aleatoria
2. `CurrentRulePolicy` - regla municipal actual (simulada)
3. `BaselineRule`      - baseline transparente: sin padrón + consumo bajo
4. `LogisticPolicy`    - modelo probabilístico regularizado y calibrado,
                         envolvible en `CostSensitivePolicy` (costes +
                         abstención)

Interfaz común: `fit(X, y, groups)` opcional y `score(X) -> np.ndarray`.
Un score mayor = mayor prioridad de inspección. `seleccionar` convierte
scores en una decisión bajo presupuesto.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .synth import FEATURE_NAMES, regla_municipal_score


def _idx(name: str) -> int:
    return FEATURE_NAMES.index(name)


class Policy:
    """Interfaz común. Las subclases implementan `score`."""

    name = "base"

    def fit(self, X: np.ndarray, y: np.ndarray, groups: np.ndarray | None = None) -> "Policy":
        return self

    def score(self, X: np.ndarray) -> np.ndarray:  # pragma: no cover - abstracta
        raise NotImplementedError

    def seleccionar(self, X: np.ndarray, presupuesto: int, rng: np.random.Generator | None = None) -> np.ndarray:
        """Índices de las `presupuesto` viviendas priorizadas."""
        s = self.score(X)
        if rng is not None:  # desempate aleatorio reproducible
            s = s + rng.random(len(s)) * 1e-9
        return np.argsort(-s)[:presupuesto]


class RandomPolicy(Policy):
    name = "aleatoria"

    def __init__(self, seed: int = 0):
        self._rng = np.random.default_rng(seed)

    def score(self, X: np.ndarray) -> np.ndarray:
        return self._rng.random(len(X))


class CurrentRulePolicy(Policy):
    """Regla municipal actual: padrón + notificaciones devueltas."""

    name = "regla_municipal"

    def score(self, X: np.ndarray) -> np.ndarray:
        return regla_municipal_score(X)


class BaselineRule(Policy):
    """Baseline transparente: ausencia de empadronamiento + consumo bajo de agua.

    Explicable en una frase a servicios jurídicos; el listón que cualquier
    modelo debe superar con claridad.
    """

    name = "baseline_padron_agua"

    def score(self, X: np.ndarray) -> np.ndarray:
        sin_padron = X[:, _idx("meses_sin_padron")] / 24.0
        agua_bajo = X[:, _idx("agua_meses_bajo")] / 24.0
        return 0.5 * sin_padron + 0.5 * agua_bajo


class LogisticPolicy(Policy):
    """Regresión logística con regularización L2, entrenada por gradiente.

    Implementación en numpy puro para evitar dependencias. Estandariza
    features, admite pesos de muestreo (inverse probability weighting) y
    expone probabilidades calibrables con `calibrate_platt` / `calibrate_isotonic`.
    """

    name = "logistica_l2"

    def __init__(self, l2: float = 1.0, lr: float = 0.1, epochs: int = 400):
        self.l2, self.lr, self.epochs = l2, lr, epochs
        self.w: np.ndarray | None = None
        self.b: float = 0.0
        self._mu: np.ndarray | None = None
        self._sd: np.ndarray | None = None
        self._calibrador = None

    def _std(self, X: np.ndarray) -> np.ndarray:
        return (X - self._mu) / self._sd

    def fit(self, X: np.ndarray, y: np.ndarray, groups: np.ndarray | None = None,
            sample_weight: np.ndarray | None = None) -> "LogisticPolicy":
        self._mu = X.mean(axis=0)
        self._sd = X.std(axis=0) + 1e-9
        Z = self._std(X)
        n, d = Z.shape
        w = np.zeros(d)
        b = 0.0
        sw = np.ones(n) if sample_weight is None else sample_weight / sample_weight.mean()
        for _ in range(self.epochs):
            p = 1 / (1 + np.exp(-(Z @ w + b)))
            g = sw * (p - y)
            gw = Z.T @ g / n + self.l2 * w / n
            gb = g.mean()
            w -= self.lr * gw
            b -= self.lr * gb
        self.w, self.b = w, b
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        p = 1 / (1 + np.exp(-(self._std(X) @ self.w + self.b)))
        if self._calibrador is not None:
            p = self._calibrador(p)
        return p

    def score(self, X: np.ndarray) -> np.ndarray:
        return self.predict_proba(X)

    def calibrate_platt(self, X_val: np.ndarray, y_val: np.ndarray) -> "LogisticPolicy":
        """Platt scaling: logística 1D sobre el logit del score de validación."""
        raw = np.clip(self.predict_proba(X_val), 1e-6, 1 - 1e-6)
        z = np.log(raw / (1 - raw))
        a, b = 1.0, 0.0
        for _ in range(500):
            p = 1 / (1 + np.exp(-(a * z + b)))
            ga = ((p - y_val) * z).mean()
            gb = (p - y_val).mean()
            a -= 0.1 * ga
            b -= 0.1 * gb
        za, zb = a, b
        self._calibrador = lambda q: 1 / (1 + np.exp(-(za * np.log(np.clip(q, 1e-6, 1 - 1e-6) / (1 - np.clip(q, 1e-6, 1 - 1e-6))) + zb)))
        return self

    def calibrate_isotonic(self, X_val: np.ndarray, y_val: np.ndarray) -> "LogisticPolicy":
        """Regresión isotónica (PAVA) sobre el conjunto de validación."""
        raw = self.predict_proba(X_val)
        orden = np.argsort(raw)
        xs, ys = raw[orden], y_val[orden].astype(float)
        # Pool Adjacent Violators
        vals = list(ys)
        wts = [1.0] * len(ys)
        i = 0
        while i < len(vals) - 1:
            if vals[i] > vals[i + 1]:
                nueva = (vals[i] * wts[i] + vals[i + 1] * wts[i + 1]) / (wts[i] + wts[i + 1])
                wts[i] += wts[i + 1]
                vals[i] = nueva
                del vals[i + 1], wts[i + 1]
                i = max(i - 1, 0)
            else:
                i += 1
        # reconstruir la función escalonada
        xs_step, ys_step, pos = [], [], 0
        for v, w_ in zip(vals, wts):
            pos += int(w_)
            xs_step.append(xs[min(pos - 1, len(xs) - 1)])
            ys_step.append(v)
        xs_a, ys_a = np.array(xs_step), np.array(ys_step)
        self._calibrador = lambda q: np.interp(q, xs_a, ys_a)
        return self


@dataclass
class CostSensitivePolicy(Policy):
    """Capa de teoría de decisiones sobre una política probabilística.

    Prioriza por valor esperado (p*V_caso - (1-p)*C_error - C_inspeccion) y
    se abstiene cuando la evidencia es insuficiente: si la probabilidad cae
    en la banda [umbral_abstencion_bajo, umbral_abstencion_alto], el caso se
    marca para revisión humana en lugar de inspección directa.
    """

    base: Policy = field(default_factory=LogisticPolicy)
    valor_caso: float = 3000.0
    coste_error: float = 900.0
    coste_inspeccion: float = 350.0
    umbral_abstencion_bajo: float = 0.35
    umbral_abstencion_alto: float = 0.65
    name: str = "coste_sensible"

    def fit(self, X, y, groups=None):
        self.base.fit(X, y, groups)
        return self

    def score(self, X: np.ndarray) -> np.ndarray:
        p = self.base.score(X)
        return p * self.valor_caso - (1 - p) * self.coste_error - self.coste_inspeccion

    def abstenerse(self, X: np.ndarray) -> np.ndarray:
        """Máscara de casos que deben ir a revisión humana, no a inspección."""
        p = self.base.score(X)
        return (p >= self.umbral_abstencion_bajo) & (p <= self.umbral_abstencion_alto)

    def explicar(self, X: np.ndarray, i: int) -> list[tuple[str, float]]:
        """Contribuciones por feature (w_j * z_ij) para el caso i, ordenadas.

        Solo disponible si la base es LogisticPolicy: la explicación son los
        indicios administrativos revisables que empujan la recomendación.
        """
        if not isinstance(self.base, LogisticPolicy) or self.base.w is None:
            raise ValueError("explicaciones disponibles solo para LogisticPolicy entrenada")
        z = (X[i] - self.base._mu) / self.base._sd
        contrib = self.base.w * z
        orden = np.argsort(-np.abs(contrib))
        return [(FEATURE_NAMES[j], float(contrib[j])) for j in orden]


def pesos_ipw(p_seleccion: np.ndarray, trunc_q: float = 0.5) -> np.ndarray:
    """Pesos de inverse probability weighting truncados y normalizados.

    Los expedientes históricos provienen de la regla municipal, no de un
    muestreo aleatorio: el IPW corrige ese sesgo de selección. Pero los
    pesos crudos (1/p) pueden variar órdenes de magnitud y desestabilizar el
    entrenamiento; se truncan en el cuantil `trunc_q` (compromiso
    sesgo-varianza estándar; documentar la elección en el protocolo).
    """
    w = 1.0 / np.clip(p_seleccion, 1e-9, None)
    w = np.clip(w, None, np.quantile(w, trunc_q))
    return w / w.mean()


def politicas_experimento(seed: int = 0) -> list[Policy]:
    """Las cuatro políticas del experimento mínimo, en orden."""
    return [
        RandomPolicy(seed=seed),
        CurrentRulePolicy(),
        BaselineRule(),
        CostSensitivePolicy(base=LogisticPolicy()),
    ]
