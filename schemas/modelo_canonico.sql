-- Modelo de datos canónico para el sistema de priorización de inspecciones
-- de vivienda vacía. La unidad de análisis es la VIVIENDA (inmueble
-- residencial susceptible de inspección), no la parcela ni la sección censal.
--
-- Convenciones:
--  * Identificadores seudónimos para titulares (nunca NIF/nombre en claro).
--  * Todo hecho con vigencia temporal lleva fecha_inicio / fecha_fin.
--  * La referencia catastral de bien inmueble (20 caracteres) es la clave
--    de enlace preferente con Catastro; el id interno municipal es la clave
--    primaria operativa.

PRAGMA foreign_keys = ON;

CREATE TABLE municipio (
    id              INTEGER PRIMARY KEY,
    codigo_ine      TEXT NOT NULL UNIQUE,      -- 5 dígitos INE
    nombre          TEXT NOT NULL,
    provincia       TEXT,
    comunidad       TEXT,
    poblacion       INTEGER,
    parque_viviendas INTEGER
);

CREATE TABLE parcela (
    id              INTEGER PRIMARY KEY,
    municipio_id    INTEGER NOT NULL REFERENCES municipio(id),
    ref_catastral_parcela TEXT NOT NULL,       -- 14 caracteres (finca)
    geometria_wkt   TEXT,                      -- de INSPIRE CP
    UNIQUE (municipio_id, ref_catastral_parcela)
);

CREATE TABLE edificio (
    id              INTEGER PRIMARY KEY,
    parcela_id      INTEGER NOT NULL REFERENCES parcela(id),
    anio_construccion INTEGER,
    num_plantas     INTEGER,
    num_viviendas   INTEGER,                   -- numberOfDwellings de INSPIRE BU
    geometria_wkt   TEXT
);

CREATE TABLE direccion (
    id              INTEGER PRIMARY KEY,
    municipio_id    INTEGER NOT NULL REFERENCES municipio(id),
    via             TEXT,
    numero          TEXT,
    bloque          TEXT,
    escalera        TEXT,
    planta          TEXT,
    puerta          TEXT,
    codigo_postal   TEXT,
    normalizada     TEXT,                      -- forma canónica para linkage
    fuente          TEXT                       -- catastro | callejero | padron
);

-- Unidad construida: cada bien inmueble dentro de una parcela (viviendas,
-- locales, garajes...). "vivienda" es la vista filtrada a uso residencial.
CREATE TABLE unidad_construida (
    id              INTEGER PRIMARY KEY,
    edificio_id     INTEGER REFERENCES edificio(id),
    parcela_id      INTEGER NOT NULL REFERENCES parcela(id),
    direccion_id    INTEGER REFERENCES direccion(id),
    ref_catastral   TEXT UNIQUE,               -- 20 caracteres (bien inmueble)
    uso             TEXT NOT NULL,             -- residencial | comercial | ...
    superficie_m2   REAL,
    planta          TEXT,
    puerta          TEXT
);

CREATE TABLE titular (
    id              INTEGER PRIMARY KEY,
    seudonimo       TEXT NOT NULL UNIQUE,      -- hash con sal gestionada por el municipio
    tipo            TEXT,                      -- fisica | juridica | entidad_financiera | publica
    num_viviendas_municipio INTEGER,           -- para el umbral legal
    num_viviendas_total INTEGER
);

CREATE TABLE titularidad (
    unidad_id       INTEGER NOT NULL REFERENCES unidad_construida(id),
    titular_id      INTEGER NOT NULL REFERENCES titular(id),
    fecha_inicio    TEXT NOT NULL,
    fecha_fin       TEXT,                      -- NULL = vigente
    PRIMARY KEY (unidad_id, titular_id, fecha_inicio)
);

-- Vista operativa: la unidad de análisis del proyecto.
CREATE VIEW vivienda AS
SELECT u.*
FROM unidad_construida u
WHERE u.uso = 'residencial';

-- Indicadores mensuales de ocupación (padron, agua, electricidad...),
-- una fila por vivienda, indicador y mes. Seudonimizados y minimizados.
CREATE TABLE indicador_mensual (
    unidad_id       INTEGER NOT NULL REFERENCES unidad_construida(id),
    indicador       TEXT NOT NULL,             -- padron_personas | agua_m3 | luz_kwh | contrato_agua | ...
    mes             TEXT NOT NULL,             -- YYYY-MM
    valor           REAL,
    fuente          TEXT,
    PRIMARY KEY (unidad_id, indicador, mes)
);

-- Eventos administrativos puntuales (licencias, notificaciones, fianzas...).
CREATE TABLE evento (
    id              INTEGER PRIMARY KEY,
    unidad_id       INTEGER NOT NULL REFERENCES unidad_construida(id),
    tipo            TEXT NOT NULL,             -- licencia_turistica | licencia_obras | notif_devuelta |
                                               -- fianza_deposito | orden_inhabitabilidad | anuncio_mercado | ...
    fecha           TEXT NOT NULL,
    detalle         TEXT,
    fuente          TEXT
);

CREATE TABLE expediente (
    id              INTEGER PRIMARY KEY,
    unidad_id       INTEGER NOT NULL REFERENCES unidad_construida(id),
    fecha_apertura  TEXT NOT NULL,
    motivo_seleccion TEXT,                     -- denuncia | regla_padron | modelo | aleatorio | ...
    p_seleccion     REAL,                      -- prob. de inclusión si hubo muestreo (para IPW)
    estado          TEXT NOT NULL DEFAULT 'abierto',
                    -- ver schemas/expediente_estados.yaml
    fecha_cierre    TEXT,
    horas_personal  REAL
);

CREATE TABLE inspeccion (
    id              INTEGER PRIMARY KEY,
    expediente_id   INTEGER NOT NULL REFERENCES expediente(id),
    fecha           TEXT NOT NULL,
    hora            TEXT,
    inspector_seudonimo TEXT NOT NULL,
    resultado       TEXT NOT NULL,             -- indicios_ocupacion | indicios_desocupacion | sin_acceso | dudoso
    segunda_revision INTEGER DEFAULT 0,        -- 1 si revisada por segunda persona
    notas_estructuradas TEXT                   -- JSON con campos del protocolo de visita
);

CREATE TABLE evidencia (
    id              INTEGER PRIMARY KEY,
    expediente_id   INTEGER NOT NULL REFERENCES expediente(id),
    tipo            TEXT NOT NULL,             -- padron | consumo_agua | consumo_luz | acta_visita |
                                               -- alegacion_titular | fotografia | otra
    fecha           TEXT,
    admisible_prueba INTEGER,                  -- 1 si sirve para declarar, 0 si solo para priorizar
    referencia      TEXT
);

CREATE TABLE resolucion (
    id              INTEGER PRIMARY KEY,
    expediente_id   INTEGER NOT NULL UNIQUE REFERENCES expediente(id),
    fecha           TEXT NOT NULL,
    decision        TEXT NOT NULL,             -- declarada_desocupada | archivado | causa_justificada | ...
    causa_justificada TEXT,                    -- ver legal.CAUSAS_JUSTIFICADAS
    audiencia_realizada INTEGER NOT NULL DEFAULT 0,
    recargo_pct     REAL,
    recurso         INTEGER DEFAULT 0,
    resultado_recurso TEXT                     -- confirmada | anulada | pendiente
);

CREATE INDEX ix_indicador_unidad ON indicador_mensual(unidad_id, indicador);
CREATE INDEX ix_evento_unidad ON evento(unidad_id, tipo);
CREATE INDEX ix_expediente_unidad ON expediente(unidad_id);
