# Fuentes de datos — fase Prepare
 
Evaluación de las fuentes con el criterio **ROCCC** del certificado Google Data Analytics (Reliable, Original, Comprehensive, Current, Cited).
 
_Fecha de evaluación: 24/11/2026 (ESIOS añadido el 01/12/2026; trampas de la descarga de OMIE añadidas el 01/12/2026; descarga de MIBGAS y decisión sobre el precio del gas actualizadas el 02/12/2026; granularidad histórica de ESIOS añadida el 03/12/2026; descarga de ESIOS documentada el 04/12/2026)_
 
## Fuentes
 
| Fuente | Qué aporta | Acceso |
|---|---|---|
| REData (Red Eléctrica) | Datos diarios y comprobaciones (no sirve datos horarios) | API REST pública, sin token (`apidatos.ree.es`) |
| ESIOS (Red Eléctrica) | Demanda y generación por tecnología **horarias** (fuente principal) | API REST con token personal (`api.esios.ree.es`) |
| OMIE | Precio del mercado diario (fuente principal) | Ficheros diarios descargables (omie.es); 2022 en un zip anual |
| MIBGAS | Precio diario del gas (€/MWh), producto D+1 (`GDAES_D+1`) | Ficheros anuales descargables (mibgas.es) |
 
El precio de mercado que también publica REData se usará como **fuente secundaria** para hacer una validación cruzada con OMIE.
 
## Evaluación ROCCC
 
### REData (generación y demanda)
 
| Criterio | Valoración | Razón |
|---|---|---|
| Reliable | Parcial | Los datos recientes son provisionales y se consolidan meses después con las lecturas de los contadores. |
| Original | Sí | Es la API de la propia REE, que mide la generación y la demanda. |
| Comprehensive | Parcial | Cubre todo el periodo de análisis (2022-2025), pero no sirve datos horarios de demanda ni de generación (ver Limitaciones). |
| Current | Sí | Publica los datos con unas horas de retraso. |
| Cited | Sí | Es el operador oficial del sistema eléctrico español; fuente fiable y reconocida. |
 
### OMIE (precio del mercado diario)
 
| Criterio | Valoración | Razón |
|---|---|---|
| Reliable | Sí | Es el mercado que fija los precios: el dato es el resultado de la casación, no una estimación. |
| Original | Sí | Es la fuente que fija el precio oficial de la electricidad. |
| Comprehensive | Sí | Cubre todo el periodo 2022-2025 sin huecos. Ojo: desde el 01/10/2025 hay 96 periodos al día y habrá que agregarlos a horas. |
| Current | Sí | Los precios se publican al poco tiempo. |
| Cited | Sí | Es el propio mercado ibérico de electricidad; fuente totalmente reconocida. |
 
### MIBGAS (precio del gas)
 
| Criterio | Valoración | Razón |
|---|---|---|
| Reliable | Sí | Es el propio mercado: el precio es el resultado de la negociación, no una medida ni una estimación. |
| Original | Sí | Es fuente primaria y me da los datos que necesito. |
| Comprehensive | Parcial | Los datos son diarios y mi análisis es horario, así que hay que transformarlos. Además, la estructura de los ficheros cambia entre años (*schema drift*, ver "Decisión sobre el precio del gas"). |
| Current | Sí | Se publica de forma prácticamente actualizada. |
| Cited | Sí | Es el mercado oficial del gas en España y Portugal; su índice diario es la referencia que usa el sector. |
 
### ESIOS (demanda y generación horarias)
 
| Criterio | Valoración | Razón |
|---|---|---|
| Reliable | Parcial | Los datos recientes son provisionales (se ve en `values_updated_at`) y se consolidan después. |
| Original | Sí | Es el sistema de información del operador del sistema (REE), que mide la demanda y la generación. |
| Comprehensive | Sí | Datos cada 5 minutos (cada 10 minutos en los datos antiguos, ver "Granularidad"), peninsulares, por tecnología. Descargados los 48 meses de 2022-2025 para los 5 indicadores; falta comprobar en la limpieza que no hay huecos dentro de cada mes. |
| Current | Sí | Publica los datos casi en tiempo real. |
| Cited | Sí | Es la plataforma oficial de REE; fuente de referencia del sector. |
 
## Formato de los ficheros de OMIE (precio del mercado diario)
 
Revisado a mano el 24/11/2026 con los ficheros del 01/01/2024 y de noviembre de 2025.
 
