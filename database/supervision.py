from database.cuentas import administracion


def grupos():
    with administracion() as cursor:
        cursor.execute("""
            SELECT a.id_agora, a.nombre_agora, a.tema, a.nivel, a.horario,
                   a.activa, a.cupo_maximo, m.nombre AS materia, t.nombre AS tutor,
                   (SELECT COUNT(*) FROM inscripciones_agora i
                    WHERE i.id_agora=a.id_agora) AS inscritos
            FROM agoras a
            JOIN materias m ON m.id_materia=a.id_materia
            JOIN tutores t ON t.id_tutor=a.id_tutor
            ORDER BY a.nombre_agora, a.id_agora
        """)
        return cursor.fetchall()


def participantes(id_agora):
    with administracion() as cursor:
        cursor.execute("""
            SELECT p.nombre, p.carnet, p.carrera, p.ciclo
            FROM inscripciones_agora i
            JOIN pupilos p ON p.id_pupilo=i.id_pupilo
            WHERE i.id_agora=%s
            ORDER BY p.nombre, p.carnet
        """, (id_agora,))
        return cursor.fetchall()
