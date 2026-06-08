-- Migración: tabla ventanas_malla
-- Períodos configurables en que se habilita la importación de malla curricular.
-- Independiente de las gestiones académicas (la malla puede actualizarse cada ~4 años).
CREATE TABLE IF NOT EXISTS ventanas_malla (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    descripcion  TEXT        NOT NULL,
    fecha_inicio DATE        NOT NULL,
    fecha_fin    DATE        NOT NULL,
    activa       BOOLEAN     NOT NULL DEFAULT FALSE,
    creada_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
