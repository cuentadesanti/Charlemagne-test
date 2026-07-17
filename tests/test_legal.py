from vivienda_vacia.legal import (
    EtapaLegal, ParametrosOrdenanza, SituacionVivienda, evaluar, recargo_aplicable,
)


def _situacion_accionable(**kw) -> SituacionVivienda:
    base = dict(
        indicios_inactividad=True, indicios_multiples=True,
        meses_desocupacion=30, causas_alegadas=(), causa_acreditada=None,
        viviendas_titular=5, audiencia_realizada=True,
    )
    base.update(kw)
    return SituacionVivienda(**base)


def test_sin_indicios_no_avanza():
    assert evaluar(SituacionVivienda()) is EtapaLegal.NINGUNA


def test_un_solo_indicio_se_queda_en_indicio():
    s = SituacionVivienda(indicios_inactividad=True)
    assert evaluar(s) is EtapaLegal.INDICIO


def test_duracion_insuficiente_se_queda_en_potencial():
    s = _situacion_accionable(meses_desocupacion=12)
    assert evaluar(s) is EtapaLegal.POTENCIAL


def test_sin_audiencia_no_pasa_de_continuada():
    s = _situacion_accionable(audiencia_realizada=False)
    assert evaluar(s) is EtapaLegal.CONTINUADA


def test_causa_justificada_bloquea():
    s = _situacion_accionable(causas_alegadas=("obras_o_rehabilitacion",))
    assert evaluar(s) is EtapaLegal.CONTINUADA


def test_segunda_residencia_caduca_pasados_cuatro_anios():
    s = _situacion_accionable(causas_alegadas=("segunda_residencia",), meses_desocupacion=60)
    assert evaluar(s) is EtapaLegal.ACCIONABLE


def test_titular_pequeno_no_accionable():
    s = _situacion_accionable(viviendas_titular=2)
    assert evaluar(s) is EtapaLegal.SIN_CAUSA


def test_accionable_y_recargos():
    s = _situacion_accionable()
    assert evaluar(s) is EtapaLegal.ACCIONABLE
    assert recargo_aplicable(s) == 50.0
    s_larga = _situacion_accionable(meses_desocupacion=40)
    assert recargo_aplicable(s_larga) == 100.0
    s_multi = _situacion_accionable(meses_desocupacion=40,
                                    inmuebles_desocupados_titular_municipio=3)
    assert recargo_aplicable(s_multi) == 150.0


def test_ordenanza_modulable():
    p = ParametrosOrdenanza(viviendas_minimas_titular=2)
    s = _situacion_accionable(viviendas_titular=2)
    assert evaluar(s, p) is EtapaLegal.ACCIONABLE
