# Sistema Atenea 🏛️

<div align="center">
  <img src="ui/assets/atenea.png" width="130" alt="Emblema del Sistema Atenea">

  **Sistema de gestión de refuerzos académicos**<br>
  *«El conocimiento construye el futuro»*
</div>

Atenea es una aplicación de escritorio desarrollada en **Python y PySide6**, con una base de datos compartida en **MySQL**. Reúne a tutores y pupilos para organizar sesiones de refuerzo, compartir materiales, entregar actividades y dar seguimiento a la participación. Su identidad visual se inspira en Atenea, la sabiduría y la antigua Grecia, con azul oscuro, dorado y superficies claras.

Esta versión corresponde a la entrega final de Programación Computacional III. El [manual de usuario (PDF)](docs/Manual_Usuario_Sistema_Atenea.pdf) explica el uso de las funciones de administración, tutor y pupilo mediante capturas y procedimientos.

## El problema que resuelve

Un refuerzo necesita conectar a las personas que practican el mismo contenido, organizar sus encuentros y mantener accesibles los materiales y las actividades. Atenea concentra ese trabajo en un sistema independiente de la administración de una universidad.

La unidad de trabajo es el **grupo de refuerzo o ágora**, definido por un tutor, una materia, un tema, un nivel esperado y un cupo. Pupilos de diferentes carreras pueden compartir un grupo cuando necesitan reforzar los mismos contenidos y tienen un nivel compatible. El nombre de una materia por sí solo no determina esa compatibilidad. Un tutor puede administrar varios grupos y un pupilo puede participar en varios refuerzos.

## Qué puede hacer cada rol

| Rol | Funciones disponibles |
| --- | --- |
| **Pupilo** | Consultar Inicio, grupos, próximas sesiones, desafíos y edictos; enviar una respuesta y un enlace por actividad; consultar compañeros; ver y descargar recursos; enviar mensajes; revisar pendientes con Atenea; consultar su perfil y gestionar su foto. |
| **Tutor** | Crear grupos por materia, tema y nivel; inscribir una selección de pupilos; programar sesiones; confirmar asistencias; publicar desafíos y abrir o cerrar sus buzones; consultar entregas; publicar edictos y recursos; usar mensajería y consultar el Oráculo de sus grupos. |
| **Administrador** | Crear cuentas y perfiles de tutor o pupilo; vincular una cuenta a un perfil existente; consultar el Inicio de otro perfil en modo de lectura; supervisar grupos y participantes; consultar el Oráculo con alcance global sobre los grupos activos. |

La **Vista por perfil** administrativa permite consultar el resumen de otra persona. No inicia sesión como esa persona ni habilita todas sus operaciones. La supervisión actual de grupos es de consulta.

## Módulos y reglas de funcionamiento

| Módulo | Funcionamiento |
| --- | --- |
| **Inicio** | Tarjetas de refuerzos, horarios, entregas, anuncios y próxima sesión, según la cuenta que inició sesión. |
| **Pupilos y grupos** | Selección múltiple para inscribir. La operación comprueba el cupo y guarda la selección en una transacción. |
| **Calendario** | Sesiones con tema, fecha y horas de inicio y fin. El tutor programa sus grupos y se comprueban cruces de horario. El pupilo consulta sus sesiones. |
| **Asistencia** | Casillas de presencia y tardanza, con observación opcional. La fecha se comprueba al guardar con la hora de El Salvador. Se distingue cada sesión del día; si no hay sesión programada, existe un registro diario de respaldo. |
| **Desafíos y buzones** | Actividades con fecha límite. El tutor controla si el buzón acepta entregas. Una nueva respuesta del mismo pupilo actualiza su entrega existente. |
| **Edictos** | Avisos publicados por el tutor para los integrantes de un grupo. |
| **Recursos** | Archivos de hasta **5 MiB**, almacenados en MySQL. Icono por formato, vista previa y descarga. La vista de Word muestra texto de `.docx`; CSV se limita a 200 filas y 30 columnas. |
| **Mensajes** | Conversaciones directas entre cuentas registradas, con búsqueda de destinatario e historial. |
| **Atenea** | Guía de tareas pendientes, sesiones, anuncios, recursos y mensajes por revisar. Abre la sección correspondiente y permite marcar elementos como revisados. Funciona mediante consultas y reglas; no utiliza un modelo de inteligencia artificial. |
| **Mi perfil** | Tarjeta de identidad del pupilo, avatar circular o iniciales, carrera, ciclo, carnet y correo. La foto tiene vista previa, Guardar, Descartar y Quitar, con confirmación y mensajes de resultado. |
| **Oráculo** | Resumen y gráficos de asistencia, entregas, carreras, ciclos y ocupación; filtro por grupo y exportación PNG. Consulta datos guardados en MySQL. |

