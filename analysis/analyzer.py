import json
import logging
from pathlib import Path
from typing import List, Dict

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

PLATFORM_ORDER = ["Rappi", "Uber Eats", "DiDi Food"]
SOCIO_ORDER = ["alto", "medio_alto", "turistico", "medio", "popular", "periferico"]


class DataAnalyzer:
    def __init__(self, records: List[Dict]):
        self.df_raw = pd.DataFrame(records) if records else pd.DataFrame()
        self.df = self._clean(self.df_raw)

    def save_csv(self, path: str = "data/processed/results.csv", append: bool = False):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        if append and Path(path).exists():
            existing = pd.read_csv(path)
            combined = pd.concat([existing, self.df], ignore_index=True).drop_duplicates()
            combined.to_csv(path, index=False, encoding="utf-8-sig")
            logger.info(f"Appended {len(self.df)} rows → {path} (total {len(combined)})")
        else:
            self.df.to_csv(path, index=False, encoding="utf-8-sig")
            logger.info(f"Saved {len(self.df)} rows → {path}")
        return path

    def save_json(self, path: str = "data/raw/results.json", append: bool = False):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        if append and Path(path).exists():
            import json
            with open(path, encoding="utf-8") as f:
                existing = json.load(f)
            combined = existing + self.df.to_dict("records")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(combined, f, ensure_ascii=False, indent=2)
        else:
            self.df.to_json(path, orient="records", force_ascii=False, indent=2)
        return path

    @classmethod
    def from_csv(cls, path: str = "data/processed/results.csv") -> "DataAnalyzer":
        df = pd.read_csv(path)
        return cls(df.to_dict("records"))

    def delivery_fee_by_platform(self) -> pd.DataFrame:
        return (
            self.df.groupby("platform_display")["delivery_fee"]
            .agg(["mean", "median", "min", "max", "count"])
            .reindex([p for p in PLATFORM_ORDER if p in self.df["platform_display"].unique()])
            .round(1)
        )

    def delivery_time_by_platform(self) -> pd.DataFrame:
        self.df["delivery_time_avg"] = (
            self.df["delivery_time_min"].fillna(0) + self.df["delivery_time_max"].fillna(0)
        ) / 2
        return (
            self.df.groupby("platform_display")["delivery_time_avg"]
            .agg(["mean", "median", "min", "max"])
            .reindex([p for p in PLATFORM_ORDER if p in self.df["platform_display"].unique()])
            .round(1)
        )

    def price_by_platform_product(self) -> pd.DataFrame:
        key_products = ["Big Mac", "Combo Big Mac", "Coca-Cola 500ml"]
        subset = self.df[self.df["product_name"].isin(key_products)]
        return (
            subset.pivot_table(
                values="product_price",
                index="platform_display",
                columns="product_name",
                aggfunc="mean",
            )
            .round(1)
        )

    def coverage_by_platform(self) -> pd.DataFrame:
        total = self.df.groupby("platform_display")["zone"].nunique()
        available = (
            self.df[self.df["restaurant_available"] == True]
            .groupby("platform_display")["zone"]
            .nunique()
        )
        cov = pd.DataFrame({"zones_total": total, "zones_available": available}).fillna(0)
        cov["coverage_pct"] = (cov["zones_available"] / cov["zones_total"] * 100).round(1)
        return cov

    def delivery_fee_by_zone_platform(self) -> pd.DataFrame:
        return (
            self.df.groupby(["zone", "platform_display"])["delivery_fee"]
            .mean()
            .unstack("platform_display")
            .round(1)
        )

    def delivery_time_by_socioeconomic(self) -> pd.DataFrame:
        self.df["delivery_time_avg"] = (
            self.df["delivery_time_min"].fillna(0) + self.df["delivery_time_max"].fillna(0)
        ) / 2
        return (
            self.df.groupby(["socioeconomic", "platform_display"])["delivery_time_avg"]
            .mean()
            .unstack("platform_display")
            .round(1)
        )

    def discount_rate_by_platform(self) -> pd.Series:
        return (
            self.df.groupby("platform_display")["discount_active"]
            .mean()
            .mul(100)
            .round(1)
        )

    def insights(self) -> List[Dict]:
        results = []

        try:
            pxp = self.price_by_platform_product()

            if len(pxp) > 1:
                canasta_cols = [c for c in ["Big Mac", "Combo Big Mac", "Coca-Cola 500ml"] if c in pxp.columns]
                if canasta_cols:
                    canasta = pxp[canasta_cols].sum(axis=1).dropna()
                    cheapest_total = canasta.idxmin()
                    most_exp_total = canasta.idxmax()
                    canasta_diff   = round(canasta.max() - canasta.min(), 1)
                    canasta_pct    = round((canasta.max() - canasta.min()) / canasta.min() * 100, 1)

                    bm_line = ""
                    if "Big Mac" in pxp.columns:
                        bm = pxp["Big Mac"].dropna()
                        bm_line = (
                            f" Solo en Big Mac la diferencia es "
                            f"${bm.max() - bm.min():.0f} MXN "
                            f"(${bm.min():.0f} en {bm.idxmin()} vs ${bm.max():.0f} en {bm.idxmax()})."
                        )

                    platform_summary = " · ".join(
                        f"{p}: ${v:.0f}" for p, v in canasta.sort_values().items()
                    )

                    results.append({
                        "number": 1,
                        "category": "Precios",
                        "priority": "alta",
                        "metric": f"+{canasta_pct}%",
                        "metric_label": "más cara la canasta más costosa",
                        "title": "Brecha de precios en la canasta de referencia",
                        "finding": (
                            f"La canasta completa (Big Mac + Combo + Coca-Cola) cuesta "
                            f"${canasta_diff:.0f} MXN más en {most_exp_total} que en {cheapest_total} "
                            f"— una diferencia del {canasta_pct}%.{bm_line} "
                            f"Resumen por plataforma: {platform_summary}."
                        ),
                        "impact": (
                            "Un diferencial de precio del {:.0f}% en productos ancla es suficiente para "
                            "cambiar la decisión de compra del usuario, especialmente en NSE medio y popular "
                            "donde el precio es el factor #1 de selección de plataforma.".format(canasta_pct)
                        ),
                        "recommendation": (
                            f"Priorizar paridad de precio con {cheapest_total} en los productos ancla "
                            f"(Big Mac, Combo) en las zonas de mayor volumen. "
                            f"Si la diferencia viene del restaurante y no de la plataforma, "
                            f"negociar con McDonald's condiciones diferenciadas por canal."
                        ),
                    })

            dxp = self.delivery_fee_by_platform()
            if len(dxp) > 1 and len(pxp) > 1 and "Big Mac" in pxp.columns:
                fee_mean = dxp["mean"]
                bm_mean  = pxp["Big Mac"].dropna()
                common   = fee_mean.index.intersection(bm_mean.index)
                if len(common) > 1:
                    total_cost = (fee_mean[common] + bm_mean[common]).sort_values()
                    cheapest_total = total_cost.idxmin()
                    costliest_total = total_cost.idxmax()
                    total_diff = round(total_cost.max() - total_cost.min(), 1)

                    free_ship = {}
                    for plat in self.df["platform_display"].unique():
                        subset = self.df[self.df["platform_display"] == plat]["delivery_fee"]
                        pct_free = round((subset == 0).mean() * 100, 0)
                        free_ship[plat] = int(pct_free)

                    free_ship_line = " · ".join(
                        f"{p}: {v}% de zonas con envío gratis" for p, v in free_ship.items()
                    )

                    results.append({
                        "number": 2,
                        "category": "Costos",
                        "priority": "alta",
                        "metric": f"${total_diff:.0f} MXN",
                        "metric_label": "diferencia en costo total del pedido",
                        "title": "Costo real del pedido: producto + tarifa de envío",
                        "finding": (
                            f"Al sumar el precio del Big Mac y el delivery fee promedio, "
                            f"{cheapest_total} resulta ${total_diff:.0f} MXN más barato que {costliest_total} "
                            f"en el costo total que paga el usuario. "
                            f"Envío gratis por plataforma: {free_ship_line}."
                        ),
                        "impact": (
                            "El usuario percibe el costo del pedido como un todo, no por línea. "
                            "Una plataforma con producto más caro pero envío gratis puede ganar "
                            "la transacción frente a una con producto barato y fee alto."
                        ),
                        "recommendation": (
                            f"Evaluar si subsidiar envío en zonas donde {costliest_total} pierde "
                            f"en costo total genera suficiente incremento en conversión para justificar el costo. "
                            f"Priorizar usuarios nuevos y zonas de NSE medio donde el fee es más sensible."
                        ),
                    })

            dtxs = self.delivery_time_by_socioeconomic()
            dtp  = self.delivery_time_by_platform()
            if not dtxs.empty and "periferico" in dtxs.index:
                peri_times = dtxs.loc["periferico"].dropna()
                alto_times = dtxs.loc["alto"].dropna() if "alto" in dtxs.index else None
                if len(peri_times) > 0 and alto_times is not None and len(alto_times) > 0:
                    time_gap  = round(peri_times.mean() - alto_times.mean(), 1)
                    fastest_p = dtp["mean"].idxmin() if not dtp.empty else "N/D"
                    fastest_t = dtp["mean"].min() if not dtp.empty else 0
                    slowest_p = dtp["mean"].idxmax() if not dtp.empty else "N/D"
                    slowest_t = dtp["mean"].max() if not dtp.empty else 0

                    nse_breakdown = " · ".join(
                        f"{nse}: {dtxs.loc[nse].mean():.0f} min"
                        for nse in SOCIO_ORDER
                        if nse in dtxs.index and not dtxs.loc[nse].isna().all()
                    )

                    results.append({
                        "number": 3,
                        "category": "Operaciones",
                        "priority": "alta",
                        "metric": f"+{time_gap:.0f} min",
                        "metric_label": "más espera en zonas periféricas vs. premium",
                        "title": "Brecha operativa: tiempos de entrega por zona socioeconómica",
                        "finding": (
                            f"Las zonas periféricas (Iztapalapa, Ecatepec, Xochimilco) esperan "
                            f"{time_gap:.0f} minutos más que las zonas premium (Polanco, Santa Fe, San Pedro). "
                            f"Por plataforma: {fastest_p} es la más rápida ({fastest_t:.0f} min promedio), "
                            f"{slowest_p} la más lenta ({slowest_t:.0f} min). "
                            f"Desglose por NSE: {nse_breakdown}."
                        ),
                        "impact": (
                            "Las zonas periféricas concentran el mayor volumen potencial de órdenes en México "
                            "(Iztapalapa y Ecatepec suman más de 3M de habitantes), pero la experiencia degradada "
                            "limita la frecuencia de compra y la retención."
                        ),
                        "recommendation": (
                            "Invertir en infraestructura de dark kitchens en zonas de alto volumen y bajo NSE "
                            "(Iztapalapa, Ecatepec, Tlalpan) para reducir la brecha a menos de 10 minutos. "
                            f"Benchmarkear contra {fastest_p} en estas zonas específicas."
                        ),
                    })

            cov = self.coverage_by_platform()
            if len(cov) > 1:
                cov_sorted  = cov["coverage_pct"].sort_values(ascending=False)
                leader      = cov_sorted.index[0]
                laggard     = cov_sorted.index[-1]
                gap_pts     = round(cov_sorted.iloc[0] - cov_sorted.iloc[-1], 1)

                missing_by_plat = {}
                for plat in self.df["platform_display"].unique():
                    unavailable = self.df[
                        (self.df["platform_display"] == plat) &
                        (self.df["restaurant_available"] == False)
                    ]["zone"].unique()
                    if len(unavailable):
                        missing_by_plat[plat] = list(unavailable)

                missing_lines = []
                for plat, zones in missing_by_plat.items():
                    missing_lines.append(f"{plat} sin cobertura en: {', '.join(zones[:4])}"
                                         + (" y más" if len(zones) > 4 else ""))
                missing_text = ". ".join(missing_lines) if missing_lines else "Todas las plataformas cubren las 20 zonas."

                cov_summary = " · ".join(
                    f"{p}: {v:.0f}%" for p, v in cov_sorted.items()
                )

                results.append({
                    "number": 4,
                    "category": "Cobertura",
                    "priority": "media",
                    "metric": f"{gap_pts:.0f} pts",
                    "metric_label": "diferencia de cobertura entre plataformas",
                    "title": "Cobertura geográfica: quién llega a más zonas",
                    "finding": (
                        f"{leader} lidera con {cov.loc[leader, 'coverage_pct']:.0f}% de cobertura, "
                        f"{gap_pts:.0f} puntos por encima de {laggard} ({cov.loc[laggard, 'coverage_pct']:.0f}%). "
                        f"Cobertura por plataforma: {cov_summary}. "
                        f"{missing_text}."
                    ),
                    "impact": (
                        "La cobertura define el TAM real de cada plataforma. "
                        "Las zonas sin cobertura en competidores son ventanas de oportunidad exclusiva "
                        "para capturar usuarios sin alternativa."
                    ),
                    "recommendation": (
                        f"Si Rappi lidera en cobertura, incluirlo como argumento de valor en campañas "
                        f"('Llegamos donde otros no llegan'). "
                        f"Identificar las zonas donde {laggard} no opera y activar campañas de adquisición "
                        f"dirigidas específicamente a esos usuarios."
                    ),
                })

            disc = self.discount_rate_by_platform()
            if len(disc) > 1:
                disc_sorted  = disc.sort_values(ascending=False)
                most_promo   = disc_sorted.index[0]
                least_promo  = disc_sorted.index[-1]
                promo_gap    = round(disc_sorted.iloc[0] - disc_sorted.iloc[-1], 1)

                disc_by_zone = self.df.groupby(["zone", "platform_display"])["discount_active"].mean().unstack()
                zones_with_gap = []
                for zone in disc_by_zone.index:
                    row = disc_by_zone.loc[zone].dropna()
                    if len(row) > 1 and row.max() - row.min() > 0.4:
                        zones_with_gap.append(zone)

                gap_zones_text = (
                    f"Zonas con mayor asimetría promocional: {', '.join(zones_with_gap[:4])}."
                    if zones_with_gap else ""
                )

                disc_summary = " · ".join(
                    f"{p}: {v:.0f}%" for p, v in disc_sorted.items()
                )

                results.append({
                    "number": 5,
                    "category": "Promociones",
                    "priority": "media",
                    "metric": f"{disc_sorted.iloc[0]:.0f}%",
                    "metric_label": f"de zonas con descuento activo en {most_promo}",
                    "title": "Intensidad promocional: quién invierte más en descuentos",
                    "finding": (
                        f"{most_promo} activa descuentos en el {disc_sorted.iloc[0]:.0f}% de las zonas analizadas, "
                        f"{promo_gap:.0f} puntos porcentuales más que {least_promo} ({disc_sorted.iloc[-1]:.0f}%). "
                        f"Tasa por plataforma: {disc_summary}. "
                        f"{gap_zones_text}"
                    ),
                    "impact": (
                        "Las promociones son el principal driver de adquisición y reactivación en delivery. "
                        "Una plataforma con mayor densidad promocional genera más sesiones y mayor share of wallet, "
                        "especialmente durante las horas pico del fin de semana."
                    ),
                    "recommendation": (
                        f"Monitorear la cadencia promocional de {most_promo} por zona y día de semana "
                        f"para anticipar campañas y lanzar contra-ofertas focalizadas antes de que el usuario "
                        f"abra la app competidora. "
                        f"Priorizar las zonas con mayor asimetría detectada."
                    ),
                })

        except Exception as e:
            logger.error(f"Error generating insights: {e}", exc_info=True)

        return results

    def _clean(self, df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return df
        num_cols = ["delivery_time_min", "delivery_time_max", "delivery_fee",
                    "service_fee_pct", "product_price"]
        for col in num_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
        bool_cols = ["restaurant_available", "discount_active"]
        for col in bool_cols:
            if col in df.columns:
                df[col] = df[col].astype(bool)
        return df
