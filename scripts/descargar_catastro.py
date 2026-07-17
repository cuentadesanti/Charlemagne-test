#!/usr/bin/env python3
"""Pipeline de descarga de datos INSPIRE de Catastro por municipio.

Los datos abiertos de Catastro se publican como feeds ATOM anidados:
un feed nacional por tema (BU edificios, CP parcelas, AD direcciones) que
enlaza un feed por provincia, que a su vez enlaza un ZIP (GML) por municipio.

Uso:
    python scripts/descargar_catastro.py --tema BU --provincia 08 \
        --municipio Barcelona --destino data/catastro

Registra checksum SHA-256, fecha y URL de cada descarga en un manifiesto
JSON (catálogo reproducible). Tras descargar, `resumen_gml` cuenta cuántos
edificios y viviendas (numberOfDwellings) contiene el GML: la comprobación
programática de granularidad que pide el documento de factibilidad.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

FEEDS = {
    "BU": "https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml",
    "CP": "https://www.catastro.hacienda.gob.es/INSPIRE/CadastralParcels/ES.SDGC.CP.atom.xml",
    "AD": "https://www.catastro.hacienda.gob.es/INSPIRE/Addresses/ES.SDGC.AD.atom.xml",
}
ATOM = "{http://www.w3.org/2005/Atom}"


def _leer(url: str) -> bytes:
    # los feeds de Catastro contienen rutas con espacios y acentos sin escapar
    url = urllib.parse.quote(url, safe=":/?&=%")
    req = urllib.request.Request(url, headers={"User-Agent": "vivienda-vacia/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def entradas_atom(url: str) -> list[dict]:
    root = ET.fromstring(_leer(url))
    out = []
    for e in root.iter(f"{ATOM}entry"):
        titulo = (e.findtext(f"{ATOM}title") or "").strip()
        enlace = e.find(f"{ATOM}link")
        href = enlace.get("href") if enlace is not None else None
        if href:
            out.append({"titulo": titulo, "href": href})
    return out


def descargar_municipio(tema: str, provincia: str, municipio: str, destino: Path) -> Path:
    """Navega feed nacional -> provincial -> ZIP municipal y lo descarga."""
    provincial = [e for e in entradas_atom(FEEDS[tema])
                  if re.search(rf"\b{provincia}\b", e["titulo"]) or provincia in e["href"]]
    if not provincial:
        raise SystemExit(f"provincia {provincia!r} no encontrada en el feed {tema}")
    municipales = entradas_atom(provincial[0]["href"])
    # los títulos son "NNNNN-NOMBRE <tema>"; preferir coincidencia exacta del nombre
    def nombre(e):
        n = e["titulo"].split("-", 1)[-1].strip().lower()
        return re.sub(r"\s+(buildings|cadastral parcels|addresses)$", "", n)
    exactos = [e for e in municipales if nombre(e) == municipio.lower()]
    objetivo = exactos or [e for e in municipales if municipio.lower() in nombre(e)]
    if not objetivo:
        disponibles = ", ".join(e["titulo"] for e in municipales[:10])
        raise SystemExit(f"municipio {municipio!r} no encontrado; primeros: {disponibles}")
    url = objetivo[0]["href"]
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / Path(url.split("?")[0]).name
    datos = _leer(url)
    ruta.write_bytes(datos)
    _registrar_manifiesto(destino, tema, url, ruta, datos)
    return ruta


def _registrar_manifiesto(destino: Path, tema: str, url: str, ruta: Path, datos: bytes) -> None:
    manifiesto = destino / "manifiesto.json"
    registro = json.loads(manifiesto.read_text()) if manifiesto.exists() else []
    registro.append({
        "tema": tema,
        "url": url,
        "archivo": ruta.name,
        "sha256": hashlib.sha256(datos).hexdigest(),
        "bytes": len(datos),
        "descargado": datetime.now(timezone.utc).isoformat(),
    })
    manifiesto.write_text(json.dumps(registro, indent=2, ensure_ascii=False))


def resumen_gml(ruta_zip: Path) -> dict:
    """Cuenta elementos y viviendas declaradas en un ZIP GML de Catastro.

    Responde programáticamente a la pregunta de granularidad: INSPIRE BU
    publica edificios (con atributo numberOfDwellings), no viviendas
    individuales.
    """
    conteo: dict[str, int] = {}
    viviendas = 0
    with zipfile.ZipFile(ruta_zip) as z:
        for nombre in z.namelist():
            if not nombre.endswith(".gml"):
                continue
            with z.open(nombre) as f:
                for _, el in ET.iterparse(f):
                    tag = el.tag.split("}")[-1]
                    if tag in ("Building", "BuildingPart", "CadastralParcel", "Address"):
                        conteo[tag] = conteo.get(tag, 0) + 1
                    if tag == "numberOfDwellings" and el.text:
                        viviendas += int(el.text)
                    el.clear()
    conteo["numberOfDwellings_total"] = viviendas
    return conteo


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tema", choices=FEEDS, default="BU")
    p.add_argument("--provincia", required=True, help="código o nombre de provincia, p. ej. 08")
    p.add_argument("--municipio", required=True)
    p.add_argument("--destino", type=Path, default=Path("data/catastro"))
    p.add_argument("--resumen", action="store_true", help="contar elementos del GML tras descargar")
    a = p.parse_args(argv)
    ruta = descargar_municipio(a.tema, a.provincia, a.municipio, a.destino)
    print(f"descargado: {ruta}")
    if a.resumen:
        print(json.dumps(resumen_gml(ruta), indent=2))


if __name__ == "__main__":
    sys.exit(main())
