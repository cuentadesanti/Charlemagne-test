# Cómo representa Catastro el parque inmobiliario

Respuesta a la pregunta de diseño: **¿existe un universo de decisiones
identificable a nivel vivienda?** La unidad de análisis debe ser el inmueble
residencial susceptible de inspección, no la parcela, el edificio ni la
sección censal.

## Jerarquía de objetos catastrales

| Objeto | Qué es | Identificador |
|---|---|---|
| **Parcela catastral** (finca) | El recinto de suelo. Puede contener varios edificios y decenas de inmuebles. | Referencia catastral de finca: **14 caracteres** |
| **Construcción / edificio** | Volumen construido dentro de la parcela. | No tiene referencia propia; en INSPIRE BU lleva un `gml:id` derivado de la parcela |
| **Bien inmueble** | La unidad jurídico-tributaria: cada vivienda, local, garaje o trastero con valoración propia. **Es la aproximación catastral a "una vivienda".** | Referencia catastral completa: **20 caracteres** = 14 (finca) + 4 (cargo: identifica el inmueble dentro de la finca) + 2 (dígitos de control) |
| **Local / elemento constructivo** | Desglose físico de cada bien inmueble (registro tipo 14 del formato CAT). | Referencia + orden interno |

Consecuencia directa para el proyecto: **la referencia catastral de 20
caracteres identifica la unidad residencial**. Una parcela (14 caracteres)
puede contener decenas de viviendas con estados de ocupación distintos, por
lo que cualquier dato disponible solo a nivel de parcela o edificio necesita
desagregarse o tratarse como covariable de contexto.

## Qué publica cada canal de datos abiertos

### INSPIRE (descargas ATOM por municipio, GML)

- **BU (Buildings)**: geometría de edificios y partes de edificio, año de
  construcción, nº de plantas y el atributo `numberOfDwellings`.
  **Granularidad: edificio.** No hay una feature por vivienda; sirve para
  construir el denominador (cuántas viviendas hay en cada edificio) y
  características físicas de contexto.
- **CP (Cadastral Parcels)**: geometría y referencia de parcelas (14
  caracteres). Granularidad: parcela.
- **AD (Addresses)**: direcciones georreferenciadas (portal/número).
  Granularidad: acceso/portal, no puerta.

Los feeds son anidados: nacional → provincial → ZIP GML por municipio
(`scripts/descargar_catastro.py` los recorre y cuenta elementos con
`--resumen`, que es la comprobación programática de granularidad).

### Servicios libres OVC (Sede del Catastro)

- `Consulta_DNP` / `Consulta_DNPRC`: para una referencia catastral devuelve
  los bienes inmuebles de la finca con **uso, superficie, año, planta y
  puerta**. Es la única vía abierta que baja a la unidad de 20 caracteres,
  con límites de volumen de consulta.
- `Consulta_RCCOOR`: referencia catastral a partir de coordenadas.

### Lo que NO contienen los datos abiertos

- **Titularidad** (protegida: solo accesible para titulares catastrales o
  administraciones con habilitación).
- **Valor catastral** (protegido).
- **Ocupación** (Catastro no la registra en ningún caso).
- **Histórico**: las descargas reflejan el estado vigente.

Por eso los datos abiertos de Catastro **no sustituyen el padrón del IBI
municipal**: el padrón tributario aporta el titular (seudonimizable), el
número de viviendas por titular (umbral legal) y el enlace estable con la
recaudación. Catastro aporta el esqueleto físico-geográfico del universo.

## Estrategia de enlace (linkage)

1. **Clave preferente**: referencia catastral de 20 caracteres (IBI ↔
   Catastro es directo; el recibo de IBI la incluye).
2. **Clave secundaria**: dirección normalizada (vía, número, bloque,
   escalera, planta, puerta) para padrón de habitantes, contratos de agua y
   registros autonómicos que no traen referencia catastral.
3. La tasa de correspondencia entre direcciones de Catastro (AD), callejero
   municipal y padrón es una métrica de factibilidad de primer orden:
   el criterio de go/no-go exige ≥80% de registros enlazables de forma
   inequívoca a una unidad residencial (`vivienda_vacia.scorecard`).

El modelo de datos canónico (`schemas/modelo_canonico.sql`) refleja esta
jerarquía: `parcela → edificio → unidad_construida (vista vivienda) →
titularidad`, con `direccion` como entidad propia para el linkage.
