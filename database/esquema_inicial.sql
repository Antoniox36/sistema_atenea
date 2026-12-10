-- SISTEMA ATENEA: instalación NUEVA en una base vacía.
-- Incluye las estructuras de las migraciones 001 a 009.
-- No ejecutar las migraciones 001 a 009 después de este archivo.
-- No contiene cuentas, contraseñas ni datos de demostración.
-- En una instalación existente se conservan las tablas; NO ejecutar este archivo.
-- Los CREATE TABLE fallan si una tabla existe. No fuerces la continuación ante errores.

CREATE DATABASE IF NOT EXISTS sistema_atenea
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sistema_atenea;
SET NAMES utf8mb4;

CREATE TABLE usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash CHAR(64) NOT NULL,
    rol ENUM('tutor', 'pupilo') NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Catálogo transversal de materias que reciben tutoría
CREATE TABLE materias (
    id_materia INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    area VARCHAR(80) NOT NULL
) ENGINE=InnoDB;

-- Tutores / Mentores académicos (acceso a El Partenón)
CREATE TABLE tutores (
    id_tutor INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT UNIQUE NULL,
    codigo_tutor VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    especialidad VARCHAR(120) NOT NULL,
    correo VARCHAR(120) NOT NULL,
    CONSTRAINT fk_tutor_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuarios(id_usuario) ON DELETE SET NULL
) ENGINE=InnoDB;

-- Pupilos / Estudiantes de diversas carreras y ciclos (acceso al Ágora)
CREATE TABLE pupilos (
    id_pupilo INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT UNIQUE NULL,
    carnet VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    carrera VARCHAR(120) NOT NULL,
    ciclo INT NOT NULL,
    correo VARCHAR(120) NULL,
    CONSTRAINT fk_pupilo_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuarios(id_usuario) ON DELETE SET NULL
) ENGINE=InnoDB;

