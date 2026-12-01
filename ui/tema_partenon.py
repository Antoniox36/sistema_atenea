"""Estilo compartido de los paneles académicos y administrativos."""

TEMA = """
QWidget#mainWindow { background: #f5f6f7; }
        QFrame#appContainer {
background: #f5f6f7; border: 1px solid #DCE2E9; border-radius: 12px;
        }
        QWidget#contentArea { background: #f5f6f7; }
        QFrame#sidebar {
background: #172c43; border-top-left-radius: 12px;
border-bottom-left-radius: 12px;
        }
        QLabel#sidebarLogo {
background: #1D334D; border-radius: 28px; color: white;
font: bold 24px Georgia;
        }
        QLabel#sidebarBrand { color:#f4d889; font: bold 22px Georgia; letter-spacing: 2px; }
        QLabel#sidebarCaption { color: #A2B4C8; font-size: 9px; font-weight: 600; letter-spacing: 1px; }
        QLabel#navHeading { color: #8395A7; font-size: 9px; font-weight: 700; letter-spacing: 1px; }
        QLabel#sidebarFooter { color: #8395A7; font-size: 12px; }
        QFrame#topbar { background: #172c43; border-radius: 8px; }
        QLabel#pageTitle { color: white; font-size: 16px; font-weight: 700; }
        QLabel#pageSubtitle { color: #AEC1D5; font-size: 12px; }
        QLabel#activeUser { color: #f5f6f7; font-size: 12px; font-weight: 600; }
        QLabel#sectionHeading { color: #18334b; font: bold 24px Georgia; }
        QLabel#sectionDescription, QLabel#cardHint { color: #778393; font-size: 13px; }
        QLabel#cardTitle { color: #1D2D42; font-size: 14px; font-weight: 700; }
        QLabel#fieldLabel { color: #354255; font-size: 12px; font-weight: 600; }
        QFrame#surfaceCard { background: #fffefb; border: 1px solid #d6dce0; border-top: 3px solid #b28b43; border-radius: 10px; }
        QLineEdit,
QListView, QComboBox, QSpinBox, QTextEdit {
background: #FBFCFD; border: 1px solid #D8DEE6; border-radius: 5px;
color: #202B3A; font-size: 13px; min-height: 20px; padding: 6px 8px;
selection-background-color: #52657A;
        }
        QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus { border-color: #76899E; }
        QCheckBox { color: #354255; font-size: 13px; spacing: 7px; }
        QPushButton#toggleButton, QPushButton#primaryButton {
background: #D7B45A; color: #17263A; border: none; border-radius: 5px;
font-size: 13px; font-weight: 700; padding: 7px 12px;
        }
        QPushButton#toggleButton { background: #1D334D; color: white; }
        QPushButton#primaryButton:hover { background: #E1C574; }
        QPushButton#secondaryButton {
background: #EEF2F6; color: #263447; border: 1px solid #D8DEE6;
border-radius: 5px; font-size: 13px; font-weight: 600; padding: 7px 12px;
        }
        QPushButton#navButton {
background: transparent; color: #D8E0E9; border: none; border-radius: 5px;
text-align: left; padding: 10px 9px; font-size: 13px;
        }
        QPushButton#navButton:hover {background:#28435a;color:white;}
QPushButton#navButton:checked {background:#f0d696;color:#19334b;font-weight:bold;}
        QPushButton#logoutButton {
background: #1D334D; color: white; border: 1px solid #40536A;
border-radius: 5px; padding: 6px 9px; font-size: 12px;
        }
        QTableWidget#dataTable {
background: white; alternate-background-color: #f5f6f7;
border: 1px solid #E1E6EC; border-radius: 5px; color: #263447;
font-size: 12px; selection-background-color: #E5EBF1; selection-color: #17263A;
        }
        QHeaderView::section {
background: #EEF2F6; border: none; border-bottom: 1px solid #DCE2E9;
color: #455365; font-size: 12px; font-weight: 700; padding: 8px 5px;
        }
        QScrollArea { background: transparent; }
        
QLabel { color:#20364c; background:transparent; }
QPushButton { background:#e9eef2; color:#21384c; border:1px solid #bfcdd7; border-radius:6px; padding:6px 10px; }
QPushButton:disabled {color:#637386;background:#eceff1;}
QComboBox QAbstractItemView {color:#1c344a;background:white;selection-color:white;selection-background-color:#294963;}
"""
