# FlowOps 1.2.1 · Demostración de portafolio

Proyecto independiente de portafolio desarrollado con asistencia de IA. Datos sintéticos; no es una integración comercial ni utiliza credenciales personales. En la validación nativa Windows, los tres modos de inicio pasaron con selección automática de Python 3.12.

**Windows** · Si tienes varias versiones de Python, revisa [WINDOWS.md](WINDOWS.md) para elegir la ruta a 3.12 o validar el inicio sin navegador.

## Probar la conexión API · de dos a tres minutos

Envía un ticket de prueba y averigua si se guardó cuando se pierde la confirmación.

Extrae todo el ZIP en una carpeta local y escribible. Instala Python 3.12 con pip y venv. Para descargar los paquetes públicos necesitas internet la primera vez. No se necesitan cuentas, claves ni créditos. Usa únicamente datos inventados.

- En Windows abre **CONECTAR-WINDOWS.cmd**. En macOS o Linux abre **CONECTAR-MAC-LINUX.command** con el terminal. También puedes ejecutar desde la carpeta extraída `.\CONECTAR-WINDOWS.cmd` o `python3.12 INICIAR.py --conector`. Si no se abre el navegador, copia la dirección impresa que termina en /conector.
- Deja seleccionado **Simulador local**. El botón Conectar API del panel abre la misma herramienta. Los iniciadores INICIAR y MIS-EJEMPLOS siguen disponibles. Mis ejemplos conserva los trabajos locales por formulario e importación JSON. El conector tiene un registro de entrega separado de la cola de simulaciones del panel.
- El video evidence/Conexion.mp4 resume el recorrido con cinco capturas reales. Para interactuar utiliza la aplicación.

1. Conserva **Confirmación perdida** y pulsa **Enviar ticket**. El servicio guarda el ticket y cierra la conexión antes de contestar. El registro muestra un POST sin respuesta seguido de una consulta GET que recupera el número.
2. Repite el envío sin modificar nada. Espera el mismo número. Cambia solamente la referencia y vuelve a enviar. Debe aparecer Conflicto de clave.
3. Usa una clave nueva y selecciona Confirmación y consulta fallidas. La entrega queda incierta. Conserva los datos, elige Sin fallos y pulsa **Consultar estado**. El ticket ya existía. Revisa el historial y descarga el informe.
4. Para simular recuperación tras 503 usa otra clave nueva y el escenario HTTP 503 y recuperación. Se intenta crear, se comprueba la ausencia y se reintenta con la misma clave.

Pulsa Intro en la terminal para cerrar el iniciador. Las descargas permanecen. Para conocer el contrato y probar un proceso independiente lee CONEXION.md. Las aplicaciones se desarrollaron con asistencia de IA. Son ejercicios independientes de portafolio sin relación contractual ni integración con LOVI.


Comprueba si una solicitud quedó guardada cuando se pierde la respuesta y evita repetir el mismo trabajo.

**Ejemplo para explicar en una entrevista.** El ticket se guarda antes de perderse el acuse. El siguiente intento encuentra el original. Si alguien usa la misma clave con otra referencia, se rechaza y queda constancia.

## Cómo empezar desde cero

Extrae el ZIP completo en una carpeta privada con permiso de escritura. Instala Python 3.12 con pip y venv desde una fuente oficial. La primera apertura requiere conexión para descargar paquetes públicos. Después, las verificaciones se hacen en tu equipo sin claves ni proveedores de IA.

- **Con tus ejemplos** abre MIS-EJEMPLOS-WINDOWS.cmd o MIS-EJEMPLOS-MAC-LINUX.command. El navegador debe mostrar Mis ejemplos y una sesión vacía. Si no abre, copia la dirección de la ventana de inicio que termina en /?personal=1. Como alternativa, ejecuta `.\MIS-EJEMPLOS-WINDOWS.cmd` en Windows o `python3.12 INICIAR.py --personal` en macOS o Linux, desde la carpeta extraída.
- **Con ayuda paso a paso** abre el archivo INICIAR correspondiente a tu sistema. Debajo se explica el recorrido. No necesitas leer el código.
- **Privacidad y limpieza** usa únicamente ejemplos inventados. Mantén el servidor en 127.0.0.1. No introduzcas datos de clientes, secretos, identificadores reales ni credenciales. Al terminar, cierra la pestaña y pulsa Intro en la ventana de inicio. Vuelve a abrir Mis ejemplos para empezar en blanco. El cierre normal descarta la sesión. El entorno de paquetes se conserva. Guarda o elimina por separado los archivos descargados. Una interrupción brusca puede dejar archivos temporales. Evita el uso compartido. No hay cuentas ni aislamiento entre empresas.

