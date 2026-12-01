from controllers.controlador_oraculo import ControladorOraculo
from controllers.controlador_supervision import ControladorSupervision
from database import cuentas, portal_admin
from security.sesion_activa import cerrar_sesion


class ControladorAdmin:
    def __init__(self, vista):
        self.v = vista
        self.supervision = ControladorSupervision(vista)
        self.reporte = ControladorOraculo(vista.oraculo, vista.paginas, vista.oraculo)
        vista.rol.currentIndexChanged.connect(self.cargar)
        vista.perfil.currentIndexChanged.connect(self.seleccionar)
        vista.guardar.clicked.connect(self.guardar)
        vista.salir.clicked.connect(self.salir)
        vista.tipo_consulta.currentIndexChanged.connect(self.cargar_personas)
        vista.persona.currentIndexChanged.connect(self.ver_persona)
        vista.refrescar.clicked.connect(self.cargar_personas)
        vista.paginas.currentChanged.connect(self.al_navegar)
        self.cargar()

    def al_navegar(self, indice):
        if indice == 2:
            self.cargar_personas()

    def cargar_personas(self):
        rol = self.v.tipo_consulta.currentText().lower()
        combo = self.v.persona
        anterior = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        error = ""
        try:
            for p in portal_admin.perfiles(rol):
                combo.addItem(f"{p['nombre']} · {p['codigo']}", (rol,p["id"],p["area"]))
            if anterior:
                for i in range(combo.count()):
                    if combo.itemData(i)[:2] == anterior[:2]:
                        combo.setCurrentIndex(i)
                        break
        except ValueError as exc:
            error = str(exc)
        finally:
            combo.blockSignals(False)
        self.ver_persona()
        if error:
            self.v.contexto.setText(error)

    def ver_persona(self):
        datos = self.v.persona.currentData()
        self.v.paneles.setVisible(bool(datos))
        if not datos:
            self.v.contexto.setText("No hay perfiles con cuenta activa para consultar.")
            return
        rol, ident, area = datos
        self.v.paneles.setCurrentIndex(0 if rol == "tutor" else 1)
        rotulo = "Especialidad" if rol == "tutor" else "Carrera"
        self.v.contexto.setText(f"{rotulo}: {area}")
        panel = self.v.paneles.currentWidget()
        try:
            inicio, sesion = portal_admin.inicio_perfil(rol, ident)
        except ValueError as exc:
            panel.proxima.clear()
            panel.mostrar({}, str(exc))
            return
        proxima = "Todavía no hay sesiones futuras programadas."
        if sesion:
            proxima = (f"{sesion['inicio']:%d/%m/%Y · %H:%M}–{sesion['fin']:%H:%M} · "
                       f"{sesion['tema']} · {sesion['nombre_agora']}")
        panel.proxima.setText(proxima)
        panel.mostrar(inicio)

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
        pupilo = self.rol == "pupilo"
        for clave, rotulo in (("nombre","Nombre completo"), ("codigo","Carnet" if pupilo else "Código de tutor"),
                              ("area","Carrera" if pupilo else "Especialidad"),
                              ("correo","Correo (opcional)" if pupilo else "Correo")):
            campo = self.v.campos[clave]
            campo.clear()
            campo.setVisible(nuevo)
            self.v.rotulos[clave].setText(rotulo)
            self.v.rotulos[clave].setVisible(nuevo)
        self.v.ciclo.setVisible(nuevo and pupilo)
        self.v.rotulo_ciclo.setVisible(nuevo and pupilo)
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
                          campos["nombre"].text().strip(), campos["codigo"].text().strip(),
                          campos["area"].text().strip(), self.v.ciclo.value(),
                          campos["correo"].text().strip())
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
