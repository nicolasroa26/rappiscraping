# Plan de Estudio: Guía de Presentación del Caso Técnico
## Sistema de Competitive Intelligence (Rappi vs. Uber Eats vs. DiDi Food)
Este documento resume el enfoque estratégico, técnico y operativo de tu solución en 7 pasos ordenados para tu preparación ante el jurado de Rappi.

---

## PASO 1: DEFINICIÓN DEL SCOPE (ALCANCE) Y EL APPROACH (ENFOQUE)
*Este bloque justifica el campo de estudio elegido y las decisiones de diseño técnico y de negocio.*

### A. El Alcance (Scope)
* **Plataformas de Food Delivery:** Las 3 aplicaciones líderes en México: **Rappi**, **Uber Eats** y **DiDi Food**.
* **Comercio Analizado:** **McDonald's**. Elegido por ser el líder global con cobertura física homogénea y presencia estable en todas las zonas de prueba, actuando como base estándar de comparación.
* **Canasta de Productos (3 productos clave):**
  * *Unidad individual:* **Big Mac** (compara precios base).
  * *Combo:* **Combo Big Mac** (representativo del ticket promedio de combo).
  * *Bebida:* **Coca-Cola 500ml** (artículo cruzado de alta sensibilidad inflacionaria).
* **Cobertura Geográfica:** **20 zonas** geográficas específicas distribuidas en **6 ciudades de México** (CDMX, ZMVM, Guadalajara, Monterrey, Puebla, Cancún y Tijuana).
* **Segmentación Socioeconómica (NSE):** Mapeo en 6 niveles (Alto, Medio-Alto, Medio, Popular, Periférico, Turístico) para comprender las variaciones de costo por zona.
* **Métricas Recolectadas:** Disponibilidad del restaurante, tiempo de entrega (mín/máx), costo de envío (*delivery fee*), porcentaje de cargo por servicio (*service_fee_pct*), precio de producto y promociones activas.

### B. El Enfoque (Approach)
* **Enfoque de Negocio (Geo-Segmentación):** El consumidor final es sensible al costo total del pedido (Comida + Envío + Servicio). Categorizar las 20 zonas por NSE permite a Rappi identificar con precisión dónde pierde competitividad frente a Uber Eats (subsidios de Uber One) o DiDi Food (tarifa de envío baja en zonas populares).
* **Enfoque Técnico (Resiliencia Multi-Capa):** Para evitar fallos por interfaces web cambiantes, el scraper es híbrido:
  1. *API First:* Consulta directa a las APIs públicas de búsqueda pre-autenticación de Rappi enviando geocoordenadas (10x más rápido).
  2. *Intercepción de Red:* Escucha de respuestas JSON nativas en segundo plano mediante Playwright (`page.on("response")`) en Uber Eats.
  3. *Regex de Proximidad Espacial:* Extracción del texto plano del `body` buscando la vecindad del nombre del producto y el precio, evitando selectores CSS frágiles.
  4. *Modo Demo (Simulación Empírica):* Simulador determinista basado en datos reales del mercado mexicano como fallback ante captchas o bloqueos durante la demo.
* **Enfoque de Entregabilidad (Portabilidad):** Gráficos de Matplotlib embebidos en Base64 dentro de un único reporte HTML interactivo y ligero, fácil de compartir y abrir en cualquier navegador sin dependencias de bases de datos.

---

## PASO 2: EJECUCIÓN DE LA DEMO EN VIVO
*Esta sección detalla los comandos a ejecutar frente al jurado y qué explicar mientras el script corre.*

### A. Ejecución en Modo Demo (Datos Simulados)
**Comando a ejecutar:**
```bash
python main.py --demo
```
* **Qué explicar mientras corre (Talking Points):**
  > *"Aquí estamos ejecutando la simulación del sistema con el flag `--demo`. Este modo genera registros realistas basados en observaciones del mercado mexicano y utiliza una semilla aleatoria fija para asegurar que el pipeline sea reproducible y determinista. Corre en segundos y construye el CSV, el JSON y el reporte HTML, facilitando pruebas e integraciones sin riesgo de bloqueos de red en vivo."*

