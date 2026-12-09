"""Previsualiza, confirma y conserva cambios de foto ante errores de guardado."""
from pathlib import Path
from PySide6.QtCore import QBuffer, QIODevice, QSize, Qt
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import QFileDialog, QMessageBox
from database import perfil


DIALOGO_CLARO = """
QWidget {background:white;color:#20364c;font-size:13px;}
QLabel {background:transparent;}
QLineEdit,QAbstractItemView,QComboBox {background:white;color:#20364c;selection-background-color:#2a526c;selection-color:white;}
QPushButton {background:#edf2f6;color:#20364c;border:1px solid #c7d5df;border-radius:6px;padding:8px 14px;}
QPushButton:hover {background:#e4c574;}
"""


def preparar_foto(ruta):
    if Path(ruta).stat().st_size > 8 * 1024 * 1024:
        raise ValueError("Elige una foto de hasta 8 MiB.")
    lector = QImageReader(str(ruta))
    lector.setAutoTransform(True)
    if bytes(lector.format()).lower() not in (b"png", b"jpeg", b"jpg"):
        raise ValueError("Elige una imagen PNG o JPEG.")
    tam = lector.size()
    if not tam.isValid() or tam.width() * tam.height() > 40000000:
        raise ValueError("Elige una foto de hasta 40 megapíxeles.")
    if max(tam.width(), tam.height()) > 384:
        lector.setScaledSize(tam.scaled(QSize(384, 384), Qt.AspectRatioMode.KeepAspectRatio))
    imagen = lector.read()
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    if imagen.isNull() or not imagen.save(buffer, "PNG"):
        raise ValueError("No se pudo leer la foto. Prueba con otra imagen.")
    datos = bytes(buffer.data())
    if len(datos) > perfil.MAX_FOTO:
        raise ValueError("La foto procesada es demasiado grande. Prueba con otra imagen.")
    return datos


class ControladorPerfil:
    def __init__(self, ventana):
        self.v = ventana
        self.datos = {}
        self.original = None
        self.candidata = None
        self.pendiente = False
        self.disponible = False
        ventana.stacked_paginas.currentChanged.connect(self.al_entrar)
        vista = ventana.perfil
        vista.cambiar.clicked.connect(self.elegir)
        vista.guardar.clicked.connect(self.guardar)
        vista.quitar.clicked.connect(lambda: self.previsualizar(None))
        vista.descartar.clicked.connect(self.descartar)
        vista.actualizar.clicked.connect(self.actualizar)

    def al_entrar(self, indice):
        if self.v.stacked_paginas.widget(indice) is self.v.pagina_perfil and not self.pendiente:
            self.cargar()

    def cargar(self):
        vista = self.v.perfil
        try:
            datos, imagen = perfil.consultar()
        except ValueError as exc:
            self.disponible = False
            vista.habilitar(False)
            vista.estado.setText(f"{exc} Pulsa Actualizar para reintentar.")
            return False
        self.datos = datos
        self.original = bytes(imagen) if imagen else None
        self.candidata = self.original
        self.disponible = True
        self.pendiente = False
        self.pintar("Tus datos están actualizados.")
        return True

    def pintar(self, mensaje):
        vista = self.v.perfil
        vista.mostrar(self.datos, self.candidata)
        vista.habilitar(self.disponible, self.pendiente, bool(self.candidata))
        vista.estado.setText(mensaje)

    def confirmar(self, texto, accion):
        cuadro = QMessageBox(self.v)
        cuadro.setStyleSheet(DIALOGO_CLARO)
        cuadro.setWindowTitle("Mi perfil · Atenea")
        cuadro.setTextFormat(Qt.TextFormat.PlainText)
        cuadro.setText(texto)
        aceptar = cuadro.addButton(accion, QMessageBox.ButtonRole.AcceptRole)
        volver = cuadro.addButton("Volver", QMessageBox.ButtonRole.RejectRole)
        cuadro.setDefaultButton(volver)
        cuadro.setEscapeButton(volver)
        cuadro.exec()
        return cuadro.clickedButton() is aceptar

    def actualizar(self):
        if self.pendiente and not self.confirmar("Hay una foto pendiente de guardar. ¿Descartar la vista previa y actualizar?", "Descartar y actualizar"):
            return
        # Descarta solo cuando la nueva lectura concluye correctamente.
        self.cargar()

    def elegir(self):
        dialogo = QFileDialog(self.v, "Seleccionar foto")
        dialogo.setOption(QFileDialog.Option.DontUseNativeDialog, True)
        dialogo.setStyleSheet(DIALOGO_CLARO)
        dialogo.setFileMode(QFileDialog.FileMode.ExistingFile)
        dialogo.setNameFilter("Fotos (*.png *.jpg *.jpeg)")
        if not dialogo.exec():
            return
        try:
            datos = preparar_foto(dialogo.selectedFiles()[0])
        except (OSError, ValueError) as exc:
            self.v.perfil.estado.setText(str(exc))
            return
        self.previsualizar(datos)

    def previsualizar(self, imagen):
        if not self.disponible:
            return
        self.candidata = imagen
        self.pendiente = self.candidata != self.original
        texto = "Vista previa pendiente. Pulsa Guardar foto para confirmar."
        if imagen is None:
            texto = "Se mostrarán tus iniciales. Pulsa Guardar foto para quitar la fotografía."
        self.pintar(texto if self.pendiente else "La foto coincide con la guardada.")

    def descartar(self):
        self.candidata = self.original
        self.pendiente = False
        self.pintar("Cambios descartados. Se conserva la foto guardada.")

    def guardar(self):
        if not self.disponible or not self.pendiente:
            return
        quitar = self.candidata is None
        texto = "¿Quitar tu fotografía y mostrar tus iniciales?" if quitar else "¿Guardar esta fotografía en tu perfil?"
        if not self.confirmar(texto, "Quitar foto" if quitar else "Guardar foto"):
            return
        self.v.perfil.habilitar(False)
        try:
            if quitar:
                perfil.eliminar()
            else:
                perfil.guardar(self.candidata)
        except ValueError as exc:
            self.pintar(f"{exc} Tu vista previa sigue disponible para reintentar.")
            return
        self.original = self.candidata
        self.pendiente = False
        self.pintar("Foto eliminada correctamente." if quitar else "Foto guardada correctamente.")
