ALTER TABLE usuarios
    MODIFY COLUMN rol ENUM('tutor','pupilo','admin') NOT NULL,
    MODIFY COLUMN password_hash VARCHAR(255) NOT NULL;
