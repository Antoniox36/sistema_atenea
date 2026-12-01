from contextlib import contextmanager
from mysql.connector import Error
from database.conexion import conectar_bd
from security.sesion_activa import obtener_sesion


@contextmanager
def operacion():
    usuario = obtener_sesion().get("id_usuario")
    if usuario is None:
        raise ValueError("Inicia sesión para usar Mensajes.")
    conexion = conectar_bd()
    if not conexion:
        raise ValueError("No se pudo conectar con MySQL.")
    try:
        with conexion.cursor(dictionary=True) as cur:
            yield cur, usuario
        conexion.commit()
    except Error as exc:
        conexion.rollback()
        raise ValueError("No se pudo completar la operación. Revisa la conexión y la migración 005.") from exc
    finally:
        conexion.close()


def contactos():
    with operacion() as (cur, usuario):
        cur.execute("""
            SELECT * FROM (SELECT u.id_usuario, u.username, u.rol, u.activo, COALESCE(t.nombre,p.nombre,u.username) AS nombre,
                   (SELECT MAX(m.id_mensaje) FROM mensajes m WHERE
                   (m.emisor=%s AND m.receptor=u.id_usuario) OR
                   (m.receptor=%s AND m.emisor=u.id_usuario)) AS ultimo
            FROM usuarios u LEFT JOIN tutores t ON t.id_usuario=u.id_usuario
            LEFT JOIN pupilos p ON p.id_usuario=u.id_usuario
            WHERE u.id_usuario<>%s) AS directorio WHERE activo=1 OR ultimo IS NOT NULL
            ORDER BY ultimo DESC,nombre,username
        """, (usuario,usuario,usuario))
        return cur.fetchall()


def historial(otro, antes=None):
    with operacion() as (cur, usuario):
        sql = """SELECT id_mensaje,emisor,cuerpo,enviado FROM mensajes
                 WHERE ((emisor=%s AND receptor=%s) OR (emisor=%s AND receptor=%s))"""
        args = [usuario, otro, otro, usuario]
        if antes is not None:
            sql += " AND id_mensaje<%s"
            args.append(antes)
        cur.execute(sql + " ORDER BY id_mensaje DESC LIMIT 51", args)
        filas = cur.fetchall()
        return list(reversed(filas[:50])), len(filas) > 50


def enviar(otro, texto):
    texto = texto.strip()
    if not 1 <= len(texto) <= 4000:
        raise ValueError("Escribe entre 1 y 4000 caracteres.")
    with operacion() as (cur, usuario):
        cur.execute("""INSERT INTO mensajes (emisor,receptor,cuerpo,enviado)
            SELECT a.id_usuario,b.id_usuario,%s,UTC_TIMESTAMP() - INTERVAL 6 HOUR FROM usuarios a
            JOIN usuarios b ON b.id_usuario=%s WHERE a.id_usuario=%s AND a.activo=1 AND b.activo=1
            AND a.id_usuario<>b.id_usuario""", (texto,otro,usuario))
        if cur.rowcount != 1:
            raise ValueError("El destinatario ya no está disponible.")
