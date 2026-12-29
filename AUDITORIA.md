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

# Auditoría de producto 2 · Portafolio de Over
29 de diciembre de 2026 · Entrega privada para evaluación del propietario · Desarrollo asistido por IA

## Recomendación para presentarlo

Empezar por FlowOps si se quiere enseñar fiabilidad y manejo de errores. La demostración reproduce una duda concreta, si se creó el ticket al perderse una respuesta. Para un rol de calidad conversacional, empezar por DialogGuard y mostrar el caso en inglés que ya fallaba. Para gestión documental, abrir en KnowledgeGuard el día anterior y el día de entrada de una política. Las tres aplicaciones son independientes y usan la misma tienda ficticia como hilo conductor.

La muestra de competidores ya cubre aserciones, comparaciones, actualización de contenido, tratamiento de fallos y reintentos. La apuesta comercial que se puede defender hoy es una prueba local y breve de cada decisión con su evidencia. No se ha demostrado preferencia de compra, ahorro de tiempo, exclusividad o retorno financiero. El siguiente paso de producto sería observar a revisores reales resolviendo los tres ejercicios sin ayuda, medir tiempo y errores frente a su método habitual y entrevistar sobre el valor de la evidencia exportada.

## Resultado de la segunda ronda
Se incorporaron las mejoras P0 y P1 de la matriz incluida al final. Las pruebas se realizaron sobre datos sintéticos. No son integraciones ni trabajos realizados para LOVI. No se contactó a terceros. Se mantuvieron los originales privados y se trabajó en el checkout local.

- 169 pruebas Python aprobadas, frente a 136 de la versión anterior. 33 pruebas añadidas. Los flujos en navegador son verificaciones adicionales.
- En Windows se entrega INICIAR-WINDOWS.cmd. En macOS y Linux, INICIAR-MAC-LINUX.command. Se requiere Python 3.12, permisos de escritura y acceso a los paquetes públicos en el primer arranque. La guía funciona en español, incluye respuestas esperadas y verifica la acción antes de permitir avanzar. La duración de dos a tres minutos es una estimación de lectura y exploración, no una medición con usuarios.
- El video de cada aplicación es un resumen de 24 segundos con cuatro capturas reales y rótulos en español. El programa local es el recorrido interactivo. El iniciador abre una sesión temporal y no utiliza la base de trabajo manual. Se evita modificar datos personales.

## Segunda vía de prueba con datos del evaluador

Abrir el iniciador MIS-EJEMPLOS del sistema para empezar vacío. El primer arranque necesita Python 3.12, pip, venv y red para instalar paquetes. Cada ZIP incluye EMPIEZA-AQUI.md con pasos y resultados, plantillas y capturas personal-bloqueo y personal-propio. El usuario puede variar los textos y condiciones, revisar el resultado y descargar el informe. Los casos propios se probaron en pruebas adicionales con entradas ajenas al recorrido guiado. Esto demuestra variación de resultados con las entradas ensayadas. No generaliza fuera de los contratos de reglas, fechas, claves y rutas descritos. Las entradas son ficticias y no deben incluir datos de clientes. Al finalizar con Intro se descarta la sesión temporal y permanecen las descargas.

## DialogGuard 0.4.0

**Para explicarlo.** Detecta cuándo una nueva respuesta del asistente incumple una regla y muestra qué cambió.

La tienda ofrece 30 días. Una respuesta promete 15 y otra añade un correo ficticio. El caso en inglés ya fallaba, pero ahora es prioritario por el nuevo riesgo.

**Valor que se puede mostrar.** Dos casos comparables, dos regresiones y una alerta crítica nueva. El inglés ya fallaba. El orden por gravedad lo coloca por delante del caso español.

