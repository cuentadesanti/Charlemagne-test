"""Checklist computable de go/no-go y scorecard de viabilidad municipal.

Convierte los criterios de la sección 6 del documento de factibilidad en un
checklist con estados VERDE / ÁMBAR / ROJO / DESCONOCIDO, calculable
inicialmente con información pública y actualizable con datos municipales.
Genera un reporte HTML autocontenido.
"""

from __future__ import annotations

import html
from dataclasses import dataclass, field
from typing import Callable

VERDE, AMBAR, ROJO, DESCONOCIDO = "verde", "ambar", "rojo", "desconocido"
_COLORES = {VERDE: "#1a7f37", AMBAR: "#b58900", ROJO: "#c0392b", DESCONOCIDO: "#7f8c8d"}
_ETIQUETAS = {VERDE: "VERDE", AMBAR: "ÁMBAR", ROJO: "ROJO", DESCONOCIDO: "DESCONOCIDO"}


@dataclass
class Criterio:
    clave: str
    descripcion: str
    evaluador: Callable[[dict], str]   # dict de datos -> estado
    evidencia: Callable[[dict], str] = field(default=lambda d: "")


def _umbral(clave: str, verde: float, ambar: float, mayor_es_mejor: bool = True):
    def ev(d: dict) -> str:
        v = d.get(clave)
        if v is None:
            return DESCONOCIDO
        if mayor_es_mejor:
            return VERDE if v >= verde else AMBAR if v >= ambar else ROJO
        return VERDE if v <= verde else AMBAR if v <= ambar else ROJO
    return ev


def _booleano(clave: str):
    def ev(d: dict) -> str:
        v = d.get(clave)
        if v is None:
            return DESCONOCIDO
        return VERDE if v else ROJO
    return ev


def criterios_go_no_go() -> list[Criterio]:
    """Los ocho criterios de 'seguir con la propuesta empírica'."""
    return [
        Criterio("acceso_expedientes",
                 "Al menos un municipio ofrece acceso a expedientes y datos seudonimizados",
                 _booleano("acceso_expedientes")),
        Criterio("tasa_linkage",
                 "≥80% de los registros enlazables de forma inequívoca a una unidad residencial",
                 _umbral("tasa_linkage", 0.80, 0.65),
                 lambda d: f"tasa observada: {d.get('tasa_linkage')}"),
        Criterio("cobertura_indicadores",
                 "≥70% de los candidatos con dos indicadores independientes de ocupación",
                 _umbral("cobertura_indicadores", 0.70, 0.50),
                 lambda d: f"cobertura observada: {d.get('cobertura_indicadores')}"),
        Criterio("n_expedientes",
                 "≥500 resultados históricos (o posibilidad realista de muestra equivalente)",
                 _umbral("n_expedientes", 500, 250),
                 lambda d: f"expedientes con resultado: {d.get('n_expedientes')}"),
        Criterio("n_positivos",
                 "≥100 casos positivos legalmente accionables",
                 _umbral("n_positivos", 100, 50),
                 lambda d: f"positivos: {d.get('n_positivos')}"),
        Criterio("baseline_supera_aleatoria",
                 "La regla baseline supera claramente la selección aleatoria",
                 _booleano("baseline_supera_aleatoria")),
        Criterio("tolerancia_fp_definida",
                 "Servicios jurídicos pueden definir un coste o tolerancia de falsos positivos",
                 _booleano("tolerancia_fp_definida")),
        Criterio("ranking_accionable",
                 "El municipio considera accionable el ranking resultante",
                 _booleano("ranking_accionable")),
    ]


def criterios_viabilidad_institucional() -> list[Criterio]:
    """Rúbrica preliminar calculable con información pública."""
    return [
        Criterio("ordenanza_aprobada", "Ordenanza de recargo del IBI aprobada",
                 _booleano("ordenanza_aprobada")),
        Criterio("voluntad_politica", "Evidencia pública de voluntad política (pleno, presupuesto, prensa)",
                 _booleano("voluntad_politica")),
        Criterio("parque_residencial", "Parque residencial ≥20.000 viviendas (≥8.000 ámbar)",
                 _umbral("parque_residencial", 20_000, 8_000)),
        Criterio("datos_abiertos", "Portal de datos abiertos con datasets de vivienda/padrón",
                 _booleano("datos_abiertos")),
        Criterio("empresa_municipal_vivienda", "Existe empresa municipal de vivienda",
                 _booleano("empresa_municipal_vivienda")),
        Criterio("capacidad_inspectora", "Unidad de inspección con ≥2 efectivos (1 ámbar)",
                 _umbral("capacidad_inspectora", 2, 1)),
        Criterio("experiencia_previa", "Experiencia previa en programas de vivienda vacía",
                 _booleano("experiencia_previa")),
        Criterio("colaboracion_academica", "Colaboraciones académicas o pilotos de datos previos",
                 _booleano("colaboracion_academica")),
    ]


def evaluar_scorecard(datos: dict, criterios: list[Criterio] | None = None) -> dict:
    """Evalúa el checklist. `datos` puede ser parcial: lo ausente queda DESCONOCIDO."""
    criterios = criterios or criterios_go_no_go()
    filas = []
    for c in criterios:
        estado = c.evaluador(datos)
        filas.append({
            "clave": c.clave,
            "descripcion": c.descripcion,
            "estado": estado,
            "evidencia": c.evidencia(datos),
        })
    n = {e: sum(1 for f in filas if f["estado"] == e) for e in _COLORES}
    if n[ROJO] > 0:
        veredicto = "NO-GO (criterios en rojo): reformular como Track B"
    elif n[DESCONOCIDO] > 2:
        veredicto = "INSUFICIENTE: completar auditoría antes de decidir"
    elif n[AMBAR] > 0:
        veredicto = "GO CONDICIONAL: resolver los criterios en ámbar"
    else:
        veredicto = "GO: seguir con la propuesta empírica (Track A)"
    return {"criterios": filas, "conteos": n, "veredicto": veredicto,
            "score": (n[VERDE] + 0.5 * n[AMBAR]) / len(filas)}


def render_html(resultado: dict, titulo: str = "Scorecard de viabilidad") -> str:
    """Reporte HTML autocontenido del scorecard."""
    filas = "\n".join(
        f"<tr><td>{html.escape(f['descripcion'])}</td>"
        f"<td><span style='color:{_COLORES[f['estado']]};font-weight:700'>"
        f"{_ETIQUETAS[f['estado']]}</span></td>"
        f"<td>{html.escape(f['evidencia'] or '')}</td></tr>"
        for f in resultado["criterios"]
    )
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>{html.escape(titulo)}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ddd;padding:.5rem;text-align:left}}
th{{background:#f5f5f5}}</style></head><body>
<h1>{html.escape(titulo)}</h1>
<p><strong>Veredicto:</strong> {html.escape(resultado['veredicto'])}<br>
<strong>Score:</strong> {resultado['score']:.2f} &nbsp;
(verde: {resultado['conteos']['verde']}, ámbar: {resultado['conteos']['ambar']},
rojo: {resultado['conteos']['rojo']}, desconocido: {resultado['conteos']['desconocido']})</p>
<table><tr><th>Criterio</th><th>Estado</th><th>Evidencia</th></tr>
{filas}
</table>
<p style="color:#666;font-size:.85rem">Generado automáticamente por vivienda_vacia.scorecard.
Los criterios provienen de la sección de go/no-go del documento de factibilidad.</p>
</body></html>"""
