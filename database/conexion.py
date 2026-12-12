"""
Módulo de conexión centralizada a MySQL para el Sistema Atenea.
Lee la configuración desde el archivo local .env, sin credenciales
predeterminadas en el código.
"""

import os
from pathlib import Path

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ_PROYECTO / ".env")


def conectar_bd():
    """
    Establece y retorna una conexión activa hacia MySQL.
    Retorna None si falta configuración o falla la conexión.
    """
    usuario = os.getenv("DB_USER", "").strip()
    contrasena = os.getenv("DB_PASSWORD", "")

    if not usuario or not contrasena:
        print("[DB ERROR] Configura DB_USER y DB_PASSWORD en el archivo .env.")
        return None

    try:
        puerto = int(os.getenv("DB_PORT", "3306"))
        if not 1 <= puerto <= 65535:
            raise ValueError("Puerto fuera de rango.")
    except ValueError:
        print("[DB ERROR] DB_PORT debe ser un número entre 1 y 65535.")
        return None

    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=puerto,
            database=os.getenv("DB_NAME", "sistema_atenea"),
            user=usuario,
            password=contrasena,
            charset="utf8mb4",
            connection_timeout=8,
        )
        if conexion.is_connected():
            return conexion
        conexion.close()
    except Error as e:
        # No mostramos la configuración ni credenciales en el registro.
        print(f"[DB ERROR] No se pudo conectar a MySQL (código: {e.errno}).")
    return None


def verificar_conexion() -> tuple[bool, str]:
    """
    Comprueba la conectividad con MySQL y devuelve (exito, mensaje).
    """
    conexion = conectar_bd()
    if conexion:
        try:
            info = conexion.server_info
            return True, f"Conectado exitosamente a MySQL Server {info}"
        finally:
            conexion.close()

    return (
        False,
        "No se pudo establecer conexión con MySQL. "
        "Verifica el servidor, la red o Radmin VPN y el archivo .env.",
    )


if __name__ == "__main__":
    ok, msg = verificar_conexion()
    print(msg)
