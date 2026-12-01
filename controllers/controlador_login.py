from PySide6.QtWidgets import QMessageBox

from ui.ventana_admin import VentanaAdmin
from controllers.controlador_admin import ControladorAdmin
from security.auth_manager import verificar_credenciales
from ui.ventana_login import VentanaLogin
from ui.ventana_partenon import VentanaPartenon
from ui.ventana_agora_pupilo import VentanaAgoraPupilo
from controllers.controlador_main import ControladorMain
from controllers.controlador_pupilo import ControladorPupilo


class ControladorLogin:
    def __init__(self, ventana: VentanaLogin):
        self.ventana = ventana
        self.ventana_siguiente = None
        self.controlador_siguiente = None
        self._conectar_eventos()

    def _conectar_eventos(self):
        self.ventana.boton_ingresar.clicked.connect(self.autenticar)
        self.ventana.contrasena.returnPressed.connect(self.autenticar)

    def autenticar(self):
        usuario = self.ventana.usuario.text().strip()
        contrasena = self.ventana.contrasena.text()

        if not usuario or not contrasena:
            QMessageBox.warning(
                self.ventana,
                "Campos vacíos",
                "Por favor ingresa tu usuario y contraseña.",
            )
            return

        datos = verificar_credenciales(usuario, contrasena)

        if datos is None:
            QMessageBox.warning(
                self.ventana,
                "Acceso denegado",
                "Credenciales incorrectas o usuario inactivo.",
            )
            self.ventana.contrasena.clear()
            self.ventana.contrasena.setFocus()
            return

        rol = datos.get("rol")

        if rol == "admin":
            self.ventana_siguiente = VentanaAdmin()
            self.controlador_siguiente = ControladorAdmin(self.ventana_siguiente)
            self.ventana_siguiente.controlador = self.controlador_siguiente
            self.ventana_siguiente.show()
            self.ventana.close()

        elif rol == "tutor":
            self.ventana_siguiente = VentanaPartenon(datos)
            self.controlador_siguiente = ControladorMain(self.ventana_siguiente)
            # Mantener referencia en la vista para evitar recolección de basura
            self.ventana_siguiente.controlador = self.controlador_siguiente
            self.ventana_siguiente.show()
            self.ventana.close()

        elif rol == "pupilo":
            self.ventana_siguiente = VentanaAgoraPupilo(datos)
            self.controlador_siguiente = ControladorPupilo(self.ventana_siguiente)
            self.ventana_siguiente.controlador = self.controlador_siguiente
            self.ventana_siguiente.show()
            self.ventana.close()

        else:
            QMessageBox.critical(
                self.ventana,
                "Error de rol",
                f"Rol no reconocido en el sistema: '{rol}'.",
            )