- **Ubicación:** acceso a ficheros de omie.es → Mercado Diario → 1. Precios → "Precios horarios del mercado diario en España" (`marginalpdbc`).
- **Nombre del fichero:** `marginalpdbc_AAAAMMDD.V`, un fichero por día. La extensión `V` es el **número de versión** (confirmado el 01/12/2026): ver "Trampas de la descarga".
- **Mercado day-ahead:** el fichero de un día se publica el día anterior.
- **Formato:** texto plano, separador `;`, decimales con punto y cada línea termina en `;` (al leerlo con pandas aparece una columna vacía extra).
- **Cabecera y pie:** la primera línea (`MARGINALPDBC;`) y la última (`*`) no son datos y hay que saltarlas.
- **Columnas:** año; mes; día; periodo; precio; precio. Las dos columnas de precio son las de Portugal y España, **en ese orden** (primero Portugal), validado el 26/11/2026 contra el gráfico de la web de OMIE. Coinciden salvo cuando hay separación de mercados (*market splitting*).
- **Periodos por día (validación con recuento esperado):**
 
| Tipo de día | Hasta el 30/09/2025 (horario) | Desde el 01/10/2025 (15 minutos) |
|---|---|---|
| Normal | 24 | 96 |
| Cambio de hora de marzo (último domingo) | 23 | 92 |
| Cambio de hora de octubre (último domingo) | 25 | 100 |
 
### Trampas de la descarga (descarga automática del 01/12/2026, `src/download_omie.py`)
 
- **Versiones:** cuando OMIE corrige un día, publica una versión nueva (`.2`, `.3`...) y **la anterior deja de estar disponible** (la URL del `.1` devuelve `404`). En 2023-2025 hay tres casos: 28/05/2023 (`.2`), 30/10/2025 (`.3`) y 27/11/2025 (`.2`). El script prueba las versiones de la 1 a la 5 y guarda la primera que existe, con su nombre original. No se fija ninguna versión a mano (*hardcoding*), para que el script siga funcionando si OMIE corrige otros días.
- **Años antiguos en zip:** 2022 ya no está en ficheros diarios sueltos (la URL diaria devuelve `404`), sino en un fichero anual, `marginalpdbc_2022.zip`, con 365 ficheros que siguen el mismo patrón de nombre (`marginalpdbc_2022MMDD.1`). El script descarga el zip y lo extrae en `data/raw/`. 2023 sigue en ficheros diarios.
- **Idempotencia:** antes de descargar, el script comprueba si ya existe un fichero de ese día con **cualquier versión** (`glob`, `marginalpdbc_AAAAMMDD.*`), y el zip solo se descarga si no existe. Volver a ejecutarlo solo reintenta lo que falta.
- **Control de errores:** solo se guarda la respuesta si el código es `200`. Si no, se avisa con la fecha y el código, en lugar de guardar una página de error como si fueran datos (*silent error*).
- **Rate limiting:** pausa de 0,5 s entre peticiones, para no saturar el servidor ni arriesgarse a un bloqueo (`429`/`403`). La descarga completa tarda unos 20-30 minutos.
- **Resultado:** 1.461 ficheros diarios (2022-2025), sin huecos.
 
## Formato de los ficheros de MIBGAS (precio del gas)
 
Revisado a mano el fichero de 2024 (25/11/2026) y comparados los cuatro años con código el 02/12/2026 (`notebooks/04_explore_mibgas.ipynb`).
 
- **Ubicación:** mibgas.es → Mercado ibérico del gas → Resultados del mercado → Acceso a ficheros (`/es/file-access`) → carpeta "AÑO YYYY" → `MIBGAS_Data_YYYY.xlsx`.
- **URL de descarga:** `https://www.mibgas.es/es/file-access/MIBGAS_Data_{year}.xlsx?path=AGNO_{year}/XLS` (el año aparece dos veces).
- **Nombre del fichero:** `MIBGAS_Data_YYYY.xlsx`, un fichero por año.
- **Formato elegido:** Excel (.xlsx) en lugar de CSV: contiene todas las hojas (incluida `Definitions`, el diccionario de datos) y es el formato más completo y original para los datos en bruto.
- **Número de hojas por año:** 2022: 10 · 2023: 11 · 2024: 12 · 2025: 12. La estructura cambia entre años (ver "Decisión sobre el precio del gas").
- **Unidad:** €/MWh **de gas** (energía térmica). No se puede comparar directamente con el €/MWh eléctrico: con un rendimiento de ~50 %, una central de ciclo combinado necesita ~2 MWh de gas por MWh eléctrico (además del coste del CO₂).
 
