from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QFormLayout, QFrame,
                               QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListView,
                               QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from ui.calendario import POPUP


class Supervision(QWidget):
    def __init__(self):
        super().__init__()
        columna = QVBoxLayout(self)
        filtros = QHBoxLayout()
        self.buscar = QLineEdit()
        self.buscar.setPlaceholderText("Buscar por grupo, materia, tema o tutor")
        self.buscar.setAccessibleName("Buscar grupos")
        self.estado_grupo = QComboBox()
        self.estado_grupo.setAccessibleName("Estado del grupo")
        self.estado_grupo.addItem("Activos", 1)
        self.estado_grupo.addItem("Inactivos", 0)
        self.estado_grupo.addItem("Todos", None)
        self.actualizar = QPushButton("Actualizar")
        filtros.addWidget(self.buscar, 1)
        filtros.addWidget(self.estado_grupo)
        filtros.addWidget(self.actualizar)
        columna.addLayout(filtros)
        self.resultado = QLabel()
        columna.addWidget(self.resultado)
        self.grupo = QComboBox()
        self.grupo.setAccessibleName("Seleccionar grupo")
        for combo in (self.estado_grupo, self.grupo):
            combo.setView(QListView())
            combo.view().setStyleSheet(POPUP)
        columna.addWidget(self.grupo)
        self.ficha = QFrame()
        self.ficha.setObjectName("marmol")
        campos = QFormLayout(self.ficha)
        self.datos = {}
        for clave, titulo in (("tutor", "Tutor"), ("materia", "Materia"), ("tema", "Tema"),
                              ("nivel", "Nivel"), ("horario", "Horario"), ("plazas", "Ocupación")):
            valor = QLabel()
            valor.setTextFormat(Qt.TextFormat.PlainText)
            valor.setWordWrap(True)
            campos.addRow(titulo, valor)
            self.datos[clave] = valor
        columna.addWidget(self.ficha)
        self.aviso = QLabel()
        self.aviso.setWordWrap(True)
        columna.addWidget(self.aviso)
        self.tabla = QTableWidget(0, 4)
        self.tabla.setHorizontalHeaderLabels(["Pupilo", "Carnet", "Carrera", "Ciclo"])
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.verticalHeader().hide()
        header = self.tabla.horizontalHeader()
        for i in (0, 2):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        for i in (1, 3):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        columna.addWidget(self.tabla, 1)

    def mostrar_grupo(self, grupo):
        self.ficha.setVisible(grupo is not None)
        if grupo is not None:
            for clave, campo in self.datos.items():
                valor = (f"{grupo['inscritos']} de {grupo['cupo_maximo']} plazas"
                         if clave == "plazas" else grupo[clave])
                campo.setText(str(valor or "Sin especificar"))

    def mostrar_personas(self, personas, aviso):
        self.aviso.setText(aviso)
        self.tabla.setRowCount(len(personas))
        for fila, persona in enumerate(personas):
            for col, clave in enumerate(("nombre", "carnet", "carrera", "ciclo")):
                self.tabla.setItem(fila, col, QTableWidgetItem(str(persona[clave])))
        self.tabla.setVisible(bool(personas))
