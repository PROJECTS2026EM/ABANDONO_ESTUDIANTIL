-- Agrega FK de malla_curricular a periodos_registro_malla
-- Permite saber qué período habilitó la importación de cada registro de malla.
ALTER TABLE malla_curricular
    ADD COLUMN IF NOT EXISTS periodo_registro_malla_id BIGINT
        REFERENCES periodos_registro_malla(id) ON DELETE SET NULL;
