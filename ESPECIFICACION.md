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

# FlowOps · Alcance vigente 1.1.0

Comprueba si una solicitud quedó guardada cuando se pierde la respuesta y evita repetir el mismo trabajo.

## Aceptación funcional

1. Pulsa **Definir trabajo**. Elige Procesar devolución, clave `taller-89`, referencia `BICI-056`, descripción «Reparación Ñandú 🚲» y Fallo temporal. Otra opción es importar plantillas/trabajo.json. Revisa el formulario antes de pulsar **Encolar**.
2. Espera a ver **Efecto local confirmado**. Comprueba dos intentos y una solicitud creada. Pulsa **Repetir entrada** y revisa el duplicado. Abre el formulario otra vez con la misma clave y los mismos datos, cambia únicamente la descripción e intenta encolar. Debe rechazar la operación. Consulta **Auditoría** y descarga el informe JSON.
3. Con otra clave elige Agotar intentos. Tras tres intentos consulta la cola de errores y recupera el trabajo indicando el motivo. El nuevo ciclo simula una reparación. Conserva la evidencia antes de cerrar.

**Formato.** Un objeto JSON UTF-8 por archivo de hasta 8 KiB. id es la clave de 3–40 caracteres y ref la referencia de 2–36. Ambas admiten letras ASCII, cifras, guion o guion bajo. plan admite handoff para derivar y return para devoluciones. mode admite ok, temporary, lost, exhaust o permanent para éxito, caída temporal, confirmación perdida, agotamiento o rechazo definitivo. note es un texto opcional de una línea de hasta 240 caracteres. Evita campos extra y claves repetidas. El archivo se valida y se lleva al formulario. El envío requiere tu acción.

**Cómo interpretarlo.** El efecto se guarda dentro de SQLite. Reutiliza la misma clave si no sabes si se completó un envío. Una clave nueva permite otro efecto incluso con igual referencia. Solo hay dos rutas locales programadas. La descripción es texto inerte. No se aceptan scripts ni direcciones de destino. Una entrega única en servicios externos exigiría cooperación del proveedor y reconciliación.

Formulario en blanco e importación JSON con revisión previa. Descripción opcional note incluida en la comparación de duplicados y en el informe. Migración aditiva de jobs con valor vacío para registros anteriores. La API rechaza saltos de línea al igual que la interfaz.

## Requisitos no funcionales y arquitectura

Una persona en un equipo confiable, HTTP local con FastAPI y validación tipada, interfaz web sin compilación, acciones por teclado, retorno visible tras un fallo y vistas de 320 a 1440 px. Los criterios de aceptación están en QA.md. El modelo de amenazas está en AUDITORIA.md. Sin autenticación ni multiempresa. Se eligió Python para compartir validaciones entre API y pruebas, y usar un instalador común. SQLite permite transacciones y copias locales sin administrar un servidor. Una sola instancia escribe y serializa operaciones. No está dimensionada para concurrencia comercial.



**Mejoras de producto.** Dos niveles de incertidumbre. El modo lost guarda el efecto de negocio y simula que no llegó el acuse. El intento siguiente reutiliza la clave única y comprueba el efecto existente. Por separado, si el navegador pierde la respuesta del alta, consulta GET /api/jobs/{clave}. Solo confirma cuando coinciden clave, plan, referencia, descripción y modo. Si no puede saberlo, conserva el formulario y pide mantener los mismos datos. En una red caída no hay certeza. No abras otra ejecución con una clave distinta para solucionar ese fallo.

**Recuperación.** POST /api/jobs acepta id de 3–40 caracteres, ref de 2–36, plan handoff o return y mode ok, lost, temporary, exhaust o permanent. Identificadores ASCII con letras, números, guion o guion bajo. Una clave distinta para la misma referencia representa otro trabajo. La clave dura toda la base. En exhaust se permiten tres intentos totales con pausas nominales de 1 y 2 segundos. permanent va a errores al primer intento. POST /api/jobs/{clave}/redrive conserva compatibilidad con {} y admite reason igual a available, mapping o manual. Una sola reentrada autorizada desde el primer ciclo en errores. El segundo ciclo simula reparación exitosa y registra el motivo. Un destino real no se repara automáticamente. Filtrar Auditoría por reparaciones para localizarla.

**Arquitectura.** Un único proceso, trabajador de fondo y sondeo cada 200 ms de un vencimiento. El navegador actualiza cada 800 ms sin solapar consultas automáticas. Peticiones de la interfaz con límite de 10 s. Ruta, efecto, estado y eventos se confirman juntos en SQLite. Una caída antes de confirmar revierte la transacción. El trabajador retoma pendientes al reiniciar. El orden se reconstruye con audit.n, los tiempos son Unix y la vista de historial usa UTC. Una anomalía interna reintenta el ciclo del trabajador tras 2 s fuera del presupuesto de negocio. Puede causar bloqueo persistente de cola. Aún se necesita supervisión, límites por destino, dispersión de reintentos y reconciliación con proveedores reales. No se garantiza ejecución única distribuida.

