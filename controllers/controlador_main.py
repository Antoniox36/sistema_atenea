from controllers.controlador_inicio import ControladorInicio
from datetime import datetime
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox, QTableWidgetItem

from security.sesion_activa import obtener_id_perfil, obtener_sesion
from ui.ventana_partenon import VentanaPartenon
from controllers.validaciones import (
    validar_pupilo,
    validar_agora,
    validar_desafio,
    validar_edicto,
)
from database import asistencia_grupo
from database.inscripciones import inscribir_grupo
from database.conexion import conectar_bd
from database import (
    crud_pupilos,
    crud_agoras,
    crud_tareas,
    crud_asistencia_comunicados,
)


class ControladorMain:
    def __init__(self, ventana: VentanaPartenon):
        self.ventana = ventana
        sesion = obtener_sesion()
        self.id_tutor = obtener_id_perfil()
        self.nombre_tutor = str(sesion.get("nombre") or "").strip()
        self.ids_agoras_tutor: set[int] = set()

        self._conectar_eventos()
        self._cargar_datos_iniciales()
        self.controlador_inicio = ControladorInicio(ventana)

    # ------------------------------------------------------------------
    # CONEXIONES (btn_cerrar_sesion ya está conectado en VentanaPartenon)
    # ------------------------------------------------------------------
    def _conectar_eventos(self):
        # Página 0: Pupilos y Ágoras
        self.ventana.btn_registrar_pupilo.clicked.connect(self.registrar_pupilo)
        if hasattr(self.ventana.spin_ciclo, "returnPressed"):
            self.ventana.spin_ciclo.returnPressed.connect(self.registrar_pupilo)
        else:
            self.ventana.spin_ciclo.lineEdit().returnPressed.connect(self.registrar_pupilo)

        self.ventana.btn_crear_agora.clicked.connect(self.crear_agora)
        self.ventana.combo_agora_inscripcion.currentIndexChanged.connect(self.cargar_candidatos)
        self.ventana.btn_inscribir_pupilo.clicked.connect(self.inscribir_pupilo)

        # Página 1: Desafíos y Buzones
        self.ventana.btn_crear_desafio.clicked.connect(self.crear_desafio)
        self.ventana.btn_abrir_buzon.clicked.connect(lambda: self._cambiar_estado_buzon(True))
        self.ventana.btn_cerrar_buzon.clicked.connect(lambda: self._cambiar_estado_buzon(False))
        self.ventana.btn_ver_entregas.clicked.connect(self.ver_entregas)

        # Página 2: Asistencia
        self.ventana.combo_agora_asistencia.currentIndexChanged.connect(
            self._al_cambiar_agora_asistencia
        )
        self.ventana.btn_actualizar_asistencia.clicked.connect(self._al_cambiar_agora_asistencia)
        self.ventana.btn_registrar_asistencia.clicked.connect(self.registrar_asistencia)

        # Página 3: Edictos
        self.ventana.btn_publicar_edicto.clicked.connect(self.publicar_edicto)

    def _cargar_datos_iniciales(self):
        self.cargar_pupilos()
        self.cargar_materias()
        self.cargar_selectores_agora()
        self.cargar_desafios()
        self.cargar_edictos()

    # ------------------------------------------------------------------
    # HELPERS DE TABLAS Y EXTRACCIÓN SEGURA
    # ------------------------------------------------------------------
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
    # PÁGINA 0: PUPILOS Y ÁGORAS
    # ------------------------------------------------------------------
    def cargar_pupilos(self):
        registros = crud_pupilos.obtener_pupilos()
        filas_tabla = []
        self.pupilos = registros
        self.cargar_candidatos()

        for p in registros:
            id_p = p.get("id_pupilo")
            carnet = p.get("carnet", "")
            nombre = p.get("nombre", "")
            carrera = p.get("carrera", "")
            ciclo = p.get("ciclo", "")
            correo = p.get("correo") or ""

            filas_tabla.append([id_p, carnet, nombre, carrera, ciclo, correo])

        self._poblar_tabla(self.ventana.tabla_pupilos, filas_tabla)

    def registrar_pupilo(self):
        carnet = self.ventana.input_carnet.text().strip()
        nombre = self.ventana.input_nombre_pupilo.text().strip()
        carrera = self.ventana.input_carrera.text().strip()
        ciclo = self.ventana.spin_ciclo.value()
        correo = self.ventana.input_correo_pupilo.text().strip()

        es_valido, mensaje = validar_pupilo(carnet, nombre, carrera, ciclo, correo)
        if not es_valido:
            QMessageBox.warning(self.ventana, "Validación de Pupilo", mensaje)
            return

        exito = crud_pupilos.registrar_pupilo(carnet, nombre, carrera, ciclo, correo)
        if not exito:
            QMessageBox.critical(
                self.ventana,
                "Error al registrar",
                "No se pudo registrar el pupilo. Verifica que el carnet no esté duplicado.",
            )
            return

        self.ventana.input_carnet.clear()
        self.ventana.input_nombre_pupilo.clear()
        self.ventana.input_carrera.clear()
        self.ventana.spin_ciclo.setValue(1)
        self.ventana.input_correo_pupilo.clear()

        self.cargar_pupilos()
        QMessageBox.information(self.ventana, "Pupilo registrado", "El pupilo fue registrado correctamente.")

    def cargar_materias(self):
        self.ventana.combo_materia.clear()
        materias = crud_agoras.obtener_materias()
        for m in materias:
            id_m = m.get("id_materia")
            codigo = m.get("codigo", "")
            nombre_m = m.get("nombre", "")
            etiqueta = f"{codigo} - {nombre_m}" if codigo else str(nombre_m)
            self.ventana.combo_materia.addItem(etiqueta, id_m)

    def _obtener_o_crear_id_materia(self) -> int | None:
        texto_materia = self.ventana.combo_materia.currentText().strip()
        idx = self.ventana.combo_materia.findText(texto_materia, Qt.MatchFlag.MatchFixedString)

        if idx >= 0:
            id_materia = self.ventana.combo_materia.itemData(idx)
            if id_materia is not None:
                return int(id_materia)

        # Buscar por nombre exacto en BD o insertar nueva materia si el tutor escribió una nueva
        for m in crud_agoras.obtener_materias():
            if m.get("nombre", "").strip().lower() == texto_materia.lower():
                return int(m["id_materia"])

        conexion = conectar_bd()
        if not conexion:
            return None

        cursor = None
        try:
            cursor = conexion.cursor()
            codigo_gen = f"MAT-{datetime.now().strftime('%H%M%S')}"
            cursor.execute(
                "INSERT INTO materias (codigo, nombre, area) VALUES (%s, %s, %s)",
                (codigo_gen, texto_materia, "General"),
            )
            conexion.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"[CTRL ERROR] No se pudo crear materia nueva: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
            conexion.close()

    def crear_agora(self):
        if self.id_tutor is None:
            QMessageBox.warning(self.ventana, "Sesión requerida", "No se detectó un perfil de tutor activo.")
            return

        nombre_agora = self.ventana.input_nombre_agora.text().strip()
        materia_texto = self.ventana.combo_materia.currentText().strip()
        horario = self.ventana.input_horario.text().strip()
        cupo = self.ventana.spin_cupo.value()

        tema = self.ventana.input_tema.text().strip()
        nivel = self.ventana.input_nivel.text().strip()
        if not tema or not nivel:
            QMessageBox.warning(self.ventana, "Grupo de refuerzo", "Indica el tema y el nivel esperado.")
            return

        es_valido, mensaje = validar_agora(nombre_agora, materia_texto, horario, cupo)
        if not es_valido:
            QMessageBox.warning(self.ventana, "Validación de Ágora", mensaje)
            return

        id_materia = self._obtener_o_crear_id_materia()
        if id_materia is None:
            QMessageBox.critical(self.ventana, "Error", "No se pudo asociar la materia seleccionada.")
            return

        exito = crud_agoras.crear_agora(nombre_agora, self.id_tutor, id_materia, horario, cupo, tema=tema, nivel=nivel)
        if not exito:
            QMessageBox.critical(self.ventana, "Error al crear Ágora", "No se pudo registrar el Ágora en MySQL.")
            return

        self.ventana.input_tema.clear()
        self.ventana.input_nivel.clear()
        self.ventana.input_nombre_agora.clear()
        self.ventana.input_horario.clear()
        self.ventana.spin_cupo.setValue(30)

        self.cargar_materias()
        self.cargar_selectores_agora()
        QMessageBox.information(self.ventana, "Grupo creado", "El grupo de refuerzo está listo.")

    def cargar_selectores_agora(self):
        agoras = crud_agoras.obtener_agoras(self.id_tutor) if self.id_tutor is not None else []

        self.ids_agoras_tutor = {int(a["id_agora"]) for a in agoras if a.get("id_agora") is not None}

        combos = [
            self.ventana.combo_agora_inscripcion,
            self.ventana.combo_agora_desafio,
            self.ventana.combo_agora_asistencia,
            self.ventana.combo_agora_edicto,
        ]

        for combo in combos:
            combo.blockSignals(True)
            combo.clear()
            for a in agoras:
                id_a = a.get("id_agora")
                nombre_a = a.get("nombre_agora", "")
                materia_a = a.get("materia", "")
                etiqueta = f"{nombre_a} ({materia_a})" if materia_a else str(nombre_a)
                detalles = [a[k] for k in ("tema", "nivel") if a.get(k)]
                combo.addItem(" · ".join([etiqueta, *detalles]), id_a)
            combo.blockSignals(False)

        self._al_cambiar_agora_asistencia()

        self.cargar_candidatos()

    def cargar_candidatos(self):
        grupo = self.ventana.combo_agora_inscripcion.currentData()
        if grupo is None:
            self.ventana.selector_pupilos.cargar([], set())
            return
        inscritos = crud_agoras.obtener_pupilos_de_agora(grupo)
        self.ventana.selector_pupilos.cargar(self.pupilos, {p["id_pupilo"] for p in inscritos})

    def inscribir_pupilo(self):
        grupo = self.ventana.combo_agora_inscripcion.currentData()
        if grupo is None:
            QMessageBox.warning(self.ventana, "Inscripción", "Selecciona un grupo.")
            return
        seleccion = self.ventana.selector_pupilos.seleccionados()
        exito, mensaje = inscribir_grupo(grupo, self.id_tutor, seleccion)
        if not exito:
            QMessageBox.warning(self.ventana, "Inscripción", mensaje)
            return
        self.cargar_candidatos()
        self._al_cambiar_agora_asistencia()
        QMessageBox.information(self.ventana, "Inscripción", mensaje)

    # ------------------------------------------------------------------
    # PÁGINA 1: DESAFÍOS Y BUZONES
    # ------------------------------------------------------------------
    def cargar_desafios(self):
        desafios = crud_tareas.obtener_desafios_por_agora()
        desafios = [d for d in desafios if d.get("id_agora") in self.ids_agoras_tutor]

        filas_tabla = []
        for d in desafios:
            id_d = d.get("id_desafio")
            agora = d.get("nombre_agora", "")
            titulo = d.get("titulo", "")
            fecha_lim = d.get("fecha_limite", "")
            estado_buzon = "Abierto" if d.get("buzon_abierto") else "Cerrado"
            filas_tabla.append([id_d, agora, titulo, fecha_lim, estado_buzon])

        self._poblar_tabla(self.ventana.tabla_desafios, filas_tabla)

    def crear_desafio(self):
        id_agora = self.ventana.combo_agora_desafio.currentData()
        titulo = self.ventana.input_titulo_desafio.text().strip()
        descripcion = self.ventana.txt_descripcion_desafio.toPlainText().strip()
        fecha_limite = self.ventana.input_fecha_limite.text().strip()
        buzon_abierto = self.ventana.chk_buzon_abierto.isChecked()

        if id_agora is None:
            QMessageBox.warning(self.ventana, "Ágora requerida", "Selecciona un Ágora.")
            return

        es_valido, mensaje = validar_desafio(titulo, descripcion, fecha_limite)
        if not es_valido:
            QMessageBox.warning(self.ventana, "Validación de Desafío", mensaje)
            return

        exito = crud_tareas.crear_desafio(int(id_agora), titulo, descripcion, fecha_limite, buzon_abierto)
        if not exito:
            QMessageBox.critical(self.ventana, "Error", "No se pudo crear el desafío en MySQL.")
            return

        self.ventana.input_titulo_desafio.clear()
        self.ventana.txt_descripcion_desafio.clear()
        self.ventana.input_fecha_limite.clear()

        self.cargar_desafios()
        QMessageBox.information(self.ventana, "Desafío creado", "El desafío fue publicado correctamente.")

    def _obtener_id_desafio_seleccionado(self) -> int | None:
        fila = self.ventana.tabla_desafios.currentRow()
        if fila < 0:
            QMessageBox.information(
                self.ventana,
                "Selección requerida",
                "Por favor selecciona un desafío de la tabla primero.",
            )
            return None
        item_id = self.ventana.tabla_desafios.item(fila, 0)
        return int(item_id.text()) if item_id else None

    def _cambiar_estado_buzon(self, abrir: bool):
        id_desafio = self._obtener_id_desafio_seleccionado()
        if id_desafio is None:
            return

        exito = crud_tareas.cambiar_estado_buzon(id_desafio, abrir)
        if not exito:
            QMessageBox.critical(self.ventana, "Error", "No se pudo actualizar el estado del buzón.")
            return

        self.cargar_desafios()
        estado_txt = "abierto" if abrir else "cerrado"
        QMessageBox.information(
            self.ventana,
            "Buzón actualizado",
            f"El buzón del desafío #{id_desafio} ahora está {estado_txt}.",
        )

    def ver_entregas(self):
        id_desafio = self._obtener_id_desafio_seleccionado()
        if id_desafio is None:
            return

        entregas = crud_tareas.obtener_entregas_de_desafio(id_desafio)
        filas_tabla = []

        for ent in entregas:
            filas_tabla.append([
                ent.get("carnet", ""),
                ent.get("pupilo", ""),
                ent.get("carrera", ""),
                ent.get("contenido_entrega", ""),
                ent.get("enlace_recurso") or "",
                ent.get("fecha_entrega", ""),
            ])

        self._poblar_tabla(self.ventana.tabla_entregas, filas_tabla)
        if not filas_tabla:
            QMessageBox.information(
                self.ventana,
                "Sin entregas",
                "Aún no hay entregas registradas para este desafío.",
            )

    # ------------------------------------------------------------------
    # PÁGINA 2: ASISTENCIA
    # ------------------------------------------------------------------
    def _al_cambiar_agora_asistencia(self):
        id_agora = self.ventana.combo_agora_asistencia.currentData()
        self.fecha_lista = None
        self.filas_asistencia = []
        estado = "Selecciona un grupo."
        if id_agora is not None:
            try:
                self.fecha_lista, self.filas_asistencia = asistencia_grupo.cargar(id_agora, self.id_tutor)
                estado = f"Fecha en El Salvador: {self.fecha_lista} · Inscritos: {len(self.filas_asistencia)}"
            except ValueError as error:
                estado = str(error)
        self.ventana.fecha_asistencia.setText(estado)
        self.ventana.lista_asistencia.cargar(self.filas_asistencia)
        self.ventana.btn_registrar_asistencia.setEnabled(bool(self.filas_asistencia))
        self.ventana.tabla_asistencias.setRowCount(0)
        if self.fecha_lista:
            self.cargar_asistencias(id_agora)

    def cargar_asistencias(self, id_agora: int):
        asistencias = crud_asistencia_comunicados.obtener_asistencias_agora(id_agora)
        filas_tabla = []

        for a in asistencias:
            filas_tabla.append([
                a.get("fecha_sesion", ""),
                a.get("carnet", ""),
                a.get("pupilo", ""),
                a.get("carrera", ""),
                a.get("estado", ""),
                a.get("observacion") or "",
            ])

        self._poblar_tabla(self.ventana.tabla_asistencias, filas_tabla)

    def registrar_asistencia(self):
        id_agora = self.ventana.combo_agora_asistencia.currentData()
        cambios = self.ventana.lista_asistencia.valores()
        if not cambios:
            return
        estados = [estado for estado, _ in cambios.values()]
        resumen = " · ".join(f"{e}: {estados.count(e)}" for e in ("Presente", "Tardanza", "Ausente"))
        confirmar = QMessageBox.question(
            self.ventana, "Confirmar asistencia",
            f"{self.fecha_lista} — {resumen}\n¿Guardar esta lista?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No,
        )
        if confirmar != QMessageBox.StandardButton.Yes:
            return
        try:
            asistencia_grupo.guardar(id_agora, self.id_tutor, self.fecha_lista, self.filas_asistencia, cambios)
        except ValueError as error:
            QMessageBox.warning(self.ventana, "Asistencia", str(error))
            return
        self._al_cambiar_agora_asistencia()
        QMessageBox.information(self.ventana, "Asistencia", "Lista guardada.")

    # ------------------------------------------------------------------
    # PÁGINA 3: EDICTOS
    # ------------------------------------------------------------------
    def cargar_edictos(self):
        edictos = crud_asistencia_comunicados.obtener_edictos_por_agora()
        if self.nombre_tutor:
            filtrados = [
                ed for ed in edictos
                if str(ed.get("tutor", "")).strip().lower() == self.nombre_tutor.lower()
            ]
            edictos = filtrados if filtrados else edictos

        filas_tabla = []
        for ed in edictos:
            filas_tabla.append([
                ed.get("fecha_publicacion", ""),
                ed.get("nombre_agora", ""),
                ed.get("tutor", ""),
                ed.get("titulo", ""),
                ed.get("mensaje", ""),
            ])

        self._poblar_tabla(self.ventana.tabla_edictos, filas_tabla)

    def publicar_edicto(self):
        if self.id_tutor is None:
            QMessageBox.warning(self.ventana, "Sesión requerida", "No se detectó un perfil de tutor activo.")
            return

        id_agora = self.ventana.combo_agora_edicto.currentData()
        titulo = self.ventana.input_titulo_edicto.text().strip()
        mensaje = self.ventana.txt_mensaje_edicto.toPlainText().strip()

        if id_agora is None:
            QMessageBox.warning(self.ventana, "Ágora requerida", "Selecciona un Ágora destino.")
            return

        es_valido, msg_error = validar_edicto(titulo, mensaje)
        if not es_valido:
            QMessageBox.warning(self.ventana, "Validación de Edicto", msg_error)
            return

        exito = crud_asistencia_comunicados.publicar_edicto(
            int(id_agora), self.id_tutor, titulo, mensaje
        )
        if not exito:
            QMessageBox.critical(self.ventana, "Error", "No se pudo publicar el edicto en MySQL.")
            return

        self.ventana.input_titulo_edicto.clear()
        self.ventana.txt_mensaje_edicto.clear()

        self.cargar_edictos()
        QMessageBox.information(self.ventana, "Edicto publicado", "El comunicado ha sido publicado.")