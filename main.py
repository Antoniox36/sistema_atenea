"""
Punto de entrada principal del Sistema Atenea (Laboratorio 2).
Verifica la conectividad con el servidor MySQL antes de desplegar la interfaz.
"""

import sys
from PySide6.QtWidgets import QApplication, QMessageBox

from database.conexion import verificar_conexion
from ui.ventana_login import VentanaLogin
from controllers.controlador_login import ControladorLogin


def iniciar_sistema() -> None:
    app = QApplication(sys.argv)

    # 1. Verificar conexión con el servidor centralizado MySQL (Radmin VPN / .env)
    conectado, mensaje = verificar_conexion()
    if not conectado:
        QMessageBox.critical(
            None,
            "Error de conexión — Sistema Atenea",
            f"{mensaje}\n\nEl sistema se cerrará hasta restablecer la conexión.",
        )
        sys.exit(1)

    # 2. Instanciar ventana de acceso y vincular controlador con detección de roles
    ventana_login = VentanaLogin()
    controlador_login = ControladorLogin(ventana_login)
    ventana_login.controlador = controlador_login

    # 3. Mostrar interfaz inicial y arrancar bucle de eventos
    ventana_login.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    iniciar_sistema()