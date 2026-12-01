-- ============================================================================
-- SISTEMA ATENEA - DATOS DE DEMO (VERSION 2)
-- ----------------------------------------------------------------------------
-- Este script hace dos cosas, en este orden:
--   1) LIMPIA todos los datos de la aplicacion (incluido el catalogo de
--      materias) y conserva unicamente las cuentas de administrador.
--   2) CARGA datos de ejemplo nuevos y limpios.
-- Se puede ejecutar cuantas veces haga falta para dejar la demo desde cero.
--
-- Ejecutar con la cuenta 'antonio' (necesita permiso para TRUNCATE):
--   mysql -h <host> -u antonio -p --default-character-set=utf8mb4 sistema_atenea < datos_demo.sql
--
-- Cuentas creadas (clave de todas: 1234)
--   Tutores : antonio, marcela
--   Pupilos : pupilo (Mateo), 20260002, 20260003, 20260006
-- Los pupilos 20260004, 20260005, 20260007 y 20260008 no tienen cuenta.
--
-- Las fechas son relativas a HOY (hora de El Salvador). No hay sesion para
-- hoy: se programa en vivo en el calendario durante la demo.
-- ============================================================================

SET NAMES utf8mb4;
USE sistema_atenea;

-- ----------------------------------------------------------------------------
-- 0. LIMPIEZA (conserva las cuentas de administrador)
-- ----------------------------------------------------------------------------
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE atenea_revisados;
TRUNCATE TABLE fotos_pupilo;
TRUNCATE TABLE mensajes;
TRUNCATE TABLE recursos_grupo;
TRUNCATE TABLE asistencias;
TRUNCATE TABLE sesiones_refuerzo;
TRUNCATE TABLE edictos;
TRUNCATE TABLE entregas_desafios;
TRUNCATE TABLE desafios;
TRUNCATE TABLE inscripciones_agora;
TRUNCATE TABLE agoras;
TRUNCATE TABLE pupilos;
TRUNCATE TABLE tutores;
TRUNCATE TABLE materias;
DELETE FROM usuarios WHERE rol <> 'admin';
SET FOREIGN_KEY_CHECKS = 1;

SET @ahora = UTC_TIMESTAMP() - INTERVAL 6 HOUR;
SET @hoy   = DATE(@ahora);
-- SHA-256 de '1234' (formato que el sistema ya acepta para el login)
SET @clave = '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4';

-- ----------------------------------------------------------------------------
-- 1. CATALOGO DE MATERIAS
-- ----------------------------------------------------------------------------
INSERT INTO materias (codigo, nombre, area) VALUES
('MAT-101', 'Cálculo Diferencial e Integral',                  'Ciencias Exactas'),
('FIS-102', 'Física Mecánica y Electromagnetismo',             'Ciencias Exactas'),
('ING-103', 'Inglés Técnico y Redacción Académica',            'Humanidades'),
('QUI-105', 'Química General y Bioquímica Básica',             'Ciencias de la Salud'),
('DER-108', 'Derecho Constitucional y Teoría del Estado',      'Ciencias Jurídicas'),
('ANA-110', 'Anatomía y Fisiología Humana I',                  'Ciencias de la Salud'),
('PRG-201', 'Programación Orientada a Objetos',                'Tecnología'),
('CON-202', 'Contabilidad Financiera y Costos',                'Ciencias Económicas'),
('EST-204', 'Estadística y Probabilidad Aplicada',             'Análisis Cuantitativo'),
('BDD-301', 'Diseño y Administración de Bases de Datos',       'Tecnología');

-- ----------------------------------------------------------------------------
-- 2. CUENTAS DE USUARIO
-- ----------------------------------------------------------------------------
INSERT INTO usuarios (username, password_hash, rol, activo) VALUES
('antonio',  @clave, 'tutor',  1),
('marcela',  @clave, 'tutor',  1),
('pupilo',   @clave, 'pupilo', 1),
('20260002', @clave, 'pupilo', 1),
('20260003', @clave, 'pupilo', 1),
('20260006', @clave, 'pupilo', 1);

