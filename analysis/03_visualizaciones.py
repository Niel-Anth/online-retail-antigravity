"""Etapa 3: Visualizaciones estadisticas academicas (PNG) para P1-P4.

Lee exclusivamente los resultados definitivos de la Etapa 2 en outputs/
(y cancelaciones.csv solo para los valores exactos de las facturas C581484 y C541433).
Guarda los graficos PNG en outputs/ sin modificar docs/.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = ROOT / "outputs"
CLEAN_DIR = ROOT / "data" / "clean"

# Paleta academica sobria y distinguible para daltonismo
NAVY = "#1B365D"
TEAL = "#2A7B88"
BLUE_SOFT = "#5B8DB8"
AMBER = "#D97706"
CRIMSON = "#B91C1C"
CRIMSON_SOFT = "#DC6868"
SLATE = "#64748B"
SLATE_LIGHT = "#CBD5E1"
BG_LIGHT = "#F8FAFC"
GRID_COLOR = "#E2E8F0"

SOURCE_TEXT = (
    "Fuente: Dataset Online Retail (UCI Machine Learning Repository ID 352, Daqing Chen, CC BY 4.0) "
    "· Elaboración propia en Python (Etapa 3)."
)

DAY_ORDER = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


def setup_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.8,
            "grid.color": GRID_COLOR,
            "grid.linewidth": 0.7,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.titleweight": "bold",
            "axes.titlesize": 11.5,
            "axes.labelsize": 9.8,
            "xtick.labelsize": 8.8,
            "ytick.labelsize": 8.8,
            "legend.fontsize": 8.6,
            "savefig.dpi": 180,
            "savefig.facecolor": "white",
        }
    )


def add_header_footer(fig: plt.Figure, title: str, subtitle: str, note: str = "") -> None:
    fig.text(0.05, 0.96, title, fontsize=14, fontweight="bold", color=NAVY, va="top")
    fig.text(0.05, 0.922, subtitle, fontsize=9.8, color="#475569", va="top")
    footer = f"{note}\n{SOURCE_TEXT}" if note else SOURCE_TEXT
    fig.text(0.05, 0.014, footer, fontsize=7.6, color="#64748B", va="bottom", linespacing=1.35)


def fmt_gbp_short(x: float, _pos=None) -> str:
    sign = "-" if x < 0 else ""
    ax = abs(x)
    if ax >= 1_000_000:
        return f"{sign}£{ax/1_000_000:.2f}M"
    if ax >= 1_000:
        return f"{sign}£{ax/1_000:.0f}k"
    return f"{sign}£{ax:.0f}"


def shorten(text: str, max_len: int = 34) -> str:
    t = str(text).strip()
    return t if len(t) <= max_len else t[: max_len - 1].rstrip() + "…"


def fig_00_limpieza(resumen: pd.DataFrame, metricas: dict) -> Path:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.8))
    fig.subplots_adjust(left=0.07, right=0.97, top=0.82, bottom=0.17, wspace=0.28)

    # Panel 1: Flujo de filas desde crudo a ventas limpias
    labels = [
        "Crudo\n(Original)",
        "(-) Duplicados\nexactos",
        "(-) Cancelac.\n(prefijo C)",
        "(-) Ajustes A /\nQ≤0 / P≤0",
        "Ventas\nlimpias",
    ]
    raw_n = metricas["totales"]["filas_raw_conciliadas"]
    dup_n = 5268
    canc_n = metricas["totales"]["cancelaciones_filas"]
    inv_n = 3 + 1336 + 1174
    clean_n = metricas["totales"]["ventas_limpias_filas"]
    values = [raw_n, dup_n, canc_n, inv_n, clean_n]
    bottoms = [0, raw_n - dup_n, raw_n - dup_n - canc_n, clean_n, 0]
    colors = [NAVY, SLATE, CRIMSON, AMBER, TEAL]

    x = np.arange(len(labels))
    bars = ax1.bar(x, values, bottom=bottoms, color=colors, width=0.62, edgecolor="white", linewidth=0.8)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8.4)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v/1000)}k"))
    ax1.set_ylim(0, 610_000)
    ax1.set_ylabel("Número de filas")
    ax1.set_title("Trazabilidad de registros (cascada)", loc="left", pad=10, color=NAVY)
    ax1.grid(axis="x", visible=False)

    for xi, val, bot in zip(x, values, bottoms):
        y_pos = bot + val + 9000
        prefix = "-" if xi in (1, 2, 3) else ""
        ax1.text(xi, y_pos, f"{prefix}{val:,}", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#1E293B")

    # Panel 2: Composicion de ventas limpias (Categoria y CustomerID)
    cats = ["Por categoría\nde ítem", "Por identificación\nde cliente (P4)"]
    part_a = [
        metricas["totales"]["producto_ingreso_gbp"] / 1e6,
        metricas["p4_clientes"]["ventas_con_id_gbp"] / 1e6,
    ]
    part_b = [
        metricas["totales"]["no_producto_ingreso_gbp"] / 1e6,
        metricas["p4_clientes"]["ventas_sin_id_gbp"] / 1e6,
    ]
    x2 = np.arange(2)
    b1 = ax2.bar(x2, part_a, width=0.46, color=[TEAL, NAVY], label="Producto / Con CustomerID")
    b2 = ax2.bar(x2, part_b, bottom=part_a, width=0.46, color=[AMBER, SLATE_LIGHT], label="No producto / Sin CustomerID")

    ax2.set_xticks(x2)
    ax2.set_xticklabels(cats, fontsize=9.2)
    ax2.set_ylim(0, 13.6)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v:.0f}M"))
    ax2.set_ylabel("Ingresos de ventas limpias (£ millones)")
    ax2.set_title("Composición de ventas limpias (£10.63M)", loc="left", pad=10, color=NAVY)
    ax2.grid(axis="x", visible=False)

    # Etiquetas internas / superiores
    ax2.text(0, part_a[0] / 2, f"Producto\n£{part_a[0]:.2f}M\n(96.39%)", ha="center", va="center", color="white", fontsize=8.4, fontweight="bold")
    ax2.text(0, part_a[0] + part_b[0] + 0.25, f"No producto / Ajuste\n£{part_b[0]:.2f}M (3.61%)", ha="center", va="bottom", color="#92400E", fontsize=7.9, fontweight="bold")
    ax2.text(1, part_a[1] / 2, f"Con CustomerID\n£{part_a[1]:.2f}M\n(83.60%)", ha="center", va="center", color="white", fontsize=8.4, fontweight="bold")
    ax2.text(1, part_a[1] + part_b[1] / 2, f"Sin ID\n£{part_b[1]:.2f}M\n(16.40%)", ha="center", va="center", color="#1E293B", fontsize=7.9, fontweight="bold")

    # Nota de conciliacion
    ax2.text(
        0.5, 0.98,
        "Conciliación exacta: £9,747,747.93 crudo (dif. £0.0040)",
        transform=ax2.transAxes, ha="center", va="top", fontsize=7.9, color=NAVY,
        bbox=dict(boxstyle="round,pad=0.35", facecolor=BG_LIGHT, edgecolor=SLATE_LIGHT),
    )

    sns.despine(fig=fig)
    add_header_footer(
        fig,
        "Auditoría de limpieza y conciliación del dataset Online Retail",
        "Etapa 1 definitiva · Conservación exacta de 541,909 filas originales y desglose por categoría y CustomerID",
        "Nota: Las filas sin CustomerID se conservan en P1–P3 y se excluyen solo en P4. Los códigos no-producto (incl. 5 vales de regalo) se excluyen solo de P2.",
    )
    out = OUTPUTS_DIR / "fig_00_limpieza_conciliacion.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_01_p1_mensual(p1_m: pd.DataFrame) -> Path:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12.8, 7.6), gridspec_kw={"height_ratios": [2.2, 1.0]}, sharex=True
    )
    fig.subplots_adjust(left=0.08, right=0.95, top=0.83, bottom=0.14, hspace=0.16)

    x = np.arange(len(p1_m))
    months = p1_m["YearMonth"].tolist()
    labels = [f"{m}*" if p else m for m, p in zip(months, p1_m["is_partial_month"])]

    prod_vals = p1_m["ingreso_producto_gbp"].values
    nonp_vals = p1_m["ingreso_no_producto_gbp"].values
    net_vals = p1_m["ingreso_neto_gbp"].values
    canc_vals = p1_m["cancelaciones_gbp"].values  # negativos

    bar_colors = [TEAL if not p else "#94A3B8" for p in p1_m["is_partial_month"]]
    ax1.bar(x, prod_vals, color=bar_colors, width=0.66, label="Ventas: Producto (mes completo)")
    ax1.bar(x, nonp_vals, bottom=prod_vals, color=AMBER, width=0.66, label="Ventas: No producto / Ajuste")
    # Mostrar cancelaciones como barras negativas hacia abajo (no como ventas positivas!)
    ax1.bar(x, canc_vals, color=CRIMSON, width=0.66, alpha=0.85, label="Cancelaciones / operaciones anuladas (C*, −£)")
    ax1.plot(x, net_vals, color=NAVY, marker="o", linewidth=2.0, markersize=5, label="Ingreso neto (ventas + cancelaciones)")
    ax1.axhline(0, color="#334155", linewidth=0.9)

    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_gbp_short))
    ax1.set_ylim(-340_000, 1_780_000)
    ax1.set_ylabel("Importe (£)")
    ax1.set_title("Ingresos mensuales, cancelaciones (−£) e ingreso neto", loc="left", pad=8, color=NAVY)
    ax1.grid(axis="x", visible=False)
    ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID_COLOR, ncol=2)

    # Anotacion mes pico 2011-11
    idx_nov = months.index("2011-11")
    tot_nov = prod_vals[idx_nov] + nonp_vals[idx_nov]
    ax1.annotate(
        f"Pico completo:\n£{tot_nov/1e6:.2f}M",
        xy=(idx_nov, tot_nov),
        xytext=(idx_nov - 1.5, 1_560_000),
        fontsize=8.2, fontweight="bold", color=NAVY, ha="center",
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
    )

    # Anotacion mes parcial 2011-12 y cancelacion C581484 (23843)
    idx_dec = months.index("2011-12")
    ax1.annotate(
        "C581484 (23843)\n−£168,469.60*",
        xy=(idx_dec, canc_vals[idx_dec]),
        xytext=(idx_dec - 1.6, -295_000),
        fontsize=7.7, fontweight="bold", color=CRIMSON, ha="center",
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.0),
    )

    # Anotacion cancelacion C541433 (23166) en 2011-01
    idx_jan = months.index("2011-01")
    ax1.annotate(
        "C541433 (23166)\n−£77,183.60",
        xy=(idx_jan, canc_vals[idx_jan]),
        xytext=(idx_jan + 1.8, -280_000),
        fontsize=7.7, fontweight="bold", color=CRIMSON, ha="center",
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.0),
    )

    # Panel inferior: Pedidos y clientes unicos con ID
    ax2.bar(x, p1_m["facturas_unicas"], width=0.58, color=BLUE_SOFT, alpha=0.88, label="Facturas únicas (todos)")
    ax2_t = ax2.twinx()
    ax2_t.plot(x, p1_m["clientes_unicos_id"], color=AMBER, marker="s", linewidth=1.9, markersize=4.5, label="Clientes únicos (con CustomerID)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=20, ha="right", fontsize=8.8)
    ax2.set_ylabel("Facturas únicas", color="#1E3A5F")
    ax2_t.set_ylabel("Clientes únicos (ID)", color="#92400E")
    ax2.set_ylim(0, 3250)
    ax2_t.set_ylim(0, 2000)
    ax2.grid(axis="x", visible=False)
    ax2_t.grid(False)
    ax2.set_title("Actividad comercial: facturas y clientes activos identificados", loc="left", pad=6, color=NAVY)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_t.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True, facecolor="white", edgecolor=GRID_COLOR, ncol=2)

    sns.despine(ax=ax1)
    sns.despine(ax=ax2, right=False)
    add_header_footer(
        fig,
        "P1 · Evolución temporal mensual de ventas, cancelaciones y actividad",
        "Periodo: 01/12/2010 – 09/12/2011 · Las cancelaciones (C*) se muestran en valores negativos (£) como operaciones anuladas",
        "2011-12* es un mes incompleto (solo 9 días: 24,833 filas). En barras grises se resalta para evitar comparaciones directas con meses completos.",
    )
    out = OUTPUTS_DIR / "fig_01_p1_evolucion_mensual.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_02_p1_dia_hora(p1_dow: pd.DataFrame, p1_hm: pd.DataFrame) -> Path:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.2, 5.7), gridspec_kw={"width_ratios": [1.0, 1.55]}
    )
    fig.subplots_adjust(left=0.07, right=0.95, top=0.81, bottom=0.17, wspace=0.28)

    dow = p1_dow.set_index("DayOfWeek").reindex(DAY_ORDER).reset_index()
    y_pos = np.arange(len(dow))
    max_val = dow["ingreso_ventas_gbp"].max()
    bar_cols = [NAVY if v == max_val else (SLATE_LIGHT if v == 0 else TEAL) for v in dow["ingreso_ventas_gbp"]]

    ax1.barh(y_pos, dow["ingreso_ventas_gbp"], color=bar_cols, height=0.62)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(dow["DayOfWeek"], fontsize=9.2)
    ax1.invert_yaxis()
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_gbp_short))
    ax1.set_xlim(0, 2_780_000)
    ax1.set_xlabel("Ingresos de ventas limpias (£)")
    ax1.set_title("Ingresos por día de la semana", loc="left", pad=10, color=NAVY)
    ax1.grid(axis="y", visible=False)

    for idx, row in dow.iterrows():
        val = row["ingreso_ventas_gbp"]
        pct = row["pct_ingreso"]
        txt = "£0 (sin actividad)" if val == 0 else f"£{val/1e6:.2f}M ({pct:.1f}%)"
        ax1.text(val + 38_000, idx, txt, va="center", fontsize=8.1, fontweight="bold" if val == max_val else "normal", color="#334155")

    # Heatmap dia x hora (en miles de £)
    hm_k = p1_hm.copy() / 1000.0
    hm_k = hm_k.reindex([d for d in DAY_ORDER if d in hm_k.index])
    hm_k.columns = [f"{int(h):02d}h" for h in hm_k.columns]

    sns.heatmap(
        hm_k,
        ax=ax2,
        cmap="YlGnBu",
        linewidths=0.4,
        linecolor="white",
        cbar_kws={"label": "Ingresos (£ miles)"},
        fmt=".0f",
    )
    ax2.set_xlabel("Hora del día (06:00–20:00)")
    ax2.set_ylabel("")
    ax2.set_title("Mapa de calor: ingresos por día y hora (£ miles)", loc="left", pad=10, color=NAVY)
    ax2.tick_params(axis="x", rotation=45, labelsize=8.1)
    ax2.tick_params(axis="y", rotation=0, labelsize=9.0)

    sns.despine(ax=ax1)
    add_header_footer(
        fig,
        "P1 · Patrones semanales y horarios de facturación",
        "Ventas limpias totales (524,877 filas, £10.63M) · Jueves y franja 10:00–15:00 concentran la mayor actividad",
        "Nota: Sábado no registra transacciones en todo el periodo analizado. La hora pico global es las 10:00 (£1.44M, 13.6%), seguida de 12:00 (£1.44M).",
    )
    out = OUTPUTS_DIR / "fig_02_p1_heatmap_dia_hora.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_03_p2_top_productos(top_rev: pd.DataFrame, top_qty: pd.DataFrame) -> Path:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 7.1))
    fig.subplots_adjust(left=0.205, right=0.97, top=0.775, bottom=0.145, wspace=0.78)

    special_notes = {"23843", "23166"}

    # Panel 1: Top 15 por ingreso bruto
    df_r = top_rev.copy().iloc[::-1].reset_index(drop=True)
    y = np.arange(len(df_r))
    cols_r = [CRIMSON_SOFT if sc in special_notes else TEAL for sc in df_r["StockCode"]]
    labels_r = [f"{sc} · {shorten(d, 25)}" for sc, d in zip(df_r["StockCode"], df_r["CanonicalDescription"])]

    ax1.barh(y, df_r["ingreso_gbp"], color=cols_r, height=0.68)
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels_r, fontsize=7.8)
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_gbp_short))
    ax1.set_xlim(0, 260_000)
    ax1.set_xlabel("Ingreso bruto de ventas limpias (£)")
    ax1.set_title("Top 15 productos por ingreso bruto (£)", loc="left", pad=10, color=NAVY)
    ax1.grid(axis="y", visible=False)

    for i, row in df_r.iterrows():
        sc = row["StockCode"]
        val = row["ingreso_gbp"]
        tag = f"£{val/1000:.1f}k"
        if sc == "23843":
            tag += " [anulado]"
        elif sc == "23166":
            tag += " [cancel. may.]"
        ax1.text(val + 3000, i, tag, va="center", fontsize=7.2, fontweight="bold" if sc in special_notes else "normal", color=CRIMSON if sc in special_notes else "#1E293B")

    # Panel 2: Top 15 por unidades
    df_q = top_qty.copy().iloc[::-1].reset_index(drop=True)
    cols_q = [CRIMSON_SOFT if sc in special_notes else NAVY for sc in df_q["StockCode"]]
    labels_q = [f"{sc} · {shorten(d, 25)}" for sc, d in zip(df_q["StockCode"], df_q["CanonicalDescription"])]

    ax2.barh(y, df_q["unidades"], color=cols_q, height=0.68)
    ax2.set_yticks(y)
    ax2.set_yticklabels(labels_q, fontsize=7.8)
    ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v/1000)}k"))
    ax2.set_xlim(0, 102_000)
    ax2.set_xlabel("Unidades brutas vendidas")
    ax2.set_title("Top 15 productos por volumen (unidades)", loc="left", pad=10, color=NAVY)
    ax2.grid(axis="y", visible=False)

    for i, row in df_q.iterrows():
        sc = row["StockCode"]
        val = int(row["unidades"])
        ax2.text(val + 1100, i, f"{val:,}", va="center", fontsize=7.3, fontweight="bold" if sc in special_notes else "normal", color=CRIMSON if sc in special_notes else "#1E293B")

    # Leyenda compartida
    from matplotlib.patches import Patch

    legend_items = [
        Patch(facecolor=TEAL, label="Producto estándar (ingreso)"),
        Patch(facecolor=NAVY, label="Producto estándar (unidades)"),
        Patch(facecolor=CRIMSON_SOFT, label="Con cancelación mayorista puntual (ver Fig. 07)"),
    ]
    fig.legend(handles=legend_items, loc="upper center", bbox_to_anchor=(0.54, 0.885), ncol=3, frameon=False, fontsize=8.5)

    sns.despine(fig=fig)
    add_header_footer(
        fig,
        "P2 · Rankings de productos por ingreso bruto y volumen de unidades",
        "Solo categoría Producto (3,799 códigos, £10.25M) · Excluye 'No producto / Ajuste' y los 5 vales de regalo",
        "Advertencia de cancelaciones: 23843 tuvo anulación total (C581484: −£168,469.60) y 23166 una cancelación mayorista (C541433: −£77,183.60). Ver impacto negativo en Fig. 07.",
    )
    out = OUTPUTS_DIR / "fig_03_p2_top_productos.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_04_p2_pareto(pareto: pd.DataFrame, metricas: dict) -> Path:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.8, 5.7), gridspec_kw={"width_ratios": [1.55, 1.0]}
    )
    fig.subplots_adjust(left=0.07, right=0.96, top=0.81, bottom=0.17, wspace=0.28)

    pct_codes = pareto["pct_codigos_acumulado"].values
    pct_rev = pareto["pct_acumulado_ingreso"].values

    ax1.plot(pct_codes, pct_rev, color=NAVY, linewidth=2.4, label="Curva acumulada de ingreso (Producto)")
    ax1.fill_between(pct_codes, pct_rev, color=TEAL, alpha=0.12)
    ax1.plot([0, 100], [0, 100], linestyle="--", color=SLATE, linewidth=1.1, label="Distribución uniforme (referencia)")

    p50 = metricas["p2_productos"]["pareto_50_pct"]
    p80 = metricas["p2_productos"]["pareto_80_pct"]
    p90 = metricas["p2_productos"]["pareto_90_pct"]

    for pct_y, info, col, dx, dy in [
        (50, p50, TEAL, 6, -9),
        (80, p80, AMBER, 5, -9),
        (90, p90, CRIMSON, 5, -10),
    ]:
        cx = info["pct_codigos"]
        ax1.scatter([cx], [pct_y], color=col, s=52, zorder=5)
        ax1.vlines(cx, 0, pct_y, linestyles=":", colors=col, linewidth=1.1)
        ax1.hlines(pct_y, 0, cx, linestyles=":", colors=col, linewidth=1.1)
        ax1.annotate(
            f"{pct_y}% ingreso\n{info['codigos']} cód. ({cx:.1f}%)",
            xy=(cx, pct_y),
            xytext=(cx + dx, pct_y + dy),
            fontsize=8.0, fontweight="bold", color=col,
            arrowprops=dict(arrowstyle="->", color=col, lw=0.9),
        )

    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 102)
    ax1.set_xlabel("% acumulado de códigos de producto (ordenados de mayor a menor ingreso)")
    ax1.set_ylabel("% acumulado de ingreso de productos")
    ax1.set_title("Curva de Pareto · 3,799 códigos de Producto", loc="left", pad=10, color=NAVY)
    ax1.legend(loc="lower right", frameon=True, facecolor="white", edgecolor=GRID_COLOR)

    # Panel 2: Tramos de catalogo
    buckets = ["Top 5%\n(190 cód.)", "Top 21.5%\n(816 cód.)", "Top 34.7%\n(1,319 cód.)", "Resto 65.3%\n(2,480 cód.)"]
    top5_pct = float(pareto.loc[pareto["pct_codigos_acumulado"] <= 5.0, "pct_ingreso_producto"].sum())
    vals = [top5_pct, 80.0, 90.0, 10.0]
    bar_cols = [NAVY, TEAL, AMBER, SLATE_LIGHT]
    x2 = np.arange(len(buckets))
    ax2.bar(x2, vals, color=bar_cols, width=0.58)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(buckets, fontsize=8.1)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("% del ingreso de productos (£10.25M)")
    ax2.set_title("Concentración por tramo del catálogo", loc="left", pad=10, color=NAVY)
    ax2.grid(axis="x", visible=False)
    for xi, v in zip(x2, vals):
        ax2.text(xi, v + 2.0, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.6, fontweight="bold", color="#1E293B")

    sns.despine(fig=fig)
    add_header_footer(
        fig,
        "P2 · Concentración de ingresos del catálogo (análisis Pareto)",
        "Base: 522,540 líneas de Producto (£10,247,219.32) · 21.5% de los códigos genera el 80% de las ventas",
        "Nota: Excluye 'No producto / Ajuste' (2,337 filas, £383,829.42, incl. 5 vales de regalo). PADS (£0.003) permanece en el extremo final (puesto 3,799).",
    )
    out = OUTPUTS_DIR / "fig_04_p2_pareto_productos.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_05_p3_paises(p3: pd.DataFrame, metricas: dict) -> Path:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.4, 6.0), gridspec_kw={"width_ratios": [1.0, 1.35]}
    )
    fig.subplots_adjust(left=0.09, right=0.96, top=0.81, bottom=0.17, wspace=0.35)

    # Panel 1: UK vs Internacional
    uk_rev = metricas["p3_paises"]["uk_ingreso_gbp"]
    intl_rev = metricas["p3_paises"]["internacional_ingreso_gbp"]
    labels1 = ["Reino Unido\n(18,018 ped.)", "Internacional\n(37 etiq., 1,941 ped.)"]
    vals1 = [uk_rev / 1e6, intl_rev / 1e6]
    pcts1 = [metricas["p3_paises"]["uk_pct_ingreso"], metricas["p3_paises"]["internacional_pct_ingreso"]]
    meds1 = [metricas["p3_paises"]["uk_ticket_mediano_gbp"], metricas["p3_paises"]["internacional_ticket_mediano_gbp"]]

    x1 = np.arange(2)
    ax1.bar(x1, vals1, color=[NAVY, TEAL], width=0.52)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(labels1, fontsize=9.0)
    ax1.set_ylim(0, 10.7)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v:.0f}M"))
    ax1.set_ylabel("Ingresos de ventas limpias (£ millones)")
    ax1.set_title("Mercado principal vs. internacional", loc="left", pad=10, color=NAVY)
    ax1.grid(axis="x", visible=False)
    for xi, v, p, m in zip(x1, vals1, pcts1, meds1):
        ax1.text(xi, v + 0.22, f"£{v:.2f}M ({p:.2f}%)\nTicket mediano: £{m:.2f}", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#1E293B")

    # Panel 2: Top 10 internacionales sin UK
    top10 = p3.loc[p3["Country"] != "United Kingdom"].head(10).iloc[::-1].reset_index(drop=True)
    y2 = np.arange(len(top10))
    ax2.barh(y2, top10["ingreso_total_gbp"], color=TEAL, height=0.66)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(top10["Country"], fontsize=9.0)
    ax2.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_gbp_short))
    ax2.set_xlim(0, 495_000)
    ax2.set_xlabel("Ingresos de ventas limpias (£)")
    ax2.set_title("Top 10 mercados internacionales (excl. Reino Unido)", loc="left", pad=10, color=NAVY)
    ax2.grid(axis="y", visible=False)

    for i, row in top10.iterrows():
        val = row["ingreso_total_gbp"]
        pct_i = row["pct_sin_uk"]
        med = row["ticket_mediano_gbp"]
        cli = int(row["clientes_unicos_id"])
        ax2.text(
            val + 5500, i,
            f"£{val/1000:.1f}k ({pct_i:.1f}%) · Med. £{med:.0f} ({cli} cli.)",
            va="center", fontsize=7.6, color="#1E293B",
        )

    sns.despine(fig=fig)
    add_header_footer(
        fig,
        "P3 · Distribución geográfica de ingresos y comparación de ticket mediano",
        "Ventas limpias totales (£10.63M, 38 etiquetas en Country) · Los pedidos internacionales tienen un ticket mediano 41% mayor que UK",
        "Nota: Netherlands (9 clientes, incl. ID 14646: £280.2k) y EIRE (3 clientes) muestran alta concentración. 'Unspecified' (£4.7k) y 'European Community' (£1.3k) quedan etiquetadas aparte en p3_paises.csv.",
    )
    out = OUTPUTS_DIR / "fig_05_p3_paises.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_06_p4_clientes(clientes: pd.DataFrame, metricas: dict) -> Path:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.7))
    fig.subplots_adjust(left=0.07, right=0.96, top=0.81, bottom=0.17, wspace=0.28)

    gasto = clientes["gasto_total_gbp"].values
    med = float(np.median(gasto))
    mean = float(np.mean(gasto))

    # Panel 1: Histograma en escala log10 (muestra todos los 4,338 clientes sin truncar)
    log_g = np.log10(gasto)
    ax1.hist(log_g, bins=36, color=TEAL, edgecolor="white", alpha=0.88)
    ax1.axvline(np.log10(med), color=NAVY, linestyle="-", linewidth=2.0, label=f"Mediana: £{med:,.2f}")
    ax1.axvline(np.log10(mean), color=AMBER, linestyle="--", linewidth=2.0, label=f"Media: £{mean:,.2f}")

    ticks_gbp = [10, 50, 100, 300, 1000, 3000, 10000, 30000, 100000, 300000]
    ax1.set_xticks([np.log10(t) for t in ticks_gbp])
    ax1.set_xticklabels([fmt_gbp_short(t) for t in ticks_gbp], rotation=30, ha="right", fontsize=8.0)
    ax1.set_xlabel("Gasto bruto acumulado por cliente (escala logarítmica, £)")
    ax1.set_ylabel("Número de clientes identificados")
    ax1.set_title("Distribución del gasto total (n = 4,338 clientes)", loc="left", pad=10, color=NAVY)
    ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=GRID_COLOR)

    # Panel 2: Concentracion de gasto por top % clientes + recurrencia
    c_sorted = np.sort(gasto)[::-1]
    cum_pct_rev = np.cumsum(c_sorted) / c_sorted.sum() * 100
    cum_pct_cli = np.arange(1, len(c_sorted) + 1) / len(c_sorted) * 100

    ax2.plot(cum_pct_cli, cum_pct_rev, color=NAVY, linewidth=2.4, label="Gasto acumulado (clientes ordenados)")
    ax2.fill_between(cum_pct_cli, cum_pct_rev, color=BLUE_SOFT, alpha=0.14)
    ax2.plot([0, 100], [0, 100], linestyle="--", color=SLATE, linewidth=1.1, label="Equidad perfecta")

    for pct_x, info, col, dx, dy in [
        (1, metricas["p4_clientes"]["concentracion_top1_pct"], CRIMSON, 8, -2),
        (5, metricas["p4_clientes"]["concentracion_top5_pct"], AMBER, 9, -7),
        (20, metricas["p4_clientes"]["concentracion_top20_pct"], TEAL, 8, -11),
    ]:
        py = info["pct_gasto"]
        ax2.scatter([pct_x], [py], color=col, s=50, zorder=5)
        ax2.annotate(
            f"Top {pct_x}% ({info['clientes']} cli.)\n{py:.1f}% del gasto",
            xy=(pct_x, py),
            xytext=(pct_x + dx, py + dy),
            fontsize=7.9, fontweight="bold", color=col,
            arrowprops=dict(arrowstyle="->", color=col, lw=0.9),
        )

    rec_pct = metricas["p4_clientes"]["tasa_recurrencia_pct"]
    rec_rev = metricas["p4_clientes"]["ingreso_recurrentes_pct"]
    ax2.text(
        0.96, 0.22,
        f"Recurrencia (≥ 2 pedidos):\n{metricas['p4_clientes']['clientes_recurrentes']:,} clientes ({rec_pct:.1f}%)\ngeneran {rec_rev:.1f}% del gasto",
        transform=ax2.transAxes, ha="right", va="bottom", fontsize=8.1, color=NAVY,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=BG_LIGHT, edgecolor=SLATE_LIGHT),
    )

    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 102)
    ax2.set_xlabel("% acumulado de clientes identificados")
    ax2.set_ylabel("% acumulado del gasto (£8.89M)")
    ax2.set_title("Concentración del gasto entre clientes", loc="left", pad=10, color=NAVY)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor=GRID_COLOR)

    sns.despine(fig=fig)
    add_header_footer(
        fig,
        "P4 · Comportamiento y concentración de clientes identificados",
        "Solo registros con CustomerID (392,692 filas, £8.89M, 83.6% del ingreso limpio) · Se excluyen ventas anónimas (£1.74M)",
        "Nota: Las cifras reflejan gasto bruto antes de cancelaciones (p. ej. el cliente 16446 registra £168,472.50 bruto y −£168,469.60 anulado en C581484).",
    )
    out = OUTPUTS_DIR / "fig_06_p4_clientes_distribucion.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_07_p4_cancelaciones(
    canc_top: pd.DataFrame, canc_res: pd.DataFrame, cancel_df: pd.DataFrame
) -> Path:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(14.0, 6.7), gridspec_kw={"width_ratios": [1.55, 1.0]}
    )
    fig.subplots_adjust(left=0.215, right=0.965, top=0.76, bottom=0.16, wspace=0.26)

    # Extraer valores exactos de las dos facturas mayoristas solicitadas
    f_23843 = float(cancel_df.loc[cancel_df["InvoiceNo"] == "C581484", "TotalAmount"].sum())
    f_23166 = float(cancel_df.loc[cancel_df["InvoiceNo"] == "C541433", "TotalAmount"].sum())

    # Panel 1: Top 12 items por importe ANULADO EN VALORES NEGATIVOS (-£)
    top12 = canc_top.head(12).iloc[::-1].reset_index(drop=True)
    y1 = np.arange(len(top12))
    neg_vals = -top12["importe_cancel_abs_gbp"].values
    colors1 = [
        AMBER if cat == "No producto / Ajuste" else (CRIMSON if sc in ("23843", "23166") else CRIMSON_SOFT)
        for cat, sc in zip(top12["ItemCategory"], top12["StockCode"])
    ]
    labels1 = [f"{sc} · {shorten(d, 26)}" for sc, d in zip(top12["StockCode"], top12["CanonicalDescription"])]

    ax1.barh(y1, neg_vals, color=colors1, height=0.66)
    ax1.axvline(0, color="#334155", linewidth=1.0)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(labels1, fontsize=8.0)
    ax1.set_xlim(-315_000, 5_000)
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_gbp_short))
    ax1.set_xlabel("Importe anulado (£ negativos — no son ventas positivas)")
    ax1.set_title("Top 12 ítems por importe cancelado (−£)", loc="left", pad=10, color=NAVY)
    ax1.grid(axis="y", visible=False)

    for i, row in top12.iterrows():
        sc = row["StockCode"]
        nv = -row["importe_cancel_abs_gbp"]
        txt = f"−£{abs(nv)/1000:.1f}k"
        if sc == "23843":
            txt = f"−£168,469.60 (C581484)"
        elif sc == "23166":
            txt = f"−£{abs(nv):,.2f} (C541433: −£77,183.60)"
        ax1.text(
            nv - 3500, i, txt,
            va="center", ha="right", fontsize=7.0 if sc == "23166" else 7.3,
            fontweight="bold" if sc in ("23843", "23166") else "normal",
            color=CRIMSON if sc in ("23843", "23166") else "#1E293B",
        )

    # Panel 2: Descomposicion de las cancelaciones totales (-£893,979.73) en valores negativos
    tot_canc = float(canc_res.loc[canc_res["segmento"] == "Total cancelaciones (C*)", "importe_gbp"].iloc[0])
    nonp_canc = float(canc_res.loc[canc_res["segmento"] == "De categoría No producto / Ajuste", "importe_gbp"].iloc[0])
    prod_canc = float(canc_res.loc[canc_res["segmento"] == "De categoría Producto", "importe_gbp"].iloc[0])
    other_prod_canc = prod_canc - (f_23843 + f_23166)

    comps = [
        "No producto /\nAjuste\n(AMAZONFEE, M…)",
        "23843\n(C581484,\n2011-12)",
        "23166\n(C541433,\n2011-01)",
        "Resto de\nProducto\n(otros cód.)",
    ]
    c_vals = [nonp_canc, f_23843, f_23166, other_prod_canc]
    c_cols = [AMBER, CRIMSON, CRIMSON, CRIMSON_SOFT]

    x2 = np.arange(len(comps))
    ax2.bar(x2, c_vals, color=c_cols, width=0.58)
    ax2.axhline(0, color="#334155", linewidth=1.0)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(comps, fontsize=7.9)
    ax2.set_ylim(-515_000, 15_000)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_gbp_short))
    ax2.set_ylabel("Importe anulado (£ negativos)")
    ax2.set_title("Desglose total (−£893,979.73)", loc="left", pad=10, color=NAVY)
    ax2.grid(axis="x", visible=False)

    for xi, cv in zip(x2, c_vals):
        pct = cv / tot_canc * 100
        ax2.text(
            xi, cv - 10_000,
            f"−£{abs(cv):,.0f}\n({pct:.1f}%)",
            ha="center", va="top", fontsize=7.6, fontweight="bold",
            color=CRIMSON if xi in (1, 2) else "#1E293B",
        )

    from matplotlib.patches import Patch

    legend_items = [
        Patch(facecolor=CRIMSON, label="Cancelación mayorista destacada (23843 / 23166)"),
        Patch(facecolor=CRIMSON_SOFT, label="Otras cancelaciones de Producto"),
        Patch(facecolor=AMBER, label="No producto / Ajuste (AMAZONFEE, M, POST…)"),
    ]
    fig.legend(handles=legend_items, loc="upper center", bbox_to_anchor=(0.55, 0.88), ncol=3, frameon=False, fontsize=8.3)

    sns.despine(fig=fig)
    add_header_footer(
        fig,
        "P4 · Operaciones anuladas y cancelaciones (prefijo C, valores negativos)",
        "Total anulado: −£893,979.73 (9,251 filas, 3,836 facturas) · 'No producto / Ajuste' explica el 46.8% del total",
        "Las dos cancelaciones mayoristas puntuales — 23843 (C581484: −£168,469.60) y 23166 (C541433: −£77,183.60) — suman −£245,653.20 (51.6% de las cancelaciones de Producto).",
    )
    out = OUTPUTS_DIR / "fig_07_p4_cancelaciones.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def main() -> None:
    setup_style()

    metricas = json.loads((OUTPUTS_DIR / "metricas_resumen.json").read_text(encoding="utf-8"))
    resumen = pd.read_csv(OUTPUTS_DIR / "resumen_limpieza.csv")
    p1_m = pd.read_csv(OUTPUTS_DIR / "p1_mensual.csv")
    p1_dow = pd.read_csv(OUTPUTS_DIR / "p1_dia_semana.csv")
    p1_hm = pd.read_csv(OUTPUTS_DIR / "p1_heatmap_dia_hora.csv", index_col=0)
    top_rev = pd.read_csv(OUTPUTS_DIR / "p2_top_productos_ingreso.csv")
    top_qty = pd.read_csv(OUTPUTS_DIR / "p2_top_productos_unidades.csv")
    pareto = pd.read_csv(OUTPUTS_DIR / "p2_pareto_productos.csv")
    p3 = pd.read_csv(OUTPUTS_DIR / "p3_paises.csv")
    clientes = pd.read_csv(OUTPUTS_DIR / "p4_clientes.csv")
    canc_top = pd.read_csv(OUTPUTS_DIR / "p4_cancelaciones_top_productos.csv")
    canc_res = pd.read_csv(OUTPUTS_DIR / "p4_resumen_cancelaciones.csv")
    cancel_df = pd.read_csv(
        CLEAN_DIR / "cancelaciones.csv", dtype={"InvoiceNo": "string", "StockCode": "string"}
    )

    # Verificar los dos valores mayoristas exactos antes de graficar
    c_23843 = float(cancel_df.loc[cancel_df["InvoiceNo"] == "C581484", "TotalAmount"].sum())
    c_23166 = float(cancel_df.loc[cancel_df["InvoiceNo"] == "C541433", "TotalAmount"].sum())
    assert abs(c_23843 - (-168469.60)) < 0.01, f"Valor inesperado C581484: {c_23843}"
    assert abs(c_23166 - (-77183.60)) < 0.01, f"Valor inesperado C541433: {c_23166}"

    generated = [
        fig_00_limpieza(resumen, metricas),
        fig_01_p1_mensual(p1_m),
        fig_02_p1_dia_hora(p1_dow, p1_hm),
        fig_03_p2_top_productos(top_rev, top_qty),
        fig_04_p2_pareto(pareto, metricas),
        fig_05_p3_paises(p3, metricas),
        fig_06_p4_clientes(clientes, metricas),
        fig_07_p4_cancelaciones(canc_top, canc_res, cancel_df),
    ]

    print(f"=== ETAPA 3 COMPLETADA ({len(generated)} graficos PNG) ===")
    for p in generated:
        print(f"  {p.name}: {p.stat().st_size:,} bytes")
    print(f"Verificacion cancelaciones mayoristas: C581484 (23843) = £{c_23843:,.2f} | C541433 (23166) = £{c_23166:,.2f}")


if __name__ == "__main__":
    main()
