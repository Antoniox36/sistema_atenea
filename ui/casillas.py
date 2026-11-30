from pathlib import Path

from PySide6.QtWidgets import QCheckBox


class Casilla(QCheckBox):
    """Casilla legible con cualquiera de los temas de escritorio."""
    def __init__(self, texto="", parent=None):
        super().__init__(texto, parent)
        marca = (Path(__file__).parent / "assets" / "marca_asistencia.svg").resolve().as_posix()
        self.setStyleSheet(
            "QCheckBox {color: #18283e; spacing: 8px; padding: 3px;}"
            "QCheckBox::indicator {width: 18px; height: 18px; background: white;"
            "border: 2px solid #516881; border-radius: 3px;}"
            f'QCheckBox::indicator:checked {{image: url("{marca}"); background: #193a5b;}}'
            "QCheckBox:disabled {color: #626d79;}"
        )
