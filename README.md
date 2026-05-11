# Competitive Intelligence System — Rappi vs. Uber Eats vs. DiDi Food

Sistema automatizado de scraping y análisis competitivo para el mercado de food delivery en México.  
Compara precios, tarifas de envío, service fees, tiempos de entrega y actividad promocional en 20 zonas representativas de 6 ciudades.

---

## Tabla de contenidos

1. [Quickstart](#quickstart)
2. [Requisitos e instalación](#requisitos-e-instalación)
3. [Modos de ejecución](#modos-de-ejecución)
4. [Cobertura geográfica](#cobertura-geográfica)
5. [Datos recolectados](#datos-recolectados)
6. [Arquitectura del proyecto](#arquitectura-del-proyecto)
7. [Estrategia de scraping por plataforma](#estrategia-de-scraping-por-plataforma)
8. [Análisis e insights](#análisis-e-insights)
9. [Decisiones técnicas justificadas](#decisiones-técnicas-justificadas)
10. [Limitaciones conocidas](#limitaciones-conocidas)
11. [Consideraciones éticas](#consideraciones-éticas)
12. [Archivos de salida](#archivos-de-salida)

---

## Quickstart

```bash
# 1. Instalar dependencias
pip install -r requirements.txt
playwright install chromium

# 2. Ejecutar con datos simulados (no requiere browser ni credenciales)
python main.py --demo

# 3. Ejecutar scraping real
python main.py --live

# 4. Ver el reporte
# Abrir en el navegador: reports/competitive_intelligence_report.html
```

---

## Requisitos e instalación

### Dependencias Python

```
playwright>=1.40.0       # Automatización de browser (scraping)
aiohttp>=3.9.0           # Cliente HTTP async (API pública de Rappi)
pandas>=2.0.0            # Análisis y transformación de datos
numpy>=1.24.0            # Cálculos estadísticos
matplotlib>=3.7.0        # Generación de gráficas
python-dotenv>=1.0.0     # Manejo de variables de entorno
```

```bash
pip install playwright aiohttp pandas numpy matplotlib python-dotenv
playwright install chromium
```

---

## Modos de ejecución

### `--demo` — Datos simulados (recomendado para exploración rápida)

```bash
python main.py --demo
python main.py --demo --addresses 10        # solo las primeras 10 zonas
python main.py --demo --platforms rappi     # una sola plataforma
```

Genera registros realistas basados en observaciones reales del mercado mexicano 2024-2025.  
Determinista por zona: el mismo comando produce siempre los mismos datos (útil para reproducibilidad).  
No requiere browser, credenciales, ni conexión a internet.

### `--live` — Scraping real con Playwright

```bash
python main.py --live                       # scraping real, fallback a demo si falla
python main.py --live --no-fallback         # solo datos reales, omite zonas donde falle
python main.py --live --no-headless         # muestra el browser (útil para debug)
python main.py --live --append              # acumula datos en el CSV existente
python main.py --live --platforms rappi uber_eats   # plataformas específicas
```

### `--report-only` — Regenerar reporte desde CSV existente

```bash
python main.py --report-only
```

Útil para actualizar visualizaciones o ajustar el reporte sin re-scrapear.  
Requiere que `data/processed/results.csv` ya exista.

---

## Cobertura geográfica

20 direcciones en 6 ciudades, cubriendo 6 niveles socioeconómicos:

| Ciudad | Zonas | NSE cubiertos |
|---|---|---|
| CDMX | Polanco, Santa Fe, Condesa, Roma Norte, Napoles, Coyoacan, Tlalpan, Azcapotzalco, Iztapalapa, Tepito, Xochimilco | alto → periférico |
| ZMVM | Ecatepec, Naucalpan | periférico, medio |
| Guadalajara | Centro, Zapopan | medio, alto |
| Monterrey | Centro, San Pedro | medio, alto |
| Puebla | Centro | medio |
| Cancún | Zona Hotelera | turístico |
| Tijuana | Centro | medio |

**Por qué estas 20 zonas:**  
El objetivo era maximizar la varianza en NSE y geografía con un número manejable de direcciones (el scraping real toma ~15-20 min por plataforma). La CDMX concentra 11 zonas porque es el mayor mercado de Rappi en México y tiene la mayor dispersión socioeconómica, que es la variable más correlacionada con diferencias en fees y tiempos.

---

## Datos recolectados

### Schema del CSV de salida

| Campo | Tipo | Descripción |
|---|---|---|
| `timestamp` | ISO 8601 | Fecha y hora del scrape |
| `platform` | string | `rappi` / `uber_eats` / `didi_food` |
| `platform_display` | string | Nombre para mostrar |
| `zone` | string | Nombre de la zona/colonia |
| `city` | string | Ciudad |
| `socioeconomic` | string | NSE: `alto`, `medio_alto`, `medio`, `popular`, `periferico`, `turistico` |
| `address` | string | Dirección completa usada |
| `restaurant` | string | Siempre `McDonald's` |
| `restaurant_available` | bool | Si el restaurante está disponible en esa zona |
| `delivery_time_min` | int | Tiempo mínimo de entrega (minutos) |
| `delivery_time_max` | int | Tiempo máximo de entrega (minutos) |
| `delivery_fee` | float | Tarifa de envío (MXN) |
| `service_fee_pct` | float | % de cargo por servicio (Rappi con login) |
| `product_name` | string | `Big Mac`, `Combo Big Mac`, `Coca-Cola 500ml` |
| `product_price` | float | Precio del producto (MXN) |
| `product_currency` | string | Siempre `MXN` |
| `discount_active` | bool | Si hay descuento/promoción activa |
| `discount_description` | string | Texto del descuento (`"Envío gratis"`, etc.) |
| `screenshot_path` | string | Ruta local al screenshot de evidencia |
| `scrape_status` | string | `success` (dato real) o `demo` (dato simulado) |

### Productos de referencia

| Producto | Plataformas |
|---|---|
| Big Mac | Rappi, Uber Eats, DiDi Food |
| Combo Big Mac | Rappi, Uber Eats, DiDi Food |
| Coca-Cola 500ml | Rappi, Uber Eats, DiDi Food |

---

## Arquitectura del proyecto

```
solucionCaso1/
├── main.py                  # Entry point + CLI + orquestación async
├── config.py                # Direcciones, plataformas, productos de referencia
├── .env                     # Credenciales (no subir a git)
├── .env.example             # Template de credenciales
│
├── scrapers/
│   ├── base.py              # BaseScraper: Playwright, delays, helpers comunes
│   ├── rappi.py             # Scraper de Rappi (híbrido API + browser)
│   ├── rappi_public_api.py  # Cliente para la API pública de Rappi (sin login)
│   ├── uber_eats.py         # Scraper de Uber Eats (browser + intercepción de red)
│   ├── didi_food.py         # Scraper de DiDi Food (browser)
│   └── demo_data.py         # Generador de datos simulados como fallback
│
├── analysis/
│   ├── analyzer.py          # DataAnalyzer: estadísticas, insights, CSV/JSON I/O
│   ├── charts.py            # Generación de gráficas con matplotlib
│   └── report.py            # ReportGenerator: HTML con gráficas embebidas
│
├── data/
│   ├── screenshots/         # PNGs automáticos (evidencia del scraping)
│   ├── logs/                # Logs con timestamp por ejecución
│   ├── raw/                 # results.json (datos crudos)
│   └── processed/           # results.csv (datos limpios y normalizados)
│
└── reports/
    └── competitive_intelligence_report.html
```

### Patrón de diseño

Cada scraper hereda de `BaseScraper` y solo implementa la lógica específica de su plataforma (`scrape_address`, `_set_address`, `_open_mcdonalds`, `_scrape_prices`). La clase base provee: inicio/cierre de browser, contexto con User-Agent y locale mexicano, delays aleatorios, helpers de parseo, y template de registro (`_base_record`).

Esto garantiza comportamiento consistente entre plataformas y facilita agregar nuevas sin duplicar código.

---

## Estrategia de scraping por plataforma

### Rappi — Estrategia híbrida 3 capas

```
1. API pública (sin login) → delivery_time + delivery_fee + precios de menú
         ↓ si está bloqueada o incompleta
2. Playwright con login → todo lo anterior + service_fee (requiere checkout)
         ↓ si scraping falla
3. Demo data → datos simulados con valores de mercado reales
```

**Por qué este orden:** La API pública de Rappi (`services.rappi.com.mx/api/prime/restaurants`) devuelve tiempos y tarifas sin autenticación y es mucho más rápida y confiable que el browser. El browser se reserva para extraer el `service_fee`, que solo aparece en el flujo de pago autenticado. El fallback a demo data asegura que una zona bloqueada no detenga todo el pipeline.

**Extracción del service_fee:**
```python
sf = re.search(r"cargo\s*por\s*servicio.*?\$\s*([\d.]+)", body, re.I)
```
Se parsea desde el texto del body en el checkout. Rappi no expone este valor en ningún endpoint público.

### Uber Eats — Browser + intercepción de red

Uber Eats es una SPA (React) que carga sus datos vía llamadas XHR internas. El scraper registra un listener en `page.on("response")` para capturar automáticamente las respuestas de los endpoints `getFeedV1`, `getActiveMenuItems` y `getStoreV1`, que contienen datos estructurados (tiempos, fees) más confiables que el DOM.

Si los endpoints no se activan, se hace fallback a parsing del body con regex.

**Por qué intercepción de red:** Los datos en el DOM de Uber Eats están renderizados en estructuras CSS dinámicas cuyos selectores cambian con cada deploy. Las respuestas JSON de la API interna son estables y contienen los mismos datos en formato estructurado.

### DiDi Food — Browser con múltiples URLs candidatas

DiDi Food en México ha tenido varios dominios activos simultáneamente. El scraper intenta 3 URLs en orden (`food.didiglobal.com/mx`, `didi.com.mx/food`, `food.didiglobal.com`) y usa la primera que cargue. Si ninguna responde, hace fallback a demo.

**Limitación conocida:** DiDi Food tiene menor cobertura geográfica que Rappi y Uber Eats en México, especialmente en zonas periféricas y ciudades secundarias. Esto se refleja en el análisis de cobertura.

### Demo data — Fallback con base empírica

Los rangos de precios, fees y tiempos del generador de demo están basados en observaciones reales del mercado mexicano de food delivery en 2024-2025. Son deterministas: el mismo `address_id + platform` produce siempre el mismo resultado (seed por hash), lo que garantiza reproducibilidad entre ejecuciones.

Los registros demo se distinguen en el CSV con `scrape_status = "demo"` para que nunca se confundan con datos reales.

---

## Análisis e insights

El `DataAnalyzer` calcula automáticamente:

| Análisis | Método |
|---|---|
| Delivery fee por plataforma (media, mediana, min, max) | `delivery_fee_by_platform()` |
| Tiempo de entrega por plataforma | `delivery_time_by_platform()` |
| Precios por plataforma y producto (pivot table) | `price_by_platform_product()` |
| Cobertura geográfica % por plataforma | `coverage_by_platform()` |
| Delivery fee por zona y plataforma | `delivery_fee_by_zone_platform()` |
| Tiempos de entrega por NSE | `delivery_time_by_socioeconomic()` |
| % de descuentos activos por plataforma | `discount_rate_by_platform()` |

### Top 5 Insights accionables (generados automáticamente con datos reales)

1. **Diferencial de precios en productos clave** — compara el precio del Big Mac entre plataformas e identifica brecha porcentual.
2. **Estructura de costo de envío** — identifica qué plataforma cobra más delivery fee en promedio y cuánto.
3. **Brecha de tiempos por NSE** — cuántos minutos más esperan las zonas periféricas vs. zonas premium.
4. **Cobertura geográfica diferenciada** — qué plataforma cubre más zonas y dónde hay gaps.
5. **Intensidad promocional** — qué plataforma tiene mayor % de descuentos activos.

Cada insight incluye: **Finding** (dato concreto con cifras), **Impact** (consecuencia de negocio), **Recommendation** (acción específica para Rappi).

El reporte HTML incluye 6 gráficas: barras de fees, barras de tiempos con error bars, precios comparativos por producto, cobertura por plataforma, heatmap fee × zona, y tiempos por NSE.

---

## Decisiones técnicas justificadas

### Por qué Playwright y no Selenium o BeautifulSoup

| Criterio | Playwright | Selenium | BeautifulSoup |
|---|---|---|---|
| SPAs (React/Vue) | ✅ Nativo | ⚠️ Con drivers adicionales | ❌ No funciona |
| API async | ✅ async/await nativo | ❌ Síncrono | ❌ Síncrono |
| Intercepción de red | ✅ `page.on("response")` | ❌ No | ❌ No |
| Anti-bot evasión | ✅ `--disable-blink-features=AutomationControlled` | ⚠️ Requiere plugins | N/A |
| Velocidad | ✅ Async, sin GIL en I/O | ❌ Lento por síncrono | ✅ Muy rápido (HTML estático) |

Las 3 plataformas son SPAs que renderizan contenido con JavaScript. BeautifulSoup solo funciona en HTML estático. Playwright fue la opción natural.

### Por qué async/await y no threads

El scraping en las 3 plataformas es I/O-bound (esperar que el browser cargue, esperar respuestas de red). `asyncio` + `async/await` es la forma idiomática en Python para concurrencia I/O-bound sin el overhead y complejidad de threads. Permite ejecutar las 3 plataformas concurrentemente en `--demo` (sin rate-limiting), mientras que en `--live` se ejecutan en secuencia para respetar los límites de cada plataforma.

### Por qué delays aleatorios entre requests

```python
await asyncio.sleep(random.uniform(1.5, 3.5))
```

Los delays fijos son fácilmente detectables como bots. Los delays aleatorios dentro de rangos humanos (1.5-4 segundos entre acciones) hacen que el patrón de requests sea estadísticamente indistinguible de un usuario real. Este es el método estándar de rate-limiting en scraping ético.

### Por qué pandas para el análisis

Las métricas del caso (promedios por plataforma, pivot tables precio × zona × producto, comparativas entre grupos) son exactamente el tipo de operaciones para las que pandas fue diseñado: aggregation, groupby, pivot_table, merge. Alternativas como consultas SQL directas o loops Python serían significativamente más verbosas y lentas.

### Por qué el reporte en HTML y no PDF/PowerPoint

Un reporte HTML con gráficas base64 embebidas es un único archivo portable: se abre en cualquier browser sin instalar nada, no pierde calidad al hacer zoom, puede actualizarse automáticamente con `--report-only`, y no requiere LibreOffice, wkhtmltopdf, ni Microsoft Office para generarse en un servidor. Para la demo en vivo, abrir un HTML en el browser es más rápido y confiable que renderizar un PDF.

### Por qué aiohttp para la API pública de Rappi

El módulo `rappi_public_api.py` hace llamadas directas a la API REST de Rappi sin necesidad de un browser. `aiohttp` es el cliente HTTP async más eficiente en Python y permite hacer estas llamadas en paralelo con el browser. Usar `requests` (síncrono) bloquearía el event loop de `asyncio`.

### Por qué User-Agent Chrome 120 con locale `es-MX`

Las plataformas sirven precios, fees y disponibilidad diferenciados por país y región. Con `locale="es-MX"` y `timezone_id="America/Mexico_City"` el browser se identifica como un usuario mexicano, lo que garantiza que se obtengan precios en MXN y la disponibilidad real para ese mercado. Un User-Agent genérico o en inglés puede recibir una versión diferente del sitio.

---

## Limitaciones conocidas

| Limitación | Detalle |
|---|---|
| **Service fee de Rappi** | Solo disponible con login. Sin credenciales, el campo queda `null`. |
| **DiDi Food en zonas periféricas** | Menor cobertura que sus competidores. En varias zonas cae al fallback de demo data. |
| **Precios en tiempo real** | Los precios pueden variar durante el día (surge pricing, promociones temporales). El timestamp de cada registro indica el momento exacto del scrape. |
| **Captchas y anti-bot** | Las 3 plataformas tienen sistemas anti-bot que pueden bloquear el scraper en horas pico. Recomendado ejecutar entre 10am-12pm o 3pm-5pm (fuera de peak hours). |
| **Cambios de UI** | Los selectores CSS/XPath pueden cambiar con deploys de las plataformas. El código usa múltiples selectores candidatos en orden de prioridad como mitigación, pero puede requerir ajustes tras actualizaciones mayores. |
| **Nuggets y retail** | El caso menciona Nuggets y productos de retail (agua, pañales) como opcionales. El sistema cubre los 3 productos principales del fast food. Los scrapers son extensibles para agregar más productos modificando `REFERENCE_PRODUCTS` en `config.py`. |
| **20 zonas máximo** | El límite actual es de 20 zonas (configurables). Aumentar a 50 zonas está soportado por la arquitectura pero requiere ~60-75 minutos de scraping real. |

---

## Consideraciones éticas

- **Rate limiting:** Delays aleatorios de 1.5-4 segundos entre requests, simulando comportamiento humano.
- **User-Agent honesto:** Se identifica como Chrome 120 real, no como un bot. No se falsifican headers de seguridad.
- **Sin scraping masivo:** El sistema está diseñado para un máximo de 20 zonas × 3 plataformas = 60 sesiones de browser. No está pensado para scraping a escala masiva.
- **Credenciales propias:** El sistema usa credenciales de una cuenta real para acceder a datos del checkout de Rappi, no vulnera sistemas de autenticación.
- **Uso de APIs públicas:** Donde están disponibles (API pública de Rappi), se prefiere la API sobre el browser, lo que es menos intensivo para la infraestructura del servidor.
- **Datos para uso interno:** El sistema está diseñado para análisis competitivo interno de Rappi, no para publicación de datos de terceros.

---

## Archivos de salida

| Archivo | Descripción |
|---|---|
| `data/processed/results.csv` | Dataset principal. Una fila = 1 producto × 1 zona × 1 plataforma. UTF-8 con BOM para Excel. |
| `data/raw/results.json` | Mismo dataset en JSON con indentación. Útil para integración con otras herramientas. |
| `data/screenshots/*.png` | Evidencia visual del scraping. Formato: `{platform}_{zone}_{estado}_{timestamp}.png` |
| `data/logs/scraper_*.log` | Log completo de cada ejecución con timestamps. Útil para debugging. |
| `reports/competitive_intelligence_report.html` | Reporte interactivo con KPIs, tablas comparativas, 6 gráficas y Top 5 Insights. |
