from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHeaderView, QLineEdit, QTableWidget, QTableWidgetItem

from ui.casillas import Casilla


class ListaAsistencia(QTableWidget):
    def __init__(self):
        super().__init__(0, 4)
        self.setObjectName("dataTable")
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        self.verticalHeader().hide()
        self.verticalHeader().setDefaultSectionSize(40)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setHorizontalHeaderLabels(["Pupilo", "Presente", "Tardanza", "Observación"])
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.horizontalHeader().setStretchLastSection(True)
        self.setMinimumHeight(220)
        self.campos = {}

    def cargar(self, filas):
        self.campos.clear()
        self.setRowCount(0)
        self.setRowCount(len(filas))
        for indice, p in enumerate(filas):
            nombre = QTableWidgetItem(f"{p['carnet']} · {p['nombre']}")
            nombre.setFlags(nombre.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.setItem(indice, 0, nombre)
            presente, tarde = Casilla(), Casilla()
            presente.setAccessibleName("Presente: " + p["nombre"])
            tarde.setAccessibleName("Tardanza: " + p["nombre"])
            presente.setChecked(p["estado"] in ("Presente", "Tardanza"))
            tarde.setChecked(p["estado"] == "Tardanza")
            presente.toggled.connect(lambda si, t=tarde: t.setChecked(False) if not si else None)
            tarde.toggled.connect(lambda si, pr=presente: pr.setChecked(True) if si else None)
            nota = QLineEdit()
            nota.setMaxLength(200)
            nota.setText(p["observacion"] or "")
            for columna, campo in enumerate((presente, tarde, nota), 1):
                self.setCellWidget(indice, columna, campo)
            self.campos[p["id_pupilo"]] = (presente, tarde, nota)

    def valores(self):
        cambios = {}
        for ident, (presente, tarde, nota) in self.campos.items():
            estado = "Presente" if presente.isChecked() else "Ausente"
            if tarde.isChecked():
                estado = "Tardanza"
            cambios[ident] = (estado, nota.text().strip())
        return cambios
