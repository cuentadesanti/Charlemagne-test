# Documentación de privacidad

## Principios de diseño

1. **La unidad con datos personales nunca sale del ayuntamiento.** El
   sistema se diseña para ejecutarse sobre infraestructura municipal; el
   equipo investigador trabaja con extractos seudonimizados.
2. **Seudonimización en origen**: titulares identificados por hash con sal
   custodiada por el municipio (`titular.seudonimo` en el modelo canónico);
   inspectores igualmente seudonimizados. Nunca NIF, nombre ni contacto en
   los datos analíticos.
3. **Minimización**: los indicadores mensuales se reducen a lo necesario
   para las features (p. ej. `personas_empadronadas` como entero, no la
   composición del hogar; consumo como m³/kWh, no el detalle horario).
4. **Human in the loop, por diseño y por derecho**: art. 22 RGPD. El
   sistema produce un ranking con explicaciones por indicios revisables y
   una banda de abstención hacia revisión humana; la declaración exige
   procedimiento con audiencia (art. 72.4 TRLRHL).
5. **Sin scraping jurídicamente dudoso**: la categoría `problematico` del
   catálogo queda excluida del prototipo (ver matriz jurídica).
6. **Prototipo sin datos personales reales**: todo el desarrollo se hace
   sobre el generador sintético; la app de campo y los formularios de
   inspección se prueban sin personas reales.

## Base jurídica y obligaciones

| Aspecto | Tratamiento propuesto |
|---|---|
| Base jurídica | Art. 6.1.e RGPD (interés público, poderes del art. 72.4 TRLRHL + ordenanza) |
| EIPD | Necesaria antes de cruzar padrón + IBI + suministros (art. 35 RGPD): evaluación sistemática y a gran escala |
| DPD | Consulta previa obligatoria; entrevista específica en la auditoría institucional |
| Terceros (agua/luz) | Convenio con habilitación expresa; los consumos son indicio legalmente admitido, pero el acceso al microdato exige título habilitante |
| Retención | Solo la ventana necesaria para features (24-36 meses) + expedientes según normativa de archivo |
| Derechos | Los interesados conservan acceso/rectificación ante el ayuntamiento; el ranking no es decisión, es priorización interna |

## Qué puede publicarse

- Código, esquemas, catálogo de fuentes, métricas agregadas y el scorecard:
  **sí** (este repositorio).
- Rankings, scores o indicios por vivienda concreta: **nunca**, ni siquiera
  seudonimizados (riesgo de reidentificación por dirección).
- Resultados por barrio/sección: solo con k-anonimato razonable y acuerdo
  del municipio.