|Prueba|Esperado|Obtenido|
|---|---|---|
|CSV truncado y campo de 131.073 bytes|422 en ambos|Antes 200 y 500, ahora 422 y 422. CLI inválido 2. test_bad_quotes, test_big_cell y test_bad_cli.|
|Codificación y estructura|UTF-8 inválido y columnas extra se rechazan. Conservar el salto dentro de comillas.|Se rechazaron. Pasaron BOM, signo ¿, tildes descompuestas, emoji y frase en dos líneas. test_unicode.|
|Límites|500 válidos, 501 inválidos. Rechazar por tamaño si supera 2.000.000 bytes.|200 y 422 para los lotes. En el límite, el campo sobredimensionado da 422. Un byte adicional da 413.|
|Comparación bilingüe y cambio de idioma|Fallo crítico nuevo por delante de un fallo alto. Las reglas modificadas no son comparables.|FAIL → FAIL en inglés primero. 1/1 regresión comparable por idioma en Norte. Cambio de idioma excluido. El archivo de decisión no contiene el correo ficticio.|
|Carrera con edición|Descartar la comparación si el borrador cambia durante la petición.|Se cambió el editor entre respuesta del servidor y entrega al navegador. Resultado oculto, exportación y comparación deshabilitadas.|
|Archivo corrupto, fallo de red y recuperación|Mostrar error, recuperar cargando la demo.|CSV truncado e ilegible mostraron error, fallo inyectado al cargar y recuperación del lote. Se verificó búsqueda sin resultados.|
|Prueba integrada anterior|27 casos, 11 fallos, 3 regresiones, exportación CSV y base propia.|Aprobada en navegador y en prueba de interfaz con doble DOM. CLI sample contra sí mismo 0, demo 1, Norte 1 y espera 1.|
|Muestra de política|Comparar con etiquetas del autor.|24/24 coincidencias, 10 derivadas a revisión. No son anotaciones independientes ni precisión de mercado.|
|Reglas propias sin casos precargados|Alternar el resultado al corregir la respuesta o cambiar la regla.|Se rechazó el formulario vacío. «sede central» bloqueó. «estación Ñandú» con tilde descompuesta y emoji pasó. Exigir «andén 9» volvió a bloquear. El JSON reflejó BLOCK. Un ejemplo nuevo con «blue locker» pasó en inglés.|

Suite Python 92/92. 36 barridos de axe-core sin infracciones detectadas bajo las etiquetas seleccionadas. Contraste de texto del botón principal de práctica 8,33 a 1, calculado sobre los colores CSS que devolvió Chromium. Ver detalles de casos y resultados en tests/test_second.py, tests/acceptance.py, tests/practice.py, tests/personal.py y evidence/.

## KnowledgeGuard 1.1.0

**Para explicarlo.** Muestra qué documentos se contradicen en una fecha y qué preguntas quedan sin respaldo.

La tienda promete tres días de envío. Una guía dice cinco. Se señala la línea exacta y se comprueba que una segunda versión vuelve a coincidir con la política.

**Valor que se puede mostrar.** En la comparación de vigencia separada, al pasar del 31 de enero al 1 de febrero de 2035 se resuelve el plazo de devolución. La cobertura pasa de 5/8 a 6/8. En la práctica de envío cambia de 5/8 a 4/8 y regresa a 5/8.

|Prueba|Esperado|Obtenido|
|---|---|---|
|Corte anterior a contenido|Cero preguntas cubiertas.|1.0 ignoraba el parámetro y mostraba cinco. Para 2001-01-01 la nueva versión marca ocho sin fuente.|
|Corte exacto y días adyacentes|La versión programada no afecta al día anterior.|El 31 de enero sigue el conflicto y desde el 1 de febrero de 2035 cambia a cubierto. El navegador exportó ambas fechas y la cita nueva.|
|Pérdida parcial y cambio de valor|Advertir al omitir canal y cambiar tiempo de respuesta.|El informe conserva 24 h antes y 2 después y marca el canal ausente. Dos versiones el 29 de febrero de 2032 seleccionan la mayor.|
|Fechas inválidas y edición histórica|Rechazar formatos ambiguos y comparación inversa.|422 al invertir fechas o usar 2031-02-29. Cambio anterior a una revisión programada 409. Edición deshabilitada fuera de hoy.|
|Integridad y concurrencia|Preservar historial y aceptar un solo cambio por base.|Cuatro escrituras competidoras, una 201 y tres 409. Dos arranques sobre un esquema 1.0 conservaron el documento original con fecha inferida.|
|Límites y presentación|Respetar 4.000 caracteres, rechazar uno más. Texto seguro.|201 y 422. Emoji y español persistieron, marcado en el nombre se mostró como texto. Se comprobó foco sobre el aviso y borrador retenido.|
|Persistencia y recuperación|Copia válida sin sobrescritura.|Restauración en otro archivo con igualdad de la instantánea, intento sobre destino existente rechazado. Vista sin filas y recuperación tras lectura abortada.|
|Práctica guiada|Valor inválido, luego conflicto y corrección.|Se rechazó «cinco», se registró 5 y se corrigió a 3. La cobertura sigue dependiendo de los demás requisitos.|
|Catálogo nuevo y fuentes propias|Sin fuente, cubierto, conflicto y resolución.|«retiro.sede» rechazó oeste, aceptó Ñandú y entró en conflicto con norte. Aviso v2 recuperó 1/1 al recargar y el JSON incluyó las dos citas. Marcado HTML quedó como texto.|
|Límites de reglas|Rechazar duplicados y valores fuera del dominio.|Se aceptaron 100 preguntas y se rechazó la 101. Se conservaron 100 al reabrir. Se rechazaron opciones equivalentes, 13 opciones, 0, 1000 y unidades en el valor. 999 fue aceptado.|

