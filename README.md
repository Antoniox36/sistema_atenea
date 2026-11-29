# Sistema Atenea 🏛️

<div align="center">

**Sistema Académico y de Gestión de Tutorías**  
*«El conocimiento construye el futuro»*

[![Estado](https://img.shields.io/badge/Estado-Laboratorio%202-blue?style=for-the-badge&logo=git&logoColor=white)](https://github.com/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-GUI-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://doc.qt.io/qtforpython/)
[![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)

</div>

---

## 📌 Descripción

**Sistema Atenea** es una aplicación de escritorio modular para gestionar círculos de tutoría académica (**Ágoras**) y registrar, administrar y consultar a los **pupilos** (estudiantes) y mentores en un entorno colaborativo.

Este **Laboratorio 2 (Segundo Avance)** evoluciona el prototipo inicial hacia una persistencia centralizada en **MySQL**, conexión segura mediante variables de entorno, control de acceso diferenciado por roles (**tutor** y **pupilo**), gestión de desafíos con buzones de entrega, control de asistencias, publicación de edictos y generación de gráficos y reportes estadísticos con Pandas y Matplotlib.

---

## ✨ Funcionalidades del Laboratorio 2

| Funcionalidad | Estado |
| :--- | :---: |
| Inicio de sesión con contraseñas protegidas (SHA-256 + `hmac.compare_digest`) y control de sesión | ✅ |
| Enrutamiento según rol (`tutor` hacia **El Partenón** y `pupilo` hacia **El Ágora del Pupilo**) | ✅ |
| Registro de pupilos, creación de Ágoras e inscripción de estudiantes con validación de datos | ✅ |
| Gestión de desafíos, apertura/cierre de buzones y revisión de entregas | ✅ |
| Registro de asistencia por sesión y publicación/consulta de edictos | ✅ |
| Consulta de compañeros de Ágora para el pupilo | ✅ |
| Base de datos compartida en MySQL configurada mediante `.env` | ✅ |
| Estadísticas con Pandas y Matplotlib (gráficos y exportación CSV) | ✅ |

---

## 🖼️ Vista previa

<div align="center">

| Inicio de sesión | El Partenón (panel principal) | Estadísticas |
| :---: | :---: | :---: |
| <img src="docs/img/login.png" width="260" alt="Pantalla de inicio de sesión"> | <img src="docs/img/partenon.png" width="260" alt="Panel de administración El Partenón"> | <img src="docs/img/grafico.png" width="260" alt="Gráfico estadístico del sistema"> |

</div>

---

## 🧱 Arquitectura

El sistema separa responsabilidades en capas independientes. La interfaz nunca toca la base de datos: todo pasa por los controladores y las validaciones.

```mermaid
flowchart LR
    M["main.py"] --> UI["ui/<br>PySide6"]
    M --> C["controllers/<br>eventos y validación"]
    UI <--> C
    C --> S["security/<br>SHA-256 + HMAC"]
    C --> D["database/<br>MySQL"]
    A["analytics/<br>Pandas + Matplotlib"] --> D
```

```text
sistema_atenea/
├── main.py                                # Punto de entrada, validación de conexión y orquestador
├── requirements.txt                       # Dependencias del proyecto
├── README.md                              # Esta página
├── .env.example                           # Plantilla de variables de entorno
│
├── database/                              # CAPA DE DATOS
│   ├── atenea_mysql.sql                   # Script de base de datos, tablas y datos iniciales
│   ├── conexion.py                        # Conexión centralizada a MySQL mediante .env
│   ├── crud_pupilos.py                    # Inserción, consulta de pupilos y compañeros
│   ├── crud_agoras.py                     # Materias, tutores, Ágoras e inscripciones
│   ├── crud_tareas.py                     # Desafíos, buzones y entregas
│   └── crud_asistencia_comunicados.py     # Asistencias por sesión y edictos
│
├── security/                              # CAPA DE SEGURIDAD
│   ├── auth_manager.py                    # Hashing SHA-256, verificación de credenciales y rol
│   └── sesion_activa.py                   # Administración de la sesión activa en memoria
│
├── ui/                                    # CAPA DE INTERFAZ
│   ├── ventana_login.py                   # Pantalla de acceso
│   ├── ventana_partenon.py                # Panel principal del tutor (El Partenón)
│   └── ventana_agora_pupilo.py            # Vista del pupilo (El Ágora del Pupilo)
│
├── controllers/                           # CAPA DE CONTROLADORES
│   ├── controlador_login.py               # Eventos de autenticación y navegación por rol
│   ├── controlador_main.py                # Puente entre la vista del tutor y los módulos CRUD
│   ├── controlador_pupilo.py              # Puente entre la vista del pupilo y los módulos CRUD
│   └── validaciones.py                    # Validación de formularios, fechas, correos y enlaces
│
├── analytics/                             # CAPA ANALÍTICA
│   ├── graficos_progreso.py               # Gráficos estadísticos con Pandas y Matplotlib
│   └── exportar_oraculo.py                # Resumen de métricas, lote de gráficos y exportación CSV
│
└── docs/                                  # DOCUMENTACIÓN
    ├── img/                               # Capturas y gráficos generados
    └── reporte_atenea.csv                 # Reporte consolidado generado por analítica
```

---

## ⚙️ Instalación

Requiere **Python 3.10 o superior** y acceso al servidor **MySQL** configurado para el entorno de trabajo.

```bash
# 1. Clonar el repositorio
git clone https://github.com/Antoniox36/sistema_atenea.git
cd sistema_atenea

# 2. Crear y activar un entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Instalar las dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno locales a partir de .env.example
copy .env.example .env         # Windows
# cp .env.example .env         # macOS / Linux
```

Completa tu archivo `.env` local (sin subirlo al repositorio) con los datos de conexión de tu servidor MySQL y ejecuta `database/atenea_mysql.sql` para crear la base de datos y sus tablas.

---

## 🚀 Uso

### Aplicación principal

Ejecuta siempre desde la **raíz del proyecto**:

```bash
python main.py
```

El sistema verifica la conexión con MySQL antes de abrir la interfaz. Al autenticarse, dirige según el rol asignado en la base de datos:
- **Tutor:** accede a **El Partenón** para administrar pupilos, Ágoras, inscripciones, desafíos/buzones, asistencias y edictos.
- **Pupilo:** accede a **El Ágora del Pupilo** para consultar desafíos, enviar entregas en buzones abiertos, revisar edictos y ver compañeros.

### Módulo de estadísticas y reportes

```bash
# Generar los gráficos estadísticos en segundo plano
python -m analytics.graficos_progreso

# Obtener el resumen general, exportar el CSV y generar el paquete de gráficos
python -m analytics.exportar_oraculo
```

---

## 👥 Equipo

Cada integrante se responsabilizó de una capa, lo que permitió trabajar en paralelo en Git sin conflictos de integración.

| Integrante | Capa | Responsabilidad |
| :--- | :--- | :--- |
| **Antonio** *(Coordinador)* | `database/`, `docs/`, `main.py` | Esquema relacional en MySQL, conexión mediante `.env`, orquestación principal y documentación. |
| **Gabriel** | `ui/` | Interfaz en PySide6: ventanas sin marcos nativos, barras de navegación y vistas por rol. |
| **Pablo** | `controllers/` | Controladores de login, tutor y pupilo, enrutamiento por roles y validaciones de datos. |
| **Samuel** | `security/` | Hashing SHA-256, comparación segura con `hmac`, control de roles y sesión activa. |
| **Fredy** | `analytics/` | Procesamiento con Pandas, gráficos con Matplotlib y exportación de reportes. |

---

## ⚠️ Alcance y limitaciones del Laboratorio 2

- La conexión a la base de datos depende de la disponibilidad del servidor MySQL y de la configuración correcta del archivo local `.env`.
- Las contraseñas de prueba utilizan SHA-256 sin sal individual; se recomienda incorporar sal y funciones de derivación de clave (como PBKDF2 o scrypt) en etapas posteriores.
- La ruta de los recursos y módulos es relativa: el sistema debe ejecutarse siempre desde la raíz del proyecto.

---

## 🗺️ Hoja de ruta (Siguientes avances)

- [x] Migrar la persistencia a **MySQL** con usuarios configurados en la base de datos.
- [x] Incorporar **Ágoras**, **desafíos con buzones**, **asistencias**, **edictos** y **compañeros**.
- [x] Diferenciar flujos y permisos entre los roles **tutor** y **pupilo**.
- [ ] Incorporar sal aleatoria y derivación de clave (PBKDF2 o scrypt) en el almacenamiento de contraseñas.
- [ ] Ampliar los reportes y herramientas de seguimiento académico.

---

<div align="center">
  <small>Desarrollado por el equipo de ingeniería para la entrega del Laboratorio 2 — Noviembre 2026.</small>
</div>