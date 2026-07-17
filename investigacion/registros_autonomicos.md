# Inventario de fuentes abiertas sobre vivienda por CCAA

**Verificado 2026-07-17** mediante búsqueda web sistemática (agente de
investigación) con visita de URLs. Leyenda: ✅ = URL visitada con éxito
(respuesta 200 y/o datos descargados); ⚠️ = referenciada vía catálogo
(datos.gob.es u otro índice) pero no verificada directamente.

## 1. Depósitos de fianza de alquiler

- **Cataluña (INCASÒL)** ✅ — El portal no publica el registro bruto sino su
  explotación estadística censal: `qww9-bvhh` (precio medio del alquiler
  **por municipio**, nº de contratos y renta, anual, hasta 2025) y
  `hepw-33ik` (supramunicipal), ambos en
  `analisi.transparenciacatalunya.cat/resource/{id}.json`. Sin microdato
  contrato a contrato.
- **C. Valenciana** ✅ — Datasets anuales "Registro de las fianzas de
  alquiler de viviendas" 2020-2026, por **municipio**, CC BY:
  https://dadesobertes.gva.es/es/dataset/viv-reg-fia-2025 (CSV directo
  verificado en metadatos).
- **Aragón** ✅ — "Fianzas de alquileres de vivienda depositadas", depósitos
  y retiradas, CC BY 4.0, API GA_OD_Core (CSV/JSON):
  https://opendata.aragon.es/datos/catalogo/dataset/fianzas-de-alquileres-de-vivienda-depositadas-en-el-gobierno-de-aragon
- **Euskadi (EMAL/Bizilagun)** ✅ — Estadística del Mercado de Alquiler
  sobre fianzas: trimestral, ~85.000 contratos vigentes (T3 2025),
  municipio y hasta barrio en capitales, XLSX:
  https://www.euskadi.eus/gobierno-vasco/-/estadistica-del-mercado-de-alquiler-ema/
- **Madrid (AVS)** ✅ — Solo agregados de transparencia (nº depósitos/
  devoluciones a nivel CCAA, HTML/PDF); **sin dataset reutilizable**:
  https://www.comunidad.madrid/gobierno/estadistica/patrimonio-datos-estadisticos-agencia-vivienda-social
- **Andalucía (AVRA)** ⚠️ — Sin datos abiertos de fianzas; además el
  depósito dejó de ser obligatorio para contratos nuevos desde el
  24/01/2026, lo que trunca la serie futura.

## 2. Vivienda de uso turístico (VUT) — microdato en la mayoría de CCAA

| CCAA | Granularidad | URL clave | Estado |
|---|---|---|---|
| Cataluña | **Vivienda: nº inscripción, dirección, referencia catastral, cédula** — 104.632 HUT + 1.412 llars compartides (conteo SoQL verificado) | `analisi.transparenciacatalunya.cat/resource/t2h3-cgys.json` | ✅ |
| C. Valenciana | Vivienda, **actualización diaria**, CC BY | dataset `tur-gestur-vt` en dadesobertes.gva.es | ✅ |
| Andalucía | Vivienda (API OpenRTA) | https://www.juntadeandalucia.es/datosabiertos/portal/dataset/openrta | ✅ |
| Euskadi | Vivienda (registro REAT) | opendata.euskadi.eus (viviendas y habitaciones para uso turístico) | ✅ |
| Madrid | Declaraciones responsables | datos.comunidad.madrid (declaraciones_actividad_viviendas_uso_turistico) | ✅ |
| Castilla y León | Vivienda (CSV) | datosabiertos.jcyl.es id 1284748762495 | ⚠️ (SSL; catalogado en datos.gob.es) |
| C.-La Mancha | Vivienda | https://datosabiertos.castillalamancha.es/node/1320 | ✅ |
| Aragón | Provincia (serie desde 2016) | opendata.aragon.es | ✅ |
| Canarias | Establecimiento | datos.canarias.es (vivienda vacacional en Registro Turístico) | ✅ |
| Baleares | Vivienda georreferenciada (CSV Mallorca descargado y comprobado; Menorca verificado) | intranet.caib.es/opendatacataleg | ✅ |

## 3. Vivienda protegida (VPO)

