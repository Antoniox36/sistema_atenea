# Sistema Atenea

Aplicación de escritorio para organizar refuerzos académicos. Cada grupo tiene un tutor y una materia. El tema y el nivel permiten reunir a pupilos de distintas carreras que necesitan practicar lo mismo. La interfaz está hecha en PySide6 y la información compartida se guarda en MySQL.

## Qué puede hacer cada usuario

| Rol | Funciones disponibles |
| --- | --- |
| Pupilo | Consultar sus refuerzos, anuncios, tareas y sesiones, entregar actividades, ver o descargar recursos y enviar mensajes. |
| Tutor | Crear grupos, inscribir varios pupilos, programar sesiones, confirmar asistencia, gestionar tareas, publicar avisos y materiales, y enviar mensajes. |
| Administrador | Crear una cuenta de tutor o pupilo junto con su perfil, o dar acceso a un perfil existente. Actualmente utiliza una pantalla propia de administración de cuentas. |

Inicio resume los grupos, horarios, entregas y anuncios, y muestra la próxima sesión programada. La asistencia distingue las sesiones del día. Cuando un grupo no tiene sesión programada, admite un registro diario. Los recursos se guardan en MySQL con un límite de 5 MiB por archivo.

## Abrir el proyecto en Windows

Desde la carpeta que contiene `main.py`, con el entorno que ya usa el proyecto:

```powershell
.\venv\Scripts\python.exe main.py
```

Para preparar otro equipo:

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Crea la copia de configuración solo si todavía no tienes un archivo `.env`. Completa `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD` con los datos del servidor autorizado. La cuenta que usa la aplicación para conectarse a MySQL es distinta de la cuenta con la que una persona inicia sesión en Atenea.

## Base de datos y migraciones

El esquema histórico `database/atenea_mysql.sql` crea usuarios de MySQL y contiene instrucciones `DROP TABLE` y datos de demostración. Reserva su uso para una instalación de laboratorio en un servidor aislado. **Sobre una base existente, aplica únicamente las migraciones pendientes** en la base correcta. El proyecto no incluye un registro automático de migraciones aplicadas.

| Orden | Archivo en `database/migraciones/` | Cambio |
| --- | --- | --- |
| 001 | `001_grupos_refuerzo.sql` | Tema y nivel del grupo |
| 002 | `002_hora_asistencia.sql` | Hora de registro de asistencia |
| 003 | `003_calendario.sql` | Sesiones programadas |
| 004 | `004_recursos.sql` | Materiales compartidos por grupo |
| 005 | `005_mensajes.sql` | Mensajes entre usuarios |
| 006 | `006_asistencia_sesiones.sql` | Asistencia independiente por sesión y conservación del historial diario |
| 007 | `007_cuentas.sql` | Rol administrativo y almacenamiento de contraseñas de cuentas nuevas |

En una instalación nueva, después de aplicar la migración 007, ejecuta `python alta_admin.py` desde el entorno del proyecto. La herramienta genera la sentencia para crear la primera cuenta administradora. Si ya tienes esa cuenta, entra con ella y gestiona las demás desde el formulario.

## Organización del código

| Carpeta | Responsabilidad |
| --- | --- |
| `ui/` | Ventanas, páginas por rol, tarjetas, selectores y visor de archivos |
| `controllers/` | Eventos, navegación, validación y coordinación de las operaciones |
| `database/` | Conexión MySQL, consultas, transacciones y migraciones |
| `security/` | Verificación de credenciales y sesión activa |
| `analytics/` | Consultas agregadas, gráficas y exportación a CSV |
| `docs/` | Documentación y capturas del proyecto |

Las tablas históricas `agoras` e `inscripciones_agora` representan los grupos de refuerzo y sus inscripciones. El perfil del pupilo guarda la carrera y el del tutor la especialidad. Las materias impartidas se determinan por los grupos que tiene asignados el tutor.

## Reportes disponibles

Con la conexión configurada, los reportes se pueden generar desde la terminal:

```powershell
python -m analytics.graficos_progreso
python -m analytics.exportar_oraculo
```

## Próximas etapas

Unificar la navegación de administración, tutor y pupilo. Revisar el alcance de las consultas por rol y la consistencia de los datos académicos. Diseñar y probar el nuevo esquema en una base separada. Integrar el Oráculo gráfico y el asistente de recordatorios.

## Equipo del proyecto

Antonio (coordinación, base de datos y documentación), Gabriel (interfaz), Pablo (controladores), Samuel (seguridad) y Fredy (analítica).
