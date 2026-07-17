# Censo 2021 INE: viviendas según consumo eléctrico — descarga y validación cruzada

**Fecha:** 2026-07-17 · **Fuente:** tabla tpx 59531 del Censo de Población
y Viviendas 2021 (CSV oficial, 58.627 filas), descargada con
`curl https://www.ine.es/jaxi/files/tpx/es/csv_bdsc/59531.csv`.
Procesado municipal en
`investigacion/ine_censo2021_intensidad_uso_municipios.csv`
(3.185 municipios >1.000 hab.; los menores se agregan a nivel provincial).
Tablas complementarias verificadas: 59530 (tamaño hogar × superficie,
municipios >50k) y 59532 (percentiles de consumo por distrito).

## Qué contiene

Por municipio: viviendas totales, **viviendas vacías** (sin contrato
eléctrico o consumo anual inferior al equivalente de 15 días de ocupación),
**uso esporádico** (proxy de segunda residencia), distribución completa por
tramos de kWh y mediana de consumo. Total nacional: 26.623.708 viviendas,
3.828.307 vacías (14,4%).

## Validación cruzada INE ↔ Catastro INSPIRE (medida hoy)

| Municipio | Viviendas INE (censo) | Viviendas INSPIRE (numberOfDwellings) | Concordancia |
|---|---|---|---|
| Terrassa | 101.134 | 99.189 | 98,1% |
| Getafe | 79.835 | 80.780 | 98,8% |
| Gandia | 54.541 | 54.153 | 99,3% |

Dos fuentes independientes (contadores eléctricos vs. catastro) coinciden
en el denominador municipal con error <2%: el **denominador del universo es
sólido** incluso sin datos municipales. Aviso de linkage detectado: el
código de municipio de Catastro no siempre coincide con el código INE
(Gandia: 46133 catastral vs. 46131 INE) — la correspondencia
catastro↔INE debe tabularse, no asumirse.

## Perfiles municipales (los tres de la muestra)

| Municipio | % vacías | Uso esporádico | Mediana kWh | Lectura |
|---|---|---|---|---|
| Terrassa | 9,5% | 5.265 (5,2%) | 2.250 | bolsa urbana real de vacancia |
| Getafe | 3,6% | 2.294 (2,9%) | 2.523 | mercado tensionado, poca vacancia |
| Gandia | 17,5% | 12.084 (22,2%) | 1.419 | costa: vacía + esporádica dominan; la segunda residencia es causa justificada |

La comparación Getafe/Gandia ilustra por qué el % de vacías del INE **no
es una diana de inspección**: en Gandia gran parte de la "vacancia
eléctrica" será segunda residencia (causa justificada, máx. 4 años) y el
recargo exigiría además titulares con ≥4 viviendas.

## Límites (confirmando A07 de la tabla de afirmaciones)

- El INE no publica el consumo individual: la granularidad mínima abierta
  es municipio (tabla 59531) y distrito (59532, solo percentiles).
- Sirve para: calibración agregada, priorización de municipios candidatos,
  validación ecológica de modelos, y estimar prevalencias de partida para
  la simulación de potencia.
- No sirve para: ordenar viviendas concretas (imposible con estos datos).