En el perfil, los datos académicos se muestran en modo de lectura. La fotografía puede ser PNG o JPEG de hasta 8 MiB y 40 megapíxeles; se procesa a un máximo de 384 × 384 píxeles y se almacena como PNG. La vista previa se conserva si falla el guardado.

### Capturas

| Inicio de sesión | Panel de refuerzos |
| --- | --- |
| ![Acceso](docs/img/login.png) | ![Panel](docs/img/partenon.png) |

![Mi perfil con datos de ejemplo](docs/img/perfil.png)

La captura del perfil utiliza datos ficticios. Las otras capturas corresponden a las imágenes incorporadas al repositorio por el equipo.

## Arquitectura modular

| Carpeta o archivo | Responsabilidad |
| --- | --- |
| `main.py` | Crea la aplicación, verifica la conexión y abre el acceso. |
| `ui/` | Ventanas, tarjetas, formularios, menú lateral, visor y gráficos visibles. |
| `controllers/` | Recibe eventos, valida entradas y coordina las operaciones entre vistas y datos. |
| `database/` | Conexión, consultas, transacciones, esquema y migraciones. |
| `security/` | Comprobación de credenciales, generación de hashes y sesión activa en memoria. |
| `analytics/` | Generación de gráficos y exportación de reportes. |
| `docs/` | Capturas, [manual de usuario](docs/Manual_Usuario_Sistema_Atenea.pdf) y [guía para la exposición](docs/guia_exposicion.md). |

```mermaid
flowchart TD
    V["Vista PySide6"] -->|Evento| C["Controlador"]
    C -->|Validación y consulta| D["Acceso a datos"]
    D -->|SQL y transacción| B["MySQL"]
    B -->|Resultado| D
    D -->|Datos o error| C
    C -->|Actualizar interfaz| V
    S["Sesión activa"] --> C
    S --> D
```

Las cuentas de acceso se relacionan con los perfiles de tutores y pupilos. `inscripciones_agora` resuelve la relación de muchos a muchos entre pupilos y grupos. Los desafíos, sesiones, recursos y edictos pertenecen a un grupo; las entregas relacionan un desafío con un pupilo.

También se conservan los informes de [Laboratorio 1](<Laboratorio 1- Sistema Atenea.pdf>) y [Laboratorio 2](<Laboratorio 2- Sistema Atenea.pdf>) en la raíz del repositorio.

## Instalación y ejecución

Se requiere un servidor MySQL accesible, Python con `pip` y las dependencias de [requirements.txt](requirements.txt). El proyecto se ha trabajado con Python 3.12 y PySide6 6.12.0.

Las dependencias utilizadas directamente por los módulos son PySide6, mysql-connector-python, python-dotenv, Matplotlib y pandas. El archivo de requisitos también conserva dependencias del entorno de desarrollo; su presencia no significa que todas se utilicen en una función de la aplicación.

### 1. Preparar el proyecto en Windows

Desde PowerShell, en una instalación nueva:

