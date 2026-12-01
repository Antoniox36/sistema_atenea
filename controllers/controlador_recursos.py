import csv
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile
from ui.visor_recursos import Visor
from pathlib import Path
from PySide6.QtCore import QIODevice, QSaveFile, Qt
from PySide6.QtWidgets import QFileDialog, QListWidgetItem, QMessageBox
from database import recursos


class ControladorRecursos:
    def __init__(self, ventana):
        self.v = ventana.recursos
        self.ventana = ventana
        self.v.grupo.currentIndexChanged.connect(self.listar)
        self.v.actualizar.clicked.connect(self.actualizar)
        self.v.subir.clicked.connect(self.publicar)
        self.v.ver.connect(self.ver)
        self.v.bajar.connect(self.descargar)
        ventana.stacked_paginas.currentChanged.connect(self.al_cambiar)

    def al_cambiar(self, indice):
        if self.ventana.stacked_paginas.widget(indice) is self.ventana.pagina_recursos:
            self.actualizar()

    def actualizar(self):
        combo = self.v.grupo
        anterior = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        error = ""
        try:
            for g in recursos.grupos():
                combo.addItem(g["nombre_agora"], g["id_agora"])
            indice = combo.findData(anterior)
            if indice >= 0:
                combo.setCurrentIndex(indice)
        except ValueError as exc:
            error = str(exc)
        finally:
            combo.blockSignals(False)
        self.listar()
        if error:
            self.v.estado.setText(error)

    def listar(self):
        self.v.limpiar()
        grupo = self.v.grupo.currentData()
        self.v.subir.setEnabled(grupo is not None)
        if grupo is None:
            self.v.estado.setText("No tienes grupos de refuerzo activos.")
            return
        try:
            filas = recursos.listar(grupo)
        except ValueError as exc:
            self.v.estado.setText(str(exc))
            return
        self.v.estado.setText(f"Archivos disponibles: {len(filas)}" if filas else "Todavía no hay archivos en este grupo.")
        for f in filas:
            self.v.agregar(f)

    def publicar(self):
        ruta, _ = QFileDialog.getOpenFileName(self.v, "Selecciona un recurso")
        if not ruta:
            return
        try:
            with open(ruta, "rb") as archivo:
                datos = archivo.read(recursos.MAX_BYTES + 1)
            recursos.publicar(self.v.grupo.currentData(), Path(ruta).name, datos)
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self.v, "Recursos", str(exc))
            return
        self.listar()

    def ver(self, ident):
        try:
            fila = recursos.descargar(ident)
            visor = Visor(fila["nombre"], bytes(fila["contenido"]), self.v)
            try:
                visor.exec()
            finally:
                visor.deleteLater()
        except (ValueError, BadZipFile, ParseError, KeyError, csv.Error, ImportError, RuntimeError, OSError) as exc:
            QMessageBox.warning(self.v, "Vista previa", f"No se pudo mostrar el archivo. {exc}")

    def descargar(self, ident):
        try:
            fila = recursos.descargar(ident)
            nombre = Path(fila["nombre"].replace("\\", "/")).name
            ruta, _ = QFileDialog.getSaveFileName(self.v, "Guardar recurso", nombre)
            if not ruta:
                return
            destino = QSaveFile(ruta)
            if not destino.open(QIODevice.OpenModeFlag.WriteOnly):
                raise ValueError(destino.errorString())
            datos = bytes(fila["contenido"])
            if destino.write(datos) != len(datos) or not destino.commit():
                raise ValueError("No se pudo guardar el archivo completo.")
            self.v.estado.setText("Descarga guardada.")
        except ValueError as exc:
            QMessageBox.warning(self.v, "Recursos", str(exc))
