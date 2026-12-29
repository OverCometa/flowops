# FlowOps 1.2.1 · Inicio en Windows

Extrae el ZIP completo en una carpeta local privada y escribible. Abre uno de los tres archivos con doble clic.

|Archivo|Modo|Final de la dirección impresa|
|---|---|---|
|INICIAR-WINDOWS.cmd|Práctica guiada|/#practica|
|MIS-EJEMPLOS-WINDOWS.cmd|Tus propios ejemplos|/?personal=1|
|CONECTAR-WINDOWS.cmd|Conexión API local|/conector|

Se necesita Python 3.12 con venv y pip. El iniciador no instala Python ni cambia la versión predeterminada del equipo. En el primer inicio prepara .demo-env e instala las dependencias del producto desde el índice público. Esto requiere conexión. Al cerrar con Intro se descarta el estado temporal de la aplicación. Se mantienen los archivos descargados y la configuración del adaptador independiente.

## Qué se corrigió

En el equipo de aceptación había Python 3.15 como versión predeterminada y Python 3.12.16 registrado bajo la etiqueta de Astral. Aunque el inventario de py mostraba el segundo intérprete, el selector corto `py -3.12` no lo encontraba. La ruta directa a 3.12.16 sí permitió abrir DialogGuard en ese equipo. Este fallo se observó en la entrega anterior.

La nueva detección consulta primero PYTHON_EXECUTABLE. Si no está definida, toma las rutas instaladas que devuelve `py -0p`, independientemente del proveedor que figure en la etiqueta. A continuación busca python3.12.exe, python.exe y python3.exe en PATH si aún no ha encontrado una versión válida. Los iniciadores comprueban sys.version_info del ejecutable en modo aislado. Se admite cualquier parche 3.12.x. Se omiten rutas relativas, rutas de red UNC y alias de WindowsApps para evitar abrir la tienda. Usa una carpeta de confianza y una instalación local. El inventario debe mostrar la ruta completa al ejecutable.

## Si no encuentra el intérprete

En una ventana de **cmd.exe**, desde la carpeta extraída, ejecuta `py -0p`. Busca la ruta completa al python.exe de 3.12. Si el inventario no existe, usa la ruta que indica tu instalación de Python. Sustituye RUTA_COMPLETA_A_PYTHON.EXE por la ruta real sin añadir otro par de comillas.

```bat
set "PYTHON_EXECUTABLE=RUTA_COMPLETA_A_PYTHON.EXE"
"%PYTHON_EXECUTABLE%" --version
CONECTAR-WINDOWS.cmd --check --no-browser
echo %ERRORLEVEL%
```

La variable solo afecta a esa ventana y a sus procesos. Desde PowerShell, usa `$env:PYTHON_EXECUTABLE = 'RUTA_COMPLETA_A_PYTHON.EXE'` y `.\CONECTAR-WINDOWS.cmd --check --no-browser`. Un valor explícito incorrecto detiene la búsqueda con código 2 para que puedas corregirlo. En cmd, bórralo con `set "PYTHON_EXECUTABLE="` para recuperar la detección automática. Si falta la versión 3.12, instálala manualmente desde una fuente oficial y vuelve a intentarlo. No se necesita desinstalar Python 3.15.

## Comprobación nativa pendiente

Usa una extracción nueva y una ventana de cmd con la variable borrada. Ejecuta las líneas una por una.

```bat
set "PYTHON_EXECUTABLE="
INICIAR-WINDOWS.cmd --check --no-browser
echo %ERRORLEVEL%
MIS-EJEMPLOS-WINDOWS.cmd --check --no-browser
echo %ERRORLEVEL%
CONECTAR-WINDOWS.cmd --check --no-browser
echo %ERRORLEVEL%
```

Cada comando debe imprimir una dirección de 127.0.0.1 con la terminación de la tabla y finalizar con código 0. El puerto puede cambiar. Con --check el servidor se cierra al completar la comprobación de salud. Con --no-browser sin --check se mantiene activo hasta pulsar Intro. Para comprobar el caso negativo elige temporalmente una ruta inválida o la ruta a Python 3.15 como PYTHON_EXECUTABLE. Debe mostrar ayuda y devolver 2 sin pausar con argumentos. Para probar el modo normal vuelve a borrar la variable y abre con doble clic.

## Evidencia de este parche

Se ejecutaron los tests de Python y los recorridos web en Linux. Los tres tests adicionales comprueban el contrato de los archivos, el orden de detección y el predicado de versión con tuplas simuladas. Las pruebas de inicio invocaron INICIAR.py con las opciones extraídas de cada archivo y probaron ambas combinaciones de banderas. Se conservan los registros previos sin modificar. El resumen nuevo figura en evidence/parche-windows.txt. No se ejecutó cmd.exe ni el doble clic de Windows en este entorno.