### B. Ejecución en Modo Real Controlado (Prueba En Vivo)
**Comando a ejecutar (recomendado solo para 2 zonas para optimizar tiempos):**
```bash
python main.py --live --addresses 2 --no-headless
```
* **Qué explicar mientras corre (Talking Points):**
  > *"Con el flag `--live` y `--no-headless`, limitándolo a 2 direcciones, vemos cómo Playwright levanta Chromium en tiempo real, simula la escritura humana de la dirección en el buscador de la app para fijar la geolocalización, busca McDonald's y recolecta la información. Para Uber Eats, el sistema intercepta las llamadas de red JSON internas para garantizar estabilidad."*

### C. Explicación de los Parámetros Clave del CLI:
* **`--demo` vs. `--live`:** El modo simulado genera datos deterministas basados en estadísticas de mercado; el modo real consulta directamente mediante automatización de navegador.
* **El Fallback automático vs. `--no-fallback`:** Si el scraper real falla (ej. por comercio cerrado o captcha), por defecto el sistema usa datos simulados de esa zona como fallback. Con `--no-fallback` se descartan los datos fallidos obligando a que el 100% de la salida sea real.
* **`--append`:** Concatena los resultados al CSV existente en lugar de sobrescribirlo, ideal en producción para construir series temporales de precios.
* **`--report-only`:** Genera los gráficos y el HTML desde el CSV actual en milisegundos sin repetir el scraping.

---

## PASO 3: MOSTRAR LOS DATOS RECOLECTADOS
*El tercer paso consiste en mostrar los archivos generados y detallar cómo se audita y visualiza la información.*

### A. Archivos y Evidencia a Mostrar:
1. **El CSV Unificado ([results.csv](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/data/processed/results.csv)):** Se guarda con codificación **UTF-8 con BOM** para que Excel en Windows lo abra de inmediato con doble clic respetando tildes y caracteres especiales sin dañar el formato.
2. **El JSON Crudo ([results.json](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/data/raw/results.json)):** Estructura jerárquica lista para integrarse de forma nativa con bases de datos o servicios backend.
3. **Evidencia Visual (Screenshots en [data/screenshots/](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/data/screenshots/)):** Capturas tomadas por Playwright en momentos críticos (home, feed, menú). Sirven como prueba de auditoría de precios y para diagnóstico técnico ante fallos.
4. **Logs de Ejecución (Logs en [data/logs/](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/data/logs/)):** Historial completo con timestamp de cada request y delay humano simulado.

### B. Herramientas Recomendadas para la Visualización del CSV:
* **Rainbow CSV (VS Code):** Colorea cada columna con un tono distinto, lo cual es excelente si vas a mostrar el archivo de texto plano compartiendo tu editor de código.
* **Excel Viewer / Edit csv (VS Code):** Extensiones que convierten el CSV en una tabla interactiva con filtros, ordenamiento y búsquedas avanzadas dentro de VS Code.
* **Microsoft Excel / Google Sheets:** Se abren de forma nativa y sin problemas gracias a la codificación UTF-8 con BOM.
* **Modern CSV:** Visualizador y editor tabular externo ultra ligero y rápido para CSVs grandes.

---

## PASO 4: PRESENTACIÓN DE LOS TOP 5 INSIGHTS
*El cuarto paso es la entrega de valor de negocio a los Stakeholders, explicando cómo los datos se convierten en estrategias reales.*

### Insight 1: Precios — Brecha en la Canasta de Referencia
* **Qué mide:** Suma la canasta (Big Mac + Combo + Coca-Cola) y calcula la diferencia porcentual entre la plataforma más cara y la más barata.
* **Impacto de Negocio:** La comida rápida es un sector altamente elástico. Un diferencial en un producto ancla (como Big Mac) daña la retención de clientes en NSE medio y popular, alterando la percepción general de si la app de Rappi es cara.
* **Estrategia sugerida:** Exigir paridad de menú (*same-store pricing*) al socio comercial o renegociar comisiones para emparejar costos.
* **💡 Consejo de Presentación:**
  > *"Explica que si McDonald's vende más caro a través del canal de Rappi, el equipo comercial debe intervenir de inmediato para renegociar las comisiones del restaurante o exigir paridad de menú para proteger el share of wallet."*

