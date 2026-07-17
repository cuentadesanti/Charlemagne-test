# Memorándum de factibilidad — {MUNICIPIO} ({fecha})

> Plantilla de cinco páginas. Cada sección indica de dónde sale su
> contenido: [entrevista] = guía de entrevista, [público] = investigación
> pública automatizable, [código] = generado por este repositorio con datos
> del municipio. El objetivo es que un jurado o un concejal pueda decidir
> con esto en la mano.

## 1. El proceso municipal real (1 página)

- Diagrama del proceso de detección → inspección → audiencia → resolución →
  recurso tal y como funciona hoy. [entrevista; partir de `docs/proceso.mmd`
  y marcar dónde difiere]
- Quién decide qué se inspecciona y con qué información previa. [entrevista]
- Presupuesto anual de inspecciones: **{N} visitas / {N} expedientes**.
  [entrevista]
- Costo aproximado por expediente: **{X} € / {Y} horas**. [entrevista]

## 2. Inventario de fuentes y permisos (1 página)

- Tabla de factibilidad (extracto de `catalogo/` + fuentes municipales):
  unidad espacial, periodicidad, histórico, identificador, categoría
  jurídica. [público + entrevista; `vivienda_vacia.catalog`]
- Cobertura y linkage: **{Z}%** de registros enlazables a unidad
  residencial por referencia catastral o dirección normalizada. [código]
- Posición del DPD y estado de la EIPD. [entrevista]

## 3. Expedientes y outcomes (1 página)

- Conteo de expedientes concluidos por año y estado (diccionario de
  `schemas/expediente_estados.yaml`): confirmados, descartados, causa
  justificada, no accionables por titularidad, anulados. [código sobre
  extracción municipal]
- Estimación de prevalencia de vivienda accionable en el universo elegible
  (con IC). [código]
- ¿Se puede reconstruir el universo elegible en el momento de cada
  selección? Sí/No y cómo. [entrevista + código]

## 4. Baseline y diseño de evaluación (1 página)

- Baseline extremadamente simple (sin padrón + consumo bajo): tasa de
  confirmación que habría obtenido sobre los expedientes históricos.
  [código: `scripts/ejecutar_experimento.py`]
- Diseño retrospectivo: split temporal + validación dejando fuera barrios;
  hipótesis nula preregistrada; métrica primaria (accionables por 100
  inspecciones); mínimo efecto de interés fijado por el municipio
  (**{20}%** por defecto, ajustable a su capacidad). [código]
- Potencia esperada con los expedientes disponibles ({N} expedientes,
  {P} positivos): **{potencia}**. [código: `vivienda_vacia.power`]

## 5. Decisión y plan (1 página)

- Umbral municipal de falsos positivos definido por servicios jurídicos:
  **{definición}**. [entrevista]
- Escenarios económicos (conservador/central/optimista) y break-even del
  sistema. [código: `vivienda_vacia.economics`]
- Scorecard go/no-go con estados verde/ámbar/rojo/desconocido. [código:
  `vivienda_vacia.scorecard`, HTML adjunto]
- Carta de interés: {firmada / en trámite / denegada}.
- **Plan alternativo si el acceso falla**: Track B (benchmark agregado y
  simulación con datos abiertos), con los mismos componentes. [este repo,
  `docs/arquitectura.md`]

## Anexos

- A. Tabla comparativa de ordenanzas de municipios candidatos. [público]
- B. Matriz jurídica de datos. [`docs/marco_juridico.md`]
- C. Reporte del experimento sintético que valida el pipeline.
  [`reports/experimento.md`]
- D. Tabla de afirmaciones con fuente y nivel de confianza.
  [`docs/afirmaciones.csv`]
