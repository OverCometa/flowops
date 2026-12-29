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

# Comprobaciones de la segunda revisión

## FlowOps 1.1.0

**Para explicarlo.** Comprueba si una solicitud quedó guardada cuando se pierde la respuesta y evita repetir el mismo trabajo.

El ticket se guarda antes de perderse el acuse. El siguiente intento encuentra el original. Si alguien usa la misma clave con otra referencia, se rechaza y queda constancia.

**Valor que se puede mostrar.** La prueba descarta la respuesta HTTP después del alta. La pantalla confirma la coincidencia por clave y parámetros. Dos intentos internos dejan un efecto. Ocho recuperaciones concurrentes admiten una y rechazan siete.

|Prueba|Esperado|Obtenido|
|---|---|---|
|Respuesta de alta descartada después de confirmar|Encontrar el trabajo registrado sin segundo POST.|En 1.0 «Failed to fetch» aun existiendo ticket. En 1.1 la interfaz confirma la misma entrada mediante GET. La prueba aborta la respuesta después de route.fetch.|
|Fallo de red antes de guardar|Decir que no hay certeza y conservar el formulario.|El navegador mostró estado incierto y permitió reenviar la misma clave sin cambiar datos.|
|Acuse del efecto simulado como perdido|Dos intentos y un resultado persistente.|Hora y fila del primer efecto conservadas tras reabrir. Una copia tomada entre intentos, restaurada en otro archivo, también conserva un efecto.|
|Duplicados y conflictos|Una única admisión y rechazo de clave con otra intención.|18 solicitudes iguales, una alta y 17 duplicados. Otra referencia obtuvo 409 y evento de conflicto. Clave de 40 caracteres aceptada, 41 rechazada.|
|Competencia y transacción|Solo un consumidor por intento. Deshacer fallo interno.|Cuatro consumidores, un avance. Excepción inyectada revirtió efecto y eventos. Ocho reentradas simultáneas, una 200 y siete 409, con un evento de reparación.|
|Presupuesto|1 y 2 s nominales, tercer fallo a errores, definitivo directo.|Reloj controlado verificó no ejecutar antes del vencimiento. Navegador verificó agotamiento, recuperación y motivo Ruta corregida. Ninguna promesa de tiempo máximo real.|
|Lectura lenta y vacíos|La espera de 1,3 s no debe impedir que la vista termine de cargar.|La actualización finalizó sin aria-busy pendiente. Filtro sin trabajos activos mostró estado vacío.|
|Auditoría|Guardar motivo permitido, rechazar valor arbitrario.|Persistieron ciclo, ordinal y motivo. Campos extra o motivo fuera del catálogo devuelven 422. El motivo no identifica al operador.|
|Importación y descripción de un trabajo nuevo|No ejecutar al importar. Dos intentos con fallo temporal, un efecto y duplicados distinguibles.|Se rechazaron JSON roto, clave ausente, plan http y 8.193 bytes. Se revisó taller-89 antes de enviarlo. Dos intentos, un efecto, un duplicado y rechazo al modificar solo la nota. El informe conservó el texto con emoji y marcado literal.|
|Consistencia de la descripción|Una línea de hasta 240 caracteres.|Antes el modelo de API admitía saltos de línea. Ahora devuelve 422 para CR, LF, nulo y 241 caracteres. Aceptó 240 y devolvió 409 por cambio de contenido.|

Suite Python 35/35. 33 barridos de axe-core sin infracciones detectadas bajo las etiquetas seleccionadas. Contraste de texto del botón principal de práctica 11,14 a 1, calculado sobre los colores CSS que devolvió Chromium. Ver detalles de casos y resultados en tests/test_second.py, tests/acceptance.py, tests/practice.py, tests/personal.py y evidence/.

## Método reproducible y límites del resultado

Se instaló en un entorno virtual nuevo con Python 3.12.16 sobre Linux. Cada iniciador creó además su propio entorno local de ejecución con las versiones restringidas. pip check aprobó la instalación de pruebas. Se usó Playwright 1.62.0 con Chromium headless 158.0.8127.0 y axe-core 4.14.1. Las pruebas enviaron tráfico por HTTP a Uvicorn local y validaron SQLite en los productos persistentes. Los lanzadores se probaron desde INICIAR.py con apertura de navegador controlada por Playwright y salida por la entrada estándar. No se probó la asociación de doble clic de cada sistema ni la apertura automática del navegador predeterminado.

