from contextlib import contextmanager
from hashlib import sha256

from mysql.connector import Error
from database.conexion import conectar_bd
from security.sesion_activa import obtener_sesion


MAX_BYTES = 5 * 1024 * 1024


@contextmanager
def operacion():
    sesion = obtener_sesion()
    rol, perfil = sesion.get("rol"), sesion.get("id_perfil")
    if rol not in ("tutor", "pupilo") or perfil is None:
        raise ValueError("Tu cuenta necesita un perfil vinculado.")
    conexion = conectar_bd()
    if not conexion:
        raise ValueError("No se pudo conectar con MySQL.")
    try:
        with conexion.cursor(dictionary=True) as cursor:
            yield cursor, rol, perfil
        conexion.commit()
    except Error as error:
        conexion.rollback()
        if error.errno == 1062:
            raise ValueError("Este archivo ya está publicado en el grupo.") from error
        raise ValueError("No se pudo completar la operación. Revisa la conexión y la migración 004.") from error
    finally:
        conexion.close()


def alcance(rol):
    if rol == "tutor":
        return "a.activa=1 AND a.id_tutor=%s"
    return ("a.activa=1 AND EXISTS (SELECT 1 FROM inscripciones_agora i "
            "WHERE i.id_agora=a.id_agora AND i.id_pupilo=%s)")


def grupos():
    with operacion() as (cur, rol, perfil):
        cur.execute("SELECT a.id_agora,a.nombre_agora FROM agoras a WHERE " + alcance(rol)
                    + " ORDER BY a.nombre_agora,a.id_agora", (perfil,))
        return cur.fetchall()


def listar(grupo):
    with operacion() as (cur, rol, perfil):
        cur.execute("SELECT r.id_recurso,r.nombre,r.publicado,OCTET_LENGTH(r.contenido) AS tamano "
                    "FROM recursos_grupo r JOIN agoras a ON a.id_agora=r.id_agora WHERE "
                    + alcance(rol) + " AND a.id_agora=%s ORDER BY r.publicado DESC,r.id_recurso DESC",
                    (perfil, grupo))
        return cur.fetchall()


def publicar(grupo, nombre, contenido):
    if not contenido or len(contenido) > MAX_BYTES or not 1 <= len(nombre) <= 255:
        raise ValueError("Elige un archivo con contenido, de hasta 5 MiB y nombre de hasta 255 caracteres.")
    with operacion() as (cur, rol, perfil):
        if rol != "tutor":
            raise ValueError("Solo el tutor del grupo puede publicar.")
        cur.execute("INSERT INTO recursos_grupo (id_agora,nombre,contenido,huella,publicado) "
                    "SELECT a.id_agora,%s,%s,%s,UTC_TIMESTAMP() - INTERVAL 6 HOUR "
                    "FROM agoras a WHERE a.id_agora=%s AND " + alcance(rol),
                    (nombre, contenido, sha256(contenido).hexdigest(), grupo, perfil))
        if cur.rowcount != 1:
            raise ValueError("No tienes acceso para publicar en este grupo.")


def descargar(ident):
    with operacion() as (cur, rol, perfil):
        cur.execute("SELECT r.nombre,r.contenido FROM recursos_grupo r "
                    "JOIN agoras a ON a.id_agora=r.id_agora WHERE " + alcance(rol)
                    + " AND r.id_recurso=%s", (perfil, ident))
        fila = cur.fetchone()
        if fila is None:
            raise ValueError("Este material ya no está disponible para tu cuenta.")
        return fila
