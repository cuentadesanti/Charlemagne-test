# Arquitectura

## Dos ramas, una infraestructura

El proyecto se diseña desde el inicio con dos ramas que comparten
componentes, porque el acceso a datos municipales puede fallar:

- **Track A — validación parcelaria con socio municipal**: expedientes
  históricos seudonimizados + universo elegible reconstruible → evaluación
  retrospectiva de políticas de selección a nivel vivienda.
- **Track B — benchmark agregado y simulación con datos abiertos**:
  indicadores territoriales (Censo INE por consumo eléctrico, Atlas de
  renta, registro catalán, fianzas), validación ecológica de predicciones
  agregadas y simulaciones parcialmente identificadas que propagan
  incertidumbre de área a unidad **sin afirmar que producen ground truth**.

## Componentes compartidos

```mermaid
flowchart LR
    subgraph datos [Capa de datos]
        CAT[catalogo/fuentes.yaml<br>catálogo + tabla de factibilidad]
        SQL[schemas/modelo_canonico.sql<br>ontología administrativa]
        SYN[synth.py<br>generador sintético]
        PIPE[scripts/descargar_catastro.py<br>pipeline INSPIRE/ATOM]
    end
    subgraph nucleo [Núcleo analítico]
        POL[policies.py<br>4 políticas + costes + abstención]
        MET[metrics.py<br>métrica primaria, bootstrap, permutación]
        SPL[splits.py<br>temporal, agrupado, LOMO, anti-leakage]
        POW[power.py<br>potencia estadística]
        LEG[legal.py<br>árbol de decisión legal]
    end
    subgraph decision [Capa de decisión]
        ECO[economics.py<br>Δbeneficio + Monte Carlo]
        AGR[agreement.py<br>kappa inspectores]
        SCO[scorecard.py<br>go/no-go computable + HTML]
    end
    CAT --> POL
    SQL --> SYN --> POL --> MET --> SCO
    PIPE --> CAT
    SPL --> MET
    POW --> SCO
    LEG --> SYN
    MET --> ECO --> SCO
    AGR --> SCO
```

Regla de diseño: **todo lo que hoy consume datos sintéticos debe consumir
datos reales sin cambiar de interfaz**. `generar_universo()` produce arrays
con la misma forma que tendría la extracción del modelo canónico; cuando un
municipio entregue expedientes reales, `scripts/ejecutar_experimento.py`
corre sin modificaciones sobre la nueva fuente.

## Flujo del experimento mínimo

1. **Universo**: viviendas elegibles con features administrativas
   (24-36 meses de historia por vivienda).
2. **Split sin leakage**: entrenamiento en periodos/municipios anteriores,
   evaluación temporal + leave-one-municipality-out, con
   `verificar_sin_leakage` como asserts automáticos.
3. **Políticas bajo presupuesto fijo**: aleatoria / regla municipal /
   baseline transparente / modelo probabilístico sensible a costes (con
   IPW truncado para corregir el sesgo de selección de los expedientes
   históricos y abstención hacia revisión humana).
4. **Métrica primaria**: casos legalmente accionables por 100 inspecciones,
   IC bootstrap por bloques territoriales, test de permutación contra la
   regla municipal (H0 preregistrable).
5. **Decisión**: capa económica (Δbeneficio) + scorecard go/no-go.

## Proceso administrativo modelado

Ver `docs/proceso.mmd` (detección → priorización → inspección → audiencia →
resolución → recurso). El modelo canónico persigue poder **reconstruir una
decisión municipal concreta y su resultado**, que es la pregunta decisiva
del proyecto.
