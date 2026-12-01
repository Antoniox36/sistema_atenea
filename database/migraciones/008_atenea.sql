CREATE TABLE IF NOT EXISTS atenea_revisados (
    id_usuario INT NOT NULL,
    tipo ENUM('aviso','recurso','mensaje') NOT NULL,
    id_elemento BIGINT NOT NULL,
    PRIMARY KEY (id_usuario,tipo,id_elemento),
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
) ENGINE=InnoDB;
