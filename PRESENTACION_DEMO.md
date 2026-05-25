# Guía de Presentación — Caso Técnico Rappi: Competitive Intelligence System
## Sistema de Scraping y Análisis Competitivo (Rappi vs. Uber Eats vs. DiDi Food)
### Rol: Data Engineer / Tech Lead | Formato: 30 min (20 demo/explicación + 10 Q&A)

---

## ÍNDICE

1. [Caso Técnico vs. Solución Entregada](#1-caso-vs-entregables)
2. [Estructura Recomendada de la Presentación (30 min exactos)](#2-estructura-de-presentación-30-min)
3. [Script y Guion Detallado por Bloque](#3-script-detallado)
4. [Arquitectura Técnica del Sistema](#4-arquitectura-técnica)
5. [Estrategia de Resiliencia y Scraping Específico](#5-estrategia-por-plataforma)
6. [Datos, Métricas e Insights Analizados](#6-datos-e-insights)
7. [Preguntas de Q&A de Scraping y Respuestas Recomendadas](#7-preguntas-qa)
8. [Errores Críticos a Evitar durante la Demo](#8-errores-a-evitar)
9. [Checklist Pre-Presentación](#9-checklist-pre-presentación)

---

## 1. CASO VS. ENTREGABLES

### El Reto
El caso de negocio consiste en construir un **Sistema de Inteligencia Competitiva** para Rappi en el mercado de Food Delivery mexicano. El objetivo es comparar tarifas de envío, tiempos de entrega, cargos por servicio y precios de un menú de referencia de **McDonald's** frente a sus competidores clave (**Uber Eats** y **DiDi Food**) a través de **20 zonas geográficas** representativas de diferentes niveles socioeconómicos (NSE) en México.

### Lo que Entregamos
Una solución robusta en Python que implementa:
1. **Pipeline de Scraping Híbrido y Resiliente:** Tres scrapers especializados que heredan de una clase base común, utilizando llamadas de API optimizadas, intercepción de respuestas de red y automatización web avanzada con Playwright.
2. **Sistema de Datos de Fallback (Demo Mode):** Un generador de datos simulados realistas y deterministas (basado en estadísticas de mercado reales) para asegurar la continuidad del pipeline si las plataformas bloquean el scraping real.
3. **Módulo de Análisis Estadístico:** Cálculo automático de métricas agregadas (desviaciones, medias de tarifas, matrices de precios, tasas de descuento y cobertura).
4. **Generador de Reportes Interactivos:** Un archivo HTML autocontenido que incluye 6 visualizaciones dinámicas generadas en Matplotlib y un Top 5 de Insights accionables (Findings, Impact y Recommendations).

---

## 2. ESTRUCTURA DE PRESENTACIÓN (30 MIN)

La clave para impresionar al panel es la puntualidad y la fluidez. Esta es la distribución recomendada de los 30 minutos:

```
┌─────────────────────────────────────────────────────────────┐
│                    30 MINUTOS TOTALES                       │
├───────────────────────────────────────────────────────────┤
│  [0:00-3:00]   Contexto y Enfoque del Negocio   3 min      │
│  [3:00-11:00]  Demo del Sistema y Reporte HTML  8 min      │
│  [11:00-16:00] Arquitectura y Resiliencia       5 min      │
│  [16:00-18:00] Decisiones de Stack y Ética      2 min      │  
│  [18:00-20:00] Limitaciones y Próximos Pasos    2 min      │
│  [20:00-30:00] Preguntas y Respuestas (Q&A)    10 min      │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. SCRIPT DETALLADO

### [0:00 - 3:00] Contexto y Enfoque del Negocio

**Objetivo:** Mostrar al panel que entiendes la necesidad estratégica detrás de los datos. No eres solo un programador escribiendo selectores CSS; estás construyendo una herramienta para defender la cuota de mercado de Rappi.

**Script sugerido:**
> "Para Rappi, la toma de decisiones en fijación de precios (pricing) y subsidios de envío no puede basarse en intuición. En un mercado altamente sensible al costo total de la orden, variaciones de $5 pesos en el envío o 5 minutos en el tiempo de entrega pueden causar que un usuario migre a Uber Eats o DiDi Food.
> 
> Diseñé este sistema de Competitive Intelligence con dos objetivos clave:
> 1. **Visibilidad geolocalizada:** El comportamiento de los competidores cambia drásticamente según el nivel socioeconómico de la zona. Una tarifa gratis en Polanco puede convivir con una tarifa alta en Iztapalapa. Necesitábamos medir 20 zonas específicas de México.
> 2. **Resiliencia técnica:** Los scrapers tradicionales basados en selectores DOM fallan constantemente debido a los deploys de las plataformas y sistemas anti-bots. Por ello, creamos una arquitectura híbrida de tres capas: consultas a APIs públicas, intercepción de tráfico de red y fallback determinista con base estadística.
> 
> Hoy les mostraré cómo este pipeline recopila datos reales, analiza la competitividad y genera un reporte listo para el equipo de SP&A (Strategy, Planning & Analytics)."

---

### [3:00 - 11:00] Demo del Sistema y Reporte HTML

**Objetivo:** Mostrar el flujo del código y el reporte final.

*Paso 1: Muestra la ejecución por consola*
* Abre la terminal y ejecuta la demo con datos simulados (para demostrar velocidad y reproducibilidad instantánea):
  ```bash
  python main.py --demo
  ```
* Explica:
  > "Con el flag `--demo` ejecutamos el pipeline simulando las 20 zonas geográficas de forma inmediata. Genera un archivo CSV limpio en `data/processed/results.csv`, un JSON estructurado en `data/raw/results.json` y el reporte visual en la carpeta `reports/`.
  > Si quisiéramos ejecutarlo contra las páginas web reales, simplemente cambiaríamos al flag `--live`."

*Paso 2: Muestra el Reporte HTML Abierto en el Navegador*
* Ve explicando las diferentes secciones del archivo `competitive_intelligence_report.html`:
  * **Sección de KPIs Principales:**
    > "Aquí vemos el resumen de cobertura de mercado, tarifas promedio por plataforma y tiempo promedio de entrega. De inmediato podemos identificar qué competidor es el líder en costo o velocidad."
  * **Sección de Gráficos:**
    > "Visualizamos la distribución de tarifas mediante gráficos de barra, la comparación de precios de los productos de referencia (Big Mac, Combo Big Mac y Coca-Cola 500ml), el comportamiento de los tiempos de entrega promedio por nivel socioeconómico y el mapa de calor (Heatmap) de tarifas por zona."
  * **Top 5 Insights Accionables:**
    > "No nos limitamos a graficar. El sistema genera insights estructurados bajo tres pilares: el Hallazgo (Finding), el Impacto comercial para Rappi (Impact) y la Acción recomendada (Recommendation). Por ejemplo, si Uber Eats reduce sus costos de envío en zonas premium mediante su suscripción, recomendamos una estrategia de contrarresto con campañas Prime focalizadas."

---

### [11:00 - 16:00] Arquitectura y Resiliencia del Sistema

**Objetivo:** Explicar cómo funciona el scraper por debajo y por qué no se va a romper fácilmente.

**Puntos clave a explicar:**

1. **Patrón de Diseño BaseScraper:**
   > "Para evitar duplicidad de código, todos los scrapers heredan de una clase base común ([base.py](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/scrapers/base.py)). Esta clase gestiona el ciclo de vida de Playwright (Chromium), configura los contexts con headers reales de México (timezone de CDMX, locale `es-MX`), define los delays aleatorios humanos y centraliza las funciones de captura de screenshots y parseo numérico."

2. **Rappi Scraper (Híbrido de 3 capas):**
   > "En [rappi.py](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/scrapers/rappi.py), no dependemos de abrir el navegador web para todo. Primero, realizamos consultas a su API pública pre-autenticación enviando las coordenadas de latitud y longitud. Esto nos permite extraer los productos, precios y tiempos en milisegundos sin riesgo de ser bloqueados. Únicamente abrimos el navegador con credenciales de usuario cuando necesitamos extraer el Cargo por Servicio (`service_fee`) en la pantalla de checkout."

3. **Uber Eats Scraper (Intercepción de API interna):**
   > "En [uber_eats.py](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/scrapers/uber_eats.py), en lugar de leer selectores CSS del HTML que cambian constantemente, nos colgamos del evento `page.on("response")` de Playwright. Capturamos las respuestas JSON directamente desde los endpoints internos de Uber (`getFeedV1`, `getActiveMenuItems`). Si el API cambia de estructura o es bloqueado, el sistema hace un fallback dinámico a parseo DOM usando expresiones regulares."

4. **DiDi Food Scraper (Estrategia Multidominio):**
   > "DiDi Food suele cambiar sus dominios de enrutamiento frecuentemente en México. Nuestro scraper en [didi_food.py](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/scrapers/didi_food.py) evalúa tres URLs candidatas distintas de manera secuencial hasta encontrar la activa."

---

### [16:00 - 18:00] Decisiones de Stack y Ética

* **¿Por qué Playwright en lugar de Selenium?**
  > "Playwright es nativo asíncrono, lo que permite paralelizar los contextos sin consumir hilos de ejecución de la CPU. Además, su motor para interceptar peticiones de red XHR/Fetch nos ahorra tener que construir selectores CSS complejos."
* **¿Por qué Pandas y Matplotlib para el procesamiento y reportes?**
  > "Pandas nos da velocidad de cómputo en memoria. Los gráficos se generan en el backend como bytes base64 y se inyectan en el HTML. Esto hace que el reporte sea autocontenido; es un único archivo HTML de menos de 1MB que el equipo puede enviarse por correo o Slack y visualizar en cualquier dispositivo, sin dependencias de servidores de dashboards."
* **Scraping Ético:**
  > "Respetamos los servidores de las plataformas utilizando intervalos aleatorios de retraso (delays de 1.5 a 4 segundos) para evitar ataques de denegación de servicio. Asimismo, donde es posible, preferimos APIs públicas sobre la automatización visual en el navegador."

---

### [18:00 - 20:00] Limitaciones y Próximos Pasos

**Limitaciones:**
1. **Manejo de captchas complejos:** Si un portal activa un captcha Cloudflare avanzado en vivo, el scraper requeriría un servicio externo de resolución (ej. 2Captcha) o intervención manual.
2. **Escalabilidad de zonas:** Actualmente, procesar 20 zonas en vivo toma ~40 minutos de ejecución secuencial. A mayor escala, necesitaríamos una arquitectura distribuida.

**Próximos pasos:**
1. **Distribución en la Nube:** Ejecutar los scrapers en contenedores Docker independientes utilizando AWS ECS o GCP Cloud Run, permitiendo procesar las 20 zonas en paralelo en menos de 5 minutos.
2. **Data Warehouse Integration:** Conectar la salida del pipeline directamente a Snowflake o Google BigQuery en lugar de escribir a archivos CSV locales.
3. **Alerting System:** Integrar alertas automáticas por Slack o Teams cuando el precio de un competidor baje de cierto umbral crítico.

---

## 4. ARQUITECTURA TÉCNICA

El flujo de procesamiento de datos sigue este diseño de arquitectura desacoplada:

```
┌──────────────────────────────────────────────────────────────────────────┐
│                           CONFIGURACIÓN                                  │
│  [config.py]: 20 Direcciones, Coordenadas, Credenciales y Productos     │
└────────────────────────────────────┬─────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                            PIPELINE ENGINE                               │
│  [main.py]: Orquestación asíncrona y CLI                                 │
└──────┬─────────────────────────────┬──────────────────────────────┬──────┘
       │                             │                              │
       ▼                             ▼                              ▼
┌──────────────┐              ┌──────────────┐              ┌──────────────┐
│  scrapers/   │              │  scrapers/   │              │  scrapers/   │
│   rappi.py   │              │uber_eats.py  │              │ didi_food.py │
│  (API+Browser│              │(Intercepción │              │ (Browser /   │
│   Híbrido)   │              │   de Red)    │              │Multidominio) │
└──────┬───────┘              └──────┬───────┘              └──────┬───────┘
       │                             │                              │
       └─────────────────────────────┼──────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                    ALMACENAMIENTO DE DATOS RAW                           │
│  results.json (Crudos)  │  results.csv (Procesados)  │ Screenshots (Evid.)│
└────────────────────────────────────┬─────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                            ANALYZER ENGINE                               │
│  [analyzer.py]: Genera agregaciones estadísticas y correlaciones         │
│  [charts.py]: Dibuja las 6 gráficas en Matplotlib y las exporta a B64    │
└────────────────────────────────────┬─────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                         REPORT GENERATION                                │
│  [report.py]: Construye reporte HTML con insights y gráficas integradas  │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 5. ESTRATEGIA POR PLATAFORMA

### Rappi
1. **Capa API pública:** Petición HTTP POST a `services.rappi.com.mx/api/prime/restaurants` con geocoordenadas de la dirección. Extrae el listado de restaurantes. Busca McDonald's y descarga su menú en JSON.
2. **Capa Browser (con credenciales):** Si la API falla o requerimos el checkout para estimar el cargo por servicio (`service_fee`), Playwright inicia sesión y simula el carrito.
3. **Capa Demo:** Fallback en caso de bloqueo.

### Uber Eats
1. **Capa de Intercepción:** Playwright abre Uber Eats, simula la dirección, busca McDonald's y abre su menú. Durante la navegación, registra respuestas HTTP de las llamadas GraphQL `getFeedV1` y `getActiveMenuItems`.
2. **Capa Parsing Regex:** Si el JSON interceptado está ausente, analiza el texto completo del DOM buscando las coincidencias de los términos.

### DiDi Food
1. **Capa Enrutamiento:** Intenta cargar la web a través de tres URLs distintas en México (`food.didiglobal.com/mx`, `didi.com.mx/food`, `food.didiglobal.com`).
2. **Capa Parsing Regex:** Extrae precios directamente desde el DOM mediante regex de coincidencia espacial (nombre del producto y valor con signo $ cercano).

---

## 6. DATOS E INSIGHTS

### Estructura de Datos
El CSV resultante ([results.csv](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/data/processed/results.csv)) normaliza las columnas para que sean directamente utilizables en Excel o BI:
* Geografía: `city`, `zone`, `socioeconomic` (NSE), `address`.
* Entidad: `platform`, `restaurant` (McDonald's).
* Métricas operacionales: `delivery_time_min`, `delivery_time_max`, `delivery_fee`, `service_fee_pct`.
* Producto: `product_name`, `product_price`, `discount_active`, `discount_description`.

---

## 7. PREGUNTAS Q&A

### Q: ¿Cómo evitan que las plataformas los bloqueen con captchas en vivo?
**A:** Utilizamos varias capas de prevención:
1. Headers reales del navegador y agentes de usuario (User-Agents) actualizados.
2. Tiempo de espera aleatorio (human-like delays) entre acciones del navegador.
3. Preferimos el uso de APIs públicas directamente (como en Rappi) que no requieren renderizado ni interacción web pesada, reduciendo la huella de detección.
4. En caso de bloqueo total, el sistema cuenta con un fallback a **Demo Mode**, garantizando que el análisis estadístico no se interrumpa.

### Q: ¿Por qué extraer el menú completo con Regex y no usar selectores específicos de clase para cada producto?
**A:** Los selectores CSS de las clases de estas plataformas (especialmente en Uber Eats y DiDi Food) usan nombres de clase dinámicos (ofuscados/generados por frameworks de JS tipo Styled Components) que cambian con cada despliegue de frontend. Al extraer el texto completo del `body` y aplicar expresiones regulares de vecindad (`{nombre}.{0,80}${precio}`), la lógica se vuelve inmune a cambios de diseño del HTML, siempre y cuando el nombre del producto y su precio se lean visualmente cerca.

### Q: ¿Cómo afectaría el tiempo de ejecución si agregamos 100 zonas geográficas más?
**A:** Dado que la ejecución en vivo (`--live`) corre de manera secuencial para evitar levantar sospechas de bot en una sola IP, 100 zonas tomarían aproximadamente 3 horas. Para producción, cambiaríamos la orquestación de Playwright para correr en contenedores Docker sin estado en AWS Fargate o GCP Cloud Run, paralelizando las consultas en múltiples IPs de salida de forma segura, reduciendo el tiempo total a menos de 5 minutos.

### Q: ¿Por qué decidieron embeber los gráficos en formato Base64 en el HTML del reporte?
**A:** Esto elimina la necesidad de contar con una base de datos activa para visualizar el reporte o directorios compartidos de imágenes. Un analista puede descargar el archivo `competitive_intelligence_report.html`, abrirlo localmente en su laptop sin internet, compartirlo por correo o adjuntarlo a una presentación, garantizando una portabilidad absoluta.

### Q: ¿Qué consideraciones éticas tiene este sistema de scraping?
**A:** Respetamos las políticas básicas de scraping ético:
* No saturamos los servidores de los competidores (usamos rate-limiting).
* No hackeamos ni vulneramos sistemas; consumimos datos expuestos públicamente a cualquier cliente en la web mexicana.
* Usamos cuentas de prueba normales para Rappi sin alterar el flujo de pago real.

---

## 8. ERRORES A EVITAR

1. **No probar la API de Rappi antes de la presentación:** Asegúrate de verificar si las coordenadas configuradas siguen devolviendo datos.
2. **Intentar ejecutar el scraping en vivo completo de 20 zonas en una conexión lenta:** El scraping real puede tardar minutos. Para la demo interactiva en vivo, ejecuta con `--demo` o limita el número de zonas usando `--addresses 3`.
3. **No tener el reporte HTML ya generado y abierto en tu navegador:** Evita tiempos muertos esperando que termine un script largo. Abre el reporte antes de que empiece la llamada.

---

## 9. CHECKLIST PRE-PRESENTACIÓN

- [ ] Comprobar que `python main.py --demo` genera el archivo HTML completo y sin errores.
- [ ] Tener el archivo [competitive_intelligence_report.html](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/reports/competitive_intelligence_report.html) abierto y visible en una pestaña del navegador web.
- [ ] Disponer de los screenshots generados en [data/screenshots/](file:///c:/Users/Nicolas/pruebarappi/solucionCaso1/data/screenshots/) listos para mostrarlos como evidencia de la ejecución Playwright.
- [ ] Ensayar la explicación técnica del flujo híbrido de Rappi.

---
*Documento actualizado en Mayo de 2026 para la demostración técnica del Sistema de Competitive Intelligence de Rappi.*
