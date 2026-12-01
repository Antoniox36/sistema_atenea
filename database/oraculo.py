from mysql.connector import Error
from database.conexion import conectar_bd
from security.sesion_activa import obtener_sesion


def consultar(grupo=None):
    sesion = obtener_sesion()
    rol = sesion.get("rol")
    if rol not in ("tutor", "admin"):
        raise ValueError("El Oráculo requiere un perfil de tutor o administrador.")
    conexion = conectar_bd()
    if not conexion:
        raise ValueError("No se pudo conectar con MySQL. Pulsa Actualizar para reintentar.")
    try:
        with conexion.cursor(dictionary=True) as cur:
            cur.execute("SELECT id_usuario FROM usuarios WHERE id_usuario=%s AND rol=%s AND activo=1",
                        (sesion["id_usuario"], rol))
            if not cur.fetchone():
                raise ValueError("Esta cuenta ya no tiene acceso al reporte.")
            alcance = "a.activa=1"
            argumentos = ()
            if rol == "tutor":
                alcance += " AND a.id_tutor IN (SELECT id_tutor FROM tutores WHERE id_usuario=%s)"
                argumentos = (sesion["id_usuario"],)
            cur.execute("SELECT a.id_agora,a.nombre_agora FROM agoras a WHERE " + alcance
                        + " ORDER BY a.nombre_agora,a.id_agora", argumentos)
            grupos = cur.fetchall()
            if grupo is not None:
                if not any(g["id_agora"] == grupo for g in grupos):
                    raise ValueError("El grupo ya no está disponible. Selecciona todos los grupos.")
                alcance += " AND a.id_agora=%s"
                argumentos += (grupo,)
            cur.execute("SELECT s.estado, COUNT(*) AS total FROM asistencias s JOIN agoras a "
                        "ON a.id_agora=s.id_agora WHERE " + alcance + " GROUP BY s.estado", argumentos)
            estados = {f["estado"]: int(f["total"]) for f in cur.fetchall()}
            cur.execute("""
                SELECT COUNT(i.id_pupilo) AS esperadas, COUNT(e.id_entrega) AS recibidas
                FROM agoras a JOIN desafios d ON d.id_agora=a.id_agora
                JOIN inscripciones_agora i ON i.id_agora=a.id_agora
                LEFT JOIN entregas_desafios e ON e.id_desafio=d.id_desafio AND e.id_pupilo=i.id_pupilo
                WHERE """ + alcance, argumentos)
            tareas = cur.fetchone()
            return grupos, estados, tareas
    except Error as exc:
        raise ValueError("No se pudieron leer los reportes. Comprueba la conexión y pulsa Actualizar.") from exc
    finally:
        conexion.close()
