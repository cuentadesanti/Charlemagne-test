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

- ⬜ Base de municipios candidatos (búsqueda web sistemática de ordenanzas
  aprobadas; descargar y clasificar PDFs/HTML)
- ⬜ Extracción estructurada de cada ordenanza (definición, umbrales,
  recargo, medios de prueba, audiencia, causas, área responsable) →
  tabla comparativa
- ⬜ Contratos públicos, memorias, actas y prensa sobre inspección de
  vivienda vacía; contactos institucionales públicos
- 🔶 Ranking de municipios con la rúbrica de viabilidad
  (`scorecard.criterios_viabilidad_institucional`, ya computable)
- ⬜ 8-12 entrevistas por municipio (guía lista) y fichas conforme al schema
- ⬜ Carta de interés firmada — **evidencia clave para el fellowship**

## Fase 2 — Auditoría de datos (mixta)

- ⬜ Descarga INSPIRE de una muestra diversa de municipios + conteos de
  inmuebles/parcelas/edificios/direcciones por municipio (script listo)
- ⬜ Tasa de correspondencia direcciones Catastro ↔ callejeros ↔ registros
- ⬜ Inventario de registros autonómicos (fianzas, turística, protegida,
  vacía, rehabilitación, inhabitabilidad, ejecuciones)
- ⬜ Serie histórica completa del registro catalán + documentación de
  cobertura y cambios metodológicos
- ⬜ Mapas de intensidad de uso (Censo INE por consumo eléctrico) y
  comparación entre definiciones de vivienda vacía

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
