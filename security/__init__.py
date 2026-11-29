"""
Paquete de seguridad y autenticación para el Sistema Atenea.
"""

from security.auth_manager import (
    hashear_contrasena,
    hash_password,
    verificar_credenciales,
    verificar_login,
    check_credentials,
)
from security.sesion_activa import (
    iniciar_sesion_usuario,
    obtener_sesion,
    obtener_rol,
    obtener_id_perfil,
    hay_sesion_activa,
    cerrar_sesion,
)

__all__ = [
    # auth_manager
    "hashear_contrasena",
    "hash_password",
    "verificar_credenciales",
    "verificar_login",
    "check_credentials",
    # sesion_activa
    "iniciar_sesion_usuario",
    "obtener_sesion",
    "obtener_rol",
    "obtener_id_perfil",
    "hay_sesion_activa",
    "cerrar_sesion",
]
