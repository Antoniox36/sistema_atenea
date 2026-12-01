import csv
import io
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, Qt
from PySide6.QtGui import QImageReader, QPixmap
from PySide6.QtWidgets import (QDialog, QLabel, QPlainTextEdit, QPushButton, QTableWidget,
                               QTableWidgetItem, QVBoxLayout)


def contenido_texto(datos):
    if datos.startswith((b"\xff\xfe", b"\xfe\xff")):
        return datos.decode("utf-16")
    try:
        return datos.decode("utf-8-sig")
    except UnicodeDecodeError:
        return datos.decode("cp1252", errors="replace")


def texto_word(datos):
    with ZipFile(io.BytesIO(datos)) as archivo:
        parte = archivo.getinfo("word/document.xml")
        if parte.file_size > 12 * 1024 * 1024:
            raise ValueError("El texto del documento es demasiado grande para la vista previa.")
        raiz = ElementTree.fromstring(archivo.read(parte))
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    return "\n".join("".join(n.text or "" for n in parrafo.iter(w + "t"))
                     for parrafo in raiz.iter(w + "p"))


class Visor(QDialog):
    def __init__(self, nombre, datos, parent):
        super().__init__(parent)
        self.setWindowTitle(nombre)
        self.resize(850, 640)
        layout = QVBoxLayout(self)
        extension = Path(nombre).suffix.lower()
        if extension == ".pdf":
            from PySide6.QtPdf import QPdfDocument
            from PySide6.QtPdfWidgets import QPdfView
            self.buffer = QBuffer(self)
            self.buffer.setData(QByteArray(datos))
            self.buffer.open(QIODevice.OpenModeFlag.ReadOnly)
            self.pdf = QPdfDocument(self)
            self.pdf.load(self.buffer)
            if self.pdf.pageCount() == 0:
                raise ValueError("No se pudo leer el PDF. Puede estar dañado o protegido.")
            vista = QPdfView(self)
            vista.setDocument(self.pdf)
            vista.setPageMode(QPdfView.PageMode.MultiPage)
            vista.setZoomMode(QPdfView.ZoomMode.FitToWidth)
        elif extension == ".csv":
            texto = contenido_texto(datos)
            try:
                dialecto = csv.Sniffer().sniff(texto[:8192], delimiters=",;\t|")
            except csv.Error:
                dialecto = csv.excel
            lector = csv.reader(io.StringIO(texto), dialecto)
            vista = QTableWidget()
            vista.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            for i, fila in enumerate(lector):
                if i >= 200:
                    break
                vista.setColumnCount(max(vista.columnCount(), min(30, len(fila))))
                vista.insertRow(i)
                for j, valor in enumerate(fila[:30]):
                    vista.setItem(i, j, QTableWidgetItem(valor[:1500]))
            layout.addWidget(QLabel("Vista previa de hasta 200 filas y 30 columnas."))
        elif extension in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"):
            buffer = QBuffer()
            buffer.setData(QByteArray(datos))
            buffer.open(QIODevice.OpenModeFlag.ReadOnly)
            lector = QImageReader(buffer)
            lector.setAutoTransform(True)
            tamano = lector.size()
            if not tamano.isValid() or tamano.width() * tamano.height() > 40000000:
                raise ValueError("La imagen no es compatible con el visor.")
            lector.setScaledSize(tamano.scaled(760, 520, Qt.AspectRatioMode.KeepAspectRatio))
            imagen = lector.read()
            if imagen.isNull():
                raise ValueError("No se pudo leer la imagen.")
            vista = QLabel()
            vista.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vista.setPixmap(QPixmap.fromImage(imagen))
        else:
            texto = texto_word(datos) if extension == ".docx" else contenido_texto(datos)
            if extension == ".docx":
                layout.addWidget(QLabel("Vista de texto del documento Word"))
            vista = QPlainTextEdit()
            vista.setReadOnly(True)
            vista.setPlainText(texto[:200000])
            if len(texto) > 200000:
                layout.addWidget(QLabel("Se muestran los primeros 200 000 caracteres."))
        layout.addWidget(vista, 1)
        cerrar = QPushButton("Cerrar vista previa")
        cerrar.clicked.connect(self.accept)
        layout.addWidget(cerrar)
