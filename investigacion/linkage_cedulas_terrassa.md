# Medición real de linkage: cédulas de habitabilidad de Terrassa

**Fecha:** 2026-07-17 · **Método:** descarga completa de las cédulas de
habitabilidad de Terrassa (`codi_ine=08279`) del dataset abierto
`3pqu-s3ga` y validación programática del campo `referencia_cadastral`
contra el formato de bien inmueble (20 caracteres alfanuméricos).

## Resultados

| Métrica | Valor | % |
|---|---|---|
| Cédulas descargadas (Terrassa) | 97.433 | 100% |
| Con referencia catastral informada | 90.167 | 92,5% |
| Con referencia de 20 caracteres válida | 89.961 | **92,3%** |
| Referencias únicas válidas | 61.242 | — |
| Con piso Y puerta informados | 85.925 | 88,2% |

Estados: 40.414 otorgadas, 52.725 caducadas, 1.475 en tramitación,
resto denegadas/archivadas/revocadas.

## Lectura

1. **El criterio de linkage del scorecard (≥80% enlazable a unidad
   residencial) se supera en un dato abierto real**: 92,3% de las cédulas
   traen referencia catastral de bien inmueble válida, y 88,2% detallan
   piso y puerta. Primer punto verde medible sin pedir nada al municipio.
2. Las 61.242 referencias únicas cubren ~62% de las 99.189 viviendas de
   Terrassa (INSPIRE): la cobertura del *stock* es parcial (cédulas se
   emiten con transmisiones/alquileres), consistente con el sesgo esperado
   hacia viviendas con rotación.
3. Las **52.725 cédulas caducadas** son en sí una capa de indicios: una
   vivienda sin cédula vigente no puede alquilarse legalmente — candidata
   a obras/inhabitabilidad (causa justificada) más que a recargo.
4. Coordenadas UTM/WGS84 incluidas: georreferenciación directa sin
   geocodificar.

Reproducible:

```bash
curl "https://analisi.transparenciacatalunya.cat/resource/3pqu-s3ga.json?codi_ine=08279&\$limit=200000"
```
