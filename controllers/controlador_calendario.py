from datetime import date, datetime, time, timedelta, timezone
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QListWidgetItem, QMessageBox

from database import calendario


class ControladorCalendario:
    def __init__(self, vista, tutor):
        self.vista = vista
        self.tutor = tutor
        self.filas = []
        self.error_mes = ""
        self.error_grupos = ""
        vista.actualizar.clicked.connect(self.actualizar)
        vista.tema.textChanged.connect(self.validar)
        vista.grupo.currentIndexChanged.connect(self.validar)
        vista.inicio.timeChanged.connect(self.validar)
        vista.fin.timeChanged.connect(self.validar)
        self.vista.mes.currentPageChanged.connect(self.cargar_mes)
        self.vista.mes.selectionChanged.connect(self.mostrar_dia)
        self.vista.guardar.clicked.connect(self.guardar)
        self.vista.cancelar.clicked.connect(self.cancelar)
        self.vista.lista.currentRowChanged.connect(lambda i: self.vista.cancelar.setEnabled(i >= 0))

    def actualizar(self):
        vista = self.vista
        self.error_grupos = ""
        if self.tutor:
            anterior = vista.grupo.currentData()
            vista.grupo.clear()
            try:
                for grupo in calendario.grupos():
                    vista.grupo.addItem(grupo["nombre_agora"], grupo["id_agora"])
            except ValueError as error:
                self.error_grupos = str(error)
            indice = vista.grupo.findData(anterior)
            if indice >= 0:
                vista.grupo.setCurrentIndex(indice)
        self.cargar_mes()

    def validar(self, *_):
        if not self.tutor:
            return
        v = self.vista
        dia = v.mes.selectedDate()
        inicio = v.inicio.time()
        instante = datetime(dia.year(), dia.month(), dia.day(), inicio.hour(), inicio.minute())
        ahora = datetime.now(timezone(-timedelta(hours=6))).replace(tzinfo=None)
        mensaje = self.error_grupos or self.error_mes
        if not mensaje and v.grupo.currentData() is None:
            mensaje = "Necesitas un grupo activo para programar una sesión."
        elif not mensaje and instante <= ahora:
            mensaje = "Selecciona una fecha y hora futuras para programar la sesión."
        elif not mensaje and v.fin.time() <= inicio:
            mensaje = "La hora final debe ser posterior a la hora de inicio."
        elif not mensaje and not v.tema.text().strip():
            mensaje = "Escribe el tema de la sesión."
        v.ayuda.setText(mensaje)
        v.guardar.setEnabled(not mensaje)

    def cargar_mes(self, *_):
        mes = self.vista.mes
        primero = date(mes.yearShown(), mes.monthShown(), 1)
        siguiente = date(primero.year + (primero.month == 12), primero.month % 12 + 1, 1)
        self.error_mes = ""
        try:
            self.filas = calendario.sesiones(primero, siguiente)
        except ValueError as error:
            self.filas = []
            self.error_mes = str(error)
        self.vista.destacar(self.filas)
        self.mostrar_dia()

    def mostrar_dia(self):
        dia = self.vista.mes.selectedDate()
        fecha = date(dia.year(), dia.month(), dia.day())
        lista = self.vista.lista
        lista.clear()
        for r in self.filas:
            if r["inicio"].date() == fecha:
                item = QListWidgetItem(f"{r['inicio']:%H:%M}–{r['fin']:%H:%M} · {r['tema']}\n"
                                       f"{r['nombre_agora']} · {r['docente']}", lista)
                item.setData(Qt.ItemDataRole.UserRole, r["id_sesion"])
        self.vista.estado.setText(self.error_mes or f"{fecha:%d/%m/%Y} · Sesiones: {lista.count()}")
        self.vista.cancelar.setEnabled(False)
        self.validar()

    def guardar(self):
        vista = self.vista
        dia = vista.mes.selectedDate()
        fecha = date(dia.year(), dia.month(), dia.day())
        horas = [datetime.combine(fecha, time(c.time().hour(), c.time().minute())) for c in (vista.inicio, vista.fin)]
        try:
            calendario.programar(vista.grupo.currentData(), vista.tema.text(), *horas)
        except ValueError as error:
            QMessageBox.warning(vista, "Calendario", str(error))
            return
        vista.tema.clear()
        self.cargar_mes()

    def cancelar(self):
        item = self.vista.lista.currentItem()
        if item and self.vista.confirmar_cancelacion():
            try:
                calendario.cancelar(item.data(Qt.ItemDataRole.UserRole))
            except ValueError as error:
                QMessageBox.warning(self.vista, "Calendario", str(error))
            self.cargar_mes()