Suite Python 42/42. 33 barridos de axe-core sin infracciones detectadas bajo las etiquetas seleccionadas. Contraste de texto del botón principal de práctica 7,07 a 1, calculado sobre los colores CSS que devolvió Chromium. Ver detalles de casos y resultados en tests/test_second.py, tests/acceptance.py, tests/practice.py, tests/personal.py y evidence/.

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

---

# Anexo · Segunda auditoría de producto · Plan previo a implementación
29 de diciembre de 2026 · Laboratorio privado de Over · Versiones de entrada DialogGuard UI 0.3, KnowledgeGuard 1.0 y FlowOps 1.0

## Decisión comercial
Quien revisa una demostración necesita seguir una decisión y su prueba. Una empresa ficticia, Tienda Norte, quiere corregir respuestas, publicar políticas de devolución con fechas y evitar tickets repetidos. Estos son ejercicios independientes de portafolio, desarrollados con asistencia de IA, sin relación contractual, conexión con LOVI ni acceso a clientes. Las oportunidades son hipótesis sobre una muestra documental. No hay estudio de cuota, ahorro real, disposición de pago ni prueba de exclusividad.

## Matriz priorizada antes de tocar código
P0 trata errores que invalidan decisiones o pueden ocasionar duplicaciones. P1 mejora la capacidad de explicar, reproducir o restaurar el resultado. P2 exige trabajo operativo o validación externa. El impacto indicado es esperado.

|Nivel y competencia|Problema observable o hipótesis|Propuesta y ventaja en esta demostración|Aceptación verificable|Impacto previsto / riesgo|
|---|---|---|---|---|
|P0 · DialogGuard · Promptfoo [2,4,5], Python [32]|El lector CSV tolerante puede interpretar un archivo truncado como respuesta completa.|Validación estricta y diagnóstico recuperable. Separar una importación fallida de una mala contestación.|Comillas abiertas, UTF-8 inválido, columnas extra y campo desmesurado dan error controlado. Un ejemplo multilínea válido se conserva.|Evitar decisiones sobre lotes corruptos / rechazar archivos antes tolerados.|
|P1 · DialogGuard · LangSmith, CheckList [1–3,6,7]|Un cambio grave puede quedar detrás de otro al ordenar por ID. La comparación ya existe.|Primero regresiones críticas, después las altas. Evidencia anterior y nueva, idioma y resumen descargable sin diálogos. Par sintético ES/EN.|Comprobar que un FAIL que suma una alerta crítica aparece antes de una pérdida de frase. Invalidar la descarga al editar. Comparar dos idiomas.|Reduce pasos de revisión / prioridad heurística, sin estimación de daño ni juicio semántico.|
|P0 · KnowledgeGuard · Dify y Zendesk [10–12]|Una política futura puede sustituir a la que aplica hoy. Una revisión completa también puede borrar claves.|Corte por fecha de vigencia, elección explícita de versión y citas por pregunta. Migración desde el esquema anterior.|A un día del cambio, el día exacto y después, las citas y cobertura cambian conforme a las reglas. Ninguna revisión futura contamina un corte anterior.|Prevenir una promesa prematura / se requiere fecha fiable y declarar cómo se tratan revisiones antiguas.|
|P1 · KnowledgeGuard · Fin [8,9,13]|El porcentaje solo no dice qué perdió cobertura ni qué fuente sustituyó a otra.|Comparar contra otro corte, mostrar cambios y exportar ambos contextos. Proteger revisión histórica contra edición accidental.|Mostrar pérdida y resolución entre fechas, cambios de valor sin cambio de estado, enlace al historial y copia restaurable.|Facilita justificar una corrección / historia efectiva distinta de la fecha en que se registró.|
|P0 · FlowOps · Stripe, AWS y n8n [14,15,17,21]|La respuesta del alta puede perderse aunque el ticket ya exista. La simulación actual cubre solo el efecto interno.|Reconciliar clave y parámetros contra SQLite antes de indicar un reenvío. Diferenciar duplicado, colisión e incertidumbre.|Descartar una respuesta HTTP real después del alta. La interfaz encuentra el registro con idénticos datos y hay un solo efecto. Un contenido distinto no se declara éxito.|Evita repetir a ciegas / sin garantía para servicios externos ni otra clave.|
|P1 · FlowOps · Temporal y SQS [16,18–20]|La reentrada actual carece de justificación específica y la encuesta periódica puede solaparse.|Registrar motivo de reparación entre opciones permitidas. Una consulta automática a la vez y recuperación visible. Verificar persistencia.|Una sola reentrada entre solicitudes concurrentes, motivo durable y reloj de intentos visible. Una lectura de más de 800 ms termina.|Facilita investigación / sin identidad autenticada ni firma de eventos.|
|P0 y P1 · transversal [22–32]|Información que tarda, errores invisibles o controles imprecisos dañan la confianza.|Foco, estado de carga y de error, contraste, interfaz estrecha, copia verificable para SQLite y documentación reproducible.|Entrada HTTP real, pruebas limpias, navegador y teclado, 320/390 px y escritorio, sin errores JS no controlados, copia y recuperación en nueva ruta.|Permite repetir la demostración / no certifica accesibilidad, seguridad o rendimiento.|
|P2 · todos [28–31]|Operación comercial implica usuarios, empresa, permisos y fallos prolongados.|Separación de organizaciones, autenticación, retención y borrado, restauración ensayada con objetivos, supervisión y pruebas de carga. Calibrar lenguaje con etiquetas humanas independientes.|Requiere pruebas con revisores, permisos reales y entorno controlado fuera de esta demo.|Necesario antes de producción / coste operativo y de privacidad.|