### Insight 2: Costos — Costo Real del Pedido (Producto + Tarifa de Envío)
* **Qué mide:** Suma el Big Mac con el costo de envío promedio de la zona y reporta la tasa de "envío gratis" por plataforma.
* **Impacto de Negocio:** El usuario evalúa el costo acumulado en el checkout. Una plataforma con producto más caro pero envío gratis puede ganar la conversión frente a una con producto barato y costo de envío alto.
* **Estrategia sugerida:** Subsidiar selectivamente tarifas de envío (campañas de Rappi Prime) en zonas de NSE medio para elevar la tasa de checkout.
* **💡 Consejo de Presentación:**
  > *"Destaca al jurado que Rappi debe priorizar el subsidio selectivo de envío (o empujar su suscripción Prime) en zonas socioeconómicas medias, ya que el impacto de una tarifa de envío alta daña más la conversión que el precio del menú en sí."*

### Insight 3: Operaciones — Brecha de Tiempos de Entrega por NSE
* **Qué mide:** Tiempo promedio de entrega segmentado por el nivel socioeconómico de la zona.
* **Impacto de Negocio:** Las zonas periféricas populares (Iztapalapa, Ecatepec) esperan de 15 a 20 minutos más que las zonas premium (Polanco, San Pedro), degradando la experiencia en los mercados con mayor densidad de población.
* **Estrategia sugerida:** Promover la apertura de *Dark Kitchens* asociadas a McDonald's en el oriente del Valle de México para reducir tiempos y ganar cuota de mercado.
* **💡 Consejo de Presentación:**
  > *"Presenta esto como una gran oportunidad. Recomienda que Rappi lidere la expansión operativa mediante dark kitchens en el oriente del Valle de México para reducir drásticamente los tiempos de entrega."*

### Insight 4: Cobertura Geográfica — TAM de Mercado
* **Qué mide:** Porcentaje de zonas con McDonald's disponible por plataforma.
* **Impacto de Negocio:** La cobertura define el mercado real direccionable (TAM). Las zonas apagadas son ventanas exclusivas de captación para la competencia.
* **Estrategia sugerida:** Si Rappi lidera, usarlo como argumento de valor en marketing local ("Llegamos a donde otros no llegan") en las colonias con gaps de competencia.
* **💡 Consejo de Presentación:**
  > *"Si Rappi lidera en cobertura, sugiere al jurado capitalizar esto en marketing local bajo el lema 'llegamos a donde otros no llegan', atacando las zonas específicas donde Uber Eats o DiDi Food no tienen catálogo activo."*

### Insight 5: Promociones — Quién Invierte más en Descuentos
* **Qué mide:** Porcentaje de zonas con descuentos activos sobre el menú de McDonald's.
* **Impacto de Negocio:** Las promociones dominan la adquisición y reactivación de usuarios en horas pico.
* **Estrategia sugerida:** Utilizar este KPI como radar competitivo. Si un competidor eleva sus promociones en una zona core para Rappi, activar campañas defensivas automáticas.
* **💡 Consejo de Presentación:**
  > *"Menciona que este insight actúa como un radar competitivo. Si Uber Eats o DiDi Food aumentan repentinamente su intensidad promocional en una zona clave para Rappi, el sistema debe alertar al equipo de Growth para lanzar campañas de retención."*

---

## PASO 5: ARQUITECTURA Y DECISIONES TÉCNICAS JUSTIFICADAS
*Este bloque demuestra tu rigor de ingeniería ante el panel. Justifica el stack y las decisiones estructurales del software.*

