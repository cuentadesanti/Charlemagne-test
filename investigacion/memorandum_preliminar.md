# Memorándum de resultados preliminares

**Priorización de inspecciones de vivienda vacía en municipios españoles**
· 2026-07-17 · Todo lo afirmado aquí es reproducible desde este
repositorio (scripts citados en cada sección; afirmaciones con fuente en
`docs/afirmaciones.csv`).

## 1. Qué se ha comprobado empíricamente

### El denominador es sólido; la unidad de decisión no es pública

Descargamos y procesamos los datos INSPIRE de Catastro de cinco municipios
diversos y los contrastamos con el Censo 2021 del INE (consumo eléctrico):

- La coincidencia del parque municipal entre ambas fuentes independientes
  supera el **98%** (Terrassa 98,1%, Getafe 98,8%, Gandia 99,3%).
- Pero INSPIRE publica las viviendas solo como recuento por edificio
  (`numberOfDwellings`): **no existe en los datos abiertos masivos una
  enumeración de unidades residenciales accionables**. Europa tiene
  denominadores sólidos y una infraestructura fragmentada para
  convertirlos en decisiones.

> Preliminary feasibility work across four municipalities shows that open
> INSPIRE cadastral data accurately reproduce more than 98% of the
> municipal housing stock, but identify dwellings only as building-level
> counts rather than actionable residential units.

### Existe una espina dorsal pública a nivel vivienda (Cataluña)

Las cédulas de habitabilitat (dataset abierto, 3,55M filas) resultan ser
un registro a nivel vivienda con referencia catastral. Auditamos su
cardinalidad y su linkage en tres municipios (`scripts/auditoria_cedulas.py`):

| | Terrassa | Mataró | Lleida (control) |
|---|---|---|---|
| Viviendas identificadas individualmente | 61.242 (61% del parque) | 33.182 (63%) | 34.880 (52%) |
| Cédulas por vivienda (histórico) | x1,47 | x1,46 | x1,46 |
| Match exacto parcela→edificio INSPIRE | 97,1% | 96,1% | 95,2% |
| Parque alcanzado a nivel de edificio | 89,6% | 92,3% | 91,5% |

Las filas no son viviendas (factor estable ~1,46 de cédulas históricas por
unidad); con la regla "cédula más reciente por referencia" el grafo
`vivienda → referencia catastral → edificio → geometría → contexto censal`
se construye íntegramente con datos públicos. El municipio control (Lleida)
muestra peor enumeración y el triple de edificios grandes infracubiertos:
la calidad de esta infraestructura es medible y heterogénea.

> In Catalonia, an open register of 3.55 million habitability certificates
> provides a previously underused dwelling-level administrative spine; in
> Terrassa, 92.3% of records contain a valid cadastral reference.

### El hueco recurrente es operativo, no normativo

Analizamos 16 regímenes municipales (fuentes primarias para Mataró,
Sabadell, Terrassa, Vitoria y Donostia; `investigacion/ordenanzas_municipios.md`):

- **Vitoria-Gasteiz** (régimen foral): regla ejecutable de oficio → 4.120
  viviendas recargadas provisionalmente en 2026 (~556.000 €). Demuestra
  que con definición operativa y universo administrativo el recargo escala
  — pero grava una población distinta (no-residencia habitual), por lo que
  no valida la intervención estatal del art. 72.4.
- **Santiago de Compostela**: ordenanza en vigor y cero aplicación — falta
  el procedimiento de declaración. Capacidad normativa sin capacidad
  operativa.
- **Terrassa y Mataró**: procedimiento de declaración reglado + empresa
  municipal + la mejor infraestructura de linkage medida → mejores
  candidatos para probar la arquitectura estatal ordinaria.

> A review of sixteen municipal regimes reveals a recurring implementation
> gap: municipalities may possess the legal authority to surcharge
> long-term vacancy while lacking an operational process for identifying
> and verifying candidate properties.

## 2. Qué NO afirmamos

- El IHB catalán (serie 2018-2024 descargada) cubre solo personas
  jurídicas y su ruptura 2023→2024 es un cambio de régimen: lo usamos como
  *aggregate external consistency benchmark*, nunca como ground truth
  parcelario ni validación del ranking individual.
- Ninguna fuente abierta permite etiquetar viviendas concretas como
  desocupadas: la simulación de valor de información
  (`scripts/valor_informacion.py`) muestra que los datos abiertos solos no
  ordenan (≈3 accionables/100, indistinguible del azar), y que la señal
  llega con padrón (+16), suministros (+11) y expedientes entrenables (+9),
  hasta ~40/100 en el escenario sintético completo.

## 3. La promesa empírica, reformulada

> The project will first construct and audit a reproducible,
> dwelling-linked residential data spine using open cadastral,
> habitability and census records. It will then test whether adding secure
> municipal administrative evidence improves inspection prioritization
> under a fixed budget. Where historical inspection outcomes are
> available, the evaluation will compare confirmed actionable cases per
> inspection against current rule-based selection. Where they are not, the
> open-data infrastructure will support aggregate benchmarking and
> decision simulations without claiming dwelling-level ground truth.

## 4. Estado de viabilidad y único riesgo central

- **Track B (datos abiertos): GO.** Universo aproximado a nivel vivienda
  en Cataluña, linkage vivienda-edificio-territorio medido, catálogo
  reproducible, comparación institucional y simulador operativos.
- **Track A (validación operativa): GO condicional.** El riesgo ya no es
  técnico: es el acceso a padrón del IBI, universo histórico de elegibles
  y expedientes con resultado (los `?` del funnel,
  `investigacion/funnel_institucional.md`).

Siguiente acción: paquete de contacto a Terrassa y Mataró
(`investigacion/paquete_contacto.md`) con seis preguntas concretas y la
petición de una extracción seudonimizada previo informe del DPD. Criterios
de go/no-go y umbrales ya codificados (`src/vivienda_vacia/scorecard.py`);
mínimo efecto de interés a fijar con el municipio antes del análisis.
