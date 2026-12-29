# FlowOps 1.2.1 · Guía de conexión

**Windows** · Si tienes varias versiones de Python, revisa [WINDOWS.md](WINDOWS.md) para elegir la ruta a 3.12 o validar el inicio sin navegador.

## Probar la conexión API · de dos a tres minutos

Envía un ticket de prueba y averigua si se guardó cuando se pierde la confirmación.

Extrae todo el ZIP en una carpeta privada y escribible. Instala Python 3.12 con pip y venv. Para descargar los paquetes públicos necesitas internet la primera vez. No se necesitan cuentas, claves ni créditos. Usa únicamente datos inventados.

- En Windows abre **CONECTAR-WINDOWS.cmd**. En macOS o Linux abre **CONECTAR-MAC-LINUX.command** con el terminal. También puedes ejecutar desde la carpeta extraída `.\CONECTAR-WINDOWS.cmd` o `python3.12 INICIAR.py --conector`. Si no se abre el navegador, copia la dirección impresa que termina en /conector.
- Deja seleccionado **Simulador local**. El botón Conectar API del panel abre la misma herramienta. Los iniciadores INICIAR y MIS-EJEMPLOS siguen disponibles. Mis ejemplos conserva los trabajos locales por formulario e importación JSON. El conector tiene un registro de entrega separado de la cola de simulaciones del panel.
- El video evidence/Conexion.mp4 resume el recorrido con cinco capturas reales. Para interactuar utiliza la aplicación.

1. Conserva **Confirmación perdida** y pulsa **Enviar ticket**. El servicio guarda el ticket y cierra la conexión antes de contestar. El registro muestra un POST sin respuesta seguido de una consulta GET que recupera el número.
2. Repite el envío sin modificar nada. Espera el mismo número. Cambia solamente la referencia y vuelve a enviar. Debe aparecer Conflicto de clave.
3. Usa una clave nueva y selecciona Confirmación y consulta fallidas. La entrega queda incierta. Conserva los datos, elige Sin fallos y pulsa **Consultar estado**. El ticket ya existía. Revisa el historial y descarga el informe.
4. Para simular recuperación tras 503 usa otra clave nueva y el escenario HTTP 503 y recuperación. Se intenta crear, se comprueba la ausencia y se reintenta con la misma clave.

Pulsa Intro en la terminal para cerrar el iniciador. Las descargas permanecen. Para conocer el contrato y probar un proceso independiente lee CONEXION.md. Las aplicaciones se desarrollaron con asistencia de IA. Son ejercicios independientes de portafolio sin relación contractual ni integración con LOVI.

## Cómo conectaría una empresa su entorno de QA

La modalidad normal solo usa el simulador. El segundo modo sirve para conectar un proceso independiente en el mismo equipo. Para ensayar el contrato sin contactar a un proveedor, usa el adaptador de referencia que viene con el proyecto. Para probar una aplicación interna, su responsable tendría que exponer exactamente este contrato en el puerto indicado con datos ficticios y sin salida a proveedores. No se habilita una pasarela de producción.

1. Abre y cierra una vez CONECTAR para instalar el entorno. Cierra otros procesos de prueba del mismo proyecto. Abre dos ventanas de terminal en la carpeta de la aplicación.
2. En la primera inicia el servicio de referencia con `.demo-env\Scripts\python.exe adaptador.py` en Windows o `.demo-env/bin/python adaptador.py` en macOS o Linux. Si el puerto ya está en uso, detente e identifica al propietario antes de continuar.
3. En la segunda ejecuta `.\CONECTAR-WINDOWS.cmd --adaptador` o `python3.12 INICIAR.py --adaptador`. Elige **Adaptador de empresa · QA local**. Verifica la configuración, marca la confirmación y ejecuta. La confirmación se restablece tras cada operación. La opción habilitada no garantiza conexión. Si el contrato falla, se interrumpe la operación sin sustituirla por una simulación.
4. Revisa el resultado y descarga el JSON. Pulsa Intro en el iniciador y Ctrl+C en el servicio de referencia. Mantén los archivos locales en una ubicación privada.