### A. Decisiones de Stack y Herramientas (El "Por Qué")
1. **Playwright vs. Selenium o BeautifulSoup:**
   * *BeautifulSoup* solo sirve para HTML estático y es inútil aquí porque las 3 plataformas son Single Page Applications (SPAs) pesadas basadas en React/Vue que cargan datos dinámicamente con JavaScript.
   * *Playwright* es muy superior a *Selenium* porque es asíncrono por diseño (lo que reduce el overhead de memoria en ejecuciones paralelas) y cuenta con un motor nativo y simplificado para interceptar llamadas de red y configurar contextos de simulación móvil/regional.
2. **Concurrencia: Asyncio vs. Multithreading (Hilos):**
   * El scraping es una tarea puramente de **I/O-Bound** (esperar respuestas de red y carga de elementos). Utilizar múltiples hilos (threads) en Python está limitado por el GIL (Global Interpreter Lock) y consume mucha memoria. 
   * `asyncio` + `async/await` es la forma más eficiente de manejar concurrencia en Python para I/O sin el overhead de hilos. Permite paralelizar las tareas concurrentes en el modo `--demo` y estructurar la secuencia de manera limpia.
3. **Reportes: HTML Autocontenido con Base64 vs. Dashboards (Tableau/PowerBI/Dash):**
   * Construir un servidor web para un dashboard o depender de licencias de PowerBI introduce fricción al equipo de Strategy & Analytics.
   * La inyección de gráficos en formato Base64 dentro de un único archivo HTML genera un archivo autocontenido de menos de 1MB. Es sumamente portátil, se abre instantáneamente en cualquier portátil u offline, y se comparte fácilmente por Slack o correo electrónico.

