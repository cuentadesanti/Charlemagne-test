# Protocolo de visita e inspección — plantilla digital

> Base para el formulario estructurado de campo (offline-first, sin datos
> personales reales durante el prototipo). Los campos marcados con * son
> obligatorios; el registro se guarda como `inspeccion.notas_estructuradas`
> (JSON) en el modelo canónico. Inspirado en la práctica documentada
> públicamente (p. ej. Barcelona: candidatos por padrón + consumo de agua,
> trabajo de campo con 3-5 visitas en casos dudosos).

## Antes de la visita (revisión administrativa previa)

- [ ] * Vivienda identificada por referencia catastral (20 caracteres)
- [ ] * Resumen de indicios (padrón, consumos, notificaciones) revisado
- [ ] * Comprobado que no hay expediente duplicado ni causa ya conocida
- [ ] Prob. de selección registrada (si procede de muestreo, para IPW)

## Datos de la visita

| Campo | Tipo | Obligatorio |
|---|---|---|
| id_expediente | texto | * |
| fecha, hora | fecha/hora | * |
| inspector (seudónimo) | texto | * |
| nº de visita dentro del expediente | entero | * |
| franja (mañana/tarde/noche, laborable/festivo) | enum | * (debe variar entre visitas) |

## Evidencia estructurada (no solo comentarios libres)

Cada ítem con valores `sí / no / no observable`:

- Respuesta al llamar a la puerta
- Buzón: correo acumulado / desbordado / vaciado
- Contador de agua/luz visible: ¿marca actividad?
- Persianas/ventanas: estado y cambios respecto a visita anterior
- Vecino/portería consultada (sin recoger datos de terceros): indicios de uso
- Signos de obra o rehabilitación
- Signos de uso turístico (cerraduras inteligentes, cartelería)
- Vivienda inaccesible (motivo)

**Clasificación preliminar*** (enum): `indicios_ocupacion` ·
`indicios_desocupacion` · `dudoso` · `sin_acceso`

**Motivo de descarte** (si aplica, enum del diccionario de estados):
ocupación efectiva · causa justificada aparente · titular bajo umbral ·
prueba insuficiente · otro (especificar)

## Reglas del protocolo

1. **Dos o más visitas** en distintos días y franjas antes de cualquier
   clasificación de desocupación.
2. **Asignación ciega a segunda revisión**: los casos `dudoso` (y una
   muestra aleatoria del resto, ≥10%, para medir kappa) se reasignan a un
   segundo inspector que no ve la clasificación del primero.
3. El resultado solo se considera **legalmente relevante** tras contacto o
   audiencia al titular: la clasificación de campo alimenta la etiqueta
   `aparentemente desocupada`, nunca la declaración.
4. Desacuerdos y tiempos alimentan el dashboard de calidad
   (`vivienda_vacia.agreement.reporte_desacuerdo`): objetivo kappa > 0.7
   en la clasificación preliminar.