- **Cataluña** ✅ — `v8i4-fa4q`: HPO iniciadas/acabadas por municipio,
  anual 2002-2025, georreferenciado.
- **Madrid** ✅ — Calificaciones de vivienda protegida:
  datos.comunidad.madrid/catalogo/dataset/1006047.
- **Euskadi** ✅ — Promociones Etxebide (compra y alquiler protegido).
- **Cantabria** ✅ — ICANE, estadística de vivienda protegida.
- **Baleares / Canarias** ⚠️ — valor tasado de VPO (catalogados en datos.gob.es).

## 4. Vivienda vacía / deshabitada

- **Cataluña** ✅ — El Registre d'habitatges buits **no es dato abierto**;
  el derivado fiscal sí: IHB `w8kv-kmwv` (municipio, 2018-2024) y
  `2pwz-wwxf` (importes por tenedor). Ver `investigacion/registro_catalan.md`.
- **Euskadi** ✅ — **Estadística de Vivienda Vacía (EVV)**, hoy "Encuesta
  sobre el Uso de la Vivienda (EUV)": operación bienal pionera
  (2009-2023), granularidad **municipio** y territorio histórico, XLSX,
  CC BY 4.0:
  https://opendata.euskadi.eus/webopd00-dataset/es/contenidos/estadistica/evv_tablas_estadisticas/es_def/index.shtml
  (ediciones históricas como datasets separados en Open Data Euskadi).
- **Estatal** — Censo INE 2021 por consumo eléctrico: ya descargado y
  procesado (`investigacion/ine_intensidad_uso.md`).

## 5. Rehabilitación y licencias de obra

- **Euskadi** ✅ — Licencias de obra mayor por trimestre y territorio
  histórico (EDYVI). **Cataluña** ✅ — `j8h8-vxug` (viviendas iniciadas/
  acabadas, trimestral 2000-, municipio) y `txkt-yjtq` (anual 1990-).
  **Navarra** ✅ — rehabilitación protegida **por localidad**. **Madrid** ✅
  — rehabilitación de vivienda protegida. **Galicia** ✅ — IGE, edificios y
  viviendas según tipo de obra. **Baleares/Canarias** ⚠️.

## 6. Inhabitabilidad / habitabilidad

**Ninguna CCAA publica "declaraciones de inhabitabilidad" como dato
abierto.** Existe el registro positivo (cédulas de habitabilidad):
Cataluña `3pqu-s3ga` (microdato por vivienda, verificado — ver
`investigacion/linkage_cedulas_terrassa.md`) y Menorca (CAIB) ✅. Lo más
cercano en Madrid capital: órdenes de ejecución del deber de conservación
(datos.madrid.es, municipal) ⚠️.

## 7. Ejecuciones hipotecarias

- **INE (EH)** ✅ — trimestral desde 2014, provincia/CCAA; tabla clave
  t=10744 (viviendas con ejecución iniciada según estado, por provincia),
  15 tablas vía API Tempus (`TABLAS_OPERACION/EH`).
- **CGPJ** ✅ — Estadística judicial de ejecuciones hipotecarias y
  lanzamientos por TSJ/provincia/partido judicial, trimestral desde 2007
  (XLS/PC-Axis).

## Conclusiones para el proyecto

1. **Microdato a nivel vivienda solo existe en**: registros VUT (7 CCAA) y
   cédulas de habitabilidad catalanas. Todo lo demás (fianzas, vivienda
   vacía, VPO, rehabilitación) se publica agregado, municipio en el mejor
   caso — confirma que el Track B es de naturaleza agregada/ecológica.
2. **Euskadi es el territorio con mejor ecosistema para validación**: EVV
   municipal bienal + EMAL trimestral + recargo foral aplicándose de facto
   (Vitoria: miles de liquidaciones/año) → posible ground truth agregado
   contra el que contrastar indicadores.
3. **Cataluña es el territorio con mejor linkage abierto**: cédulas + VUT
   con referencia catastral + IHB + fianzas municipales.
4. Vacíos notables: Madrid sin dataset de fianzas; Andalucía sin
   estadística de fianzas (y obligación extinta desde 01/2026);
   inhabitabilidad inexistente como dato abierto en todas las CCAA.
