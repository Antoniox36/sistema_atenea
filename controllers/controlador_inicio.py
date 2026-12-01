from controllers.controlador_mensajes import ControladorMensajes
from controllers.controlador_recursos import ControladorRecursos
from controllers.controlador_calendario import ControladorCalendario
from database import calendario
from database.inicio import consultar_inicio
from security.sesion_activa import obtener_sesion


class ControladorInicio:
    def __init__(self, ventana):
        self.ventana = ventana
        self.mensajes = ControladorMensajes(ventana)
        self.recursos = ControladorRecursos(ventana)
        self.agenda = ControladorCalendario(ventana.calendario, ventana.inicio.tutor)
        ventana.inicio.calendario.clicked.connect(ventana.btn_nav_calendario.click)
        ventana.inicio.actualizar.clicked.connect(self.cargar)
        ventana.stacked_paginas.currentChanged.connect(self.al_cambiar)
        self.cargar()

    def al_cambiar(self, indice):
        if self.ventana.stacked_paginas.widget(indice) is self.ventana.inicio:
            self.cargar()
        elif self.ventana.stacked_paginas.widget(indice) is self.ventana.pagina_calendario:
            self.agenda.actualizar()

    def cargar(self):
        try:
            proximas = calendario.sesiones()
            detalle = "Todavía no hay sesiones futuras programadas."
            if proximas:
                r = proximas[0]
                detalle = (f"{r['inicio']:%d/%m/%Y · %H:%M}–{r['fin']:%H:%M} · "
                           f"{r['tema']} · {r['nombre_agora']}")
        except ValueError as error:
            detalle = str(error)
        self.ventana.inicio.proxima.setText(detalle)
        sesion = obtener_sesion()
        try:
            datos = consultar_inicio(sesion.get("rol"), sesion.get("id_perfil"))
        except ValueError as error:
            self.ventana.inicio.mostrar({}, str(error))
            return
        self.ventana.inicio.mostrar(datos)
