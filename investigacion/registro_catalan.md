# Datos catalanes de vivienda vacía — descarga y evaluación

**Fecha:** 2026-07-17 · **Método:** consulta del catálogo Socrata de
`analisi.transparenciacatalunya.cat` (API `catalog/v1`) y descarga completa
verificada de los recursos. Serie IHB en
`investigacion/ihb_municipi_2018_2024.csv`.

## 1. El "Registre d'habitatges buits" NO está en el portal abierto

Búsquedas sistemáticas ("registre habitatges", "habitatges buits", "buits")
confirman que el registro administrativo en sí **no se publica como
dataset abierto**. Lo que sí existe, verificado:

| Dataset | ID Socrata | Contenido | Filas |
|---|---|---|---|
| **Impost sobre els habitatges buits (IHB) per municipi i exercici** | `w8kv-kmwv` | Viviendas vacías gravadas, tenedores y superficie por municipio y año | 5.343 |
| IHB per import ingressat pels tenidors | `2pwz-wwxf` | Recaudación por tenedor (personas jurídicas, con nombre) y año | — |
| **Cèdules d'habitabilitat** | `3pqu-s3ga` | Cédulas con **referencia catastral**, dirección y vigencia | **3.548.677** |
| Establiments d'allotjament turístic (RTC) | `t2h3-cgys` | Registro de alojamiento turístico con dirección | — |
| Preu mitjà del lloguer per municipi | `qww9-bvhh` | Precios medios derivados de las **fianzas INCASÒL** | — |

URLs de acceso: `https://analisi.transparenciacatalunya.cat/resource/{id}.json`
(API Socrata, paginable con `$limit`/`$offset`).

## 2. Serie IHB 2018-2024 (descargada completa)

El IHB es el impuesto autonómico (Ley 14/2015) sobre viviendas vacías más
de 2 años **en manos de personas jurídicas**. Totales anuales:

| Ejercicio | Viviendas gravadas | Tenedores | Municipios con dato |
|---|---|---|---|
| 2018 | 17.566 | 2.819 | 737 |
| 2019 | 13.381 | 2.897 | 763 |
| 2020 | 15.000 | 3.038 | 775 |
| 2021 | 15.163 | 3.195 | 757 |
| 2022 | 14.080 | 3.337 | 761 |
| 2023 | 10.390 | 2.922 | 726 |
| 2024 | 19.319 | 3.350 | 824 |

Top municipios 2024: Barcelona (880), **Terrassa (730)**, L'Hospitalet
(612), Sabadell (555), Badalona (494), Salou (440), Lleida (352), Mataró
(352), Santa Coloma (343), Deltebre (327).

### Evaluación como fuente

- **Cobertura**: solo personas jurídicas sujetas al IHB (bancos, fondos,
  promotoras). Excluye por diseño a los titulares personas físicas — que
  son precisamente el objetivo del recargo del IBI de la Ley 12/2023
  (≥4 viviendas). **No es ground truth parcelario ni universal.**
- **Uso legítimo**: *aggregate external consistency benchmark* — contraste
  de consistencia externa a nivel agregado (¿son coherentes nuestras
  estimaciones municipales con las viviendas gravadas?), nunca validación
  del ranking individual; y señal de qué municipios tienen bolsa de
  vivienda vacía "institucional" (Terrassa, Sabadell, Mataró destacan —
  los tres con historial de política activa de vivienda vacía).
- **Ruptura de serie**: el salto 2023→2024 (+86%) y el mínimo de 2023
  sugieren cambios normativos/gestión, no cambios reales del parque;
  cualquier uso debe modelar efectos de año.

## 3. Cédulas de habitabilidad: dato abierto a nivel VIVIENDA

Hallazgo relevante para el linkage: `3pqu-s3ga` publica **3,55 millones**
de cédulas con campos `referencia_cadastral`, dirección completa (vía,
número, piso, puerta), municipio y fechas. Implicaciones:

1. Es el único dato abierto catalán a **granularidad de vivienda** con
   referencia catastral: permite medir la tasa de correspondencia
   dirección↔referencia (el criterio de linkage ≥80% del scorecard) sin
   pedir nada al municipio.
2. La cédula caducada o inexistente es en sí un **indicio** (vivienda no
   apta para ser ocupada legalmente → candidata a causa justificada u
   obras, no a recargo).
3. Cobertura no universal (cédulas emitidas desde ~años 90, obligatorias
   en transmisiones y alquileres): sesgo hacia viviendas con rotación.

## 4. Correcciones aplicadas al catálogo

- `registre_habitatges_buits_catalunya`: URL sustituida por el dataset IHB
  verificado (`w8kv-kmwv`) y nota reescrita (el registro administrativo no
  es público; el IHB es el mejor proxy abierto).
- `incasol_fiances`: la fuente pública derivada de fianzas es `qww9-bvhh`
  (precios por municipio); el microdato de fianzas sigue requiriendo
  convenio.
- Añadidas: cédulas de habitabilidad (`3pqu-s3ga`) y registro de turismo
  (`t2h3-cgys`).
