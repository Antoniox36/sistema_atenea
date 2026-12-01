from PySide6.QtCore import QSaveFile, QIODevice, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QComboBox, QFileDialog, QHBoxLayout, QLabel, QListView,
                               QMessageBox, QPushButton, QSizePolicy, QVBoxLayout, QWidget)
from ui.calendario import POPUP


class GaleriaOraculo(QWidget):
    POR_PAGINA = 6

    def __init__(self):
        super().__init__()
        self.series = {}
        self.grupo = ""
        self.pagina = 0
        self.png = b""
        self.pix = QPixmap()
        col = QVBoxLayout(self)
        fila = QHBoxLayout()
        self.tipo = QComboBox()
        self.tipo.setView(QListView())
        self.tipo.view().setStyleSheet(POPUP)
        self.tipo.addItems(["Asistencia", "Carreras", "Ciclos", "Entregas", "Ocupación"])
        fila.addWidget(self.tipo, 1)
        self.exportar = QPushButton("Guardar PNG")
        fila.addWidget(self.exportar)
        col.addLayout(fila)
        self.imagen = QLabel()
        self.imagen.setMinimumSize(240, 190)
        self.imagen.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        self.imagen.setAlignment(Qt.AlignmentFlag.AlignCenter)
        col.addWidget(self.imagen, 1)
        pie = QHBoxLayout()
        self.anterior = QPushButton("Anterior")
        self.siguiente = QPushButton("Siguiente")
        self.numero = QLabel()
        for w in (self.anterior, self.numero, self.siguiente):
            pie.addWidget(w)
        col.addLayout(pie)
        self.tipo.currentIndexChanged.connect(self.reiniciar)
        self.siguiente.clicked.connect(lambda: self.mover(1))
        self.anterior.clicked.connect(lambda: self.mover(-1))
        self.exportar.clicked.connect(self.guardar)

    def cargar(self, series, grupo):
        self.series = series
        self.grupo = grupo
        self.reiniciar()

    def reiniciar(self):
        self.pagina = 0
        self.dibujar()

    def mover(self, paso):
        self.pagina += paso
        self.dibujar()

    def showEvent(self, evento):
        super().showEvent(evento)
        self.dibujar()

    def dibujar(self):
        tipo = self.tipo.currentText()
        filas = self.series.get(tipo, [])
        paginas = (len(filas) + self.POR_PAGINA - 1) // self.POR_PAGINA
        self.pagina = max(0, min(self.pagina, paginas - 1))
        self.anterior.setEnabled(self.pagina > 0)
        self.siguiente.setEnabled(self.pagina + 1 < paginas)
        self.numero.setText(f"{self.pagina + 1} de {paginas}" if paginas else "")
        self.png = b""
        self.pix = QPixmap()
        self.exportar.setEnabled(False)
        self.imagen.clear()
        if not self.isVisible():
            return
        if not any(any(f[1:]) for f in filas):
            self.imagen.setText("Aún no hay datos para este gráfico.")
            return
        inicio = self.pagina * self.POR_PAGINA
        visibles = filas[inicio:inicio + self.POR_PAGINA]
        try:
            from analytics.figuras_oraculo import generar_png
        except ImportError as exc:
            self.imagen.setText(f"Falta una dependencia de análisis: {exc.name}. Revisa requirements.txt.")
            return
        self.png = generar_png(tipo, self.grupo, visibles, self.pagina + 1, paginas)
        self.pix.loadFromData(self.png)
        self.imagen.setAccessibleName("; ".join(" · ".join(map(str, f)) for f in visibles))
        self.ajustar()
        self.exportar.setEnabled(True)

    def ajustar(self):
        if not self.pix.isNull():
            self.imagen.setPixmap(self.pix.scaled(self.imagen.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                                  Qt.TransformationMode.SmoothTransformation))

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self.ajustar()

    def guardar(self):
        if not self.png:
            return
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar gráfico",
                                              f"Oraculo-{self.tipo.currentText()}-{self.pagina+1}.png",
                                              "Imagen PNG (*.png)")
        if not ruta:
            return
        archivo = QSaveFile(ruta if ruta.lower().endswith(".png") else ruta + ".png")
        if (not archivo.open(QIODevice.OpenModeFlag.WriteOnly) or archivo.write(self.png) != len(self.png)
                or not archivo.commit()):
            QMessageBox.warning(self, "Oráculo", "No se pudo guardar el gráfico en esa ubicación.")
