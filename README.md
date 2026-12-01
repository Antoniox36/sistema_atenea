# Sistema Atenea 🏛️

<div align="center">

<img src="ui/assets/atenea.png" width="140" alt="Logo del Sistema Atenea">

**Sistema Académico y de Gestión de Refuerzos**  
*«El conocimiento construye el futuro»*

[![Estado](https://img.shields.io/badge/Estado-Segundo%20Avance-D7B45A?style=for-the-badge&logo=git&logoColor=14243A)](https://github.com/Antoniox36/sistema_atenea)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-6.12.0-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://doc.qt.io/qtforpython/)
[![MySQL](https://img.shields.io/badge/MySQL-Cliente--Servidor-00758F?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)

</div>

---

## 📌 Descripción del proyecto

**Sistema Atenea** es una aplicación de escritorio modular desarrollada en **PySide6** y respaldada por una base de datos centralizada en **MySQL**, diseñada para organizar y dar seguimiento a **refuerzos académicos universitarios**.

Cada grupo de refuerzo tiene asignado un **tutor** y una **materia**, incorporando criterios de **tema y nivel** que permiten reunir en un mismo espacio a pupilos de distintas carreras que necesitan practicar exactamente los mismos contenidos. En este **Segundo Avance**, la plataforma opera con tres roles diferenciados (**Pupilo**, **Tutor** y **Administrador**), resumen operativo en **Inicio**, programación de sesiones en calendario, toma de asistencia por sesión con registro de hora, tareas, almacenamiento de materiales en MySQL (hasta 5 MiB por archivo), mensajería interna y generación de reportes estadísticos.

---

## ✨ Funcionalidades por rol

| Rol | Funciones disponibles |
| :--- | :--- |
| **Pupilo** | Consultar sus grupos de refuerzo, anuncios, tareas y sesiones programadas; entregar actividades; visualizar o descargar recursos compartidos y enviar mensajes. |
| **Tutor** | Crear grupos por materia, tema y nivel; inscribir múltiples pupilos; programar sesiones en calendario; confirmar asistencia por sesión; gestionar tareas; publicar avisos y materiales (hasta 5 MiB) y enviar mensajes. |
| **Administrador** | Crear cuentas de tutor o pupilo junto con su perfil académico, o habilitar acceso a un perfil existente desde su pantalla de administración de cuentas. |

### Aspectos destacados de operación

* **Panel de Inicio:** Resume los grupos activos, horarios, entregas y anuncios, destacando de forma prioritaria la próxima sesión programada.
* **Control de asistencia:** Distingue las sesiones programadas del día registrando la hora de confirmación; cuando un grupo no tiene sesión programada, admite un registro diario de respaldo.
* **Repositorio de recursos:** Los materiales compartidos se almacenan directamente en MySQL con un límite de **5 MiB** por archivo y cuentan con visor y descarga integrada.

---

## 📦 Librerías y versiones

El proyecto requiere **Python 3.10 o superior**. A continuación se detallan las librerías principales y sus respectivas versiones fijadas en `requirements.txt`:

| Librería | Versión | Función dentro del proyecto |
| :--- | :---: | :--- |
| `PySide6` | `6.12.0` | Construcción de la interfaz gráfica de escritorio, ventanas por rol, tablas y visor de archivos. |
| `mysql-connector-python` | `26.10.0` | Conexión cliente-servidor, transacciones y consultas hacia MySQL. |
| `python-dotenv` | `1.2.4` | Carga segura de parámetros de conexión desde el archivo local `.env`. |
| `pandas` | `3.0.6` | Procesamiento y agrupación de datos académicos para analítica. |
| `matplotlib` | `3.11.2` | Generación de gráficos estadísticos en formato PNG. |
| `numpy` | `2.5.4` | Soporte numérico para cálculo de métricas y series de datos. |
| `pydantic` | `2.14.2` | Validación de estructuras y tipos de datos. |

*(El listado completo de dependencias y subdependencias se encuentra en el archivo `requirements.txt` en la raíz del repositorio).*

---

## ⚙️ Pasos para la instalación y ejecución

### 1. Clonar el repositorio y crear el entorno virtual (Windows PowerShell)

```powershell
# Clonar el proyecto
git clone https://github.com/Antoniox36/sistema_atenea.git
cd sistema_atenea

# Crear entorno virtual e instalar dependencias
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configurar las variables de entorno

Crea el archivo local `.env` a partir de la plantilla `.env.example` (únicamente si aún no existe en tu equipo):

```powershell
Copy-Item .env.example .env
```

Completa en tu archivo `.env` local (excluido de Git) los datos de conexión al servidor MySQL autorizado (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD`). La cuenta utilizada para conectar con MySQL es independiente de las cuentas internas con las que los usuarios inician sesión en Atenea.

### 3. Configurar la base de datos y aplicar migraciones

* **Instalación nueva de laboratorio:** Ejecuta `database/atenea_mysql.sql` en un servidor aislado y luego aplica las migraciones de `database/migraciones/`.
* **Base de datos existente:** Aplica únicamente las migraciones pendientes en orden secuencial:

| Orden | Archivo en `database/migraciones/` | Descripción del cambio |
| :---: | :--- | :--- |
| `001` | `001_grupos_refuerzo.sql` | Incorporación de tema y nivel en grupos de refuerzo. |
| `002` | `002_hora_asistencia.sql` | Registro de hora exacta al tomar asistencia. |
| `003` | `003_calendario.sql` | Programación de sesiones en calendario. |
| `004` | `004_recursos.sql` | Almacenamiento de materiales compartidos por grupo (límite 5 MiB). |
| `005` | `005_mensajes.sql` | Mensajería directa entre usuarios. |
| `006` | `006_asistencia_sesiones.sql` | Asistencia independiente por sesión del día y respaldo diario. |
| `007` | `007_cuentas.sql` | Rol administrativo y gestión de cuentas nuevas. |

### 4. Crear la cuenta administradora inicial y ejecutar el sistema

En una instalación nueva, después de aplicar la migración `007`, ejecuta el asistente para generar la sentencia del primer administrador y luego inicia la aplicación desde la raíz del proyecto:

```powershell
.\venv\Scripts\python.exe alta_admin.py
.\venv\Scripts\python.exe main.py
```

### 5. Generar reportes estadísticos (opcional)

Con la conexión a MySQL configurada, los gráficos y reportes consolidados se generan desde la terminal:

```powershell
.\venv\Scripts\python.exe -m analytics.graficos_progreso
.\venv\Scripts\python.exe -m analytics.exportar_oraculo
```

---

## 🧱 Arquitectura y organización del código

```mermaid
flowchart LR
    M["main.py"] --> UI["ui/<br>PySide6"]
    M --> C["controllers/<br>Eventos y Validación"]
    UI <--> C
    C --> S["security/<br>Autenticación y Sesión"]
    C --> D["database/<br>MySQL"]
    S --> D
    A["analytics/<br>Pandas + Matplotlib"] --> D
```

```text
sistema_atenea/
├── main.py                      # Punto de entrada y arranque de la aplicación
├── alta_admin.py                # Herramienta para generar la primera cuenta administradora
├── requirements.txt             # Librerías y versiones fijadas del proyecto
├── .env.example                 # Plantilla pública de variables de entorno
├── README.md                    # Documentación general del repositorio
│
├── ui/                          # CAPA DE INTERFAZ (PySide6)
│   └── assets/                  # Logo institucional (atenea.png) e íconos SVG
├── controllers/                 # CAPA DE CONTROLADORES (eventos, navegación y validaciones)
├── database/                    # CAPA DE DATOS (conexión MySQL, consultas y migraciones/)
├── security/                    # CAPA DE SEGURIDAD (verificación de credenciales y sesión activa)
├── analytics/                   # CAPA ANALÍTICA (consultas agregadas, gráficos y exportación CSV)
└── docs/                        # DOCUMENTACIÓN (informes y capturas del proyecto)
```

---

## 👥 Integrantes del equipo

| Nombre completo | Carnet | Capa / Responsabilidad |
| :--- | :---: | :--- |
| **Oscar Antonio Ramos Carbajal** *(Coordinador)* | `SMSS036825` | Base de datos, migraciones, coordinación y documentación. |
| **Gabriel Alejandro Ramírez Segovia** | `SMSS015825` | Interfaz gráfica en PySide6, vistas por rol y recursos visuales. |
| **Pedro Pablo Trejo Guevara** | `SMSS023925` | Controladores de eventos, navegación y validaciones. |
| **Samuel Alexander Aguilar Salamanca** | `SMSS125525` | Autenticación, control de acceso y gestión de sesión activa. |
| **Fredy Alexander Rivas Loza** | `SMSS033025` | Consultas agregadas, gráficos estadísticos y exportación CSV. |

---

<div align="center">
  <small>Desarrollado colaborativamente para la entrega del Segundo Avance — Ingeniería en Sistemas y Redes Informáticas (2026).</small>
</div>