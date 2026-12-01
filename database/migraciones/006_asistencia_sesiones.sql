-- Ejecutar una vez, después de 002 y 003. NULL identifica los registros diarios previos.
ALTER TABLE asistencias
    ADD COLUMN id_sesion INT NULL,
    ADD COLUMN clave_sesion INT GENERATED ALWAYS AS (COALESCE(id_sesion, 0)) STORED,
    ADD UNIQUE KEY uq_asistencia_por_lista (id_agora,id_pupilo,fecha_sesion,clave_sesion),
    ADD CONSTRAINT fk_asistencia_sesion_programada FOREIGN KEY (id_sesion)
        REFERENCES sesiones_refuerzo(id_sesion) ON DELETE RESTRICT,
    DROP INDEX uq_asistencia_sesion;