### Descarga (02/12/2026, `src/download_mibgas.py`)
 
- Bucle 2022-2025 con el mismo patrón que OMIE: comprobación de "ya descargado" (`os.path.exists`) **antes** de la petición (idempotente), guardado solo con `200`, aviso con el código de estado si falla y pausa entre peticiones.
- Los cuatro años siguen el mismo patrón de URL (a diferencia de OMIE, no hay zip para los años antiguos).
- **Resultado:** 4 ficheros (2022-2025).
 
### Decisión sobre el precio del gas (02/12/2026)
 
**Serie elegida:** `Reference Price` del producto `GDAES_D+1`, hoja `Trading Data PVB&VTP`, filtrando `Area = ES` y `Place of delivery = PVB`. Se usa en los cuatro años (2022-2025).
 
**Por qué:**
 
- **Consistencia en el tiempo (*consistency over time*):** la columna `MIBGAS PVB Average Price Index Day-Ahead` (hoja `MIBGAS Indexes`) **no existe en el fichero de 2022**. El `GDAES_D+1` está en los cuatro años con la misma definición (*"average weighted price of all the Trades arranged in a Trading Session for a specific product"*, comprobada en la hoja `Definitions` de 2022 y de 2024). Usar una sola definición en todo el periodo evita un cambio de metodología (*methodology break*).
- **Sin look-ahead bias:** el `GDAES_D+1` se negocia el día anterior a la entrega, así que refleja el precio del gas que conocían las centrales al ofertar en la subasta de OMIE.
 
**Descartado:**
 
- **`MIBGAS-ES Index`** (en 2022, hoja `Indices`, columna `MIBGAS Index` con `Area = ES`): incluye todos los productos con entrega ese gas day, también el intradiario `GWDES`, negociado el propio día de entrega, después de la subasta de OMIE → **look-ahead bias** (y **data leakage** en el modelo de la versión 2).
- **`PGN Price`:** precio del mecanismo ibérico de tope al gas; solo existe mientras estuvo activo (2022-2023), no cubre todo el periodo.
- **Mezclar el índice day-ahead (2023-2025) con el `GDAES_D+1` (2022):** serían dos definiciones distintas en una misma serie.
- **`MIBGAS PVB Average Price Index Day-Ahead`** (elegida el 25/11/2026): sustituida por esta decisión al descubrir que no existe en 2022. Se mantiene solo para la validación cruzada (ver "Pendiente").
 
**Clave de unión:** `First Day Delivery` (día de entrega), **no** `Trading day` (día de negociación). Una fila de `GDAES_D+1` negociada el 30/12/2022 se entrega el 31/12/2022. Unir por `Trading day` desplazaría toda la serie del gas un día sin dar ningún error. `Product` y `Area` no son claves de unión: son filtros.
 
**Cambios de estructura entre años (*schema drift*) en la hoja `Trading Data PVB&VTP`:**
 
| | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| Hojas en el fichero | 10 | 11 | 12 | 12 |
| Columnas en la hoja | 15 | 19 | 18 | 18 |
| Nombre de la columna de precio | `Daily Reference Price` | `Reference Price` | `Reference Price` | `Reference Price` |
| Hoja de índices | `Indices` | `MIBGAS Indexes` | `MIBGAS Indexes` | `MIBGAS Indexes` |
 
- Las seis primeras columnas (`Trading day`, `Product`, `Place of delivery`, `Area`, `First Day Delivery`, `Last Day Delivery`) son idénticas en los cuatro años.
- Los nombres de las columnas tienen **caracteres ocultos**: saltos de línea (`\n`) y espacios no separables (`\xa0`). → En la limpieza se renombran todas las columnas a *snake_case*; nunca se seleccionan escribiendo el nombre original a mano.
- Columnas nuevas desde 2023: `Bid`, `Ask`, `Source` y `OTC Volume Registered`. `EOD Price` desaparece en 2024. No se usan.
- La hoja `PGN_RD_10_2022` (tope ibérico) aparece en 2022 y 2023 y desaparece en 2024, en línea con el fin del mecanismo.
 
### Peculiaridades
 
- Formato **largo** (*long format*): varias filas por día de negociación (una por producto y zona) → filtrar por `Product`, `Area` y `Place of delivery`.
- Filas ordenadas de **más reciente a más antiguo** → ordenar por fecha en la limpieza.
- Productos sin operaciones ese día (por ejemplo, los portugueses `GDAPT_D+1`) tienen el precio **vacío** (*missing value*).
- MIBGAS negocia también en fin de semana (el 31/12/2022, sábado, hay operaciones). En la hoja de índices de 2024, el sábado y el domingo tenían el mismo precio (producto Weekend): falta comprobar cómo se refleja esto en el `GDAES_D+1`.
- Dato **diario**: para unirlo con datos horarios, se repite el valor en todas las horas del día (forward-fill / broadcast).
 
