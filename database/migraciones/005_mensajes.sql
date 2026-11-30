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
