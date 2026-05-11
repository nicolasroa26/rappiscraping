import io
import base64
import logging
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

COLORS = {
    "Rappi":     "#FF441F",
    "Uber Eats": "#06C167",
    "DiDi Food": "#FF6B35",
}
PLATFORM_ORDER = ["Rappi", "Uber Eats", "DiDi Food"]


def _fig_to_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def chart_delivery_fee(df: pd.DataFrame) -> str:
    data = (
        df.groupby("platform_display")["delivery_fee"]
        .mean()
        .reindex([p for p in PLATFORM_ORDER if p in df["platform_display"].unique()])
        .dropna()
    )
    if data.empty or data.isna().all():
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.text(0.5, 0.5, "Sin datos de delivery fee", ha="center", va="center", fontsize=14)
        return _fig_to_b64(fig)
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(data.index, data.values,
                  color=[COLORS.get(p, "#888") for p in data.index], width=0.5, zorder=3)
    ax.bar_label(bars, fmt="$%.0f", padding=4, fontsize=11, fontweight="bold")
    ax.set_title("Costo de envio promedio por plataforma (MXN)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Delivery Fee (MXN)")
    max_val = data.max()
    ax.set_ylim(0, (max_val * 1.3) if max_val > 0 else 10)
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return _fig_to_b64(fig)


def chart_delivery_time(df: pd.DataFrame) -> str:
    df2 = df.copy()
    df2["avg_time"] = (df2["delivery_time_min"].fillna(0) + df2["delivery_time_max"].fillna(0)) / 2
    grouped = df2.groupby("platform_display")["avg_time"]
    means = grouped.mean().reindex([p for p in PLATFORM_ORDER if p in df2["platform_display"].unique()]).dropna()
    if means.empty:
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.text(0.5, 0.5, "Sin datos de tiempos", ha="center", va="center", fontsize=14)
        return _fig_to_b64(fig)
    mins  = df2.groupby("platform_display")["delivery_time_min"].mean().reindex(means.index).fillna(means)
    maxs  = df2.groupby("platform_display")["delivery_time_max"].mean().reindex(means.index).fillna(means)

    fig, ax = plt.subplots(figsize=(7, 4))
    x = range(len(means))
    bars = ax.bar(x, means.values,
                  color=[COLORS.get(p, "#888") for p in means.index], width=0.5, zorder=3)
    err_low  = np.clip(means.values - mins.values, 0, None)
    err_high = np.clip(maxs.values - means.values, 0, None)
    ax.errorbar(x, means.values, yerr=[err_low, err_high], fmt="none", color="black", capsize=6, linewidth=1.5, zorder=4)
    ax.bar_label(bars, fmt="%.0f min", padding=4, fontsize=11, fontweight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels(means.index)
    ax.set_title("Tiempo de entrega promedio por plataforma (min)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Minutos")
    max_val = maxs.max() if not maxs.isna().all() else 60
    ax.set_ylim(0, (max_val * 1.4) if max_val > 0 else 60)
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return _fig_to_b64(fig)


def chart_product_prices(df: pd.DataFrame) -> str:
    products = ["Big Mac", "Combo Big Mac", "Coca-Cola 500ml"]
    subset = df[df["product_name"].isin(products)]
    pivot = (
        subset.pivot_table(values="product_price", index="platform_display",
                           columns="product_name", aggfunc="mean")
        .reindex([p for p in PLATFORM_ORDER if p in subset["platform_display"].unique()])
        .dropna(how="all")
    )

    fig, ax = plt.subplots(figsize=(9, 5))
    n_prod = len(pivot.columns)
    n_plat = len(pivot)
    x = np.arange(n_prod)
    width = 0.25
    offsets = np.linspace(-(n_plat - 1) * width / 2, (n_plat - 1) * width / 2, n_plat)

    for i, platform in enumerate(pivot.index):
        vals = [pivot.loc[platform, prod] if prod in pivot.columns else 0
                for prod in products if prod in pivot.columns]
        x_pos = x[:len(vals)] + offsets[i]
        bars = ax.bar(x_pos, vals, width=width * 0.9,
                      color=COLORS.get(platform, "#888"), label=platform, zorder=3)
        ax.bar_label(bars, fmt="$%.0f", padding=3, fontsize=9)

    ax.set_xticks(x[:len([p for p in products if p in pivot.columns])])
    ax.set_xticklabels([p for p in products if p in pivot.columns], fontsize=11)
    ax.set_title("Precios de productos de referencia por plataforma (MXN)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Precio (MXN)")
    ax.legend(loc="upper right")
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return _fig_to_b64(fig)


def chart_fee_by_zone(df: pd.DataFrame) -> str:
    df2 = df.dropna(subset=["delivery_fee"])
    pivot = (
        df2.groupby(["zone", "platform_display"])["delivery_fee"]
        .mean()
        .unstack("platform_display")
        .fillna(0)
    )
    pivot = pivot.loc[pivot.std(axis=1).nlargest(min(10, len(pivot))).index]

    if pivot.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, "Sin datos suficientes", ha="center", va="center", fontsize=14)
        return _fig_to_b64(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    pivot.plot(kind="bar", ax=ax, color=[COLORS.get(c, "#888") for c in pivot.columns],
               width=0.7, zorder=3)
    ax.set_title("Costo de envío por zona (top 10 zonas con mayor variabilidad)", fontsize=12, fontweight="bold", pad=12)
    ax.set_ylabel("Delivery Fee promedio (MXN)")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=40)
    ax.legend(loc="upper right")
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return _fig_to_b64(fig)