```powershell
git clone https://github.com/Antoniox36/sistema_atenea.git
cd sistema_atenea
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Si ya tienes una copia y un entorno funcional, conserva ambos y aplica los archivos de la actualización.

### 2. Configurar la conexión

Si todavía no existe `.env`, copia la plantilla:

```powershell
Copy-Item .env.example .env
```

Configura `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD`. Utiliza los valores de tu servidor; la plantilla utiliza localhost como ejemplo. El sistema requiere definir el usuario y la contraseña de MySQL en el archivo local .env. El usuario de MySQL es distinto de las cuentas internas de Atenea. `.env` está excluido de Git.

### 3. Elegir el procedimiento de base de datos

| Situación | Procedimiento |
| --- | --- |
| **Instalación nueva, sin tablas** | Ejecuta [database/esquema_inicial.sql](database/esquema_inicial.sql). Crea las 15 tablas e incluye las estructuras de las migraciones 001 a 009. Después no vuelvas a aplicar esas migraciones. |
| **Base existente del proyecto** | Conserva los datos y ejecuta únicamente las migraciones pendientes. Para esta mejora del perfil no se necesita una migración adicional si ya aplicaste la 009. |
| **Reiniciar una demostración** | [database/atenea_mysql.sql](database/atenea_mysql.sql) requiere las tablas existentes y **borra los datos de la aplicación, salvo las cuentas administradoras**, para cargar ejemplos nuevos. No es el instalador del esquema. Ejecútalo solo en la base de demostración que quieras reiniciar. |

El esquema inicial utiliza `sistema_atenea`. Si eliges otro nombre, ajusta las sentencias `CREATE DATABASE` y `USE` y el valor `DB_NAME`. Si una tabla ya existe, detén la instalación nueva y revisa las migraciones pendientes.

Historial de migraciones para instalaciones anteriores:

| Orden | Cambio |
| --- | --- |
| 001 | Tema y nivel de los grupos. |
| 002 | Momento de confirmación de asistencia. |
| 003 | Sesiones del calendario. |
| 004 | Recursos de los grupos. |
| 005 | Mensajería. |
| 006 | Asistencia por sesión y registro diario. |
| 007 | Rol administrador y ampliación del hash de contraseña. |
| 008 | Elementos revisados en la guía Atenea. |
| 009 | Foto del perfil del pupilo. |

### 4. Crear el primer administrador

Con las tablas listas, ejecuta:

```powershell
.\venv\Scripts\python.exe alta_admin.py
```

El programa solicita una contraseña y **muestra una sentencia `INSERT`**. Debes ejecutarla en MySQL para crear `admin_atenea`; el programa no inserta la cuenta por sí mismo. Desde esa cuenta podrás crear los accesos de tutores y pupilos.

### 5. Iniciar Atenea

```powershell
.\venv\Scripts\python.exe main.py
```

Para la clase, el script de demostración incluye los tutores `antonio` y `marcela`, el pupilo `pupilo` y otros accesos de ejemplo. Sus credenciales y los datos que reinicia están descritos al principio del propio script.

## Reportes y comprobación

En la aplicación, un tutor o administrador puede abrir **Oráculo → Gráficos**, elegir una categoría y guardar el PNG. Los reportes se calculan a partir de los registros almacenados; si cargas la base de demostración, representan esos datos de ejemplo.

También se conservan las herramientas de terminal:

```powershell
.\venv\Scripts\python.exe -m analytics.graficos_progreso
.\venv\Scripts\python.exe -m analytics.exportar_oraculo
```

Estas herramientas realizan consultas globales usando la cuenta configurada en `.env`. El alcance por rol de la interfaz se gestiona desde el Oráculo de la aplicación.

Para verificar la sintaxis de los módulos, ejecuta:

```powershell
.\venv\Scripts\python.exe -m compileall -q main.py alta_admin.py analytics controllers database security ui
```

Esta comprobación no sustituye una prueba funcional. Verifica el inicio de sesión y las operaciones de los tres roles con una base MySQL de demostración en el equipo de presentación.

## Alcance actual y siguientes mejoras

- Las cuentas nuevas emplean PBKDF2-HMAC-SHA256 con sal; se mantiene compatibilidad con los hashes SHA-256 de los datos antiguos y de demostración.
- La administración cuenta con altas, consulta de perfiles y supervisión. La edición general de perfiles y grupos sigue pendiente.
- Mi perfil y su fotografía están disponibles para pupilos. Queda pendiente extenderlos a tutores y administradores y mostrar los avatares en las conversaciones.
- Atenea abre las secciones de pendientes. La navegación al elemento exacto y el marcado automático de lectura son mejoras pendientes.
- La revisión visual completa de las demás pantallas, los globos de conversación y la unificación global de diálogos claros siguen pendientes.
- La aplicación se conecta directamente a MySQL. Una evolución para uso fuera del entorno académico requeriría revisar despliegue, permisos y acceso a través de un servicio.

## Equipo

| Integrante | Carnet | Responsabilidad del equipo |
| --- | --- | --- |
| Oscar Antonio Ramos Carbajal — Coordinador | SMSS036825 | Base de datos, migraciones, coordinación y documentación. |
| Gabriel Alejandro Ramírez Segovia | SMSS015825 | Interfaz PySide6, vistas por rol y recursos visuales. |
| Pedro Pablo Trejo Guevara | SMSS023925 | Controladores, navegación y validaciones. |
| Samuel Alexander Aguilar Salamanca | SMSS125525 | Autenticación y gestión de sesión. |
| Fredy Alexander Rivas Loza | SMSS033025 | Consultas agregadas, gráficos y exportación CSV. |

Para explicar el proyecto y realizar una demostración ordenada, consulta [la guía de exposición](docs/guia_exposicion.md).
