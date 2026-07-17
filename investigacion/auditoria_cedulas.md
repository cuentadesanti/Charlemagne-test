# Auditoría de cardinalidad y grafo de linkage de las cédulas de habitabilidad

**Fecha:** 2026-07-17 · **Generado por** `scripts/auditoria_cedulas.py`
(datos crudos en `investigacion/auditoria_cedulas.json`, regenerable).
Municipios: Terrassa y Mataró (candidatos con procedimiento reglado) y
**Lleida como control** (sin evidencia de ordenanza/procedimiento en la
base de ordenanzas, pero con presencia IHB comparable).

## A. Cardinalidad: las filas NO son viviendas

| Métrica | Terrassa | Mataró | Lleida (control) |
|---|---|---|---|
| Filas (cédulas) | 97.433 | 53.390 | 59.510 |
| Referencias catastrales únicas (20c válidas) | 61.242 | 33.182 | 34.880 |
| **Cédulas por referencia** | **x1,47** | **x1,46** | **x1,46** |
| Refs con cédula vigente hoy (otorgada y no caducada) | 56,9% | 60,8% | 57,7% |

- El factor ~1,46-1,47 es **estable entre municipios**: una vivienda
  acumula cédulas históricas (renovaciones cada 15 años, segundas
  ocupaciones, rehabilitaciones). La regla operativa correcta es
  **"cédula más reciente por referencia"**, ya implementada en el script.
- Solo ~57-61% de las viviendas identificadas tiene cédula vigente: la
  caducidad masiva (las cédulas de los 90-2000 expiran a los 15 años) hace
  que la *vigencia* sea una señal, no un requisito del universo.
- Los 3,55M de filas del dataset completo equivalen, por tanto, a
  aproximadamente **2,4M de viviendas identificables** — extrapolación del
  factor 1,46, a confirmar si se procesa el dataset completo.

## B. Grafo de linkage público (cédula → parcela → edificio INSPIRE)

| Métrica | Terrassa | Mataró | Lleida (control) |
|---|---|---|---|
| Parcelas con cédulas que casan con INSPIRE (match exacto 14c) | **97,1%** | 96,1% | 95,2% |
| Refs únicas enlazadas / viviendas INSPIRE | 61,2% | 62,5% | **52,2%** |
| Viviendas del parque en parcelas alcanzadas por ≥1 cédula | **89,6%** | **92,3%** | 91,5% |
| Parcelas sobrecubiertas (más cédulas únicas que viviendas declaradas) | 394 | 193 | 168 |
| Parcelas infracubiertas (≥10 viviendas y <20% con cédula) | 56 | 61 | **178** |

Lectura:

1. **La espina dorsal existe y enlaza**: >95% de las parcelas con cédula
   casan exactamente con un edificio INSPIRE por el prefijo de 14
   caracteres. El grafo `cédula → referencia → parcela → edificio →
   geometría/contexto` se construye con datos públicos sin geocodificar.
2. **Dos números de cobertura distintos, y ambos importan**: la
   enumeración *dentro* del edificio es parcial (52-62% de las viviendas
   individuales tienen cédula identificable), pero el **parque alcanzado a
   nivel de parcela ronda el 90-92%** — casi todo el universo residencial
   queda conectado al grafo por su edificio, aunque no toda unidad esté
   enumerada individualmente.
3. **El control se distingue donde debe**: Lleida tiene 9-10 puntos menos
   de enumeración individual (52,2%) y el triple de edificios grandes
   infracubiertos (178 vs 56-61). La calidad de la infraestructura de
   linkage no es homogénea entre municipios — es medible, y los candidatos
   elegidos no lo fueron solo por conveniencia.
4. **Las parcelas sobrecubiertas** (cédulas únicas > viviendas declaradas:
   394 en Terrassa) marcan divisiones no reflejadas en Catastro,
   referencias antiguas o errores — la lista concreta de casos a revisar
   con el municipio, no un residuo estadístico.

## Cautelas que siguen abiertas

- La referencia de 20 caracteres identifica el bien inmueble, pero una
  vivienda dividida/agrupada cambia de referencia: el historial de
  transformaciones solo está en el padrón del IBI municipal.
- No medimos aún cobertura por antigüedad de edificio ni por barrio
  (posible con `dateOfConstruction` INSPIRE + coordenadas de cédulas);
  queda como siguiente iteración si se necesita para el memorándum.
- El sesgo de selección de las cédulas (rotación) implica que la vivienda
  *sin* cédula reciente es precisamente la más interesante para vivienda
  vacía — la espina dorsal sirve para construir el universo, no para
  restringirlo a viviendas con cédula.
