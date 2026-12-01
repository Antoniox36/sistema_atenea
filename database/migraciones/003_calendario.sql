CREATE TABLE IF NOT EXISTS sesiones_refuerzo (
    id_sesion INT AUTO_INCREMENT PRIMARY KEY,
    id_agora INT NOT NULL,
    tema VARCHAR(160) NOT NULL,
    inicio DATETIME NOT NULL,
    fin DATETIME NOT NULL,
    INDEX idx_sesion_grupo_inicio (id_agora, inicio),
    FOREIGN KEY (id_agora) REFERENCES agoras(id_agora) ON DELETE CASCADE
) ENGINE=InnoDB;