-- Ágoras: Círculos de tutoría donde un tutor imparte una materia
CREATE TABLE agoras (
    id_agora INT AUTO_INCREMENT PRIMARY KEY,
    nombre_agora VARCHAR(120) NOT NULL,
    id_tutor INT NOT NULL,
    id_materia INT NOT NULL,
    horario VARCHAR(100) NOT NULL,
    cupo_maximo INT NOT NULL DEFAULT 30,
    activa TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT fk_agora_tutor FOREIGN KEY (id_tutor)
        REFERENCES tutores(id_tutor) ON DELETE CASCADE,
    CONSTRAINT fk_agora_materia FOREIGN KEY (id_materia)
        REFERENCES materias(id_materia) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Inscripción N:M de pupilos en diferentes Ágoras
CREATE TABLE inscripciones_agora (
    id_inscripcion INT AUTO_INCREMENT PRIMARY KEY,
    id_agora INT NOT NULL,
    id_pupilo INT NOT NULL,
    fecha_inscripcion DATE NOT NULL,
    UNIQUE KEY uq_agora_pupilo (id_agora, id_pupilo),
    CONSTRAINT fk_insc_agora FOREIGN KEY (id_agora)
        REFERENCES agoras(id_agora) ON DELETE CASCADE,
    CONSTRAINT fk_insc_pupilo FOREIGN KEY (id_pupilo)
        REFERENCES pupilos(id_pupilo) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Desafíos (Tareas) y control de Buzón habilitado/cerrado por el tutor
CREATE TABLE desafios (
    id_desafio INT AUTO_INCREMENT PRIMARY KEY,
    id_agora INT NOT NULL,
    titulo VARCHAR(150) NOT NULL,
    descripcion TEXT NOT NULL,
    fecha_limite DATETIME NOT NULL,
    buzon_abierto TINYINT(1) NOT NULL DEFAULT 1,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_desafio_agora FOREIGN KEY (id_agora)
        REFERENCES agoras(id_agora) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Entregas enviadas por los pupilos en el buzón del desafío
CREATE TABLE entregas_desafios (
    id_entrega INT AUTO_INCREMENT PRIMARY KEY,
    id_desafio INT NOT NULL,
    id_pupilo INT NOT NULL,
    contenido_entrega TEXT NOT NULL,
    enlace_recurso VARCHAR(255) NULL,
    fecha_entrega TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    calificacion DECIMAL(4,2) NULL,
    retroalimentacion VARCHAR(255) NULL,
    UNIQUE KEY uq_desafio_pupilo (id_desafio, id_pupilo),
    CONSTRAINT fk_entrega_desafio FOREIGN KEY (id_desafio)
        REFERENCES desafios(id_desafio) ON DELETE CASCADE,
    CONSTRAINT fk_entrega_pupilo FOREIGN KEY (id_pupilo)
        REFERENCES pupilos(id_pupilo) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Registro de asistencia por sesión de tutoría
CREATE TABLE asistencias (
    id_asistencia INT AUTO_INCREMENT PRIMARY KEY,
    id_agora INT NOT NULL,
    id_pupilo INT NOT NULL,
    fecha_sesion DATE NOT NULL,
    estado ENUM('Presente', 'Ausente', 'Tardanza') NOT NULL DEFAULT 'Presente',
    observacion VARCHAR(200) NULL,
    UNIQUE KEY uq_asistencia_sesion (id_agora, id_pupilo, fecha_sesion),
    CONSTRAINT fk_asist_agora FOREIGN KEY (id_agora)
        REFERENCES agoras(id_agora) ON DELETE CASCADE,
    CONSTRAINT fk_asist_pupilo FOREIGN KEY (id_pupilo)
        REFERENCES pupilos(id_pupilo) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Edictos (Comunicados publicados por el tutor para su Ágora)
CREATE TABLE edictos (
    id_edicto INT AUTO_INCREMENT PRIMARY KEY,
    id_agora INT NOT NULL,
    id_tutor INT NOT NULL,
    titulo VARCHAR(150) NOT NULL,
    mensaje TEXT NOT NULL,
    fecha_publicacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_edicto_agora FOREIGN KEY (id_agora)
        REFERENCES agoras(id_agora) ON DELETE CASCADE,
    CONSTRAINT fk_edicto_tutor FOREIGN KEY (id_tutor)
        REFERENCES tutores(id_tutor) ON DELETE CASCADE
) ENGINE=InnoDB;


-- Ampliaciones incluidas en el esquema completo (001 a 009).

-- 001_grupos_refuerzo.sql
-- Ejecutar una vez sobre la base de Atenea, después del esquema inicial.
ALTER TABLE agoras
    ADD COLUMN tema VARCHAR(160) NULL,
    ADD COLUMN nivel VARCHAR(60) NULL;


-- 002_hora_asistencia.sql
-- Ejecutar una vez en la base de Atenea. Las filas históricas conservan NULL.
ALTER TABLE asistencias ADD COLUMN registrado_utc DATETIME(6) NULL;


-- 003_calendario.sql
CREATE TABLE IF NOT EXISTS sesiones_refuerzo (
    id_sesion INT AUTO_INCREMENT PRIMARY KEY,
    id_agora INT NOT NULL,
    tema VARCHAR(160) NOT NULL,
    inicio DATETIME NOT NULL,
    fin DATETIME NOT NULL,
    INDEX idx_sesion_grupo_inicio (id_agora, inicio),
    FOREIGN KEY (id_agora) REFERENCES agoras(id_agora) ON DELETE CASCADE
) ENGINE=InnoDB;


-- 004_recursos.sql
CREATE TABLE IF NOT EXISTS recursos_grupo (
    id_recurso INT AUTO_INCREMENT PRIMARY KEY,
    id_agora INT NOT NULL,
    nombre VARCHAR(255) NOT NULL,
    contenido MEDIUMBLOB NOT NULL,
    huella CHAR(64) CHARACTER SET ascii NOT NULL,
    publicado DATETIME NOT NULL,
    UNIQUE KEY uq_recurso_contenido (id_agora, huella),
    FOREIGN KEY (id_agora) REFERENCES agoras(id_agora) ON DELETE CASCADE
) ENGINE=InnoDB;


-- 005_mensajes.sql
CREATE TABLE IF NOT EXISTS mensajes (
    id_mensaje BIGINT AUTO_INCREMENT PRIMARY KEY,
    emisor INT NOT NULL,
    receptor INT NOT NULL,
    cuerpo TEXT NOT NULL,
    enviado DATETIME NOT NULL,
    INDEX idx_conversacion (emisor, receptor, id_mensaje),
    INDEX idx_recepcion (receptor, emisor, id_mensaje),
    FOREIGN KEY (emisor) REFERENCES usuarios(id_usuario),
    FOREIGN KEY (receptor) REFERENCES usuarios(id_usuario)
) ENGINE=InnoDB;


-- 006_asistencia_sesiones.sql
-- Ejecutar una vez, después de 002 y 003. NULL identifica los registros diarios previos.
ALTER TABLE asistencias
    ADD COLUMN id_sesion INT NULL,
    ADD COLUMN clave_sesion INT GENERATED ALWAYS AS (COALESCE(id_sesion, 0)) STORED,
    ADD UNIQUE KEY uq_asistencia_por_lista (id_agora,id_pupilo,fecha_sesion,clave_sesion),
    ADD CONSTRAINT fk_asistencia_sesion_programada FOREIGN KEY (id_sesion)
        REFERENCES sesiones_refuerzo(id_sesion) ON DELETE RESTRICT,
    DROP INDEX uq_asistencia_sesion;


-- 007_cuentas.sql
ALTER TABLE usuarios
    MODIFY COLUMN rol ENUM('tutor','pupilo','admin') NOT NULL,
    MODIFY COLUMN password_hash VARCHAR(255) NOT NULL;


-- 008_atenea.sql
CREATE TABLE IF NOT EXISTS atenea_revisados (
    id_usuario INT NOT NULL,
    tipo ENUM('aviso','recurso','mensaje') NOT NULL,
    id_elemento BIGINT NOT NULL,
    PRIMARY KEY (id_usuario,tipo,id_elemento),
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
) ENGINE=InnoDB;


-- 009_foto_perfil.sql
CREATE TABLE IF NOT EXISTS fotos_pupilo (
    id_pupilo INT PRIMARY KEY,
    imagen MEDIUMBLOB NOT NULL,
    FOREIGN KEY (id_pupilo) REFERENCES pupilos(id_pupilo) ON DELETE CASCADE
) ENGINE=InnoDB;