La pasarela debe escuchar únicamente en 127.0.0.1:39773. El conector primero pide GET /qa/contract con el encabezado X-QA-Contract de valor FlowOps/1. La respuesta debe ser HTTP 200 con el texto exacto FlowOps/1, sin salto final, en menos de 1,5 s. También se envía esa cabecera durante las llamadas de negocio. Los nombres de ruta están cerrados. El navegador solo llama a la aplicación local. Todas las solicitudes POST del cliente al conector usan application/json, Content-Length y X-Local-UI igual a 1 y un máximo de 32 KiB. El archivo plantillas/conector.json ilustra el cuerpo HTTP completo. Para un adaptador se usa source adapter, consent true y fault none. El modo mock usa consent false.

Una empresa debe proporcionar un entorno de tickets de prueba que reserve de forma atómica la clave y permita consultar el resultado. Las rutas de demostración son /qa/tickets y /qa/requests. Para ambas, el encabezado Idempotency-Key identifica la operación. POST recibe ref y note como JSON. GET con la misma cabecera busca el ticket. La respuesta es un objeto JSON con key, ticket, payload idéntico, status stored y created booleano. El servicio de referencia devuelve 201 al crear, 200 al recuperar, 409 para otra intención y 404 con status absent y key si no existe. No se admiten direcciones de destino ni instrucciones ejecutables. El servicio guarda sus tickets en SQLite con unicidad por ruta y clave.

POST /api/connector/send y /lookup usan el formato de plantillas/conector.json. Clave de 3 a 40 caracteres, referencia de 2 a 36, ambas con letras y cifras ASCII, guion o guion bajo. note admite una línea de hasta 240 caracteres. La huella de destino, referencia y descripción se asocia a la clave en la base local. En la misma sesión la clave tampoco se puede usar para cambiar de ruta. Una clave distinta puede crear otro ticket para el mismo asunto.

Se registra el inicio antes de salir a la red. Tras un fallo de transporte o 502, 503, 504 se consulta el estado antes de considerar otro envío. Solo un 404 con el indicador y la clave esperados permite reintentar un envío sin ticket confirmado. Una consulta explícita nunca crea tickets. Máximo tres llamadas de negocio por operación y dos segundos por llamada al adaptador. Una entrega incierta requiere investigar con la misma clave. Si se interrumpe el proceso puede quedar solo el evento de inicio. El registro local no es una cola distribuida ni ejecuta reintentos en segundo plano. El historial del conector muestra los últimos 12 eventos de esa clave y no se mezcla con la auditoría de la cola manual. La clave debe conservarse en el destino durante todo el periodo de recuperación. Sin contrato de idempotencia del proveedor no se garantiza un efecto único.

El simulador usa otra base temporal junto a APP_DB con sufijo .tickets. El adaptador independiente conserva .qa/tickets.sqlite3 incluso después de cerrar el iniciador. Para una prueba en blanco usa una nueva carpeta de extracción y claves ficticias distintas. Protege por separado los archivos del servicio y de la aplicación.

## Comprobación técnica

Después de instalar las dependencias de prueba que detalla README.md, ejecuta python -m unittest discover -s tests -v y python tests/connector_browser.py. La segunda prueba usa el iniciador real, Playwright, Chromium y axe-core, además de un proceso de referencia en una carpeta temporal. Deja libre el puerto 39773. La prueba crea el servicio, comprueba su arranque y lo detiene. CAPTURE=1 vuelve a generar las imágenes. Usa una extracción de pruebas separada.

## Privacidad y límites de seguridad

Utiliza una carpeta privada, un equipo de confianza y una sola instancia local. No cargues datos reales ni secretos. No se solicitan credenciales y la aplicación no tiene campos de URL, cabeceras personalizadas ni claves de proveedores. Tampoco acepta enlaces a servicios de pago. Los nombres de producto y el encabezado X-QA-Contract son información pública de protocolo. Identifican un servicio compatible, sin autenticarlo. Otro proceso local malicioso podría suplantar el servicio. El equipo debe estar aislado y protegido.

