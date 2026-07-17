"""Árbol de decisión legal para el recargo del IBI a viviendas desocupadas.

Separa las seis etapas que el documento de factibilidad exige distinguir:

1. INDICIO          - vivienda con indicios de inactividad
2. POTENCIAL        - vivienda potencialmente desocupada
3. CONTINUADA       - desocupación continuada (>= duración mínima legal)
4. SIN_CAUSA        - sin causa justificada alegada o acreditada
5. TITULAR_UMBRAL   - el titular cumple el umbral legal de nº de viviendas
6. ACCIONABLE       - finalmente susceptible de recargo

Marco de referencia (parametrizable por ordenanza municipal):
- Art. 72.4 TRLRHL en la redacción dada por la Ley 12/2023, de 24 de mayo,
  por el derecho a la vivienda: recargo de hasta el 50% (hasta el 100% si la
  desocupación supera 3 años; +50 puntos adicionales para titulares de 2 o
  más inmuebles desocupados en el mismo término municipal).
- Desocupación continuada: más de 2 años, titular de 4 o más viviendas de
  uso residencial (salvo que la ordenanza o normativa autonómica module).
- Causas justificadas (lista de la Ley 12/2023, no exhaustiva): traslado
  temporal por razones laborales o de formación, cambio de domicilio por
  dependencia, salud o emergencia social, segunda residencia (máx. 4 años de
  desocupación), obras o rehabilitación, litigio o proceso pendiente que
  impida el uso, vivienda en oferta de venta o alquiler a precio de mercado.

Nada de este módulo constituye interpretación jurídica vinculante; es un
modelo computable para separar "estar vacío" de "ser accionable".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum


class EtapaLegal(IntEnum):
    """Etapa máxima alcanzada por una vivienda en el árbol legal."""

    NINGUNA = 0
    INDICIO = 1
    POTENCIAL = 2
    CONTINUADA = 3
    SIN_CAUSA = 4
    TITULAR_UMBRAL = 5
    ACCIONABLE = 6


CAUSAS_JUSTIFICADAS = (
    "traslado_laboral_o_formacion",
    "dependencia_salud_o_social",
    "segunda_residencia",
    "obras_o_rehabilitacion",
    "litigio_o_proceso_pendiente",
    "oferta_venta_o_alquiler_mercado",
)


@dataclass
class ParametrosOrdenanza:
    """Parámetros que cada ordenanza municipal puede modular."""

    meses_minimos_desocupacion: int = 24
    viviendas_minimas_titular: int = 4
    max_anios_segunda_residencia: int = 4
    recargo_base_pct: float = 50.0
    recargo_tres_anios_pct: float = 100.0
    puntos_extra_multipropietario_municipal: float = 50.0


@dataclass
class SituacionVivienda:
    """Hechos relevantes de una vivienda para el árbol legal.

    Los booleanos representan hechos acreditados en el expediente, no
    predicciones del modelo. `None` significa desconocido.
    """

    indicios_inactividad: bool = False        # p.ej. sin padrón + consumo bajo
    indicios_multiples: bool = False          # dos o más indicios independientes
    meses_desocupacion: int | None = None     # acreditados, no estimados
    causas_alegadas: tuple[str, ...] = field(default_factory=tuple)
    causa_acreditada: bool | None = None      # tras audiencia al titular
    viviendas_titular: int | None = None      # nº de viviendas residenciales
    inmuebles_desocupados_titular_municipio: int = 0
    audiencia_realizada: bool = False
    uso_residencial: bool = True


def evaluar(s: SituacionVivienda, p: ParametrosOrdenanza | None = None) -> EtapaLegal:
    """Devuelve la etapa máxima del árbol legal que la vivienda alcanza."""
    p = p or ParametrosOrdenanza()

    if not s.uso_residencial or not s.indicios_inactividad:
        return EtapaLegal.NINGUNA
    etapa = EtapaLegal.INDICIO

    if not s.indicios_multiples:
        return etapa
    etapa = EtapaLegal.POTENCIAL

    if s.meses_desocupacion is None or s.meses_desocupacion < p.meses_minimos_desocupacion:
        return etapa
    etapa = EtapaLegal.CONTINUADA

    # La declaración exige audiencia; sin ella no se puede descartar causa.
    if not s.audiencia_realizada:
        return etapa
    if s.causas_alegadas and s.causa_acreditada is not False:
        # Causa alegada y no desvirtuada -> no avanza.
        # Excepción: segunda residencia deja de justificar pasado el máximo legal.
        solo_segunda = set(s.causas_alegadas) == {"segunda_residencia"}
        supera_max = (
            s.meses_desocupacion is not None
            and s.meses_desocupacion > p.max_anios_segunda_residencia * 12
        )
        if not (solo_segunda and supera_max):
            return etapa
    etapa = EtapaLegal.SIN_CAUSA

    if s.viviendas_titular is None or s.viviendas_titular < p.viviendas_minimas_titular:
        return etapa
    etapa = EtapaLegal.TITULAR_UMBRAL

    return EtapaLegal.ACCIONABLE


def recargo_aplicable(s: SituacionVivienda, p: ParametrosOrdenanza | None = None) -> float:
    """Recargo (%) sobre la cuota líquida del IBI si la vivienda es accionable, 0 en otro caso."""
    p = p or ParametrosOrdenanza()
    if evaluar(s, p) is not EtapaLegal.ACCIONABLE:
        return 0.0
    pct = p.recargo_base_pct
    if s.meses_desocupacion is not None and s.meses_desocupacion > 36:
        pct = p.recargo_tres_anios_pct
    if s.inmuebles_desocupados_titular_municipio >= 2:
        pct += p.puntos_extra_multipropietario_municipal
    return pct
