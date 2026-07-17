# Granularidad real de los datos INSPIRE de Catastro — medición empírica

**Fecha:** 2026-07-17 · **Método:** descarga de los ZIP GML oficiales por
municipio con `scripts/descargar_catastro.py` y conteo programático de
elementos (`resumen_gml`). Checksums SHA-256 en `manifiesto.json`
(reproducido abajo). Los ZIP no se versionan (≈32 MB); el manifiesto
permite verificar que una re-descarga produce los mismos datos o detectar
actualización semestral.

## Muestra (4 municipios deliberadamente diversos)

| Municipio | Perfil | Tema | Elementos | numberOfDwellings |
|---|---|---|---|---|
| Terrassa (08279) | ciudad industrial, ~225k hab. | BU | 25.883 Building / 101.745 BuildingPart | **99.189** |
| Terrassa (08279) | | CP | 29.078 CadastralParcel | — |
| Terrassa (08279) | | AD | 33.131 Address | — |
| Getafe (28065) | metro de Madrid, ~190k hab. | BU | 15.030 Building / 77.780 BuildingPart | **80.780** |
| Gandia (46133) | costero-turístico, ~77k hab. | BU | 8.506 Building / 37.322 BuildingPart | **54.153** |
| Madrigal de las Altas Torres (05114) | rural, <1.500 hab. | BU | 1.352 Building / 3.469 BuildingPart | **1.024** |

## Lo que la medición confirma

1. **INSPIRE BU no publica viviendas como objetos.** Las viviendas solo
   existen como el atributo agregado `numberOfDwellings` por edificio. En
   Terrassa: 99.189 viviendas repartidas en 25.883 edificios (~3,8
   viviendas/edificio de media; 5,4 en Getafe, 6,4 en Gandia). La unidad
   de análisis del proyecto (el bien inmueble residencial) **no es
   observable individualmente en los datos abiertos masivos** — solo vía
   consulta OVC por referencia catastral (con límites de volumen) o vía el
   padrón del IBI municipal.
2. **Direcciones ≠ viviendas.** Terrassa tiene 33.131 direcciones (AD)
   para 99.189 viviendas: la dirección INSPIRE llega al portal/acceso, no
   a la puerta. El linkage dirección→vivienda exige el detalle
   planta/puerta, que solo está en el padrón/IBI o en la consulta DNP.
3. **Parcelas ≠ edificios ≠ viviendas.** 29.078 parcelas vs. 25.883
   edificios vs. 99.189 viviendas en Terrassa: una política a nivel de
   parcela ignoraría que la parcela media contiene ~3,4 viviendas (y las
   plurifamiliares, decenas) con estados de ocupación distintos.
4. **El perfil municipal cambia los ratios drásticamente.** En Madrigal
   (rural) hay más edificios que viviendas (1.352 vs. 1.024: almacenes,
   naves agrícolas, edificios auxiliares); en Gandia el ratio
   viviendas/habitante (~0,70) delata el peso de la segunda residencia —
   exactamente la causa justificada que el árbol legal debe descontar.
5. **Coste operativo bajo.** Descargar y procesar los 4 municipios llevó
   minutos y ~32 MB: escalar la auditoría de granularidad a decenas de
   municipios candidatos es trivial con el script actual.

## Implicación para el diseño

El universo de decisiones a nivel vivienda **existe pero no es público**:
los datos abiertos dan el esqueleto (edificio, parcela, dirección,
recuento de viviendas) y el denominador por edificio, mientras que la
enumeración de bienes inmuebles requiere either el padrón del IBI (socio
municipal, Track A) o reconstrucción vía OVC (lenta, limitada). Esto
respalda la decisión de arquitectura de dos tracks: sin socio municipal no
hay universo parcelario completo, y cualquier afirmación en contrario
sería falsa.

## Manifiesto de descargas

Ver `investigacion/catastro_manifiesto.json` (URL, SHA-256, bytes y fecha
por archivo). Regenerable con:

```bash
python scripts/descargar_catastro.py --tema BU --provincia 08 --municipio TERRASSA --resumen
```
