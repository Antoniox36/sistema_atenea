from PySide6.QtCore import QBuffer, QIODevice, QSize, Qt
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import QFileDialog, QMessageBox
from database import perfil


class ControladorPerfil:
    def __init__(self, ventana):
        self.v = ventana
        ventana.stacked_paginas.currentChanged.connect(self.al_entrar)
        ventana.perfil.cambiar.clicked.connect(self.elegir)

    def al_entrar(self, indice):
        if self.v.stacked_paginas.widget(indice) is self.v.pagina_perfil:
            self.cargar()

    def cargar(self):
        vista = self.v.perfil
        try:
            datos, imagen = perfil.consultar()
        except ValueError as exc:
            vista.mostrar({}, None)
            vista.estado.setText(str(exc))
            vista.cambiar.setEnabled(False)
            return
        vista.mostrar(datos, imagen)
        vista.estado.clear()
        vista.cambiar.setEnabled(True)

    def elegir(self):
        ruta, _ = QFileDialog.getOpenFileName(self.v, "Seleccionar foto", "", "Fotos (*.png *.jpg *.jpeg)")
        if not ruta:
            return
        lector = QImageReader(ruta)
        lector.setAutoTransform(True)
        tam = lector.size()
        if not tam.isValid() or tam.width() * tam.height() > 40000000:
            QMessageBox.warning(self.v, "Mi perfil", "Elige una foto PNG o JPEG de hasta 40 megapíxeles.")
            return
        if max(tam.width(), tam.height()) > 384:
            lector.setScaledSize(tam.scaled(QSize(384,384), Qt.AspectRatioMode.KeepAspectRatio))
        imagen = lector.read()
        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        if imagen.isNull() or not imagen.save(buffer, "PNG"):
            QMessageBox.warning(self.v, "Mi perfil", "No se pudo leer esa foto.")
            return
        try:
            perfil.guardar(bytes(buffer.data()))
        except ValueError as exc:
            QMessageBox.warning(self.v, "Mi perfil", str(exc))
            return
        self.cargar()
