# Guía semiestructurada de entrevista — auditoría de viabilidad institucional

**Municipio:** ______________ **Fecha:** ______ **Entrevistador/a:** ______
**Perfil entrevistado** (marcar): Hacienda municipal · Vivienda/Urbanismo ·
Inspección · Servicios jurídicos · Padrón · Catastro/gestión tributaria ·
DPD · Empresa/concesionaria de agua

> Registrar las respuestas en una ficha conforme a
> `schemas/municipio.schema.json` (bloque `proceso_actual`). Duración
> objetivo: 45-60 min. Las preguntas entre corchetes son sondas de
> seguimiento, no obligatorias.

## A. Proceso actual (todos los perfiles)

1. ¿Cómo surge actualmente un candidato a inspección de vivienda vacía?
   [¿Denuncia, cruce de padrón, campaña, azar? ¿Quién decide?]
2. ¿Qué información ve el inspector **antes** de la visita?
   [¿Ficha? ¿Historial de consumos? ¿Solo la dirección?]
3. ¿Cuántos casos se investigan al año? [¿Y cuántos les gustaría poder investigar?]
4. ¿Cuántas visitas requiere un expediente típico? [¿Y uno dudoso?]
5. ¿Qué proporción de expedientes termina en declaración de desocupación?
6. ¿Cuáles son las razones más frecuentes para descartar un caso?
   [ocupación efectiva, causa justificada, titular bajo umbral, prueba insuficiente]
7. ¿Cuántos expedientes son recurridos? ¿Cuántos anulados? [¿Por qué motivo?]

## B. Costes y tolerancias (Hacienda, jurídicos, inspección)

8. ¿Qué costo político o jurídico consideran tolerable?
   [¿Qué pasó la última vez que un expediente salió mal?]
9. ¿Pueden expresar un límite de falsos positivos? [p. ej. "no más de X
   expedientes anulados al año", "ningún titular vulnerable señalado"]
10. ¿Cuánto cuesta (horas, euros) un expediente completo? ¿Y una visita?

## C. Datos e identificadores (Padrón, Catastro/tributaria, agua, DPD)

11. ¿Qué datos pueden utilizar **legalmente** para priorizar, aunque no
    puedan publicarlos? [padrón, IBI, agua, luz, fianzas, licencias]
12. ¿Existe un identificador común entre padrón, Catastro, agua, IBI e
    inspecciones? [¿Referencia catastral en el recibo de agua? ¿Dirección
    normalizada? ¿Qué % de registros casa?]
13. ¿Qué historial conservan y con qué profundidad temporal? [¿24-36 meses
    de consumos? ¿Altas/bajas de padrón con fecha?]
14. ¿Los resultados de inspecciones pasadas están digitalizados y
    estructurados? [¿Se puede reconstruir quién era elegible cuando se
    seleccionó cada caso?]
15. (DPD) ¿Qué base jurídica ven para el cruce? ¿EIPD hecha o prevista?

## D. Voluntad y capacidad (dirección de área)

16. ¿Usarían un ranking probabilístico para ordenar inspecciones si viene
    con explicación por indicios y opción de abstención?
17. ¿Quién validaría el proceso y los costes? [nombre del rol, no persona]
18. ¿Sería posible una evaluación retrospectiva con expedientes cerrados?
19. ¿Firmarían una carta de interés no vinculante? (plantilla en
    `docs/plantillas/carta_interes.md`)

## Cierre

- Pedir: ordenanza vigente, memoria anual, nº de expedientes/año,
  ejemplo de expediente anonimizado (si es posible).
- Registrar en la ficha los campos `metricas_scorecard` que hayan quedado
  respondidos, y el estado (verde/ámbar/rojo/desconocido) se recalcula con
  `vivienda_vacia.scorecard`.