-- ----------------------------------------------------------------------------
-- 3. TUTORES
-- ----------------------------------------------------------------------------
INSERT INTO tutores (id_usuario, codigo_tutor, nombre, especialidad, correo) VALUES
((SELECT id_usuario FROM usuarios WHERE username = 'antonio'), 'TUT-001',
 'Oscar Antonio Ramos Carbajal', 'Matemática Aplicada y Programación', 'antonio.tutor@atenea.edu.sv'),
((SELECT id_usuario FROM usuarios WHERE username = 'marcela'), 'TUT-002',
 'Marcela Beatriz Quintanilla Ortiz', 'Estadística y Ciencia de Datos', 'marcela.quintanilla@atenea.edu.sv');

-- ----------------------------------------------------------------------------
-- 4. PUPILOS (el id_usuario queda NULL si no tienen cuenta)
-- ----------------------------------------------------------------------------
INSERT INTO pupilos (id_usuario, carnet, nombre, carrera, ciclo, correo) VALUES
((SELECT id_usuario FROM usuarios WHERE username = 'pupilo'),   '20260001', 'Mateo Josué Alvarado Reyes',        'Ingeniería en Sistemas y Redes Informáticas', 3, '20260001@ugb.edu.sv'),
((SELECT id_usuario FROM usuarios WHERE username = '20260002'), '20260002', 'Isabella Nicole Rivera Cañas',      'Licenciatura en Enfermería',                 2, '20260002@ugb.edu.sv'),
((SELECT id_usuario FROM usuarios WHERE username = '20260003'), '20260003', 'Gabriel Esteban Menjívar Ortiz',    'Ingeniería Civil',                           5, '20260003@ugb.edu.sv'),
((SELECT id_usuario FROM usuarios WHERE username = '20260004'), '20260004', 'Ximena Abigail Cornejo Pineda',     'Licenciatura en Psicología',                 4, '20260004@ugb.edu.sv'),
((SELECT id_usuario FROM usuarios WHERE username = '20260005'), '20260005', 'Santiago David Bonilla Argueta',    'Ingeniería Industrial',                      6, '20260005@ugb.edu.sv'),
((SELECT id_usuario FROM usuarios WHERE username = '20260006'), '20260006', 'Renata Lucía Sandoval Mejía',       'Contaduría Pública',                         3, '20260006@ugb.edu.sv'),
((SELECT id_usuario FROM usuarios WHERE username = '20260007'), '20260007', 'Emilio Andrés Zelaya Portillo',     'Ingeniería Mecatrónica',                     2, '20260007@ugb.edu.sv'),
((SELECT id_usuario FROM usuarios WHERE username = '20260008'), '20260008', 'Valentina Raquel Guardado Flores',  'Licenciatura en Administración de Empresas', 4, '20260008@ugb.edu.sv');

-- ----------------------------------------------------------------------------
-- 5. ÁGORAS (grupos de refuerzo con tema y nivel)
-- ----------------------------------------------------------------------------
INSERT INTO agoras (nombre_agora, id_tutor, id_materia, horario, cupo_maximo, tema, nivel)
SELECT 'Ágora de Arquímedes — Cálculo Diferencial', t.id_tutor, m.id_materia,
       'Martes y Jueves 14:00 - 16:00', 35, 'Derivadas y aplicaciones', 'Básico'
FROM tutores t, materias m WHERE t.codigo_tutor = 'TUT-001' AND m.codigo = 'MAT-101';

INSERT INTO agoras (nombre_agora, id_tutor, id_materia, horario, cupo_maximo, tema, nivel)
SELECT 'Ágora de Atlas — Programación Orientada a Objetos', t.id_tutor, m.id_materia,
       'Lunes y Miércoles 10:00 - 12:00', 30, 'Clases, herencia y polimorfismo', 'Intermedio'
FROM tutores t, materias m WHERE t.codigo_tutor = 'TUT-001' AND m.codigo = 'PRG-201';

INSERT INTO agoras (nombre_agora, id_tutor, id_materia, horario, cupo_maximo, tema, nivel)
SELECT 'Ágora de Urania — Estadística Aplicada', t.id_tutor, m.id_materia,
       'Viernes 13:00 - 15:00', 30, 'Medidas de tendencia central', 'Básico'