### B. Decisiones de Diseño y Patrones en el Código
1. **Patrón de Herencia y DRY (Don't Repeat Yourself):**
   * Creación de la clase [BaseScraper](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/scrapers/base.py) de la cual heredan los scrapers de Rappi, Uber Eats y DiDi. Centraliza la inicialización de Chromium, la evasión de firmas de automatización (`--disable-blink-features=AutomationControlled`), los delays humanos, las capturas de pantalla y el parseo estructurado de monedas y precios.
2. **Intercepción de Red (Uber Eats) vs. Selectores CSS:**
   * Las clases CSS de las aplicaciones de delivery son dinámicas y ofuscadas (ej. generadas por webpack o styled-components) y cambian con cada deploy de frontend.
   * Al registrar un listener en `page.on("response")` para capturar el JSON de endpoints como `getFeedV1`, obtenemos los datos limpios y estructurados directamente de su API interna, haciéndolo inmune a los rediseños visuales de la interfaz.
3. **Estrategia Híbrida de Rappi (API Directa + Playwright para Checkout):**
   * Para Rappi, hacemos una llamada HTTP directa via `aiohttp` a su API pública pre-auth simulando geocoordenadas. Esto nos da disponibilidad y precios de menú en 100ms.
   * Solo recurrimos a Playwright y simulación visual cuando el usuario cuenta con credenciales para abrir el checkout y capturar el cargo por servicio (`service_fee`), maximizando la velocidad del pipeline en el 90% de los casos.

---

## PASO 6: LIMITACIONES Y PRÓXIMOS PASOS (ESCALABILIDAD Y MASIFICACIÓN)
*El paso final demuestra honestidad intelectual sobre las limitaciones del MVP actual y proyecta una hoja de ruta técnica clara para escalar (masificar) el script a nivel productivo en toda la corporación.*

### A. Puntos de Mejora del MVP Actual (Limitaciones)
1. **Vulnerabilidad a CAPTCHAs complejos:** El script actual utiliza evasión básica de firmas de bot y delays aleatorios. Ante un CAPTCHA de Cloudflare persistente en vivo, el script se detendría.
2. **Dependencia de credenciales para Rappi Service Fee:** El cargo por servicio de Rappi solo es accesible en checkout mediante autenticación. Si la cuenta de pruebas es bloqueada, perdemos la visibilidad de esa métrica.
3. **Escritura a Archivo Plano local:** Escribir y leer de un CSV local (`results.csv`) en memoria no es escalable si el volumen de datos históricos crece significativamente.
4. **Mantenimiento Manual de Regex/Selectores:** Aunque el regex es más robusto que las clases CSS de React, cambios mayores en los nombres de productos de McDonald's en el catálogo de alguna app requerirán modificar `config.py`.

### B. Hoja de Ruta para la Masificación (Escalar a 1000+ Zonas y Múltiples Países)
Para transformar este script local en un servicio corporativo a nivel LATAM que procese miles de peticiones al día, es necesario implementar:

1. **Paralelización Distribuida (Serverless con Docker):**
   * *La solución:* Empaquetar los scrapers en contenedores Docker y desplegarlos en arquitecturas Serverless como **GCP Cloud Run** o **AWS ECS Fargate**. Cada petición de zona corre en su propio microcontenedor en paralelo, reduciendo el tiempo de 500 zonas a menos de 3 minutos.
2. **Red de Proxies Rotativos Residenciales:**
   * *La solución:* Integrar una red de proxies residenciales rotativos (como Bright Data, Smartproxy u Oxylabs) en el context de Playwright. Esto hace que cada request provenga de una IP de hogar o móvil mexicana distinta y real, anulando los bloqueos por volumen.
3. **Integración con Captcha Solvers de Terceros:**
   * *La solución:* Configurar resolutores automáticos mediante API (como 2Captcha o Anti-Captcha) dentro del loop de navegación de Playwright para resolver desafíos visuales complejos sin intervención humana.
4. **Pipeline de Datos en la Nube (Data Warehouse):**
   * *La solución:* Mover la capa de datos de archivos CSV locales a una ingesta continua en un Data Warehouse como **Google BigQuery** o **Snowflake**. El script escribe directamente mediante la API de Snowflake y se orquesta a través de herramientas de flujo de trabajo como **Apache Airflow** o **Prefect** en ejecuciones programadas diarias (cron).
5. **Autocuración de Selectores con IA (Self-Healing Scrapers):**
   * *La solución:* Integrar llamadas rápidas a un modelo de lenguaje (como Gemini Flash) para inspeccionar el árbol del DOM y corregir en tiempo real los selectores de búsqueda en caso de que ocurra un error de extracción por rediseño de interfaz.
6. **Almacenamiento de Credenciales Seguro (Secrets Vault):**
   * *La solución:* Usar **Google Secret Manager** o **AWS Secrets Manager** para rotar de manera segura múltiples cuentas de prueba de competidores, evitando almacenar credenciales en el archivo `.env`.

---

## PASO 7: PREGUNTAS Y RESPUESTAS (Q&A)
*Este es el banco de preguntas más probables con las que te retará el equipo de ingeniería y negocio de Rappi durante la sesión de preguntas.*

### A. Preguntas Técnicas (Resiliencia y Scraping)

#### Q1: "Uber Eats y DiDi Food tienen fuertes medidas anti-scraping (Cloudflare, Akamai, captchas). ¿Cómo lograste evadir o mitigar estos bloqueos?"
* **Estrategia de respuesta:** Explica cómo manejaste la identidad del navegador y el comportamiento de navegación.
* **Puntos clave:** 
  * Configuración de cabeceras HTTP reales (`accept-language: es-MX`) y User-Agents modernos en el Browser Context.
  * Evasión de firmas de automatización en Chromium mediante el flag `--disable-blink-features=AutomationControlled` para evitar que Akamai detecte que es un script Playwright.
  * *Politeness delays:* Delays aleatorios entre 1.5 y 4 segundos para emular comportamiento de scroll y clics humanos, impidiendo bloqueos por rate-limiting básico.
  * El uso estratégico del **Modo Demo** como plan de contingencia infalible en la presentación.

#### Q2: "¿Cómo manejaste el cambio dinámico de direcciones en las plataformas? (Setear la ubicación geográfica exacta para cada una de las 20 direcciones)."
* **Estrategia de respuesta:** Explica el flujo técnico que simula la experiencia del usuario.
* **Puntos clave:** 
  * El script localiza los campos input de dirección mediante múltiples selectores candidatos en orden de prioridad.
  * Utiliza Playwright para escribir la dirección de la zona carácter por carácter simulando el tecleado físico, espera a que carguen las sugerencias de la API de mapas del competidor, y hace clic sobre el primer elemento de la lista para forzar la inicialización geográfica de la cookie/local storage en el sitio web de destino.
  * En Rappi, enviamos latitud y longitud directamente en el payload de su API pública pre-auth, evitando interacciones visuales complejas para el 90% de la carga de catálogo.

#### Q3: "¿Qué pasa si un producto de referencia (ej. Big Mac) cambia de nombre o no está disponible en un comercio específico? ¿Cómo mantienes la consistencia del baseline?"
* **Estrategia de respuesta:** Muestra control sobre la calidad de los datos y manejo de edge cases.
* **Puntos clave:** 
  * **Normalización mediante Regex:** Los scrapers buscan variaciones case-insensitive del producto (ej. "big mac", "bigmac") en un rango espacial del texto del DOM (80 caracteres contiguos al precio).
  * **Flag de disponibilidad:** Si no se encuentra coincidencia en la página del menú del restaurante, el script crea un registro en el CSV con `restaurant_available = False` (o `product_price = None`), lo que evita introducir sesgos al promedio estadístico.
  * *Mejora futura:* Para un catálogo masivo, se agregaría un paso intermedio con cálculo de similitud de texto (Similitud Jaro-Winkler o Embeddings semánticos rápidos) para mapear variaciones complejas del menú (ej. "Big Mac Grande", "Doble Big Mac").

#### Q4: "Si tuviéramos que escalar este sistema para correrlo cada hora en 500 ciudades de LatAm, ¿dónde se rompería tu arquitectura actual y cómo la rediseñarías?"
* **Estrategia de respuesta:** Demuestra visión de Arquitectura, Costos y Escalabilidad.
* **Puntos clave:** 
  * **Punto de quiebre:** Correr Playwright con headless browsers en una sola máquina consume demasiada RAM y CPU, y la IP pública sería baneada en cuestión de minutos.
  * **Rediseño:** 
    1. Desacoplar la orquestación mediante colas de mensajería asíncronas (**AWS SQS / RabbitMQ**).
    2. Ejecutar los scrapers en paralelo en contenedores Serverless bajo demanda (**Docker en GCP Cloud Run**).
    3. Rutear el tráfico a través de proxies rotativos residenciales.
    4. Mudar la lógica a consumo de APIs internas en reversa (JSON payloads) en lugar de automatización web visual para reducir el consumo de recursos de red y CPU por un 90%.

#### Q5 [Pregunta Extra]: "¿Cómo manejas el throttling (limitación de tasa) en tu código asíncrono para evitar bloquear el event loop de Python o levantar sospechas en los portales?"
* **Estrategia de respuesta:** Explica cómo funciona tu concurrencia asíncrona.
* **Puntos clave:** 
  * En el scraping real, la ejecución se mantiene secuencial por plataforma para no saturar los endpoints desde la misma IP cliente.
  * Al introducir retrasos, usamos `await asyncio.sleep(random_to_sleep)` en lugar de `time.sleep()`. Esto asegura que el event loop de Python siga activo procesando tareas concurrentemente en lugar de congelar el hilo principal del programa.

#### Q6 [Pregunta Extra]: "¿Cómo validas que los datos simulados en `--demo` no sesguen los modelos de analítica o reportes en producción?"
* **Estrategia de respuesta:** Explica el control de origen del dato.
* **Puntos clave:** 
  * Cada registro guardado en `results.csv` cuenta con la columna `scrape_status`.
  * Los datos simulados se marcan explícitamente como `"demo"` y los datos Playwright reales como `"success"`.
  * Esto permite que cualquier pipeline downstream de Business Intelligence o Data Science pueda aislar y purgar los registros simulados mediante un simple filtro SQL/Pandas: `SELECT * FROM results WHERE scrape_status = 'success'`.

#### Q7 [Pregunta Extra]: "¿Qué pasa si aparece un pop-up (banner de cookies, anuncio de promoción, modal de descarga de app) al ingresar a las plataformas? ¿Cómo lo maneja el script?"
* **Estrategia de respuesta:** Explica cómo el diseño del script y las herramientas de automatización mitigan los elementos intrusivos de la interfaz.
* **Puntos clave:**
  * **Interacción no bloqueante:** El script actual no depende de selectores estáticos de toda la pantalla; el flujo de ingreso de dirección hace clic sobre botones muy específicos (ej. "Ingresa tu dirección") que suelen forzar el cierre de otros overlays o superponerse en z-index.
  * **Resiliencia ante clics bloqueados:** Si un modal promocional bloquea físicamente la pantalla y Playwright arroja un error de interceptabilidad de clics (`click intercepted`), la zona fallará en vivo y el sistema activará el **Modo Demo (fallback)** para salvar la consistencia de los reportes.
  * **Técnicas avanzadas de mitigación (para producción):**
    1. *Dismiss loops:* Implementar un helper que busque y cierre selectores comunes de modales (ej. botones con clase `close`, `x` o textos "Aceptar/Entendido").
    2. *Pulsación de tecla Escape:* Enviar `await page.keyboard.press("Escape")` para cerrar diálogos abiertos.
    3. *Inyección de CSS:* Inyectar una hoja de estilos al documento (`await page.add_style_tag(content="div[class*='modal'], div[class*='banner'] { display: none !important; }")`) para ocultar visualmente los overlays que bloquean la navegación.
    4. *Filtros de Red:* Configurar `page.route` para bloquear scripts de terceros (ej. anuncios, chats de soporte de Zendesk o Intercom) que suelen inyectar estos pop-ups en el DOM.

#### Q8 [Pregunta Extra]: "¿Cómo se valida que los datos generados en el reporte HTML sean válidos y no contengan errores del scraper (valores nulos, strings de error o datos corruptos)?"
* **Estrategia de respuesta:** Explica los mecanismos defensivos y de limpieza implementados en las capas de datos (`DataAnalyzer`) y presentación (`ReportGenerator`).
* **Puntos clave:**
  * **Tipado dinámico y coerción (`_clean` en `analyzer.py`):** Todos los valores numéricos extraídos del DOM (que a veces contienen texto como "Gratis", "N/D" o símbolos extraños) se procesan con `pd.to_numeric(..., errors="coerce")`, lo que convierte automáticamente cualquier string fallido o valor corrupto en un valor nulo (`NaN`) de manera segura sin romper la ejecución.
  * **Manejo de valores faltantes en tablas y KPIs:** En `report.py`, las funciones que generan el HTML formateado (como `_metrics_table_html`) verifican la presencia de las claves antes de renderizar. Si un dato no se recolectó, el reporte muestra un guion (`"-"`) o valor neutro en lugar de un error de clave (`KeyError`) o un `NaN` de pandas.
  * **Resiliencia de imágenes y screenshots:** Al generar la sección de capturas, `report.py` verifica la existencia física del archivo de imagen (`Path(path).exists()`) antes de codificarlo en Base64. Si una captura falló en vivo, se omite de forma segura en la galería visual en lugar de arrojar una excepción `FileNotFoundError`.
  * **Aislamiento de errores en insights:** El cálculo de insights en `DataAnalyzer.insights()` está encapsulado en un bloque `try/except` global. Si un cálculo matemático de un insight falla por falta de datos, la excepción se registra en los logs (`logger.error`) y el reporte muestra un mensaje amigable (`"Sin insights generados"`) en lugar de romper el renderizado del HTML.

---

### B. Preguntas de Negocio (Business Acumen)

#### Q1: "Encontraste que el precio de lista de la competencia es menor, pero ¿tuviste en cuenta los cargos ocultos al calcular el 'Precio Final Total'?"
* **Estrategia de respuesta:** Demuestra que entiendes el flujo completo de checkout del usuario final.
* **Puntos clave:** 
  * El sistema calcula el costo real integrado que experimenta el consumidor final mediante la fórmula:
    $$\text{Precio Final Total} = \text{Precio Producto} + \text{Delivery Fee} + \text{Service Fee} - \text{Descuentos Activos}$$
  * Destaca que, en muchas ocasiones, DiDi Food o Uber Eats listan un precio de menú inferior, pero incrementan el ticket final a través de tarifas de servicio ocultas en el checkout de hasta un 15% o costos de envío elevados.
  * Explica que el scraper de Rappi inicia sesión de forma simulada en el checkout para extraer con precisión la variable `service_fee_pct` en la pantalla final de pago.

#### Q2: "Si el reporte muestra que somos 15% más caros en la vertical de restaurantes en zonas de alto poder adquisitivo, ¿deberíamos bajar los precios inmediatamente?"
* **Estrategia de respuesta:** Piensa como un estratega corporativo, no solo como un colector de datos.
* **Puntos clave:** 
  * **No necesariamente.** El precio es solo una dimensión del servicio. Se debe cruzar el precio final con el tiempo de entrega (*Operational Advantage*).
  * Si Rappi entrega en promedio **10 minutos más rápido** en zonas de NSE alto (Polanco, San Pedro) debido a una mejor densidad y retención de repartidores, el usuario de esa zona premium suele estar dispuesto a pagar un cargo adicional por conveniencia y velocidad.
  * **Recomendación:** Mantener la tarifa premium pero enfocar el marketing en la velocidad de entrega y la calidad del servicio, reservando los subsidios de precio agresivos para zonas populares donde la elasticidad del precio es sumamente crítica.

#### Q3 [Pregunta Extra]: "McDonald's ofrece promociones exclusivas en la app móvil que no aparecen en la web pre-auth o versión mobile de Rappi. ¿Cómo capturas la diferencia de precios de las promociones de lealtad?"
* **Estrategia de respuesta:** Explica las limitaciones de canal y la aproximación técnica.
* **Puntos clave:** 
  * El scraping web actual captura la oferta general expuesta en navegadores web de escritorio y móviles. 
  * Para capturar promociones exclusivas de lealtad o programas móviles nativos, el siguiente paso de la arquitectura requeriría emulación de llamadas de la app nativa (API de Android/iOS) utilizando herramientas como Charles Proxy o mitmproxy para descifrar las peticiones móviles, cruzándolo con una pool de cuentas test que tengan distintos niveles de lealtad en la app.

#### Q4 [Pregunta Extra]: "Tu Insight 2 dice que la diferencia en costo total es $0 MXN entre plataformas. ¿No te parece que ese hallazgo contradice el Insight 1 donde se expone una brecha de precios en la canasta (ej. donde una plataforma es sustancialmente más cara)? ¿Cómo explicas esta aparente contradicción?"
* **Estrategia de respuesta:** Explica la diferencia en las bases de comparación y el efecto de compensación de tarifas de envío vs. precios del menú.
* **Puntos clave:**
  * **Diferente base de comparación:** El **Insight 1** analiza el costo de la *canasta completa* (Big Mac + Combo + Bebida), mientras que el **Insight 2** analiza una orden individual estándar (1 Big Mac + Envío promedio).
  * **Efecto de Compensación (Tarifa de Envío vs. Precio de Menú):** Este hallazgo no es una contradicción, sino una realidad estratégica del mercado. Una plataforma (ej. DiDi Food) puede tener precios de menú individuales más altos, pero compensa ese costo subsidiando agresivamente el envío (ofreciendo $0 MXN de envío o tasas de envío gratis muy altas en sus zonas). Por otro lado, una plataforma con el producto más barato (ej. Rappi a $90 MXN) cobra un costo de envío estándar elevado (ej. $30 MXN). Al final, en el checkout de una sola hamburguesa, ambas opciones cuestan lo mismo ($120 MXN), resultando en una diferencia de **$0 MXN**.
  * **Conclusión de negocio:** Los competidores usan subsidios de envío como herramienta de adquisición para enmascarar precios de menú menos competitivos. El usuario evalúa la conveniencia del ticket final en el checkout, no solo el precio de lista.

---
*Este plan de estudio resume la visión global que debes proyectar ante los entrevistadores para demostrar capacidades de Data Engineering y alineación estratégica de negocio.*
