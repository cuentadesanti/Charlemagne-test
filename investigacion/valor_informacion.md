# Valor incremental de cada fuente administrativa (simulación)

**Generado por `scripts/valor_informacion.py`** (universo sintético,
evaluación leave-one-municipality-out, presupuesto 100
inspecciones, semilla 20260717, IC bootstrap por barrios). Los
escenarios E1-E4 usan reglas transparentes (sin outcomes no hay nada
que entrenar); E5 entrena con expedientes; E6 añade el cribado legal
que solo el padrón del IBI hace posible.

| Escenario | Accionables/100 | IC 95% |
|---|---|---|
| Solo datos abiertos (catastro, licencias) | 3.0 | [0.0, 7.1] |
| + padrón del IBI (cartera y cambios de titular) | 4.0 | [0.0, 9.3] |
| + padrón de habitantes | 20.0 | [14.1, 25.0] |
| + agua, contratos y notificaciones | 31.0 | [26.1, 37.2] |
| + expedientes históricos (modelo entrenado) | 40.0 | [33.0, 47.5] |
| + reglas jurídicas de accionabilidad (cribado titular ≥4) | 40.0 | [33.0, 47.5] |

## Lectura

1. Los datos abiertos solos (E1) no ordenan: el ranking es
   indistinguible del azar. La espina dorsal pública construye el
   *universo*, no la *señal*.
2. Los saltos grandes llegan con los datos municipales internos
   (padrón, agua) y con los expedientes que permiten entrenar y
   calibrar (E5).
3. El cribado legal explícito (E6) no añade ganancia de ranking
   sobre E5 en esta simulación: el modelo entrenado ya aprende el
   umbral de titularidad de los datos. Su valor es de otra clase —
   garantía jurídica y explicabilidad (ninguna vivienda no accionable
   puede colarse en la lista) — y se volvería ganancia de ranking
   si el modelo fuera peor o la señal de titularidad más débil.
4. Esto es una simulación con datos sintéticos: su función es
   estructurar la petición al municipio como una intervención
   incremental y medible (cada convenio de datos tiene un valor
   esperado concreto), no estimar los números reales.