FROM tutores t, materias m WHERE t.codigo_tutor = 'TUT-002' AND m.codigo = 'EST-204';

-- ----------------------------------------------------------------------------
-- 6. INSCRIPCIONES (pupilos de distintas carreras en el mismo grupo)
-- ----------------------------------------------------------------------------
INSERT INTO inscripciones_agora (id_agora, id_pupilo, fecha_inscripcion)
SELECT a.id_agora, p.id_pupilo, @hoy - INTERVAL 7 DAY
FROM agoras a JOIN pupilos p
WHERE (a.tema = 'Derivadas y aplicaciones'        AND p.carnet IN ('20260001','20260003','20260005','20260007'))
   OR (a.tema = 'Clases, herencia y polimorfismo' AND p.carnet IN ('20260001','20260003','20260004','20260006'))
   OR (a.tema = 'Medidas de tendencia central'    AND p.carnet IN ('20260002','20260004','20260006','20260008'));

-- ----------------------------------------------------------------------------
-- 7. SESIONES (4 pasadas con asistencia y 3 futuras en el calendario)
--    Horas guardadas en hora local de El Salvador, como las guarda la app.
-- ----------------------------------------------------------------------------
INSERT INTO sesiones_refuerzo (id_agora, tema, inicio, fin)
SELECT a.id_agora, v.sesion,
       TIMESTAMP(DATE_ADD(@hoy, INTERVAL v.dia DAY), v.ini),
       TIMESTAMP(DATE_ADD(@hoy, INTERVAL v.dia DAY), v.fin)
FROM (
    SELECT 'Derivadas y aplicaciones' AS grupo, 'Repaso de funciones y límites' AS sesion, -4 AS dia, '14:00:00' AS ini, '16:00:00' AS fin
    UNION ALL SELECT 'Derivadas y aplicaciones',        'Reglas de derivación',                -2, '14:00:00', '16:00:00'
    UNION ALL SELECT 'Clases, herencia y polimorfismo', 'Encapsulamiento y atributos',         -3, '10:00:00', '12:00:00'
    UNION ALL SELECT 'Medidas de tendencia central',    'Media, mediana y moda',               -1, '13:00:00', '15:00:00'
    UNION ALL SELECT 'Derivadas y aplicaciones',        'Regla de la cadena',                   1, '14:00:00', '16:00:00'
    UNION ALL SELECT 'Clases, herencia y polimorfismo', 'Herencia y polimorfismo',              2, '10:00:00', '12:00:00'
    UNION ALL SELECT 'Medidas de tendencia central',    'Dispersión y desviación estándar',     3, '13:00:00', '15:00:00'
) v
JOIN agoras a ON a.tema = v.grupo;

-- ----------------------------------------------------------------------------
-- 8. ASISTENCIAS de las sesiones ya realizadas (con hora de registro)
-- ----------------------------------------------------------------------------
INSERT INTO asistencias (id_agora, id_pupilo, fecha_sesion, estado, observacion, id_sesion, registrado_utc)
SELECT s.id_agora, i.id_pupilo, DATE(s.inicio),
       CASE
           WHEN p.carnet = '20260005' THEN 'Tardanza'
           WHEN p.carnet = '20260008' THEN 'Ausente'
           WHEN p.carnet = '20260003' AND s.tema = 'Reglas de derivación' THEN 'Ausente'
           ELSE 'Presente'
       END,
       CASE
           WHEN p.carnet = '20260005' THEN 'Ingresó 10 minutos tarde'
           WHEN p.carnet = '20260008' THEN 'Justificó cruce con laboratorio'
           WHEN p.carnet = '20260003' AND s.tema = 'Reglas de derivación' THEN 'Avisó que estaba enfermo'
           ELSE NULL
       END,
       s.id_sesion,
       s.inicio + INTERVAL 6 HOUR + INTERVAL 5 MINUTE
FROM sesiones_refuerzo s
JOIN inscripciones_agora i ON i.id_agora = s.id_agora
JOIN pupilos p ON p.id_pupilo = i.id_pupilo
WHERE s.inicio < @ahora;