Pruebas de práctica, ejemplos propios y aceptación en 1440×1000, 390×844 y 320×844. Regresión adicional a 1024 para DialogGuard y 1366 para los otros dos productos. Se inspeccionaron capturas, navegación con Tab, Enter o Escape según el flujo, formularios inválidos, resultados vacíos, carga, reintentos y recuperación. Sin errores JS no gestionados ni desbordamiento de documento en las vistas verificadas. Los barridos de accesibilidad cubren 102 estados, incluyendo repeticiones de la misma interfaz a distintos anchos, con las etiquetas wcag2a, wcag2aa, wcag21a, wcag21aa y wcag22aa. Sin violaciones detectadas por esas reglas en esos estados. No equivale a certificación WCAG. Falta observar lectores de pantalla, zoom real, ampliación de texto, móviles físicos, Firefox, Safari y Windows en estas versiones.

Se leyó la configuración YAML de los workflows y se validó la sintaxis de sus pasos de shell con bash -n. Se ejecutaron localmente los comandos de pruebas equivalentes, comprobaciones de CLI e integración de navegador. No se ejecutaron GitHub Actions, act, Docker o Podman. Los tres últimos no están instalados. El navegador utilizado era una distribución de pruebas disponible localmente. No se verificaron builds para otros sistemas.

## Seguridad, dependencias y continuidad
- **Modelo de confianza.** Una persona, equipo confiable, solo loopback y contenido ficticio. El navegador, el proceso Python, la base local, los informes y los respaldos son límites de confianza distintos. Una aplicación maliciosa local o una segunda persona con acceso al archivo pueden leer o modificar el estado. No existe identidad autenticada ni separación de empresas. El motivo de recuperación es declarado por el operador. No es una firma.
- **Entrada y salida.** Límites de campos, renderizado de texto, restricciones de scripts y consultas parametrizadas. Los dos servicios SQLite exigen cabecera propia y verifican origen cuando viene presente. DialogGuard mantiene la API local de evaluación, sin almacenamiento durable de sesión. Los datos del editor y las descargas requieren cuidado. Los informes JSON de los dos servicios persistentes contienen historial. Ningún filtro de patrones garantiza anonimato.
- **Registros.** Con acceso HTTP desactivado en los lanzamientos de aceptación, se revisó que los logs del servidor no incluyeran los marcadores sintéticos elegidos ni trazas de excepciones. Esto no cubre todos los mensajes, volcados, historiales del navegador, servidores proxy o herramientas externas. Los eventos de negocio sí incluyen identificadores y referencias.
- **Dependencias.** pip-audit consultó las 19 distribuciones Python fijadas de la instalación de prueba sin encontrar avisos conocidos en la consulta. Se conserva el resultado. No cubre sistema operativo, paquetes de Node, intérprete, imagen base ni nuevos avisos. El instalador descarga de índices públicos, con versiones fijadas y sin hashes. Starlette advierte que TestClient dejará de usar httpx. Probar la migración antes de actualizar. Evitar instalar desde fuentes no confiables.
- **Disponibilidad.** SQLite serializa escrituras, el archivo y el historial pueden crecer sin cuota y las consultas completas no son paginadas. La copia local verificada evita sobrescribir la anterior. No cubre pérdida del dispositivo, retención, restauración programada ni objetivos de recuperación. DialogGuard requiere conservar fuera de la sesión los insumos sintéticos que se deseen repetir.
- **P2 antes de comercializar.** Definir responsables, permisos y aislamiento por empresa en todas las consultas y exportaciones. Implementar cifrado, gestión de secretos, límites de consumo, respaldo independiente con prueba de restauración, monitoreo con alertas y auditoría protegida. Validar datos y política de privacidad, pruebas de carga y recuperación ante caída del sistema, consistencia con destinos externos y evaluación de calidad por idioma con anotadores independientes. No se han hecho pruebas de penetración ni se garantiza ausencia de fallos.
