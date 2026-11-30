from contextlib import contextmanager

from mysql.connector import Error
from database.conexion import conectar_bd


@contextmanager
def operacion():
    conexion = conectar_bd()
    if conexion is None:
        raise ValueError("No se pudo conectar con MySQL.")
    try:
        with conexion.cursor(dictionary=True) as cursor:
            yield cursor
        conexion.commit()
    except Error as error:
        conexion.rollback()
        raise ValueError("No se completó la operación. Revisa la conexión y la migración 002.") from error
    finally:
        conexion.close()


def leer_lista(cursor, grupo, tutor):
    cursor.execute("SELECT id_agora FROM agoras WHERE id_agora=%s AND id_tutor=%s "
                   "AND activa=1 FOR UPDATE", (grupo, tutor))
    if not cursor.fetchone():
        raise ValueError("El grupo no está disponible para tu cuenta.")
    cursor.execute("SELECT DATE(UTC_TIMESTAMP() - INTERVAL 6 HOUR) AS hoy")
    fecha = cursor.fetchone()["hoy"]
    cursor.execute("""
        SELECT p.id_pupilo, p.nombre, p.carnet, a.estado, a.observacion
          FROM inscripciones_agora i JOIN pupilos p ON p.id_pupilo=i.id_pupilo
          LEFT JOIN asistencias a ON a.id_agora=i.id_agora AND a.id_pupilo=i.id_pupilo
                                 AND a.fecha_sesion=%s
         WHERE i.id_agora=%s ORDER BY p.nombre,p.id_pupilo
    """, (fecha, grupo))
    return fecha, cursor.fetchall()


def cargar(grupo, tutor):
    with operacion() as cursor:
        return leer_lista(cursor, grupo, tutor)


def guardar(grupo, tutor, fecha, originales, cambios):
    with operacion() as cursor:
        hoy, actuales = leer_lista(cursor, grupo, tutor)
        if hoy != fecha:
            raise ValueError("Cambió el día en El Salvador. Pulsa Actualizar lista.")
        if actuales != originales or {p["id_pupilo"] for p in actuales} != set(cambios):
            raise ValueError("La lista cambió desde que la abriste. Pulsa Actualizar lista.")
        if not cambios:
            raise ValueError("El grupo está vacío.")
        filas = []
        for alumno in actuales:
            ident = alumno["id_pupilo"]
            estado, nota = cambios[ident]
            if estado not in ("Presente", "Ausente", "Tardanza") or len(nota) > 200:
                raise ValueError("Revisa el estado y la observación.")
            filas.append((grupo, ident, hoy, estado, nota or None))
        cursor.executemany("""
            INSERT INTO asistencias
                (id_agora,id_pupilo,fecha_sesion,estado,observacion,registrado_utc)
            VALUES (%s,%s,%s,%s,%s,UTC_TIMESTAMP(6))
            ON DUPLICATE KEY UPDATE estado=VALUES(estado),observacion=VALUES(observacion),
                                    registrado_utc=VALUES(registrado_utc)
        """, filas)