-- ----------------------------------------------------------------------------
-- 9. DESAFÍOS (tareas): uno vencido y cerrado, tres vigentes y abiertos
-- ----------------------------------------------------------------------------
INSERT INTO desafios (id_agora, titulo, descripcion, fecha_limite, buzon_abierto)
SELECT a.id_agora, v.titulo, v.descripcion,
       TIMESTAMP(DATE_ADD(@hoy, INTERVAL v.dia DAY), '23:59:00'), v.abierto
FROM (
    SELECT 'Derivadas y aplicaciones' AS grupo,
           'Desafío I: Derivadas por definición' AS titulo,
           'Calcular con la definición de límite las derivadas de los 8 ejercicios de la guía.' AS descripcion,
           -2 AS dia, 0 AS abierto
    UNION ALL SELECT 'Derivadas y aplicaciones',
           'Desafío II: Regla de la cadena',
           'Derivar las 8 funciones compuestas de la guía y explicar cada paso.', 3, 1
    UNION ALL SELECT 'Clases, herencia y polimorfismo',
           'Desafío III: Clases y encapsulamiento',
           'Implementar la clase CuentaBancaria con atributos privados y métodos de acceso.', 5, 1
    UNION ALL SELECT 'Medidas de tendencia central',
           'Desafío IV: Medidas de tendencia central',
           'Calcular media, mediana y moda del conjunto de datos entregado en la sesión.', 2, 1
) v
JOIN agoras a ON a.tema = v.grupo;

-- ----------------------------------------------------------------------------
-- 10. ENTREGAS (el pupilo "Mateo" deja pendientes los desafíos II y III
--     para entregarlos en vivo durante la demo)
-- ----------------------------------------------------------------------------
INSERT INTO entregas_desafios (id_desafio, id_pupilo, contenido_entrega, enlace_recurso, calificacion, retroalimentacion)
SELECT d.id_desafio, p.id_pupilo, v.contenido, v.enlace, v.nota, v.comentario
FROM (
    SELECT 'Desafío I: Derivadas por definición' AS titulo, '20260001' AS carnet,
           'Guía resuelta paso a paso aplicando la definición de derivada.' AS contenido,
           'https://drive.google.com/ejemplo-derivadas-mateo' AS enlace,
           9.50 AS nota, 'Excelente procedimiento y orden.' AS comentario
    UNION ALL SELECT 'Desafío I: Derivadas por definición', '20260003',
           'Ejercicios del 1 al 8 resueltos en formato PDF.',
           'https://drive.google.com/ejemplo-derivadas-gabriel', 8.80, 'Revisar el signo en el ejercicio 5.'
    UNION ALL SELECT 'Desafío I: Derivadas por definición', '20260005',
           'Resolví 6 de los 8 ejercicios.', NULL, 7.50, 'Faltó justificar el ejercicio 7.'
    UNION ALL SELECT 'Desafío III: Clases y encapsulamiento', '20260006',
           'Clase CuentaBancaria con atributos privados y métodos depositar y retirar.',
           'https://github.com/ejemplo/cuenta-bancaria', NULL, NULL
    UNION ALL SELECT 'Desafío IV: Medidas de tendencia central', '20260002',
           'Cálculo de media, mediana y moda con el procedimiento completo.', NULL, NULL, NULL
) v
JOIN desafios d ON d.titulo = v.titulo
JOIN pupilos  p ON p.carnet = v.carnet;

-- ----------------------------------------------------------------------------
-- 11. EDICTOS (avisos de los tutores)
-- ----------------------------------------------------------------------------
INSERT INTO edictos (id_agora, id_tutor, titulo, mensaje)
SELECT a.id_agora, a.id_tutor, v.titulo, v.mensaje
FROM (
    SELECT 'Derivadas y aplicaciones' AS grupo,
           'Bienvenida al Ágora de Arquímedes' AS titulo,
           'Traigan su guía de derivadas, impresa o digital, para la próxima sesión de refuerzo.' AS mensaje
    UNION ALL SELECT 'Clases, herencia y polimorfismo',
           'Buzón abierto: Clases y encapsulamiento',
           'Ya está abierto el buzón del Desafío III. Suban el enlace a su repositorio antes de la fecha límite.'
    UNION ALL SELECT 'Medidas de tendencia central',
           'Recordatorio de entrega',
           'El Desafío IV vence en dos días. Revisen el material compartido en Recursos.'
) v
JOIN agoras a ON a.tema = v.grupo;

