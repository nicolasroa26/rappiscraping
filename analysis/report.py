import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict

import pandas as pd

from .analyzer import DataAnalyzer
from .charts import (
    chart_delivery_fee,
    chart_delivery_time,
    chart_product_prices,
    chart_fee_by_zone,
    chart_time_by_socioeconomic,
    chart_coverage,
)

logger = logging.getLogger(__name__)

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1.0"/>
  <title>Competitive Intelligence Report – Rappi Mexico</title>
  <style>
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{font-family:'Segoe UI',Arial,sans-serif;background:#f5f6fa;color:#222}}
    header{{background:linear-gradient(135deg,#FF441F,#ff7e5f);color:#fff;padding:32px 48px}}
    header h1{{font-size:1.9rem;margin-bottom:6px}}
    header p{{opacity:.85;font-size:.95rem}}
    .container{{max-width:1100px;margin:32px auto;padding:0 24px}}
    section{{background:#fff;border-radius:10px;padding:28px 32px;margin-bottom:28px;
              box-shadow:0 2px 8px rgba(0,0,0,.07)}}
    h2{{font-size:1.25rem;color:#FF441F;margin-bottom:16px;border-bottom:2px solid #f0f0f0;
        padding-bottom:8px}}
    h3{{font-size:1.05rem;color:#333;margin:16px 0 8px}}
    .kpi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:16px;margin-bottom:4px}}
    .kpi{{background:#fafafa;border:1px solid #eee;border-radius:8px;padding:18px 20px;text-align:center}}
    .kpi .val{{font-size:1.8rem;font-weight:700;color:#FF441F}}
    .kpi .lbl{{font-size:.82rem;color:#666;margin-top:4px}}
    table{{width:100%;border-collapse:collapse;font-size:.9rem;margin-top:8px}}
    th{{background:#FF441F;color:#fff;padding:10px 14px;text-align:left;font-weight:600}}
    td{{padding:9px 14px;border-bottom:1px solid #f0f0f0}}
    tr:hover td{{background:#fff8f7}}
    .chart-grid{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}
    .chart-grid.single{{grid-template-columns:1fr}}
    .chart-box{{background:#fafafa;border:1px solid #eee;border-radius:8px;padding:16px;text-align:center}}
    .chart-box img{{width:100%;height:auto;border-radius:4px}}
    .chart-box p{{font-size:.8rem;color:#888;margin-top:6px}}
    .insight-card{{border:1px solid #f0e0dc;border-top:4px solid #FF441F;padding:20px 24px;
                   margin-bottom:20px;background:#fff;border-radius:8px;
                   box-shadow:0 2px 6px rgba(255,68,31,.06)}}
    .insight-header{{display:flex;align-items:center;gap:12px;margin-bottom:14px;
                     flex-wrap:wrap}}
    .insight-num{{font-size:.72rem;font-weight:700;color:#fff;background:#FF441F;
                  border-radius:50%;width:24px;height:24px;display:flex;align-items:center;
                  justify-content:center;flex-shrink:0}}
    .insight-category{{font-size:.72rem;font-weight:600;color:#FF441F;background:#fff0ed;
                       padding:3px 10px;border-radius:12px;text-transform:uppercase;
                       letter-spacing:.06em}}
    .insight-priority-alta{{font-size:.72rem;font-weight:600;color:#fff;background:#e53935;
                             padding:3px 10px;border-radius:12px}}
    .insight-priority-media{{font-size:.72rem;font-weight:600;color:#fff;background:#fb8c00;
                              padding:3px 10px;border-radius:12px}}
    .insight-title{{font-size:1.05rem;font-weight:700;color:#1a1a1a;flex:1}}
    .insight-metric-box{{display:flex;align-items:center;gap:16px;background:#fff8f7;
                         border:1px solid #f0e0dc;border-radius:8px;padding:12px 16px;
                         margin-bottom:14px}}
    .insight-metric-val{{font-size:1.9rem;font-weight:800;color:#FF441F;line-height:1;
                         white-space:nowrap}}
    .insight-metric-lbl{{font-size:.8rem;color:#666;line-height:1.4}}
    .insight-finding{{font-size:.9rem;color:#333;line-height:1.65;margin-bottom:14px}}
    .insight-blocks{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
    .insight-block{{background:#fafafa;border:1px solid #eee;border-radius:6px;padding:12px 14px}}
    .insight-block-label{{font-size:.72rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.06em;margin-bottom:5px}}
    .insight-block-label.impact{{color:#1565c0}}
    .insight-block-label.rec{{color:#2e7d32}}
    .insight-block p{{font-size:.87rem;color:#444;line-height:1.55}}
    .badge{{display:inline-block;padding:3px 10px;border-radius:12px;font-size:.78rem;font-weight:600}}
    .badge-rappi{{background:#FF441F;color:#fff}}
    .badge-uber{{background:#06C167;color:#fff}}
    .badge-didi{{background:#FF6B35;color:#fff}}
    footer{{text-align:center;color:#999;font-size:.82rem;margin:32px 0 48px}}
    .shot-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}}
    .shot-box{{background:#fafafa;border:1px solid #eee;border-radius:8px;padding:12px;text-align:center}}
    .shot-box img{{width:100%;height:180px;object-fit:cover;border-radius:4px;border:1px solid #e0e0e0}}
    .shot-box p{{font-size:.75rem;color:#888;margin-top:6px;word-break:break-all}}
    @media(max-width:700px){{
      .chart-grid{{grid-template-columns:1fr}}
      .insight-blocks{{grid-template-columns:1fr}}
    }}
  </style>
</head>
<body>
<header>
  <h1>Competitive Intelligence Report</h1>
  <p>Sistema de monitoreo competitivo · Rappi Mexico · Generado: {generated_at}</p>
</header>
<div class="container">

  <!-- KPIs -->
  <section>
    <h2>Resumen Ejecutivo</h2>
    <div class="kpi-grid">
      <div class="kpi"><div class="val">{total_records}</div><div class="lbl">Registros recolectados</div></div>
      <div class="kpi"><div class="val">{total_zones}</div><div class="lbl">Zonas analizadas</div></div>
      <div class="kpi"><div class="val">{total_platforms}</div><div class="lbl">Plataformas comparadas</div></div>
      <div class="kpi"><div class="val">{total_cities}</div><div class="lbl">Ciudades cubiertas</div></div>
      <div class="kpi"><div class="val">{scrape_mode}</div><div class="lbl">Modo de recolección</div></div>
    </div>
  </section>

  <!-- Comparative Table -->
  <section>
    <h2>Comparativa de métricas clave por plataforma</h2>
    {metrics_table}
  </section>

  <!-- Charts -->
  <section>
    <h2>Análisis visual comparativo</h2>
    <div class="chart-grid">
      <div class="chart-box">
        <img src="data:image/png;base64,{chart_fee}" alt="Delivery fee"/>
        <p>Fig 1. Costo de envío promedio por plataforma</p>
      </div>
      <div class="chart-box">
        <img src="data:image/png;base64,{chart_time}" alt="Delivery time"/>
        <p>Fig 2. Tiempo de entrega promedio (barras de error = rango)</p>
      </div>
      <div class="chart-box">
        <img src="data:image/png;base64,{chart_prices}" alt="Product prices"/>
        <p>Fig 3. Precios de productos de referencia por plataforma</p>
      </div>
      <div class="chart-box">
        <img src="data:image/png;base64,{chart_coverage}" alt="Coverage"/>
        <p>Fig 4. Cobertura geográfica por plataforma</p>
      </div>
    </div>
    <div class="chart-grid" style="margin-top:24px">
      <div class="chart-box">
        <img src="data:image/png;base64,{chart_fee_zone}" alt="Fee by zone"/>
        <p>Fig 5. Costo de envío por zona (top 10 con mayor variabilidad)</p>
      </div>
      <div class="chart-box">
        <img src="data:image/png;base64,{chart_time_socio}" alt="Time by socioeconomic"/>
        <p>Fig 6. Tiempo de entrega por nivel socioeconómico</p>
      </div>
    </div>
  </section>

  <!-- Screenshots evidence -->
  {screenshots_section}

  <!-- Insights -->
  <section>
    <h2>Top 5 Insights Accionables</h2>
    {insights_html}
  </section>

  <!-- Methodology -->
  <section>
    <h2>Metodología y scope</h2>
    <p style="margin-bottom:12px"><strong>Plataformas:</strong> Rappi, Uber Eats, DiDi Food (México)</p>
    <p style="margin-bottom:12px"><strong>Producto de referencia:</strong> McDonald's – Big Mac, Combo Big Mac, Coca-Cola 500ml</p>
    <p style="margin-bottom:12px"><strong>Cobertura geográfica:</strong> 20 direcciones representativas en CDMX (zonas premium, medio-alto, popular, periférica) + Guadalajara, Monterrey, Puebla, Cancún, Tijuana</p>
    <p style="margin-bottom:12px"><strong>Métricas recolectadas:</strong> delivery fee, tiempo estimado de entrega, precio del producto, disponibilidad del restaurante, descuentos activos</p>
    <p style="margin-bottom:12px"><strong>Herramientas:</strong> Python · Playwright (Chromium) · pandas · matplotlib · HTML report</p>
    <p><strong>Ética:</strong> rate limiting aplicado (1.5–4 s entre requests), User-Agent real de Chrome, sin sobrecargar servidores. Datos de uso público.</p>
  </section>

  <!-- Addresses -->
  <section>
    <h2>Direcciones monitoreadas</h2>
    {addresses_table}
  </section>

</div>
<footer>Rappi Competitive Intelligence System · {generated_at} · Uso interno confidencial</footer>
</body>
</html>
"""


def _metrics_table_html(analyzer: DataAnalyzer) -> str:
    try:
        fee   = analyzer.delivery_fee_by_platform()
        times = analyzer.delivery_time_by_platform()
        prices = analyzer.price_by_platform_product()
        disc  = analyzer.discount_rate_by_platform()

        platforms = list(
            dict.fromkeys(
                [p for p in ["Rappi", "Uber Eats", "DiDi Food"]
                 if p in analyzer.df["platform_display"].unique()]
            )
        )

        rows = ""
        for plat in platforms:
            fee_val   = f"${fee.loc[plat, 'mean']:.0f}" if plat in fee.index else "-"
            time_val  = (f"{times.loc[plat, 'mean']:.0f} min"
                         if plat in times.index else "-")
            bm_val    = (f"${prices.loc[plat, 'Big Mac']:.0f}"
                         if plat in prices.index and "Big Mac" in prices.columns else "-")
            disc_val  = f"{disc.loc[plat]:.0f}%" if plat in disc.index else "-"
            badge_cls = {"Rappi": "badge-rappi", "Uber Eats": "badge-uber",
                         "DiDi Food": "badge-didi"}.get(plat, "")
            rows += (
                f"<tr><td><span class='badge {badge_cls}'>{plat}</span></td>"
                f"<td>{fee_val}</td><td>{time_val}</td><td>{bm_val}</td><td>{disc_val}</td></tr>"
            )

        return f"""
        <table>
          <tr>
            <th>Plataforma</th>
            <th>Delivery Fee promedio</th>
            <th>Tiempo entrega promedio</th>
            <th>Precio Big Mac</th>
            <th>Zonas con descuento</th>
          </tr>
          {rows}
        </table>"""
    except Exception as e:
        logger.error(f"metrics_table_html error: {e}")
        return "<p>No se pudo generar la tabla.</p>"


def _insights_html(insights: List[Dict]) -> str:
    html = ""
    for ins in insights:
        cat      = ins.get("category", "")
        priority = ins.get("priority", "media")
        metric   = ins.get("metric", "")
        mlabel   = ins.get("metric_label", "")
        priority_cls = f"insight-priority-{priority}"
        priority_lbl = "Prioridad Alta" if priority == "alta" else "Prioridad Media"

        metric_block = ""
        if metric:
            metric_block = f"""
          <div class="insight-metric-box">
            <div class="insight-metric-val">{metric}</div>
            <div class="insight-metric-lbl">{mlabel}</div>
          </div>"""

        html += f"""
        <div class="insight-card">
          <div class="insight-header">
            <div class="insight-num">{ins['number']}</div>
            <span class="insight-category">{cat}</span>
            <span class="{priority_cls}">{priority_lbl}</span>
            <div class="insight-title">{ins['title']}</div>
          </div>
          {metric_block}
          <div class="insight-finding">{ins['finding']}</div>
          <div class="insight-blocks">
            <div class="insight-block">
              <div class="insight-block-label impact">Impacto de negocio</div>
              <p>{ins['impact']}</p>
            </div>
            <div class="insight-block">
              <div class="insight-block-label rec">Recomendacion</div>
              <p>{ins['recommendation']}</p>
            </div>
          </div>
        </div>"""
    return html or "<p>Sin insights generados.</p>"


def _screenshots_section_html(df: pd.DataFrame) -> str:
    import base64

    if "screenshot_path" not in df.columns:
        return ""

    paths_seen = set()
    all_paths = []
    if "all_screenshots" in df.columns:
        for val in df["all_screenshots"].dropna().unique():
            for p in str(val).split("|"):
                p = p.strip()
                if p and p not in paths_seen and Path(p).exists():
                    paths_seen.add(p)
                    all_paths.append(p)
    else:
        for p in df["screenshot_path"].dropna().unique():
            p = str(p).strip()
            if p and p not in paths_seen and Path(p).exists():
                paths_seen.add(p)
                all_paths.append(p)

    if not all_paths:
        return ""

    items = ""
    for path in all_paths[:18]:
        try:
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            fname = Path(path).stem
            parts = fname.split("_")
            label = " ".join(parts[-3:]) if len(parts) >= 3 else fname
            items += f"""
            <div class="shot-box">
              <img src="data:image/png;base64,{b64}" alt="{label}"/>
              <p>{label.replace("_", " ")}</p>
            </div>"""
        except Exception:
            pass

    if not items:
        return ""

    return f"""
  <section>
    <h2>Evidencia visual del scraping (capturas automaticas)</h2>
    <p style="margin-bottom:16px;color:#666;font-size:.9rem">
      Capturas tomadas automaticamente durante la ejecucion en vivo.
      Se capturan 3 momentos por zona: pagina de inicio, feed de restaurantes, menu de McDonald's.
    </p>
    <div class="shot-grid">{items}</div>
  </section>"""


def _addresses_table_html(addresses) -> str:
    rows = "".join(
        f"<tr><td>{a['zone']}</td><td>{a['city']}</td>"
        f"<td>{a.get('socioeconomic','')}</td><td style='font-size:.82rem;color:#666'>{a['address']}</td></tr>"
        for a in addresses
    )
    return f"""
    <table>
      <tr><th>Zona</th><th>Ciudad</th><th>Nivel socioeconómico</th><th>Dirección</th></tr>
      {rows}
    </table>"""


class ReportGenerator:
    def __init__(self, analyzer: DataAnalyzer, addresses: list = None):
        self.analyzer = analyzer
        self.addresses = addresses or []

    def generate(self, output_path: str = "reports/competitive_intelligence_report.html") -> str:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df = self.analyzer.df

        logger.info("Generating charts…")
        c_fee   = chart_delivery_fee(df) if not df.empty else ""
        c_time  = chart_delivery_time(df) if not df.empty else ""
        c_price = chart_product_prices(df) if not df.empty else ""
        c_cov   = chart_coverage(df) if not df.empty else ""
        c_fzone = chart_fee_by_zone(df) if not df.empty else ""
        c_tsoc  = chart_time_by_socioeconomic(df) if not df.empty else ""

        scrape_mode = "Demo (simulado)" if "demo" in df.get("scrape_status", pd.Series([])).values else "Live"

        html = HTML_TEMPLATE.format(
            generated_at=datetime.now().strftime("%d/%m/%Y %H:%M"),
            total_records=len(df),
            total_zones=df["zone"].nunique() if not df.empty else 0,
            total_platforms=df["platform_display"].nunique() if not df.empty else 0,
            total_cities=df["city"].nunique() if not df.empty else 0,
            scrape_mode=scrape_mode,
            metrics_table=_metrics_table_html(self.analyzer),
            chart_fee=c_fee,
            chart_time=c_time,
            chart_prices=c_price,
            chart_coverage=c_cov,
            chart_fee_zone=c_fzone,
            chart_time_socio=c_tsoc,
            screenshots_section=_screenshots_section_html(df),
            insights_html=_insights_html(self.analyzer.insights()),
            addresses_table=_addresses_table_html(self.addresses),
        )

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)

        logger.info(f"Report saved → {output_path}")
        return output_path
