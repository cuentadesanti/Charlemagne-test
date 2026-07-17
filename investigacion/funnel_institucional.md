# Funnel administrativo reconstruido por municipio

**Fecha:** 2026-07-17. Cada celda lleva su procedencia: [ine] Censo 2021
tabla 59531; [ihb] serie IHB 2018-2024; [aud] auditoría de cédulas propia;
[ord] base de ordenanzas (niveles P/S/B); **`?` = desconocido público** —
cada `?` es literalmente una pregunta de la guía de entrevista. El funnel
es la estructura que el municipio debe poder rellenar para que la
evaluación retrospectiva sea posible.

## El funnel

```text
parque residencial
→ viviendas potencialmente elegibles (uso residencial, en ámbito de la ordenanza)
→ viviendas con indicios (padrón/consumos)
→ candidatas revisadas en gabinete
→ inspeccionadas
→ expediente iniciado
→ declaradas desocupadas
→ recargadas
→ recurridas
→ confirmadas
```

## Valores conocidos y huecos

| Etapa | Terrassa | Mataró | Lleida (control) | Vitoria-Gasteiz | Santiago |
|---|---|---|---|---|---|
| Parque residencial [ine] | 101.134 | 52.996 | 68.299 | 119.853 | 56.746 |
| Vacías según consumo eléctrico [ine] | 9.623 (9,5%) | 1.901 (3,6%) | 5.330 (7,8%) | 4.901 (4,1%) | 6.198 (10,9%) |
| Viviendas identificables en espina abierta [aud] | 61.242 (61%) | 33.182 (63%) | 34.880 (52%) | — | — |
| Viviendas IHB (personas jurídicas, 2024) [ihb] | 730 | 352 | 352 | n/a (foral) | n/a |
| Ordenanza con recargo [ord] | Sí (P, desde 2023) | Sí (P, 2026) | **No encontrada** | Sí (P, foral) | Sí (S, 2025) |
| Procedimiento de declaración reglado [ord] | Sí (P, art. 7.5) | Sí (P, verificación 2021) | ? | Sí (P, art. 16 bis) | **No (bloqueado)** |
| Viviendas con indicios detectadas/año | ? | ? | ? | 4.983 cartas (2026) [ord S] | 0 |
| Inspecciones o verificaciones/año | ? | ? | ? | ? (gabinete + alegaciones) | 0 |
| Expedientes iniciados/año | ? | ? | ? | ? | 0 |
| Declaradas desocupadas/año | ? | ? | ? | 4.120 provisionales (2026) [ord S] | 0 |
| Recargadas (importe) | ? | ? | ? | ~556.000 € (2026) [ord S] | 0 |
| Alegaciones/recursos | ? | ? | ? | ~958 alegaciones, ~90% estimadas [ord S] | n/a |
| Confirmadas firmes | ? | ? | ? | ? (pendiente resolución) | 0 |
| Coste por expediente / horas | ? | ? | ? | ? | ? |
| Regla actual de selección documentada | parcial [ord P] | parcial [ord P] | ? | Sí (padrón a 1 de enero) [ord P] | no existe aún |

## Lo que el funnel ya demuestra

1. **Vitoria es el único municipio con el funnel casi completo en
   público** — porque su regla es ejecutable de oficio (padrón a 1 de
   enero + 17 exenciones): no necesita inspección de campo para la
   liquidación provisional. Su tasa pública de éxito provisional es
   4.120/4.983 = 83% de las cartas, pero con ~90% de alegaciones
   estimadas: el "rendimiento neto" real queda en duda — exactamente el
   tipo de métrica que este proyecto formaliza (accionables *firmes* por
   100 actuaciones).
2. **Santiago tiene el funnel en cero** con la ordenanza en vigor: la
   etapa "viviendas con indicios → declaradas" no tiene procedimiento.
   Es el caso de uso narrativo: capacidad normativa sin capacidad
   operativa.
3. **Terrassa y Mataró tienen todo lo previo al funnel** (universo,
   espina, procedimiento reglado) y todos los `?` en las etapas
   operativas: son los huecos exactos que la entrevista y el convenio
   deben llenar. La comparación con Lleida (control) muestra que además
   parten con mejor infraestructura de linkage (61-63% vs 52%).
4. Las tasas de conversión entre etapas (indicios→inspección→declaración→
   firmeza) son **los parámetros que alimentan la simulación de potencia y
   la calculadora económica** ya implementadas: cada `?` que se rellene
   convierte un supuesto en un dato.
