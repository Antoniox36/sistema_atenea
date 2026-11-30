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
