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
        raise ValueError("No se completó la operación. Revisa la conexión y la migración 006.") from error
    finally:
        conexion.close()


def sesiones_hoy(grupo, tutor):
    with operacion() as cursor:
        cursor.execute("""
            SELECT s.id_sesion,s.tema,s.inicio,s.fin FROM sesiones_refuerzo s
            JOIN agoras a ON a.id_agora=s.id_agora
            WHERE a.id_agora=%s AND a.id_tutor=%s AND a.activa=1
              AND DATE(s.inicio)=DATE(UTC_TIMESTAMP() - INTERVAL 6 HOUR)
            ORDER BY s.inicio,s.id_sesion
        """, (grupo,tutor))
        return cursor.fetchall()


def leer_lista(cursor, grupo, tutor, sesion):
    cursor.execute("SELECT id_agora FROM agoras WHERE id_agora=%s AND id_tutor=%s "
                   "AND activa=1 FOR UPDATE", (grupo, tutor))
    if not cursor.fetchone():
        raise ValueError("El grupo no está disponible para tu cuenta.")
    cursor.execute("SELECT DATE(UTC_TIMESTAMP() - INTERVAL 6 HOUR) AS hoy")
    fecha = cursor.fetchone()["hoy"]
    cursor.execute("SELECT id_sesion FROM sesiones_refuerzo WHERE id_agora=%s "
                   "AND DATE(inicio)=%s FOR UPDATE", (grupo, fecha))
    sesiones = {fila["id_sesion"] for fila in cursor.fetchall()}
    if (sesion is None and sesiones) or (sesion is not None and sesion not in sesiones):
        raise ValueError("La sesión seleccionada no corresponde a este grupo y día. Actualiza la lista.")
    cursor.execute("""
        SELECT p.id_pupilo, p.nombre, p.carnet, a.estado, a.observacion
          FROM inscripciones_agora i JOIN pupilos p ON p.id_pupilo=i.id_pupilo
          LEFT JOIN asistencias a ON a.id_agora=i.id_agora AND a.id_pupilo=i.id_pupilo
                                 AND a.fecha_sesion=%s AND a.id_sesion <=> %s
         WHERE i.id_agora=%s ORDER BY p.nombre,p.id_pupilo
    """, (fecha, sesion, grupo))
    return fecha, cursor.fetchall()


def cargar(grupo, tutor, sesion=None):
    with operacion() as cursor:
        return leer_lista(cursor, grupo, tutor, sesion)


def guardar(grupo, tutor, fecha, originales, cambios, sesion=None):
    with operacion() as cursor:
        hoy, actuales = leer_lista(cursor, grupo, tutor, sesion)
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
            filas.append((grupo, ident, hoy, estado, nota or None, sesion))
        cursor.executemany("""
            INSERT INTO asistencias
                (id_agora,id_pupilo,fecha_sesion,estado,observacion,id_sesion,registrado_utc)
            VALUES (%s,%s,%s,%s,%s,%s,UTC_TIMESTAMP(6))
            ON DUPLICATE KEY UPDATE estado=VALUES(estado),observacion=VALUES(observacion),
                                    registrado_utc=VALUES(registrado_utc)
        """, filas)
