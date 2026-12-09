# Guía para explicar Sistema Atenea en clase

Esta guía corresponde a las funciones del repositorio y a la mejora de Mi perfil. El resultado del equipo en la feria fue el tercer lugar.

## Presentación de un minuto

> Atenea es un sistema de escritorio para organizar refuerzos académicos. Un tutor crea un grupo indicando materia, tema y nivel, y puede reunir pupilos de distintas carreras que necesiten practicar ese mismo contenido. El sistema integra sesiones, asistencia, desafíos, recursos, mensajes y reportes. Elegimos a Atenea como concepto de sabiduría y lo expresamos mediante su emblema, el búho y una identidad azul y dorada.

## Recorrido sugerido de 8 a 10 minutos

| Tiempo aproximado | Qué mostrar | Qué explicar |
| --- | --- | --- |
| 1 minuto | Acceso e Inicio | Una misma aplicación muestra distintas herramientas según el rol. |
| 1 minuto | Tutor → Pupilos y grupos | El grupo se define por materia, tema y nivel. La carrera del alumno no impide su inscripción. |
| 1 minuto | Tutor → Calendario y Asistencia | Programa una sesión para hoy con inicio futuro; después confirma la asistencia del día. La fecha se verifica al guardar. |
| 1 minuto | Tutor → Desafíos y Recursos | Selecciona una actividad con buzón abierto. Muestra un recurso dentro del visor. |
| 1–2 minutos | Pupilo → Atenea, desafío y Mi perfil | Consulta pendientes, envía una respuesta y muestra la foto en vista previa. Descarta una vez y luego guarda otra elección. |
| 1 minuto | Tutor → Oráculo | Muestra el cambio en entregas, selecciona un gráfico y explica qué registros cuenta. |
| 1 minuto | Admin → Cuentas y Supervisión | Muestra los grupos y participantes. Explica cómo se habilita una cuenta para un perfil existente. |
| 1 minuto | Arquitectura y cierre | Identifica interfaz, controladores, acceso a datos y sesión. Explica una mejora pendiente. |

El script de demostración prepara datos relativos al día en que se ejecuta. Si ya tienes una base útil para presentar, conserva esos datos. `database/atenea_mysql.sql` reinicia la demostración y elimina el trabajo anterior, salvo las cuentas administradoras.

## Cómo explicar el código

Una acción sigue este recorrido:

1. Un botón de `ui/` emite una señal de PySide6.
2. El controlador conectado recoge los campos y valida lo que corresponda.
3. Un módulo de `database/` consulta o modifica MySQL.
4. El resultado vuelve al controlador, que actualiza la vista o comunica el error.

**Ejemplo verificable con Mi perfil:**

| Archivo | Qué enseñar |
| --- | --- |
| `ui/perfil.py` | Las tarjetas, el avatar circular y los botones. No contiene SQL. |
| `controllers/controlador_perfil.py` | `preparar_foto`, `previsualizar`, `guardar` y `descartar`. Seleccionar una imagen prepara una vista previa; Guardar confirma el cambio. |
| `database/perfil.py` | `acceso`, `consultar`, `guardar` y `eliminar`. Obtiene el pupilo de la cuenta activa y utiliza consultas parametrizadas. |
| `database/migraciones/009_foto_perfil.sql` | La foto está relacionada con el pupilo mediante su identificador. |
| `tests/test_perfil.py` | Pruebas de cancelación, fallos, reducción de imágenes y autorización. La conexión se simula. |

Si MySQL rechaza el guardado, la operación se revierte y la imagen pendiente se conserva para reintentar. Los datos académicos aparecen en modo de lectura; la foto es el elemento editable de este módulo.

## Modelo de datos que conviene dominar

- `usuarios` almacena las credenciales, el rol y el estado de la cuenta. `tutores` y `pupilos` contienen sus datos de perfil.
- Cada fila de `agoras` identifica un grupo con un tutor y una materia. Incluye tema, nivel y cupo.
- `inscripciones_agora` permite que un pupilo pertenezca a varios grupos y que cada grupo tenga varios pupilos. Su clave única impide repetir la misma inscripción.
- `desafios` pertenece al grupo y `entregas_desafios` relaciona cada actividad con un pupilo. Solo existe una entrega por esa pareja; una actualización reemplaza la respuesta anterior.
- `sesiones_refuerzo` registra encuentros. `asistencias` relaciona grupo, pupilo, día y sesión. Una clave calculada distingue la sesión programada del registro diario sin sesión.
- Recursos y fotos se guardan como contenido binario. Mensajes y elementos revisados tienen sus propias tablas.

La hora de las sesiones se expresa en El Salvador. La marca precisa de confirmación de asistencia se almacena en UTC.

## Preguntas probables

**¿Por qué un grupo admite alumnos de distintas carreras?**  
Porque el refuerzo se organiza alrededor de un contenido y un nivel compatibles. Dos alumnos con una materia de nombre parecido pueden necesitar grupos diferentes si sus temas son distintos.

**¿Atenea es un chatbot de inteligencia artificial?**  
La guía actual reúne pendientes mediante consultas a MySQL y reglas del sistema. No hay un modelo de lenguaje ni un servicio de IA conectado.

**¿Los gráficos muestran información real?**  
Se generan a partir de los registros almacenados. En una demostración representan los datos de ejemplo cargados; después de guardar nuevas asistencias o entregas, reflejan esos cambios al actualizar.

**¿Qué significa el porcentaje de entregas?**  
Compara las entregas recibidas con las esperadas para los inscritos actuales y las actividades de los grupos seleccionados. Incluye actividades abiertas y cerradas. Es seguimiento de entrega, no una calificación académica.

**¿Por qué separar usuario y pupilo?**  
Un perfil académico puede existir antes de que se le habilite acceso. El administrador puede crear una cuenta para ese perfil sin duplicar sus datos.

**¿El administrador puede usar todas las acciones como otro usuario?**  
Actualmente dispone de creación de cuentas, supervisión, Oráculo global y consulta de Inicio por perfil. Esa consulta es de lectura; no suplanta la sesión del tutor o del pupilo.

**¿Cómo se protegen las contraseñas?**  
Las cuentas nuevas usan PBKDF2-HMAC-SHA256 con una sal aleatoria. El sistema conserva compatibilidad con hashes SHA-256 anteriores. Las contraseñas simplificadas del script son exclusivamente para la demostración.

**¿Qué mejorarían después?**  
La edición administrativa de perfiles y grupos, los perfiles de tutores, avatares y globos en mensajes, la revisión visual global y una capa de servicio para gestionar el acceso a datos en un despliegue más amplio.

## Antes de presentar

Comprueba conexión, cuentas de prueba, sesión de hoy, actividad abierta y un archivo de foto o recurso disponible. Abre el Oráculo una vez para cargar sus dependencias. Ensaya el recorrido con los mismos datos que mostrarás en clase.

Para reproducir las pruebas del perfil:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

El esquema nuevo `database/esquema_inicial.sql` sirve para instalaciones vacías. Quien ya tiene las migraciones 001–009 aplicadas puede actualizar el perfil sin ejecutar SQL adicional.
