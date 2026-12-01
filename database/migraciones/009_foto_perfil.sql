CREATE TABLE IF NOT EXISTS fotos_pupilo (
    id_pupilo INT PRIMARY KEY,
    imagen MEDIUMBLOB NOT NULL,
    FOREIGN KEY (id_pupilo) REFERENCES pupilos(id_pupilo) ON DELETE CASCADE
) ENGINE=InnoDB;
