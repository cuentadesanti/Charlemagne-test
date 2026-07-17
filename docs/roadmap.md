# Roadmap

Estado: ✅ implementado en este repo · 🔶 esqueleto/plantilla listos, falta
ejecutar con datos reales · ⬜ pendiente (requiere red, socio municipal o
trabajo de campo).

## Fase 0 — Infraestructura reproducible (este repositorio)

- ✅ Modelo de datos canónico (municipio→parcela→edificio→vivienda,
  titular seudonimizado, expediente/inspección/evidencia/resolución)
- ✅ Árbol de decisión legal computable con parámetros por ordenanza
- ✅ Generador sintético (universo + señales + expedientes con p_selección)
- ✅ Cuatro políticas con interfaz común + costes + abstención + explicaciones
- ✅ Métrica primaria e IC bootstrap por bloques; test de permutación (H0)
- ✅ Splits temporal/agrupado/LOMO con verificación anti-leakage
- ✅ Simulación de potencia (¿bastan 500 expedientes / 100 positivos?)
- ✅ Kappa de Cohen/Fleiss/ponderado + sensibilidad a prevalencia
- ✅ Calculadora económica (Δbeneficio, escenarios, Monte Carlo, break-even)
- ✅ Scorecard go/no-go computable (verde/ámbar/rojo/desconocido) + HTML
- ✅ Catálogo de fuentes + tabla de factibilidad (CSV/SQLite) + chequeo de URLs
- ✅ Pipeline de descarga INSPIRE con manifiesto de checksums y resumen de
  granularidad GML
- ✅ Tabla de afirmaciones con fuente/confianza y tests que exigen cita
- ✅ Plantillas: guía de entrevista, ficha municipal (JSON Schema), carta de
  interés, correo de contacto, memorándum, protocolo de visita, diagrama
  de proceso

## Fase 1 — Auditoría institucional (requiere red y trabajo humano)

- ✅ Base de municipios candidatos con tabla comparativa de ordenanzas
  (16 municipios, niveles de verificación P/S/B:
  `investigacion/ordenanzas_municipios.md`)
- ✅ Extracción estructurada de las ordenanzas primarias (Mataró, Sabadell,
  Terrassa, Vitoria, Donostia: definición, umbrales, recargo, prueba,
  audiencia, causas, área responsable)
- 🔶 Contratos públicos, memorias y actas — parcial (evidencia de
  implementación: Vitoria 4.120 viviendas 2026, censo Barcelona 2019);
  falta barrido de perfiles de contratante
- ✅ Ranking preliminar de municipios con la rúbrica computable
  (`scripts/ranking_municipios.py` → `investigacion/ranking_municipios.md`)
- ✅ Funnel institucional reconstruido con huecos explícitos para 5
  municipios + comparación con control
  (`investigacion/funnel_institucional.md`)
- ✅ Simulador de valor incremental de fuentes E1-E6
  (`scripts/valor_informacion.py`)
- ✅ Paquete de contacto con cifras propias y 6 preguntas concretas
  (`investigacion/paquete_contacto.md`) + memorándum preliminar
  (`investigacion/memorandum_preliminar.md`)
- ⬜ 8-12 entrevistas por municipio (guía lista) y fichas conforme al schema
- ⬜ Carta de interés firmada — **evidencia clave para el fellowship**

## Fase 2 — Auditoría de datos (mixta)

- ✅ Descarga INSPIRE de muestra diversa (Terrassa, Getafe, Gandia,
  Madrigal) + conteos programáticos de granularidad
  (`investigacion/catastro_granularidad.md`)
- ✅ Tasa de correspondencia — auditoría de cardinalidad y grafo de linkage
  cédula→parcela→edificio en Terrassa, Mataró y Lleida (control): 95-97%
  de match exacto, ~90% del parque alcanzado, factor 1,46 cédulas/vivienda
  (`investigacion/auditoria_cedulas.md`); falta contraste con callejero
  municipal
- ✅ Inventario de registros autonómicos verificado por CCAA
  (`investigacion/registros_autonomicos.md`)
- ✅ Serie IHB catalana 2018-2024 descargada y documentada; el registro
  administrativo no es dato abierto (`investigacion/registro_catalan.md`)
- 🔶 Censo INE por consumo eléctrico descargado y procesado a CSV municipal
  con validación cruzada INE↔INSPIRE (`investigacion/ine_intensidad_uso.md`);
  faltan mapas y comparación formal de definiciones

## Fase 3 — Ground truth y experimento (requiere socio municipal)

- 🔶 Carga de expedientes históricos (plantilla y diccionario de estados
  listos; controles de calidad en el modelo canónico)
- 🔶 Levantamiento prospectivo alternativo: muestreo aleatorio +
  estratificado con probabilidades de inclusión (pesos IPW implementados)
- ⬜ Formularios de campo y dashboard de acuerdo entre inspectores
- 🔶 Ejecución del experimento con datos reales
  (`scripts/ejecutar_experimento.py` corre hoy con sintéticos)
- 🔶 Memorándum de factibilidad autorrellenado (plantilla lista)

## Decisión

Los criterios de go/no-go están codificados en
`vivienda_vacia.scorecard.criterios_go_no_go`. Si el acceso falla, el
proyecto pivota al Track B (benchmark agregado + simulación), reutilizando
todos los componentes de la Fase 0 (ver `docs/arquitectura.md`).
