from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout, QWidget


from ui.casillas import Casilla


class SelectorPupilos(QWidget):
    """Mantiene las casillas marcadas al cambiar la búsqueda."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.busqueda = QLineEdit()
        self.busqueda.setPlaceholderText("Buscar por nombre, carnet, carrera o ciclo")
        self.lista = QListWidget()
        self.lista.setMinimumHeight(130)
        layout.addWidget(self.busqueda)
        self.estado = QLabel()
        self.estado.setStyleSheet("color: #354255;")
        self.lista.setStyleSheet("QListWidget {background: white; color: #18283E;}")
        layout.addWidget(self.estado)
        layout.addWidget(self.lista)
        self.busqueda.textChanged.connect(self.filtrar)

    def cargar(self, registros, inscritos):
        self.lista.clear()
        for p in registros:
            texto = f"{p['carnet']} · {p['nombre']} · {p['carrera']} · Ciclo {p['ciclo']}"
            inscrito = p["id_pupilo"] in inscritos
            if inscrito:
                texto += " · Ya inscrito"
            item = QListWidgetItem(self.lista)
            item.setData(Qt.ItemDataRole.UserRole, p["id_pupilo"])
            casilla = Casilla(texto)
            casilla.setChecked(inscrito)
            casilla.setEnabled(not inscrito)
            item.setSizeHint(casilla.sizeHint())
            self.lista.setItemWidget(item, casilla)
        self.filtrar(self.busqueda.text())

    def filtrar(self, texto):
        visibles = 0
        disponibles = 0
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            casilla = self.lista.itemWidget(item)
            coincide = texto.strip().casefold() in casilla.text().casefold()
            item.setHidden(not coincide)
            if coincide:
                visibles += 1
                if casilla.isEnabled():
                    disponibles += 1
        if not self.lista.count():
            mensaje = "No hay pupilos cargados para este grupo."
        elif not visibles:
            mensaje = "Ningún pupilo coincide. Borra la búsqueda o prueba con otro carnet."
        else:
            mensaje = f"Resultados: {visibles} · Disponibles para inscribir: {disponibles}"
        self.estado.setText(mensaje)

    def seleccionados(self):
        items = (self.lista.item(i) for i in range(self.lista.count()))
        return [item.data(Qt.ItemDataRole.UserRole) for item in items
                if self.lista.itemWidget(item).isEnabled() and self.lista.itemWidget(item).isChecked()]
