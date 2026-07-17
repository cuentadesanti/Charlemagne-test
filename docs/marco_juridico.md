# Marco jurídico

> Documento de trabajo, no interpretación jurídica vinculante. Cada
> afirmación relevante está en `docs/afirmaciones.csv` con su fuente y nivel
> de confianza; `tests/test_afirmaciones.py` falla si una afirmación queda
> sin cita.

## Normativa aplicable

### Estatal

- **Art. 72.4 TRLRHL** (RDL 2/2004), en la redacción dada por la
  **Ley 12/2023, de 24 de mayo, por el derecho a la vivienda**: los
  ayuntamientos pueden exigir un **recargo de hasta el 50%** de la cuota
  líquida del IBI a los inmuebles de uso residencial **desocupados con
  carácter permanente**. El recargo puede llegar al **100%** cuando la
  desocupación supere los **3 años**, y sumar **50 puntos adicionales**
  para titulares de **2 o más inmuebles desocupados en el mismo término
  municipal** (máximo 150%).
- Definición operativa: inmueble desocupado de forma **continuada por más
  de 2 años**, cuyo titular tenga **4 o más viviendas de uso residencial**,
  salvo causas justificadas de desocupación temporal.
- **Causas justificadas** (tasadas en la ley): traslado temporal por
  razones laborales o de formación; cambio de domicilio por situación de
  dependencia, razones de salud o emergencia social; **segunda residencia**
  (con máximo de 4 años de desocupación continuada); inmuebles en obras o
  rehabilitación; inmuebles cuyo uso esté impedido por **litigio o proceso
  pendiente** de resolución judicial o administrativa; inmuebles en
  **oferta de venta o alquiler** en condiciones de mercado.
- **Procedimiento**: la desocupación exige **declaración municipal previa**,
  con **audiencia al titular**. Como **indicios** la ley remite a los que
  establezca la ordenanza, **pudiendo utilizarse los datos del padrón
  municipal y los consumos de suministros**.

### Autonómica (heterogénea; auditar por comunidad)

- Cataluña: Ley 18/2007 del derecho a la vivienda; el **Registre
  d'habitatges buits** (solo viviendas de ejecuciones hipotecarias de
  personas jurídicas; conteos municipales, no parcelario); impuesto
  autonómico sobre viviendas vacías (Ley 14/2015) para personas jurídicas.
- País Vasco: Ley 3/2015 y canon de vivienda deshabitada, con declaración
  municipal.
- Otras comunidades definen "vivienda deshabitada" con umbrales y medios de
  prueba distintos: la comparación de definiciones (INE, CCAA, ordenanzas)
  es una tarea del Track B.

### Protección de datos

- RGPD y LOPDGDD. Base jurídica del tratamiento: **art. 6.1.e RGPD**
  (misión de interés público / ejercicio de poderes públicos conferidos por
  el art. 72.4 TRLRHL y la ordenanza municipal).
- El cruce sistemático de padrón + IBI + suministros para perfilar
  viviendas requiere **evaluación de impacto (EIPD, art. 35 RGPD)**:
  tratamiento a gran escala y evaluación sistemática.
- **Prohibición de decisión totalmente automatizada** con efectos jurídicos
  (art. 22 RGPD): el sistema **prioriza inspecciones**; la declaración la
  hace siempre un procedimiento administrativo con audiencia. Este límite
  está integrado en el diseño (política con abstención + revisión humana).
- Ver `docs/privacidad.md` para minimización, seudonimización y retención.

## Matriz jurídica de datos

Codificada en el catálogo (`catalogo/fuentes.yaml`, campo
`categoria_juridica`) y en el esquema municipal
(`schemas/municipio.schema.json`):

| Categoría | Significado | Ejemplos |
|---|---|---|
| `publico` | Dato abierto, uso libre | INSPIRE Catastro, Censo INE, Atlas de renta, registro catalán |
| `interno` | Utilizable dentro del ayuntamiento con base jurídica, no publicable | Padrón de habitantes, padrón del IBI, expedientes |
| `convenio` | Requiere convenio con tercero | Consumo de agua (empresa/concesionaria), fianzas (microdato) |
| `eipd` | Requiere evaluación de impacto antes del tratamiento | Consumo eléctrico por CUPS, cruces masivos de fuentes |
| `problematico` | Especialmente problemático; excluido del prototipo | Scraping de anuncios contra términos de uso |

Distinción transversal que la matriz obliga a mantener:

- **Evidencia utilizable para priorizar** (indicios: padrón, consumos,
  notificaciones devueltas) ≠ **evidencia necesaria para declarar**
  (visitas, audiencia, valoración de causas justificadas). El campo
  `evidencia.admisible_prueba` del modelo canónico registra esta diferencia
  por pieza de evidencia.

## Árbol de decisión legal

Implementado y testeado en `src/vivienda_vacia/legal.py`:

```mermaid
flowchart TD
    A[Vivienda de uso residencial] -->|"indicio de inactividad<br>(padrón o consumo)"| B[1. Indicio de inactividad]
    B -->|"2+ indicios independientes"| C[2. Potencialmente desocupada]
    C -->|">= 24 meses acreditados"| D[3. Desocupación continuada]
    D -->|"audiencia al titular +<br>sin causa justificada"| E[4. Sin causa justificada]
    E -->|"titular con >= 4 viviendas<br>(u umbral de la ordenanza)"| F[5. Titular sobre el umbral]
    F --> G[6. Susceptible de recargo]
    D -.->|"causa alegada y no desvirtuada"| X1[No accionable: causa justificada]
    E -.->|"titular bajo el umbral"| X2[No accionable: titularidad]
```

Los parámetros (meses mínimos, umbral de viviendas, recargos) son
modulables por ordenanza vía `ParametrosOrdenanza`, porque cada municipio
los fija de forma distinta. La consecuencia operativa: **"estar vacío" no
equivale a "ser accionable"**, y la etiqueta del proyecto es la etapa 6,
no la 1.
