from mysql.connector import Error

from database.conexion import conectar_bd


def inscribir_grupo(id_grupo, id_tutor, pupilos):
    """Inscribe toda la selección en una transacción y respeta el cupo."""
    if not pupilos:
        return False, "Marca al menos un pupilo."
    conexion = conectar_bd()
    if not conexion:
        return False, "No se pudo conectar con la base de datos."
    cursor = None
    try:
        conexion.start_transaction()
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT cupo_maximo FROM agoras "
            "WHERE id_agora = %s AND id_tutor = %s AND activa = 1 FOR UPDATE",
            (id_grupo, id_tutor),
        )
        grupo = cursor.fetchone()
        if grupo is None:
            conexion.rollback()
            return False, "El grupo ya no está disponible para este tutor."

        cursor.execute(
            "SELECT id_pupilo FROM inscripciones_agora WHERE id_agora = %s FOR UPDATE",
            (id_grupo,),
        )
        inscritos = {fila[0] for fila in cursor.fetchall()}
        nuevos = sorted(set(pupilos) - inscritos)
        disponibles = max(0, grupo[0] - len(inscritos))
        if len(nuevos) > disponibles:
            conexion.rollback()
            return False, f"Quedan {disponibles} plazas para {len(nuevos)} pupilos nuevos."
        if nuevos:
            cursor.executemany(
                "INSERT INTO inscripciones_agora (id_agora, id_pupilo, fecha_inscripcion) "
                "VALUES (%s, %s, CURRENT_DATE)",
                [(id_grupo, id_pupilo) for id_pupilo in nuevos],
            )
        conexion.commit()
        return True, f"Nuevas inscripciones: {len(nuevos)}."
    except Error as error:
        conexion.rollback()
        print(f"[DB ERROR] Inscripción de grupo: {error}")
        return False, "No se pudo guardar la inscripción. Actualiza el grupo y vuelve a intentar."
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()
