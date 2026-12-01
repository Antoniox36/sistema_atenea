from datetime import datetime, timedelta, timezone

from PySide6.QtCore import QDate, QLocale, QTime, Qt
from PySide6.QtGui import QColor, QTextCharFormat
from PySide6.QtWidgets import (
    QCalendarWidget, QComboBox, QFrame, QWidget, QListView, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QMessageBox, QPushButton, QTimeEdit, QVBoxLayout,
)


POPUP = """
QListView {background: #ffffff; color: #193550; border: 1px solid #b4c6d8;
           selection-background-color: #254866; selection-color: white;}
QListView::item {padding: 6px;}
QListView::item:selected, QListView::item:hover {background: #254866; color: white;}
"""

ESTILO = """
QWidget#agenda {background: #f5f7fa;}
QLabel {color: #213750;}
QLineEdit, QTimeEdit, QComboBox, QListWidget, QCalendarWidget QAbstractItemView {
    background: white; alternate-background-color: #edf2f7; color: #182e44;
    selection-color: white; selection-background-color: #264b69; border: 1px solid #c4d1df;}
QCalendarWidget QWidget#qt_calendar_navigationbar, QCalendarWidget QToolButton {
    background: #193650; color: white;}
QCalendarWidget QMenu, QCalendarWidget QSpinBox {background: white; color: #193650;}
QCalendarWidget QMenu::item:selected {background: #254866; color: white;}
QPushButton:disabled {background: #e4e9ee; color: #516477;}
"""


class Calendario(QWidget):
    def __init__(self, tutor, parent=None):
        super().__init__(parent)
        self.setLocale(QLocale("es_SV"))
        self.setObjectName("agenda")
        self.setStyleSheet(ESTILO)
        columna = QVBoxLayout(self)
        cabecera = QHBoxLayout()
        titulo = QLabel("Calendario de refuerzos")
        titulo.setObjectName("sectionHeading")
        cabecera.addWidget(titulo, 1)
        self.actualizar = QPushButton("Actualizar")
        self.actualizar.setObjectName("primaryButton")
        cabecera.addWidget(self.actualizar)
        columna.addLayout(cabecera)
        tarjeta = QFrame()
        tarjeta.setObjectName("surfaceCard")
        panel = QHBoxLayout(tarjeta)
        columna.addWidget(tarjeta)
        self.mes = QCalendarWidget()
        self.mes.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        hoy = datetime.now(timezone(-timedelta(hours=6)))
        self.mes.setSelectedDate(QDate(hoy.year, hoy.month, hoy.day))
        panel.addWidget(self.mes, 1)
        agenda = QVBoxLayout()
        panel.addLayout(agenda, 1)
        self.estado = QLabel()
        agenda.addWidget(self.estado)
        self.lista = QListWidget()
        self.lista.setWordWrap(True)
        agenda.addWidget(self.lista)
        self.grupo = QComboBox()
        self.grupo.setView(QListView())
        self.grupo.view().setStyleSheet(POPUP)
        self.tema = QLineEdit()
        self.tema.setMaxLength(160)
        self.inicio = QTimeEdit(QTime(9, 0))
        self.fin = QTimeEdit(QTime(10, 0))
        self.guardar = QPushButton("Programar sesión")
        self.cancelar = QPushButton("Cancelar sesión seleccionada")
        self.ayuda = QLabel()
        self.ayuda.setWordWrap(True)
        if tutor:
            caja = QFrame()
            caja.setObjectName("surfaceCard")
            campos = QVBoxLayout(caja)
            columna.addWidget(caja)
            form = QFormLayout()
            form.addRow("Grupo", self.grupo)
            form.addRow("Tema de la sesión", self.tema)
            horas = QHBoxLayout()
            for etiqueta, campo in (("Desde", self.inicio), ("hasta", self.fin)):
                campo.setDisplayFormat("HH:mm")
                horas.addWidget(QLabel(etiqueta))
                horas.addWidget(campo)
            form.addRow("Hora de El Salvador", horas)
            campos.addLayout(form)
            campos.addWidget(self.ayuda)
            self.guardar.setObjectName("primaryButton")
            campos.addWidget(self.guardar)
            agenda.addWidget(self.cancelar)
        columna.addStretch()
        self.marcas = []

    def destacar(self, filas):
        for dia in self.marcas:
            self.mes.setDateTextFormat(dia, QTextCharFormat())
        self.marcas = []
        estilo = QTextCharFormat()
        estilo.setBackground(QColor("#dcecf0"))
        estilo.setForeground(QColor("#173950"))
        for fecha in sorted({r["inicio"].date() for r in filas}):
            dia = QDate(fecha.year, fecha.month, fecha.day)
            self.marcas.append(dia)
            self.mes.setDateTextFormat(dia, estilo)

    def confirmar_cancelacion(self):
        return QMessageBox.question(self, "Cancelar sesión", "¿Cancelar la sesión seleccionada para todo el grupo?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                    QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes
