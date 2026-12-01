from controllers.controlador_perfil import ControladorPerfil
from controllers.controlador_guia import ControladorGuia
from controllers.controlador_inicio import ControladorInicio
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox, QTableWidgetItem

from security.sesion_activa import obtener_id_perfil
from ui.ventana_agora_pupilo import VentanaAgoraPupilo
from controllers.validaciones import validar_entrega
from database import (
    crud_tareas,
    crud_asistencia_comunicados,
    crud_pupilos,
)


class ControladorPupilo:
    def __init__(self, ventana: VentanaAgoraPupilo):
        self.ventana = ventana
        self.id_pupilo = obtener_id_perfil()

        self._conectar_eventos()
        self._cargar_tablas_iniciales()
        self.controlador_inicio = ControladorInicio(ventana)
        self.asistente = ControladorGuia(ventana)
        self.perfil = ControladorPerfil(ventana)

    def _conectar_eventos(self):
        self.ventana.btn_enviar_entrega.clicked.connect(self.enviar_entrega)

    def _cargar_tablas_iniciales(self):
        if self.id_pupilo is None:
            return
        self.cargar_mis_desafios()
        self.cargar_edictos()
        self.cargar_companeros()

    @staticmethod
    def _poblar_tabla(tabla, filas: list[list]):
        tabla.setRowCount(0)
        for r, fila in enumerate(filas):
            tabla.insertRow(r)
            for c, valor in enumerate(fila):
                item = QTableWidgetItem(str(valor) if valor is not None else "")
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                tabla.setItem(r, c, item)

    # ------------------------------------------------------------------
    # PÁGINA 0: MIS DESAFÍOS Y ENTREGAS (8 columnas)
    # ["ID", "Ágora", "Materia", "Título", "Fecha Límite", "Buzón", "Entrega", "Nota"]
    # ------------------------------------------------------------------
    def cargar_mis_desafios(self):
        if self.id_pupilo is None:
            return

        desafios = crud_tareas.obtener_desafios_pupilo(self.id_pupilo)
        filas_tabla = []

        for d in desafios:
            id_d = d.get("id_desafio")
            agora = d.get("nombre_agora", "")
            materia = d.get("materia", "")
            titulo = d.get("titulo", "")
            fecha_lim = d.get("fecha_limite", "")
            estado_buzon = "Abierto" if d.get("buzon_abierto") else "Cerrado"

            if d.get("id_entrega") is not None:
                entrega = "Entregado"
            else:
                entrega = "Pendiente"

            calificacion = d.get("calificacion")
            nota = str(calificacion) if calificacion is not None else "Sin calificar"

            filas_tabla.append([
                id_d, agora, materia, titulo, fecha_lim, estado_buzon, entrega, nota
            ])

        self._poblar_tabla(self.ventana.tabla_mis_desafios, filas_tabla)

    def enviar_entrega(self):
        if self.id_pupilo is None:
            QMessageBox.warning(self.ventana, "Sesión requerida", "No se detectó un perfil de pupilo activo.")
            return

        fila = self.ventana.tabla_mis_desafios.currentRow()
        if fila < 0:
            QMessageBox.information(
                self.ventana,
                "Selección requerida",
                "Selecciona un desafío de la tabla antes de enviar tu entrega.",
            )
            return

        id_desafio = int(self.ventana.tabla_mis_desafios.item(fila, 0).text())
        estado_buzon = self.ventana.tabla_mis_desafios.item(fila, 5).text().strip()

        if estado_buzon.lower() == "cerrado":
            QMessageBox.warning(
                self.ventana,
                "Buzón cerrado",
                "El buzón de este desafío está cerrado y ya no admite entregas.",
            )
            return

        contenido = self.ventana.txt_contenido_entrega.toPlainText().strip()
        enlace = self.ventana.input_enlace_recurso.text().strip()

        es_valido, mensaje = validar_entrega(contenido, enlace)
        if not es_valido:
            QMessageBox.warning(self.ventana, "Validación de Entrega", mensaje)
            return

        exito, msg_bd = crud_tareas.enviar_entrega_buzon(
            id_desafio, self.id_pupilo, contenido, enlace
        )
        if not exito:
            QMessageBox.warning(self.ventana, "No se pudo enviar", msg_bd)
            return

        self.ventana.txt_contenido_entrega.clear()
        self.ventana.input_enlace_recurso.clear()
        self.cargar_mis_desafios()
        QMessageBox.information(self.ventana, "Entrega enviada", msg_bd)

    # ------------------------------------------------------------------
    # PÁGINA 1: EDICTOS DEL PUPILO (5 columnas)
    # ["Fecha", "Ágora", "Tutor", "Título", "Mensaje"]
    # ------------------------------------------------------------------
    def cargar_edictos(self):
        if self.id_pupilo is None:
            return

        edictos = crud_asistencia_comunicados.obtener_edictos_pupilo(self.id_pupilo)
        filas_tabla = []

        for ed in edictos:
            filas_tabla.append([
                ed.get("fecha_publicacion", ""),
                ed.get("nombre_agora", ""),
                ed.get("tutor", ""),
                ed.get("titulo", ""),
                ed.get("mensaje", ""),
            ])

        self._poblar_tabla(self.ventana.tabla_edictos_pupilo, filas_tabla)

    # ------------------------------------------------------------------
    # PÁGINA 2: COMPAÑEROS DE ÁGORA (5 columnas)
    # ["Ágora", "Carnet", "Nombre", "Carrera", "Ciclo"]
    # ------------------------------------------------------------------
    def cargar_companeros(self):
        if self.id_pupilo is None:
            return

        companeros = crud_pupilos.obtener_companeros_pupilo(self.id_pupilo)
        filas_tabla = []

        for c in companeros:
            filas_tabla.append([
                c.get("nombre_agora", ""),
                c.get("carnet", ""),
                c.get("nombre", ""),
                c.get("carrera", ""),
                c.get("ciclo", ""),
            ])

        self._poblar_tabla(self.ventana.tabla_companeros, filas_tabla)