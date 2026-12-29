# FlowOps 1.2.1 · Parche de Windows

Se corrigió la selección de Python 3.12 en los tres archivos .cmd. La detección admite versiones etiquetadas por proveedor y permite definir PYTHON_EXECUTABLE. Las opciones --check y --no-browser llegan al iniciador y se conserva el código de salida. Consulta [WINDOWS.md](WINDOWS.md) para reproducir el fallo y validar el parche.

Las 52 pruebas de Python pasaron en Linux. Se repitieron los recorridos de navegador y las pruebas de inicio de INICIAR.py. Se conserva la evidencia de la versión anterior. La comprobación nativa de los archivos .cmd queda pendiente.

---

# FlowOps 1.2.0 · Conexión API local

Envía un ticket de prueba y averigua si se guardó cuando se pierde la confirmación. Mis ejemplos conserva los trabajos locales por formulario e importación JSON. El conector tiene un registro de entrega separado de la cola de simulaciones del panel.

La versión añade el conector en /conector, un simulador HTTP efímero, un adaptador local opcional e independiente, límites de ejecución, diagnóstico y descarga de informe. Consulta CONEXION.md para el contrato funcional, los pasos, la seguridad, las referencias y los riesgos vigentes.

|Comprobación|Esperado|Resultado observado|
|---|---|---|
|Confirmación perdida después de guardar|Consultar antes de repetir|POST sin acuse, GET confirmado, repetición con igual número. Se contó una fila en el destino.|
|También falla la consulta|Distinguir incertidumbre y fallo definitivo|UNCERTAIN y luego CONFIRMED al consultar con los mismos datos.|
|Diez creaciones simultáneas con una clave en el servicio de prueba|Una creación|Una respuesta 201, nueve 200 y una fila. Cambiar el contenido devolvió 409.|
|Controles de acceso local|Rechazar origen distinto, credenciales y destino no permitido|Rechazos verificados. Se comprueba también el límite de solicitudes, el contrato y la exclusión de trabajo concurrente.|
|Navegador|1440, 390 y 320 px, descarga y fallo de red|Recorridos aprobados con simulador. Adaptador independiente probado a 1440 px. El error al abortar la petición deshabilitó la exportación.|

Linux, Python 3.12, Chromium 158 y Playwright. 49 pruebas Python aprobadas y 46 barridos axe-core sin infracciones detectadas en las reglas seleccionadas, incluidos 13 de las vistas del conector. Ver evidence/connector.txt y demás registros. Los archivos de código y evidencia anteriores se conservan en la entrega privada previa. Sin verificación de Docker, GitHub Actions, Windows, macOS, dispositivos físicos, lectores de pantalla, proveedores comerciales ni calidad semántica.


---

# Antecedentes de la versión 1.1.0 · Evidencia histórica

# FlowOps 1.1.0 · Cambios frente a 1.0.0

Consulta por clave tras pérdida de respuesta, protección frente a reenvío con otros parámetros, motivo de recuperación en auditoría, control de solapamiento del sondeo, nuevos identificadores aleatorios y tiempo máximo de espera en la interfaz. Se conserva la base SQLite de 1.0.

Se añaden práctica guiada de tres acciones en español, iniciador temporal, recorridos de aceptación y capturas de navegador. Se incluye copia consistente de la base con prueba de restauración. Los ZIP originales permanecen separados. Se sustituyen ejemplos visuales desactualizados en la distribución actual.

Formulario en blanco e importación JSON con revisión previa. Descripción opcional note incluida en la comparación de duplicados y en el informe. Migración aditiva de jobs con valor vacío para registros anteriores. La API rechaza saltos de línea al igual que la interfaz.