### Limitaciones
 
- Sin comprobar la hora de cierre de la sesión D+1 de MIBGAS. Si cierra después de las 12:00, el precio incluiría algunas operaciones posteriores a la subasta de OMIE.
- Sin comprobar si el gas day va de 00:00 a 24:00 o de 06:00 a 06:00 (estándar europeo).
- Que la definición de `Reference Price` sea igual en 2022 y 2024 hace muy probable que el cálculo también lo sea, pero no lo garantiza → validación numérica pendiente.
 
## Formato de los datos de ESIOS (demanda y generación)
 
Revisado el 26-27/11/2026 con los notebooks `02_explore_esios.ipynb` y `03_esios_indicator_catalog.ipynb`.
 
- **Acceso:** API REST. El token va en la cabecera `x-api-key` y se guarda en `.env` (ignorado por Git); en el repo solo está `.env.example`.
- **Catálogo:** `/indicators` lista más de 2.000 indicadores sin unidad ni granularidad. Esos datos se consultan en la ficha de cada uno (`/indicators/{id}?values=false`).
- **Indicadores elegidos** (todos reales, peninsulares, en MW y cada 5 minutos según la ficha actual; ver "Granularidad"):
 
| ID | Serie |
|---|---|
| 1293 | Demanda real peninsular |
| 551 | Generación real eólica |
| 1295 | Generación real solar fotovoltaica (incluye autoconsumo) |
| 1294 | Generación real solar térmica |
| 552 | Generación real solar total (solo para validar: 1294 + 1295 ≈ 552) |
 
- **Unidad:** MW (**potencia**, no energía). Para pasar a horario se hace la **media** de los valores de cada hora (12 con datos cada 5 minutos, 6 con datos cada 10), no la suma: la potencia media de una hora en MW equivale a los MWh de esa hora.
- **Granularidad:** 5 minutos según la ficha actual → 288 valores en un día normal (en los cambios de hora, previsiblemente 276 y 300: pendiente de comprobar).
  - ⚠️ **La granularidad cambia con el tiempo (comprobado el 03/12/2026, `src/download_esios.py`):** la 1293 de enero de 2022 trae **4.464 valores** (144 al día), **uno cada 10 minutos** (00:00, 00:10, 00:20...), no cada 5 como dice la ficha. La ficha (*metadata*) describe la serie actual, no su historia. Se detectó porque la predicción (31 × 288 = 8.928) no coincidía con el resultado.
  - **Consecuencias:** la descarga guarda los datos tal cual (raw). En la limpieza, la media horaria sigue siendo correcta (6 o 12 valores por hora); con la suma, las horas antiguas saldrían a la mitad (*silent error*). La validación del recuento esperado por día debe tener en cuenta la granularidad de cada periodo.
  - **Pendiente:** averiguar cuándo cambia de 10 a 5 minutos y si los indicadores de generación (551, 1295, 1294, 552) siguen el mismo patrón.
- **Marca de tiempo:** indica el **inicio** del intervalo (el primer valor del día es 00:00 y el último, 23:55).
- **Zona horaria:** si no se indica, ESIOS interpreta `start_date` y `end_date` como **hora de Madrid**. Cada valor trae `datetime` (local, con offset `+01:00` / `+02:00`) y `datetime_utc`. Indicar siempre la zona de forma explícita.
 
### Descarga (03/12/2026, `src/download_esios.py`)
 
- **Tamaño de cada petición (*chunk size*):** 288 valores al día × 365 ≈ 105.000 valores por indicador y año (~2,1 millones en total). Pedir un año entero por petición la haría lenta y expuesta a un *timeout* (y si falla, se pierde todo); pedir un día por petición supondría miles de peticiones (*rate limiting*). **Decisión: una petición por indicador y mes** → 5 indicadores × 48 meses = 240 peticiones.
- **Datos en bruto:** se descargan los valores tal cual (cada 5 o 10 minutos), sin pedir a ESIOS la agregación horaria. La agregación se hace en la limpieza, con la media, para controlar cómo se calcula.
- **Un fichero JSON por indicador y mes** en `data/raw/` (nombre: `<PATRÓN>`).
- **Fechas de cada mes:** `pd.date_range(..., freq="MS")` para el primer día y `pd.offsets.MonthEnd(0)` para el último (también en años bisiestos).
- **Idempotencia:** antes de la petición se comprueba si el fichero ya existe (`os.path.exists` + `continue`). Volver a ejecutar el script solo descarga lo que falta.
- **Control de errores:**
  - Solo se guarda la respuesta si el código es `200`; si no, se avisa con el indicador, el mes y el código.
  - `timeout=30` en la petición: sin él, una petición podría quedarse colgada indefinidamente.
  - `try`/`except requests.exceptions.RequestException` solo alrededor de `requests.get`, con aviso + `continue`. Sin el `continue`, `response` conservaría la respuesta del mes anterior y se guardarían datos de otro mes con este nombre (*silent error* que la idempotencia haría permanente).
