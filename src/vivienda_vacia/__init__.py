"""Infraestructura para evaluar la factibilidad de priorizar inspecciones de vivienda vacía.

Módulos:
- legal:      árbol de decisión legal (indicio -> susceptible de recargo)
- synth:      generador de datos sintéticos (viviendas, señales, expedientes)
- policies:   políticas de selección con interfaz común
- metrics:    métrica primaria y secundarias, bootstrap y permutación
- splits:     particiones temporales, agrupadas y leave-one-municipality-out
- power:      simulación de potencia estadística
- agreement:  acuerdo entre inspectores (kappa)
- economics:  calculadora de valor esperado y Monte Carlo
- scorecard:  checklist computable de go/no-go
- catalog:    catálogo de fuentes y tabla de factibilidad
"""

__version__ = "0.1.0"