-- ----------------------------------------------------------------------------
-- 12. RECURSOS (archivos de texto pequeños; el visor los abre sin problema)
-- ----------------------------------------------------------------------------
SET @guia = 'GUIA DE DERIVADAS
1. La derivada mide la razon de cambio instantanea de una funcion.
2. Derivada de una potencia: d/dx x^n = n x^(n-1).
3. Regla de la cadena: d/dx f(g(x)) = f''(g(x)) * g''(x).
Practica los ejercicios 1 al 8 antes de la sesion.';

SET @csv = 'clase,atributo,metodo
CuentaBancaria,saldo,depositar
CuentaBancaria,titular,retirar
Estudiante,carnet,presentarse
Estudiante,nombre,promedio';

INSERT INTO recursos_grupo (id_agora, nombre, contenido, huella, publicado)
SELECT a.id_agora, 'guia_derivadas.txt', CAST(@guia AS BINARY), SHA2(@guia, 256), @ahora - INTERVAL 2 HOUR
FROM agoras a WHERE a.tema = 'Derivadas y aplicaciones';

INSERT INTO recursos_grupo (id_agora, nombre, contenido, huella, publicado)
SELECT a.id_agora, 'clases_de_ejemplo.csv', CAST(@csv AS BINARY), SHA2(@csv, 256), @ahora - INTERVAL 1 HOUR
FROM agoras a WHERE a.tema = 'Clases, herencia y polimorfismo';

-- ----------------------------------------------------------------------------
-- 13. MENSAJES
-- ----------------------------------------------------------------------------
INSERT INTO mensajes (emisor, receptor, cuerpo, enviado)
SELECT e.id_usuario, r.id_usuario, v.cuerpo, @ahora - INTERVAL v.horas HOUR
FROM (
    SELECT 'antonio' AS de, 'pupilo' AS para,
           'Hola Mateo, ya está abierto el Desafío II. Cualquier duda me escribes.' AS cuerpo, 3 AS horas
    UNION ALL SELECT 'pupilo', 'antonio',
           'Gracias. ¿La entrega puede ser un enlace de Drive?', 2
    UNION ALL SELECT 'antonio', 'pupilo',
           'Sí, pega el enlace en el cuadro de entrega.', 1
    UNION ALL SELECT 'marcela', '20260002',
           'Recuerda entregar el Desafío IV antes de la próxima sesión.', 5
) v
JOIN usuarios e ON e.username = v.de
JOIN usuarios r ON r.username = v.para;

-- ----------------------------------------------------------------------------
-- 14. VERIFICACIÓN: cuántos registros quedaron en cada tabla
-- ----------------------------------------------------------------------------
SELECT 'usuarios' AS tabla, COUNT(*) AS filas FROM usuarios
UNION ALL SELECT 'materias', COUNT(*) FROM materias
UNION ALL SELECT 'tutores', COUNT(*) FROM tutores
UNION ALL SELECT 'pupilos', COUNT(*) FROM pupilos
UNION ALL SELECT 'agoras', COUNT(*) FROM agoras
UNION ALL SELECT 'inscripciones_agora', COUNT(*) FROM inscripciones_agora
UNION ALL SELECT 'sesiones_refuerzo', COUNT(*) FROM sesiones_refuerzo
UNION ALL SELECT 'asistencias', COUNT(*) FROM asistencias
UNION ALL SELECT 'desafios', COUNT(*) FROM desafios
UNION ALL SELECT 'entregas_desafios', COUNT(*) FROM entregas_desafios
UNION ALL SELECT 'edictos', COUNT(*) FROM edictos
UNION ALL SELECT 'recursos_grupo', COUNT(*) FROM recursos_grupo
UNION ALL SELECT 'mensajes', COUNT(*) FROM mensajes;