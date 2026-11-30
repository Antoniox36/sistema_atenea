-- Ejecutar una vez en la base de Atenea. Las filas históricas conservan NULL.
ALTER TABLE asistencias ADD COLUMN registrado_utc DATETIME(6) NULL;