### Prueba con datos propios

1. Pulsa **Definir trabajo**. Elige Procesar devolución, clave `taller-89`, referencia `BICI-056`, descripción «Reparación Ñandú 🚲» y Fallo temporal. Otra opción es importar plantillas/trabajo.json. Revisa el formulario antes de pulsar **Encolar**.
2. Espera a ver **Efecto local confirmado**. Comprueba dos intentos y una solicitud creada. Pulsa **Repetir entrada** y revisa el duplicado. Abre el formulario otra vez con la misma clave y los mismos datos, cambia únicamente la descripción e intenta encolar. Debe rechazar la operación. Consulta **Auditoría** y descarga el informe JSON.
3. Con otra clave elige Agotar intentos. Tras tres intentos consulta la cola de errores y recupera el trabajo indicando el motivo. El nuevo ciclo simula una reparación. Conserva la evidencia antes de cerrar.

**Formato.** Un objeto JSON UTF-8 por archivo de hasta 8 KiB. id es la clave de 3–40 caracteres y ref la referencia de 2–36. Ambas admiten letras ASCII, cifras, guion o guion bajo. plan admite handoff para derivar y return para devoluciones. mode admite ok, temporary, lost, exhaust o permanent para éxito, caída temporal, confirmación perdida, agotamiento o rechazo definitivo. note es un texto opcional de una línea de hasta 240 caracteres. Evita campos extra y claves repetidas. El archivo se valida y se lleva al formulario. El envío requiere tu acción.

**Cómo interpretarlo.** El efecto se guarda dentro de SQLite. Reutiliza la misma clave si no sabes si se completó un envío. Una clave nueva permite otro efecto incluso con igual referencia. Solo hay dos rutas locales programadas. La descripción es texto inerte. No se aceptan scripts ni direcciones de destino. Una entrega única en servicios externos exigiría cooperación del proveedor y reconciliación.

## Recorrido guiado · de dos a tres minutos

1. Extrae todo el ZIP en una carpeta con permiso de escritura. El equipo necesita Python 3.12 con venv y conexión la primera vez para descargar paquetes públicos. No se necesitan cuentas ni claves. El recorrido usa datos inventados.
2. En Windows abre INICIAR-WINDOWS.cmd con doble clic. En macOS o Linux abre INICIAR-MAC-LINUX.command con el terminal si tu sistema permite ejecutar el archivo. También puedes abrir INICIAR.py con Python 3.12. Se crea .demo-env local y se abre el navegador en la propia máquina. Si no se abre, copia la dirección impresa que termina en /#practica. Deja abierta la ventana de inicio.
3. En la guía pulsa cada botón en orden. El texto superior confirma el resultado observado y explica qué mirar. Usa Tab y Enter si prefieres teclado. Se puede ocultar la guía y volver con Probar demo.
4. Pulsa Repetir recorrido para probar otra vez o vuelve a la ventana de inicio y pulsa Intro para cerrar. Cada arranque con el iniciador utiliza una sesión temporal y descarta los datos al cerrarse normalmente. Las descargas guardadas en tu equipo permanecen. El modo manual para desarrollo se explica en README.md.

- **Problema** — El ticket se guarda y se pierde la confirmación. ¿Debemos crearlo otra vez?
- **Acción** — Crea el ticket con fallo. Dos intentos producen un solo resultado guardado.
- **Comprobación** — Repite la entrada. Aumenta el contador de duplicados y se conserva la hora.
- **Resultado** — Cambia la referencia. El error 409 protege el ticket original y deja una traza.

**Para ver sin instalar.** Abre evidence/Guia.mp4. El video de 24 segundos resume la práctica mediante capturas reales. Las imágenes de escritorio y móvil están en evidence. La aplicación funciona con botones y servidor reales, el video solo ilustra el recorrido. 

Desarrollo asistido por IA. Ejercicio de portafolio independiente. Sin vínculo contractual, integración, acceso a clientes ni certificación de producción.

## Qué se controla

**Mejoras de producto.** Dos niveles de incertidumbre. El modo lost guarda el efecto de negocio y simula que no llegó el acuse. El intento siguiente reutiliza la clave única y comprueba el efecto existente. Por separado, si el navegador pierde la respuesta del alta, consulta GET /api/jobs/{clave}. Solo confirma cuando coinciden clave, plan, referencia, descripción y modo. Si no puede saberlo, conserva el formulario y pide mantener los mismos datos. En una red caída no hay certeza. No abras otra ejecución con una clave distinta para solucionar ese fallo.