def chart_time_by_socioeconomic(df: pd.DataFrame) -> str:
    SOCIO_LABELS = {
        "alto":       "Alto",
        "medio_alto": "Medio-Alto",
        "turistico":  "Turístico",
        "medio":      "Medio",
        "popular":    "Popular",
        "periferico": "Periférico",
    }
    df2 = df.copy()
    df2["avg_time"] = (df2["delivery_time_min"].fillna(0) + df2["delivery_time_max"].fillna(0)) / 2
    pivot = (
        df2.groupby(["socioeconomic", "platform_display"])["avg_time"]
        .mean()
        .unstack("platform_display")
    )
    socio_order = [s for s in ["alto", "medio_alto", "turistico", "medio", "popular", "periferico"]
                   if s in pivot.index]
    pivot = pivot.reindex(socio_order)
    pivot.index = [SOCIO_LABELS.get(s, s) for s in pivot.index]

    if pivot.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, "Sin datos suficientes", ha="center", va="center", fontsize=14)
        return _fig_to_b64(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    for platform in pivot.columns:
        ax.plot(pivot.index, pivot[platform], marker="o", linewidth=2,
                color=COLORS.get(platform, "#888"), label=platform, markersize=7)
    ax.set_title("Tiempo de entrega por nivel socioeconómico de zona", fontsize=12, fontweight="bold", pad=12)
    ax.set_ylabel("Minutos promedio")
    ax.set_xlabel("Nivel socioeconómico")
    ax.legend(loc="upper left")
    ax.yaxis.grid(True, linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    plt.xticks(rotation=20)
    fig.tight_layout()
    return _fig_to_b64(fig)


def chart_coverage(df: pd.DataFrame) -> str:
    total_zones = df["zone"].nunique()
    avail = (
        df[df["restaurant_available"] == True]
        .groupby("platform_display")["zone"]
        .nunique()
    )
    cov = (avail / total_zones * 100).round(1)
    cov = cov.reindex([p for p in PLATFORM_ORDER if p in cov.index]).dropna()

    fig, ax = plt.subplots(figsize=(7, 3))
    bars = ax.barh(cov.index, cov.values,
                   color=[COLORS.get(p, "#888") for p in cov.index], height=0.45, zorder=3)
    ax.bar_label(bars, fmt="%.0f%%", padding=4, fontsize=11, fontweight="bold")
    ax.set_xlim(0, 115)
    ax.set_title("Cobertura geográfica por plataforma (% de zonas con disponibilidad)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("% de zonas cubiertas")
    ax.xaxis.grid(True, linestyle="--", alpha=0.5, zorder=0)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return _fig_to_b64(fig)