- **Incidencia:** durante la descarga completa, un `ConnectTimeout` paró el script en `551` / `2024-12`. Al relanzarlo, la idempotencia hizo que continuara donde se había quedado. Después se añadieron el `timeout` y el `try`/`except`.
- **Rate limiting:** pausa de 1 s entre peticiones.
- **Resultado:** 240 ficheros (comprobado con `Get-ChildItem ... .Count`).
- **Pendiente para la limpieza (*defense in depth*):** comprobar que las fechas de dentro de cada JSON corresponden al mes del nombre del fichero, y el recuento esperado de valores por mes según la granularidad.
 
### Decisiones
 
- **Real frente a programada:** uso la generación real por coherencia con la demanda real.
- **Solo peninsular:** descarto los indicadores SNP (islas) y los nacionales, para que encajen con la demanda peninsular.
- **Fotovoltaica y térmica por separado:** se pueden sumar después, pero no separar. La térmica tiene almacenamiento, lo que importa para la duck curve.
 
### Limitaciones
 
- La generación real se conoce **después** de la subasta de OMIE. Sirve para explicar precios (versión 1), pero en el modelo sería **data leakage** → en la versión 2 se usarán previsiones (demanda prevista y generación programada).
- **Autoconsumo:** la 1295 lo incluye. Sin comprobar si la demanda 1293 también lo incluye; si no, el peso de la solar saldría inflado.
 
## Limitaciones y cómo se tratan
 
- **REData no sirve datos horarios (comprobado el 24/11/2026):** `demanda/evolucion` y `generacion/estructura-generacion` devuelven error 400 ("Los datos solicitados no están disponibles") con `time_trunc=hour`, también con el filtro peninsular (`geo_ids=8741`). Con `time_trunc=day` funcionan. **Decisión:** usar ESIOS (token recibido el 25/11/2026) como fuente de demanda y generación horarias; REData queda para datos diarios y comprobaciones.
- **Datos provisionales (REData y ESIOS):** anotar la fecha de descarga y volver a descargar los meses recientes antes del análisis final.
- **Cambio a 15 minutos (OMIE, desde 01/10/2025):** agregar a horas con la media de los cuatro cuartos y comprobar que cada hora tiene exactamente cuatro valores.
- **Versiones corregidas de OMIE:** los datos de un día pueden corregirse después de publicarse. La descarga guarda la última versión disponible en la fecha de descarga (01/12/2026).
- **Precio del gas diario (MIBGAS):** repetir el valor del día en sus 24 horas. No recoge variaciones dentro del día.
- **Cambios de estructura de MIBGAS entre años (*schema drift*):** se tratan en la limpieza con un renombrado de columnas por año a un nombre común; la descarga guarda los ficheros tal cual.
- **Mecanismo ibérico de tope al gas (mediados de 2022 – finales de 2023):** altera la relación entre el precio del gas y el de la luz en ese periodo; se tendrá en cuenta al interpretar los resultados.
 
## Pendiente
 
- Licencias y condiciones de uso de cada fuente (citarlas en el README).
- OMIE y MIBGAS: comprobar en la primera descarga si cada marca de tiempo indica el inicio o el final del periodo, y en qué zona horaria viene (en ESIOS ya está resuelto: inicio del intervalo, hora de Madrid por defecto).
- MIBGAS: comprobar que el `GDAES_D+1` (ES, PVB) tiene precio para **todos** los días de entrega de 2022-2025 (fines de semana, festivos, días sin operaciones).
- MIBGAS, validación cruzada: en 2024-2025, comparar el `GDAES_D+1` con `MIBGAS PVB Average Price Index Day-Ahead`; deberían ser muy parecidos.
- ESIOS: comprobar si la demanda 1293 incluye el autoconsumo (afecta al peso de la solar).
 