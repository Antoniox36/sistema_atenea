-- Ejecutar una vez sobre la base de Atenea, después del esquema inicial.
ALTER TABLE agoras
    ADD COLUMN tema VARCHAR(160) NULL,
    ADD COLUMN nivel VARCHAR(60) NULL;
