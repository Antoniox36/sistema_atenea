from PySide6.QtWidgets import QMessageBox
from database import mensajes
from security.sesion_activa import obtener_sesion


class ControladorMensajes:
    def __init__(self, ventana):
        self.ventana = ventana
        self.v = ventana.mensajes
        self.contactos = []
        self.filas = []
        self.actual = None
        self.borradores = {}
        self.v.actualizar.clicked.connect(self.actualizar)
        self.v.buscar.textChanged.connect(self.filtrar)
        self.v.contacto.currentIndexChanged.connect(self.conversacion)
        self.v.anteriores.clicked.connect(lambda: self.cargar(True))
        self.v.enviar.clicked.connect(self.enviar)
        ventana.stacked_paginas.currentChanged.connect(self.al_cambiar)

    def al_cambiar(self, indice):
        if self.ventana.stacked_paginas.widget(indice) is self.ventana.pagina_mensajes:
            self.actualizar()

    def actualizar(self):
        try:
            self.contactos = mensajes.contactos()
        except ValueError as exc:
            self.contactos = []
            self.filtrar()
            self.v.hilo.setPlainText(str(exc))
            return
        self.filtrar()

    def filtrar(self):
        combo = self.v.contacto
        combo.blockSignals(True)
        combo.clear()
        for c in self.contactos:
            nombre = f"{c['nombre']} · {c['username']} ({c['rol']})"
            if self.v.buscar.text().strip().casefold() in nombre.casefold():
                combo.addItem(nombre, c["id_usuario"])
        indice = combo.findData(self.actual)
        if indice >= 0:
            combo.setCurrentIndex(indice)
        combo.blockSignals(False)
        self.conversacion()

    def conversacion(self):
        if self.actual is not None:
            self.borradores[self.actual] = self.v.borrador.toPlainText()
        self.actual = self.v.contacto.currentData()
        self.v.borrador.setPlainText(self.borradores.get(self.actual, ""))
        activo = any(c["id_usuario"] == self.actual and c["activo"] for c in self.contactos)
        self.v.borrador.setEnabled(activo)
        self.v.enviar.setEnabled(activo)
        self.cargar()

    def cargar(self, anteriores=False):
        if not anteriores:
            self.filas = []
        self.v.anteriores.setVisible(False)
        if self.actual is None:
            self.v.hilo.setPlainText("No hay destinatarios para esta búsqueda.")
            return
        try:
            antes = self.filas[0]["id_mensaje"] if anteriores and self.filas else None
            lote, quedan = mensajes.historial(self.actual, antes)
        except ValueError as exc:
            self.v.hilo.setPlainText(str(exc))
            return
        self.filas = lote + self.filas
        self.v.anteriores.setVisible(quedan)
        usuario = obtener_sesion()["id_usuario"]
        bloques = []
        for fila in self.filas:
            autor = "Tú" if fila["emisor"] == usuario else self.v.contacto.currentText()
            bloques.append(f"{autor} · {fila['enviado']:%d/%m/%Y %H:%M}\n{fila['cuerpo']}")
        self.v.hilo.setPlainText("\n\n".join(bloques) or "Aún no hay mensajes en esta conversación.")
        barra = self.v.hilo.verticalScrollBar()
        barra.setValue(0 if anteriores else barra.maximum())

    def enviar(self):
        try:
            mensajes.enviar(self.actual, self.v.borrador.toPlainText())
        except ValueError as exc:
            QMessageBox.warning(self.v, "Mensajes", str(exc))
            return
        self.v.borrador.clear()
        self.cargar()
