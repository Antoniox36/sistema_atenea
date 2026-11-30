from database import cuentas
from security.sesion_activa import cerrar_sesion


class ControladorAdmin:
    def __init__(self, vista):
        self.v = vista
        vista.rol.currentIndexChanged.connect(self.cargar)
        vista.perfil.currentIndexChanged.connect(self.seleccionar)
        vista.guardar.clicked.connect(self.guardar)
        vista.salir.clicked.connect(self.salir)
        self.cargar()

    def cargar(self):
        self.rol = self.v.rol.currentText().lower()
        self.v.perfil.clear()
        self.v.perfil.addItem("Crear un perfil nuevo", None)
        try:
            for fila in cuentas.pendientes(self.rol):
                self.v.perfil.addItem(f"{fila['codigo']} · {fila['nombre']}", fila["id"])
            self.v.estado.clear()
        except ValueError as error:
            self.v.estado.setText(str(error))
        self.seleccionar()

    def seleccionar(self):
        nuevo = self.v.perfil.currentData() is None
        for campo in self.v.campos.values():
            campo.clear()
            campo.setEnabled(nuevo)
        self.v.ciclo.setEnabled(nuevo and self.rol == "pupilo")
        self.v.usuario.clear()
        self.v.clave.clear()
        self.v.confirmar.clear()

    def guardar(self):
        if self.v.clave.text() != self.v.confirmar.text():
            self.v.estado.setText("Las contraseñas son distintas.")
            return
        campos = self.v.campos
        usuario = self.v.usuario.text().strip()
        try:
            cuentas.crear(self.rol, usuario, self.v.clave.text(), self.v.perfil.currentData(),
                          campos["Nombre completo"].text().strip(), campos["Carnet o código"].text().strip(),
                          campos["Carrera o especialidad"].text().strip(), self.v.ciclo.value(),
                          campos["Correo"].text().strip())
        except ValueError as error:
            self.v.estado.setText(str(error))
            return
        self.cargar()
        self.v.estado.setText(f"Cuenta creada. {usuario} ya puede iniciar sesión como {self.rol}.")

    def salir(self):
        from controllers.controlador_login import ControladorLogin
        from ui.ventana_login import VentanaLogin
        cerrar_sesion()
        self.login = VentanaLogin()
        self.controlador_login = ControladorLogin(self.login)
        self.login.show()
        self.v.close()