## Criterio de diseño
Se conserva la densidad de la tabla DialogGuard. El orden de riesgo sirve a la revisión, con una etiqueta textual y no solo rojo. La comparación de fechas se coloca junto al catálogo y sigue en el informe. En FlowOps el estado de red se muestra junto al formulario y al historial. La tinta fría de DialogGuard, la tipografía editorial de KnowledgeGuard y el grafito de FlowOps distinguen cada tarea. Se descartan degradados, ilustraciones de relleno, nuevas tarjetas de indicadores y transiciones que demoren una acción. Las decisiones de diseño son propias. Las fuentes orientan patrones y no demuestran que los usuarios prefieran esta solución.

## Evidencia y límites
Se consultaron fuentes públicas sin cuentas ni pruebas de productos comerciales. Cada descripción identifica una observación del material y su uso en la decisión. Los reportes y preguntas reflejan experiencias individuales, incluso si el hilo está cerrado. Las lecciones de incidentes de infraestructura se usan por analogía. No se atribuye a un competidor la ausencia de una función por no verla documentada.

1. [LOVI · Conversaciones](https://docs.lovi.ai/es/api-reference/conversations/overview) — Distingue espera y asignación humana. Un texto de prueba no acredita un evento.
2. [Promptfoo · Aserciones](https://www.promptfoo.dev/docs/configuration/expected-outputs/) — Incluye comprobaciones literales y variantes que ignoran mayúsculas. Coincidencia de texto es una capacidad común.
3. [LangSmith · Comparar experimentos](https://docs.langchain.com/langsmith/compare-experiment-results) — Compara regresiones y mejoras por criterio. La comparación simple no basta como propuesta.
4. [Promptfoo #11883 · Reporte](https://github.com/promptfoo/promptfoo/issues/11883) — Un usuario describe errores con valores numéricos en dos aserciones de prefijo. Conviene distinguir datos inválidos de un fallo de respuesta.
5. [Promptfoo #2084 · Reporte cerrado](https://github.com/promptfoo/promptfoo/issues/2084) — Se informaron fallos al extraer JSON de una rúbrica con evaluador explícito. El producto local evita ese proveedor, pero debe distinguir sus propios errores de formato.
6. [CheckList · ACL 2020](https://aclanthology.org/2020.acl-main.442/) — Propone pruebas conductuales por capacidad. Inspiración para pares bilingües con la misma intención y pruebas de negación.
7. [GitHub · Comprobaciones de estado](https://docs.github.com/en/pull-requests/reference/status-checks) — Una tarea omitida puede figurar como éxito. Hay que separar la decisión del evaluador de la ejecución de la automatización.
8. [Intercom Fin · Recomendaciones](https://www.intercom.com/help/en/articles/11394959-use-ai-powered-content-recommendations-to-improve-fin) — Trabaja con lagunas de contenido y segmentación por audiencia. Nuestra medida es una lista fija de preguntas, sin observar demanda real.
9. [Comunidad Intercom · Experiencia individual](https://community.intercom.com/train-fin-94/tagging-incorrect-or-outdated-content-10870) — Un usuario pide poder marcar información desactualizada y enlazar con la fuente editable. Se toma como hipótesis de trabajo, sin inferir disponibilidad actual.
10. [Dify · Recuperación de conocimiento](https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval) — Filtra documentos mediante metadatos. Aquí se necesita explicar qué revisión específica aporta cada valor al corte.
11. [Dify #27031 · Reporte cerrado](https://github.com/langgenius/dify/issues/27031) — Un usuario informó que tras una actualización no recuperaba su base previa. Motiva probar la migración con datos preexistentes. Causa y prevalencia no verificadas.
12. [Zendesk · Verificación de artículos](https://support.zendesk.com/hc/en-us/articles/4408822044186-Verifying-articles-that-need-review) — Una revisión distingue vigencia y necesidad de verificación editorial. Una fecha por sí sola tampoco confirma exactitud.
13. [LOVI · Agentes](https://docs.lovi.ai/es/user-guide/knowledge-base) — Permite probar el agente y configurar fuentes. El análisis de este portafolio ocurre sin ejecutar ese agente.
14. [n8n · Errores](https://docs.n8n.io/flow-logic/error-handling/) — Permite un flujo específico de tratamiento del error. La cola por sí sola no diferencia la propuesta.
15. [n8n #19600 · Reporte cerrado sin plan](https://github.com/n8n-io/n8n/issues/19600) — Se informaron dos ejecuciones percibidas ante una llamada. No demuestra el origen de la repetición. Probar tanto reenvío de entrada como reintento interno.
16. [Temporal · Política de actividades](https://docs.temporal.io/develop/python/best-practices/error-handling) — Ofrece tope de intentos y errores no reintentables. Aclarar si el primer intento entra en el máximo.
17. [Stripe · Idempotencia](https://docs.stripe.com/api/idempotent_requests) — Compara parámetros al reutilizar clave. Diferenciar intento idéntico y nueva intención. La retención local difiere de Stripe.
18. [Amazon SQS · Cola de fallos](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html) — Aísla tras un máximo e indica riesgo de perder orden. No prometer orden global después de recuperación.
19. [GitHub · Postmortem de octubre de 2018](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) — Se pausó la entrega de webhooks para priorizar integridad. Inspira conservar evidencia e inspeccionar estado antes de reenviar.
20. [OpenAI · Postmortem de diciembre de 2024](https://status.openai.com/incidents/01JMYB483C404VMPCW726E8MET/write-up) — El despliegue de telemetría sobrecargó el plano de control. Analogía de diseño para acotar consultas de estado. No demuestra la misma causa en estas apps.
21. [AWS Builders Library · Reintentos seguros](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) — Describe el resultado incierto, reconciliación e identificadores con intenciones distintas. Base del ejercicio de respuesta perdida.
22. [Linear · Opciones de visualización](https://linear.app/docs/display-options) — Agrupación y propiedades ajustadas a la tarea. Ordenar los cambios por riesgo y evitar otro panel de cifras.
23. [Playwright · Trazas](https://playwright.dev/docs/trace-viewer) — Inspección por acción y comparación de antes y después. Mostrar evidencia en contexto.
24. [Sentry · Detalle](https://docs.sentry.io/product/issues/issue-details/) — La navegación por eventos respeta filtros. Mantener fecha al descargar y al consultar detalles.
25. [Carbon · Tablas](https://carbondesignsystem.com/components/data-table/usage/) — La barra próxima a los datos agrupa acciones y filtros. Evitar una tarjeta por contador.
26. [GOV.UK · Resumen de errores](https://design-system.service.gov.uk/components/error-summary/) — Guiar el foco y orientar al campo con problema. Mantener borrador ante errores.
27. [WAI APG · Diálogo modal](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) — El foco entra en el diálogo y Escape lo cierra. Probar retorno al control de origen.
28. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) — Criterios de reflujo, foco, contraste y uso del color. Automatizar una parte y declarar qué falta.
29. [SQLite · Backup en línea](https://www.sqlite.org/backup.html) — La API de copia produce una instantánea consistente. Verificar la copia abriéndola con otra instancia.
30. [OWASP · Logs](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) — Separar eventos de operación y valores sensibles. No registrar el texto de entradas malformadas.
31. [OWASP · Multiempresa](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) — Separar contexto, consultas y almacenamiento por organización. Los prototipos son monousuario y carecen de ese aislamiento.
32. [Python · CSV](https://docs.python.org/3/library/csv.html) — DictReader permite valores de relleno o columnas extra. La aplicación debe validar forma y comillas.
