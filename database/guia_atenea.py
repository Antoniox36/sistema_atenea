from contextlib import contextmanager
from mysql.connector import Error
from database.conexion import conectar_bd
from security.sesion_activa import obtener_sesion


GRUPO = """ JOIN agoras a ON a.id_agora=x.id_agora
    JOIN inscripciones_agora i ON i.id_agora=a.id_agora
    JOIN pupilos p ON p.id_pupilo=i.id_pupilo
"""
ALCANCE = " WHERE p.id_usuario=%s AND a.activa=1 "
ORIGEN = {
    "aviso": ("edictos", "id_edicto", "x.titulo", "x.fecha_publicacion"),
    "recurso": ("recursos_grupo", "id_recurso", "x.nombre", "x.publicado"),
}


@contextmanager
def operacion():
    sesion = obtener_sesion()
    if sesion.get("rol") != "pupilo" or not sesion.get("id_usuario"):
        raise ValueError("Se necesita una cuenta de pupilo.")
    cn = conectar_bd()
    if cn is None:
        raise ValueError("Sin conexión. Pulsa Actualizar para reintentar.")
    try:
        with cn.cursor(dictionary=True) as cur:
            cur.execute("SET time_zone='-06:00'")
            yield cur, sesion["id_usuario"]
        cn.commit()
    except Error as exc:
        cn.rollback()
        raise ValueError("No se pudo consultar Atenea. Revisa la conexión y la migración 008.") from exc
    finally:
        cn.close()


def novedades(tipo):
    if tipo == "mensaje":
        return ("SELECT x.id_mensaje AS id, u.username AS grupo, x.cuerpo AS titulo, x.enviado AS fecha "
                "FROM mensajes x JOIN usuarios u ON u.id_usuario=x.emisor WHERE x.receptor=%s")
    tabla, ident, titulo, fecha = ORIGEN[tipo]
    return f"SELECT x.{ident} AS id,a.nombre_agora AS grupo,{titulo} AS titulo,{fecha} AS fecha FROM {tabla} x" + GRUPO + ALCANCE


def consultar():
    with operacion() as (cur, usuario):
        cur.execute("SELECT x.id_desafio AS id,x.titulo,a.nombre_agora AS grupo,x.fecha_limite AS fecha "
                    "FROM desafios x" + GRUPO + ALCANCE + " AND x.buzon_abierto=1 AND NOT EXISTS "
                    "(SELECT 1 FROM entregas_desafios e WHERE e.id_desafio=x.id_desafio AND e.id_pupilo=p.id_pupilo)"
                    " ORDER BY x.fecha_limite,x.id_desafio", (usuario,))
        datos = {"tarea": cur.fetchall()}
        cur.execute("SELECT x.id_sesion AS id,x.tema AS titulo,a.nombre_agora AS grupo,x.inicio AS fecha "
                    "FROM sesiones_refuerzo x" + GRUPO + ALCANCE + " AND x.fin>NOW() ORDER BY x.inicio,x.id_sesion",
                    (usuario,))
        datos["sesion"] = cur.fetchall()
        for tipo in ("aviso","recurso","mensaje"):
            cur.execute("SELECT n.* FROM (" + novedades(tipo) + ") n WHERE NOT EXISTS "
                        "(SELECT 1 FROM atenea_revisados r WHERE r.id_usuario=%s AND r.tipo=%s "
                        "AND r.id_elemento=n.id) ORDER BY fecha DESC,id DESC", (usuario, usuario, tipo))
            datos[tipo] = cur.fetchall()
        return datos


def revisar(tipo, ident):
    if tipo not in ("aviso","recurso","mensaje"):
        raise ValueError("Elemento no válido.")
    with operacion() as (cur, usuario):
        cur.execute("INSERT INTO atenea_revisados(id_usuario,tipo,id_elemento) "
                    "SELECT %s,%s,n.id FROM (" + novedades(tipo) + ") n WHERE n.id=%s "
                    "ON DUPLICATE KEY UPDATE id_elemento=VALUES(id_elemento)", (usuario,tipo,usuario,ident))