El simulador escucha en un puerto temporal de 127.0.0.1. El adaptador opcional usa otra dirección de puerto fijo en esa misma interfaz, controlada por código. No se sigue ninguna redirección ni se heredan proxies HTTP en las consultas del conector. Se rechazan respuestas comprimidas y cuerpos mayores de 16 KiB. La simulación limita cada llamada a 0,8 s. Una sola ejecución por proceso, con rechazo de solicitudes simultáneas. En modo adaptador se reservan hasta 20 verificaciones de contrato y 20 llamadas de negocio por proceso, con comprobación previa de presupuesto para el peor caso. Reiniciar restablece el presupuesto. Los contadores del informe incluyen llamadas de negocio y excluyen comprobaciones de contrato y arranque. Estas restricciones no constituyen control de facturación ni limitación global de tráfico.

El código del adaptador es de confianza y se ejecuta aparte. Los archivos JSON nunca deben contener código. La aplicación renderiza las respuestas como texto. Los procesos del ejemplo deshabilitan el registro HTTP de acceso. Las pruebas inspeccionan trazas y marcadores, sin garantizar la ausencia de contenido sensible en todo mensaje o archivo posible. El navegador, los informes, las bases y las copias pueden contener texto o identificadores. Conserva las descargas bajo control. El cierre normal con Intro descarta los datos de la sesión temporal de la aplicación. El modo manual persistente, los archivos del adaptador y las descargas son independientes.

Para operar comercialmente faltan identidad y permisos, separación por empresa, protección de secretos, autenticación del destino, cifrado, observabilidad, cuotas duraderas, políticas de retención, copias y respuesta a incidentes. Un proveedor real exigiría un análisis de riesgos y validación de su acuerdo de datos. No habilites este servidor en una red compartida. El ejercicio no cubre pruebas de penetración ni resultados de modelos o servicios comerciales.

## Referencias primarias consultadas y decisiones de diseño

- [Promptfoo HTTP](https://www.promptfoo.dev/docs/providers/http/) permite transformar la respuesta. Aquí el operador elige un contrato de un catálogo cerrado. No se evalúan expresiones o código del operador.
- [Ollama Chat](https://docs.ollama.com/api/chat) orienta el formato nativo /api/chat con mensajes y stream desactivado. [LM Studio](https://lmstudio.ai/docs/developer/openai-compat) documenta /v1/chat/completions, un contrato diferente que requeriría traducción. Ninguno de los dos servidores fue ejecutado.
- [HTTPX, tiempos de espera](https://www.python-httpx.org/advanced/timeouts/) y [variables de entorno](https://www.python-httpx.org/environment_variables/) sustentan el límite por llamada y trust_env desactivado. Se añade un plazo de reloj para limitar también entregas parciales.
- [OWASP, prevención de SSRF](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) y [consumo de recursos API4](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) motivan destinos fijos, redirecciones rechazadas, límites de cuerpo, tiempo y número de intentos.
- [WireMock](https://wiremock.org/docs/simulating-faults/) describe inyección de retrasos y fallos. [Playwright](https://playwright.dev/docs/api-testing) distingue comprobación de API y estado final. Se combinaron pruebas HTTP con interacciones de navegador y efectos en SQLite. El simulador fue construido en Python.
- [Google Drive, permisos por archivo](https://developers.google.com/workspace/drive/api/guides/api-specific-auth) permite modificar archivos seleccionados con drive.file. [Formatos de exportación](https://developers.google.com/workspace/drive/api/guides/ref-export-formats) incluye text/plain para documentos compatibles. En una pasarela futura habría que limitar las operaciones y solicitar el menor permiso adecuado. Aquí se leen únicamente las dos exportaciones JSON locales designadas.
- [Amazon Bedrock, sincronización](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-data-source-sync-ingest.html) contempla altas, cambios y eliminación de fuentes. El importador actual nunca infiere una baja por una ausencia en un lote.
- [Stripe, solicitudes idempotentes](https://docs.stripe.com/api/idempotent_requests) y [Zendesk, idempotencia de tickets](https://developer.zendesk.com/api-reference/ticketing/introduction/#idempotency) ilustran la dependencia del contrato de destino. Zendesk documenta expiración a las dos horas. Una adaptación real debe guardar una referencia independiente y conciliar antes de volver a enviar fuera de esa ventana. No se asume que tales servicios implementen el GET del ejemplo.
- [n8n, tratamiento de errores](https://docs.n8n.io/flow-logic/error-handling/) inspira conservar intentos y distinguir fallo de entrega incierta. El conector local tiene un registro propio. No hay conexión a n8n.
