from database import guia_atenea
from PySide6.QtWidgets import QMessageBox


class ControladorGuia:
    def __init__(self, ventana):
        self.v = ventana
        self.guia = ventana.guia
        self.guia.actualizar.clicked.connect(self.cargar)
        self.guia.revisar.connect(self.revisar)
        self.guia.abrir.connect(self.abrir)
        ventana.stacked_paginas.currentChanged.connect(self.al_cambiar)
        self.cargar()

    def al_cambiar(self, indice):
        pagina = self.v.stacked_paginas.widget(indice)
        if pagina in (self.v.inicio, self.v.pagina_guia):
            self.cargar()

    def cargar(self):
        try:
            datos = guia_atenea.consultar()
        except ValueError as error:
            self.guia.mostrar({}, str(error))
            self.v.btn_atenea.setText("Atenea · Revisar conexión")
            return
        self.guia.mostrar(datos)
        cantidad = sum(map(len,datos.values()))
        self.v.btn_atenea.setText(f"Atenea · {cantidad}" if cantidad else "Atenea · Al día")

    def revisar(self, tipo, ident):
        try:
            guia_atenea.revisar(tipo,ident)
        except ValueError as error:
            QMessageBox.warning(self.guia,"Atenea",str(error))
        self.cargar()

    def abrir(self, tipo):
        botones = {"tarea":self.v.btn_nav_mis_desafios, "sesion":self.v.btn_nav_calendario,
                   "aviso":self.v.btn_nav_mis_edictos, "recurso":self.v.btn_nav_recursos,
                   "mensaje":self.v.btn_nav_mensajes}
        botones[tipo].click()