**Recuperación.** POST /api/jobs acepta id de 3–40 caracteres, ref de 2–36, plan handoff o return y mode ok, lost, temporary, exhaust o permanent. Identificadores ASCII con letras, números, guion o guion bajo. Una clave distinta para la misma referencia representa otro trabajo. La clave dura toda la base. En exhaust se permiten tres intentos totales con pausas nominales de 1 y 2 segundos. permanent va a errores al primer intento. POST /api/jobs/{clave}/redrive conserva compatibilidad con {} y admite reason igual a available, mapping o manual. Una sola reentrada autorizada desde el primer ciclo en errores. El segundo ciclo simula reparación exitosa y registra el motivo. Un destino real no se repara automáticamente. Filtrar Auditoría por reparaciones para localizarla.

**Arquitectura.** Un único proceso, trabajador de fondo y sondeo cada 200 ms de un vencimiento. El navegador actualiza cada 800 ms sin solapar consultas automáticas. Peticiones de la interfaz con límite de 10 s. Ruta, efecto, estado y eventos se confirman juntos en SQLite. Una caída antes de confirmar revierte la transacción. El trabajador retoma pendientes al reiniciar. El orden se reconstruye con audit.n, los tiempos son Unix y la vista de historial usa UTC. Una anomalía interna reintenta el ciclo del trabajador tras 2 s fuera del presupuesto de negocio. Puede causar bloqueo persistente de cola. Aún se necesita supervisión, límites por destino, dispersión de reintentos y reconciliación con proveedores reales. No se garantiza ejecución única distribuida.

## Reproducción técnica
Usar Python 3.12 en la raíz extraída. Se requieren dependencias de desarrollo únicamente para ejecutar las pruebas. Los comandos usan el entorno activado y Node/npm para instalar axe-core localmente.

```sh
python -m venv .venv
# Linux o macOS
source .venv/bin/activate
# PowerShell de Windows como alternativa
# .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c versiones-qa.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8012 --no-proxy-headers --no-access-log
```

En modo manual se usa local.sqlite3 o la ruta definida en APP_DB. SQLite local, una conexión por operación, bloqueo de escritura con BEGIN IMMEDIATE. GET /health verifica acceso a SQLite. GET /api/state devuelve el estado y GET /api/report descarga el historial. POST requiere JSON, cabecera X-Local-UI con valor 1 y longitud de hasta 32 KiB. 403 señala origen o cabecera, 413 tamaño, 409 conflicto, 422 validación y 503 base no disponible. No confundir la comprobación básica de salud con el progreso de las operaciones.

```sh
python -m pip install -r versiones-qa.txt
python -m pip check
python -m unittest discover -s tests -v
python -m playwright install chromium
npm install --ignore-scripts --no-save axe-core@4.14.1
python tests/browser.py
python tests/acceptance.py
python tests/practice.py
python tests/personal.py
python tests/connector_browser.py
```

Los tests acceptance, practice y personal lanzan servidores locales en puertos efímeros. CHROMIUM, CHROME_PATH y AXE admiten rutas alternativas al navegador y axe.min.js. CAPTURE=1 regenera capturas. Los resultados y sus límites se detallan en QA.md. Se incluyen flujos de CI y Dockerfile sin publicación ni ejecución externa.

## Copia y recuperación local

Antes de actualizar una base manual, usar python backup.py local.sqlite3 respaldo.sqlite3. La API de SQLite toma una instantánea y la verifica con integrity_check y foreign_key_check. Un destino existente se rechaza. Si hay un fallo, descartar cualquier archivo incompleto. Para probar restauración, detener la aplicación y ejecutar python backup.py respaldo.sqlite3 restaurado.sqlite3. Indicar la nueva ruta en APP_DB antes de arrancar manualmente. Inspeccionar informes e historial. Las copias contienen datos sin cifrar. No reemplazar una base en uso ni conservar un respaldo en una ubicación pública. No hay copia programada ni garantía ante pérdida del disco.

## Contenedor opcional
```sh
docker build -t flowops .
docker run --rm -p 127.0.0.1:8012:8000 -v flowops-data:/data flowops
```
En la revisión local faltaban Docker, Podman y act. La receta es una propuesta sin validación en contenedor. Revisar AUDITORIA.md, QA.md y CAMBIOS.md antes de cualquier piloto.
