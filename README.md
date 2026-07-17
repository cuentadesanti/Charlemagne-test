# vivienda-vacia — factibilidad de priorizar inspecciones de vivienda vacía

Infraestructura reproducible para responder a la pregunta decisiva del
proyecto, que no es *"¿puedo predecir viviendas vacías?"* sino:

> **¿Puedo reconstruir una decisión municipal concreta, observar su
> resultado y demostrar que otra política habría utilizado mejor el mismo
> presupuesto de inspección?**

El test correcto, antes de cualquier modelo bayesiano, son tres cosas en
este orden: (1) que existe un universo de decisiones identificable a nivel
**vivienda**, (2) que los indicios administrativos contienen señal
predictiva, y (3) que ordenar mejor las inspecciones produce suficiente
valor operativo para justificar el sistema. Este repositorio implementa la
infraestructura computable para las tres pruebas.

## Qué hay aquí

```
src/vivienda_vacia/     Paquete Python (solo numpy + pyyaml)
  legal.py              Árbol de decisión legal: indicio → accionable (6 etapas)
  synth.py              Generador sintético: universo, señales, expedientes con p_selección
  policies.py           4 políticas (aleatoria, regla municipal, baseline, modelo
                        coste-sensible) + calibración + abstención + explicaciones + IPW
  metrics.py            Accionables/100 inspecciones, P@k, bootstrap por bloques, permutación
  splits.py             Split temporal, agrupado, leave-one-municipality-out, anti-leakage
  power.py              Potencia estadística (¿bastan 500 expedientes / 100 positivos?)
  agreement.py          Kappa de Cohen/Fleiss, sensibilidad a prevalencia
  economics.py          Δbeneficio = ΔTP·V − ΔFP·C − C_sistema; Monte Carlo; break-even
  scorecard.py          Checklist go/no-go computable (verde/ámbar/rojo/desconocido) + HTML
  catalog.py            Catálogo de fuentes, tabla de factibilidad, chequeo de URLs
schemas/                Modelo canónico SQL, diccionario de estados, ficha municipal (JSON Schema)
catalogo/fuentes.yaml   Catálogo de fuentes abiertas con matriz jurídica
scripts/                Descarga INSPIRE de Catastro, chequeo de fuentes, experimento end-to-end
docs/                   Catastro, marco jurídico, privacidad, arquitectura, roadmap,
                        plantillas (entrevista, carta, correo, memorándum, protocolo de visita),
                        tabla de afirmaciones con fuentes
tests/                  44 tests, incluidos los que fallan si una afirmación queda sin cita
```

## Inicio rápido

```bash
pip install -e ".[dev]"
pytest                                   # suite completa
python scripts/ejecutar_experimento.py   # experimento mínimo con datos sintéticos
python scripts/comprobar_fuentes.py      # disponibilidad de las fuentes del catálogo (red)
python scripts/descargar_catastro.py --tema BU --provincia 08 \
    --municipio BARCELONA --resumen      # granularidad real de INSPIRE (red)
```

## El experimento mínimo

`scripts/ejecutar_experimento.py` compara cuatro políticas de selección
bajo presupuesto fijo, con entrenamiento en municipios/periodos distintos
del de evaluación (leave-one-municipality-out + verificación automática de
leakage). Salida con datos sintéticos (semilla 20260717, presupuesto 100):

| Política | Accionables/100 | IC 95% (bootstrap por barrios) |
|---|---|---|
| Selección aleatoria | 1.0 | [0.0, 3.4] |
| Regla municipal simulada | 24.0 | [16.9, 30.9] |
| Baseline padrón + agua | 25.0 | [14.5, 38.8] |
| Modelo coste-sensible | **40.0** | [33.0, 47.3] |

H0 (el modelo no supera la regla municipal): diferencia +16 accionables/100,
p = 0.026 (permutación). **Datos sintéticos: esto valida el pipeline, no la
señal real** — con datos municipales el mismo script produce la evidencia
del memorándum.

## Decisiones de diseño que vienen del marco legal

- **La unidad de análisis es el bien inmueble residencial** (referencia
  catastral de 20 caracteres), no la parcela ni la sección censal
  ([docs/catastro.md](docs/catastro.md)).
- **"Estar vacío" ≠ "ser accionable"**: el árbol legal (`legal.py`) separa
  indicio → potencial → continuada → sin causa → umbral de titular →
  accionable, con parámetros modulables por ordenanza
  ([docs/marco_juridico.md](docs/marco_juridico.md)).
- **Los indicios priorizan; no declaran**: el sistema ordena inspecciones y
  se abstiene bajo incertidumbre; la declaración exige audiencia
  ([docs/privacidad.md](docs/privacidad.md)).
- **Dos tracks desde el día uno**: validación parcelaria con socio
  municipal (A) o benchmark agregado + simulación (B), compartiendo toda
  esta infraestructura ([docs/arquitectura.md](docs/arquitectura.md)).

## Estado y siguientes pasos

Ver [docs/roadmap.md](docs/roadmap.md). Lo implementado aquí es la Fase 0
completa; las fases 1-3 requieren red (ordenanzas, INSPIRE real, registros
autonómicos), entrevistas y un socio municipal. Los criterios de go/no-go
están codificados en `scorecard.py` y el umbral sustantivo (p. ej. +20%
de casos confirmados por 100 inspecciones) se fija **antes** del análisis.

## Licencia

MIT. Los datos generados por `synth.py` son sintéticos; este repositorio no
contiene ni debe contener datos personales.
