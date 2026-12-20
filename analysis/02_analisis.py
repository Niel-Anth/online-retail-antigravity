"""Etapa 2: Analisis estadistico descriptivo y exploratorio (P1-P4).

Lee exclusivamente los archivos definitivos de data/clean/:
  - data/clean/ventas_limpias.csv
  - data/clean/cancelaciones.csv
  - data/clean/excluidos_auditoria.csv (solo verificacion de conciliacion)

Genera tablas CSV y metricas_resumen.json en outputs/.
No genera graficos (Etapa 3) ni modifica docs/ (Etapa 4).
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "clean"
OUTPUTS_DIR = ROOT / "outputs"

DAY_ORDER_ES = [
    "Lunes",
    "Martes",
    "Miércoles",
    "Jueves",
    "Viernes",
    "Sábado",
    "Domingo",
]


def describe_series(s: pd.Series, grupo: str, variable: str) -> dict:
    s_clean = pd.to_numeric(s, errors="raise").dropna()
    q10, q25, q50, q75, q90, q99 = np.percentile(s_clean, [10, 25, 50, 75, 90, 99])
    return {
        "grupo": grupo,
        "variable": variable,
        "n": int(s_clean.size),
        "media": round(float(s_clean.mean()), 4),
        "desv_est": round(float(s_clean.std(ddof=1)), 4),
        "min": round(float(s_clean.min()), 4),
        "p10": round(float(q10), 4),
        "p25": round(float(q25), 4),
        "mediana": round(float(q50), 4),
        "p75": round(float(q75), 4),
        "p90": round(float(q90), 4),
        "p99": round(float(q99), 4),
        "max": round(float(s_clean.max()), 4),
        "iqr": round(float(q75 - q25), 4),
    }


def main() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    str_cols = {
        "InvoiceNo": "string",
        "StockCode": "string",
        "Description": "string",
        "CanonicalDescription": "string",
        "ItemCategory": "string",
        "ItemSubcategory": "string",
        "ItemObservation": "string",
        "Country": "string",
        "YearMonth": "string",
        "Date": "string",
        "DayOfWeek": "string",
    }
    v = pd.read_csv(CLEAN_DIR / "ventas_limpias.csv", dtype=str_cols, parse_dates=["InvoiceDate"])
    c = pd.read_csv(CLEAN_DIR / "cancelaciones.csv", dtype=str_cols, parse_dates=["InvoiceDate"])
    e = pd.read_csv(
        CLEAN_DIR / "excluidos_auditoria.csv",
        dtype={
            "InvoiceNo": "string",
            "StockCode": "string",
            "Description": "string",
            "Country": "string",
            "ItemCategory": "string",
            "ItemSubcategory": "string",
            "ItemObservation": "string",
            "motivo_exclusion": "string",
        },
    )

    # Tipado seguro
    v["CustomerID"] = pd.to_numeric(v["CustomerID"], errors="coerce").astype("Int64")
    c["CustomerID"] = pd.to_numeric(c["CustomerID"], errors="coerce").astype("Int64")
    v["TotalAmount"] = v["Quantity"] * v["UnitPrice"]
    c["TotalAmount"] = c["Quantity"] * c["UnitPrice"]
    e["TotalAmount"] = e["Quantity"] * e["UnitPrice"]

    # Verificar precondiciones de Etapa 1
    allowed_cats = {"Producto", "No producto / Ajuste"}
    assert set(v["ItemCategory"].unique()) == allowed_cats
    assert (v["Quantity"] > 0).all() and (v["UnitPrice"] > 0).all()
    assert (c["Quantity"] < 0).all()
    assert len(v) + len(c) + len(e) == 541909
    raw_net_check = v["TotalAmount"].sum() + c["TotalAmount"].sum() + e["TotalAmount"].sum()
    assert abs(raw_net_check - 9747747.93) < 0.01

    total_ventas_gbp = float(v["TotalAmount"].sum())
    total_cancel_gbp = float(c["TotalAmount"].sum())
    total_neto_post_limpieza = total_ventas_gbp + total_cancel_gbp

    v_prod = v.loc[v["ItemCategory"] == "Producto"].copy()
    v_nonp = v.loc[v["ItemCategory"] == "No producto / Ajuste"].copy()
    v_cust = v.loc[v["HasCustomerID"]].copy()
    v_anon = v.loc[~v["HasCustomerID"]].copy()

    total_prod_gbp = float(v_prod["TotalAmount"].sum())
    total_nonp_gbp = float(v_nonp["TotalAmount"].sum())
    total_cust_gbp = float(v_cust["TotalAmount"].sum())
    total_anon_gbp = float(v_anon["TotalAmount"].sum())

    # ------------------------------------------------------------------
    # 0. ESTADISTICA DESCRIPTIVA
    # ------------------------------------------------------------------
    ped_all = v.groupby("InvoiceNo").agg(
        valor_pedido_gbp=("TotalAmount", "sum"),
        unidades_pedido=("Quantity", "sum"),
        lineas_pedido=("StockCode", "size"),
    )
    ped_prod = v_prod.groupby("InvoiceNo").agg(
        valor_pedido_gbp=("TotalAmount", "sum"),
        unidades_pedido=("Quantity", "sum"),
        lineas_pedido=("StockCode", "size"),
    )

    # Agregacion por cliente identificado (reutilizada en P4)
    c_cust_agg = (
        c.loc[c["HasCustomerID"]]
        .groupby("CustomerID")
        .agg(
            cancelaciones_facturas=("InvoiceNo", "nunique"),
            cancelaciones_gbp=("TotalAmount", "sum"),
        )
    )
    cust_orders = v_cust.groupby(["CustomerID", "InvoiceNo"])["TotalAmount"].sum().reset_index()
    cust_ticket = (
        cust_orders.groupby("CustomerID")["TotalAmount"]
        .agg(ticket_promedio_gbp="mean", ticket_mediano_gbp="median")
    )
    cust_country = (
        v_cust.groupby("CustomerID")["Country"]
        .agg(lambda s: s.value_counts().index[0])
        .rename("pais_principal")
    )
    clientes = (
        v_cust.groupby("CustomerID")
        .agg(
            pedidos_unicos=("InvoiceNo", "nunique"),
            lineas=("StockCode", "size"),
            unidades_totales=("Quantity", "sum"),
            productos_distintos=("StockCode", "nunique"),
            gasto_total_gbp=("TotalAmount", "sum"),
            primera_compra=("InvoiceDate", "min"),
            ultima_compra=("InvoiceDate", "max"),
        )
        .join(cust_ticket)
        .join(cust_country)
        .join(c_cust_agg)
        .reset_index()
    )
    clientes["cancelaciones_facturas"] = clientes["cancelaciones_facturas"].fillna(0).astype(int)
    clientes["cancelaciones_gbp"] = clientes["cancelaciones_gbp"].fillna(0.0)
    clientes["dias_entre_primera_ultima"] = (
        clientes["ultima_compra"] - clientes["primera_compra"]
    ).dt.days
    clientes["es_recurrente"] = clientes["pedidos_unicos"] >= 2
    clientes["tasa_cancelacion_pct"] = (
        clientes["cancelaciones_gbp"].abs() / clientes["gasto_total_gbp"] * 100
    ).round(2)
    clientes = clientes.sort_values("gasto_total_gbp", ascending=False)

    desc_rows = [
        describe_series(v["Quantity"], "Línea (ventas limpias total)", "Quantity"),
        describe_series(v["UnitPrice"], "Línea (ventas limpias total)", "UnitPrice (£)"),
        describe_series(v["TotalAmount"], "Línea (ventas limpias total)", "TotalAmount (£)"),
        describe_series(v_prod["Quantity"], "Línea (solo Producto)", "Quantity"),
        describe_series(v_prod["UnitPrice"], "Línea (solo Producto)", "UnitPrice (£)"),
        describe_series(v_prod["TotalAmount"], "Línea (solo Producto)", "TotalAmount (£)"),
        describe_series(ped_all["valor_pedido_gbp"], "Pedido (ventas limpias total)", "valor_pedido (£)"),
        describe_series(ped_all["unidades_pedido"], "Pedido (ventas limpias total)", "unidades_pedido"),
        describe_series(ped_all["lineas_pedido"], "Pedido (ventas limpias total)", "lineas_pedido"),
        describe_series(ped_prod["valor_pedido_gbp"], "Pedido (solo Producto)", "valor_pedido (£)"),
        describe_series(ped_prod["unidades_pedido"], "Pedido (solo Producto)", "unidades_pedido"),
        describe_series(ped_prod["lineas_pedido"], "Pedido (solo Producto)", "lineas_pedido"),
        describe_series(clientes["gasto_total_gbp"], "Cliente identificado (P4)", "gasto_total (£)"),
        describe_series(clientes["pedidos_unicos"], "Cliente identificado (P4)", "pedidos_unicos"),
        describe_series(clientes["ticket_promedio_gbp"], "Cliente identificado (P4)", "ticket_promedio (£)"),
        describe_series(clientes["unidades_totales"], "Cliente identificado (P4)", "unidades_totales"),
        describe_series(clientes["productos_distintos"], "Cliente identificado (P4)", "productos_distintos"),
    ]
    df_desc = pd.DataFrame(desc_rows)
    df_desc.to_csv(OUTPUTS_DIR / "estadistica_descriptiva.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------
    # P1: EVOLUCION TEMPORAL
    # ------------------------------------------------------------------
    inv_month = (
        v.groupby(["YearMonth", "InvoiceNo"])["TotalAmount"].sum().reset_index()
        .groupby("YearMonth")["TotalAmount"]
        .agg(ticket_promedio_gbp="mean", ticket_mediano_gbp="median")
    )
    m_all = v.groupby("YearMonth").agg(
        filas=("InvoiceNo", "size"),
        facturas_unicas=("InvoiceNo", "nunique"),
        clientes_unicos_id=("CustomerID", lambda s: int(s.dropna().nunique())),
        unidades=("Quantity", "sum"),
        ingreso_ventas_gbp=("TotalAmount", "sum"),
        is_partial_month=("IsPartialMonth", "any"),
    )
    m_prod = v_prod.groupby("YearMonth")["TotalAmount"].sum().rename("ingreso_producto_gbp")
    m_nonp = v_nonp.groupby("YearMonth")["TotalAmount"].sum().rename("ingreso_no_producto_gbp")
    m_canc = c.groupby("YearMonth").agg(
        cancelaciones_filas=("InvoiceNo", "size"),
        cancelaciones_facturas=("InvoiceNo", "nunique"),
        cancelaciones_gbp=("TotalAmount", "sum"),
    )

    p1_m = (
        m_all.join(m_prod, how="left")
        .join(m_nonp, how="left")
        .join(m_canc, how="left")
        .join(inv_month, how="left")
        .reset_index()
        .sort_values("YearMonth")
    )
    for col in ["ingreso_producto_gbp", "ingreso_no_producto_gbp", "cancelaciones_gbp"]:
        p1_m[col] = p1_m[col].fillna(0.0)
    for col in ["cancelaciones_filas", "cancelaciones_facturas"]:
        p1_m[col] = p1_m[col].fillna(0).astype(int)
    p1_m["ingreso_neto_gbp"] = p1_m["ingreso_ventas_gbp"] + p1_m["cancelaciones_gbp"]
    p1_m["tasa_cancelacion_pct"] = (
        p1_m["cancelaciones_gbp"].abs() / p1_m["ingreso_ventas_gbp"] * 100
    )

    # Variacion intermensual solo entre meses completos
    p1_m["mom_pct_ventas"] = p1_m["ingreso_ventas_gbp"].pct_change() * 100
    p1_m["mom_pct_neto"] = p1_m["ingreso_neto_gbp"].pct_change() * 100
    p1_m.loc[p1_m["is_partial_month"], ["mom_pct_ventas", "mom_pct_neto"]] = np.nan

    for col in [
        "ingreso_ventas_gbp",
        "ingreso_producto_gbp",
        "ingreso_no_producto_gbp",
        "cancelaciones_gbp",
        "ingreso_neto_gbp",
        "ticket_promedio_gbp",
        "ticket_mediano_gbp",
        "tasa_cancelacion_pct",
        "mom_pct_ventas",
        "mom_pct_neto",
    ]:
        p1_m[col] = p1_m[col].round(2)
    p1_m.to_csv(OUTPUTS_DIR / "p1_mensual.csv", index=False, encoding="utf-8")

    # Dia de semana (incluir los 7 dias para mostrar si Sabado = 0)
    inv_dow = (
        v.groupby(["DayOfWeek", "InvoiceNo"])["TotalAmount"].sum().reset_index()
        .groupby("DayOfWeek")["TotalAmount"]
        .agg(ticket_promedio_gbp="mean", ticket_mediano_gbp="median")
    )
    p1_dow = (
        v.groupby("DayOfWeek")
        .agg(
            filas=("InvoiceNo", "size"),
            facturas_unicas=("InvoiceNo", "nunique"),
            unidades=("Quantity", "sum"),
            ingreso_ventas_gbp=("TotalAmount", "sum"),
        )
        .join(inv_dow)
        .reindex(DAY_ORDER_ES)
        .reset_index()
    )
    for col in ["filas", "facturas_unicas", "unidades"]:
        p1_dow[col] = p1_dow[col].fillna(0).astype(int)
    p1_dow["ingreso_ventas_gbp"] = p1_dow["ingreso_ventas_gbp"].fillna(0.0).round(2)
    p1_dow["pct_ingreso"] = (p1_dow["ingreso_ventas_gbp"] / total_ventas_gbp * 100).round(2)
    p1_dow["ticket_promedio_gbp"] = p1_dow["ticket_promedio_gbp"].round(2)
    p1_dow["ticket_mediano_gbp"] = p1_dow["ticket_mediano_gbp"].round(2)
    p1_dow.to_csv(OUTPUTS_DIR / "p1_dia_semana.csv", index=False, encoding="utf-8")

    # Hora del dia
    p1_h = (
        v.groupby("Hour")
        .agg(
            filas=("InvoiceNo", "size"),
            facturas_unicas=("InvoiceNo", "nunique"),
            unidades=("Quantity", "sum"),
            ingreso_ventas_gbp=("TotalAmount", "sum"),
        )
        .reset_index()
        .sort_values("Hour")
    )
    p1_h["pct_ingreso"] = (p1_h["ingreso_ventas_gbp"] / total_ventas_gbp * 100).round(2)
    p1_h["ingreso_ventas_gbp"] = p1_h["ingreso_ventas_gbp"].round(2)
    p1_h.to_csv(OUTPUTS_DIR / "p1_hora.csv", index=False, encoding="utf-8")

    # Matriz heatmap dia x hora
    p1_hm = (
        v.pivot_table(
            index="DayOfWeek",
            columns="Hour",
            values="TotalAmount",
            aggfunc="sum",
            fill_value=0.0,
        )
        .reindex([d for d in DAY_ORDER_ES if d in v["DayOfWeek"].unique()])
        .round(2)
    )
    p1_hm.to_csv(OUTPUTS_DIR / "p1_heatmap_dia_hora.csv", encoding="utf-8")

    # ------------------------------------------------------------------
    # P2: PRODUCTOS Y PARETO (EXCLUYE "No producto / Ajuste")
    # ------------------------------------------------------------------
    p2_cat = (
        v.groupby("ItemCategory")
        .agg(
            filas=("StockCode", "size"),
            codigos_unicos=("StockCode", "nunique"),
            facturas_con_categoria=("InvoiceNo", "nunique"),
            unidades=("Quantity", "sum"),
            ingreso_gbp=("TotalAmount", "sum"),
        )
        .reset_index()
        .sort_values("ingreso_gbp", ascending=False)
    )
    p2_cat["pct_filas"] = (p2_cat["filas"] / len(v) * 100).round(2)
    p2_cat["pct_ingreso"] = (p2_cat["ingreso_gbp"] / total_ventas_gbp * 100).round(2)
    p2_cat["ingreso_gbp"] = p2_cat["ingreso_gbp"].round(2)
    p2_cat.to_csv(OUTPUTS_DIR / "p2_categorias_resumen.csv", index=False, encoding="utf-8")

    p2_subcat = (
        v.groupby(["ItemCategory", "ItemSubcategory"])
        .agg(
            filas=("StockCode", "size"),
            codigos_unicos=("StockCode", "nunique"),
            unidades=("Quantity", "sum"),
            ingreso_gbp=("TotalAmount", "sum"),
        )
        .reset_index()
        .sort_values(["ItemCategory", "ingreso_gbp"], ascending=[False, False])
    )
    p2_subcat["pct_ingreso_total"] = (p2_subcat["ingreso_gbp"] / total_ventas_gbp * 100).round(4)
    p2_subcat["ingreso_gbp"] = p2_subcat["ingreso_gbp"].round(4)
    p2_subcat.to_csv(OUTPUTS_DIR / "p2_subcategorias_resumen.csv", index=False, encoding="utf-8")

    # Ranking exclusivamente sobre ItemCategory == "Producto"
    prod_agg = (
        v_prod.groupby(["StockCode", "CanonicalDescription"], dropna=False)
        .agg(
            filas=("InvoiceNo", "size"),
            facturas_unicas=("InvoiceNo", "nunique"),
            unidades=("Quantity", "sum"),
            ingreso_gbp=("TotalAmount", "sum"),
            precio_promedio=("UnitPrice", "mean"),
            precio_mediano=("UnitPrice", "median"),
        )
        .reset_index()
        .sort_values("ingreso_gbp", ascending=False)
        .reset_index(drop=True)
    )
    prod_agg["rank_ingreso"] = prod_agg.index + 1
    prod_agg["pct_ingreso_producto"] = prod_agg["ingreso_gbp"] / total_prod_gbp * 100
    prod_agg["pct_acumulado_ingreso"] = prod_agg["pct_ingreso_producto"].cumsum()
    prod_agg["pct_codigos_acumulado"] = prod_agg["rank_ingreso"] / len(prod_agg) * 100
    total_prod_units = int(prod_agg["unidades"].sum())
    prod_agg["pct_unidades_producto"] = prod_agg["unidades"] / total_prod_units * 100

    # Comprobar 0 codigos no-producto en el ranking
    assert prod_agg["StockCode"].isin(v_nonp["StockCode"].unique()).sum() == 0

    prod_out = prod_agg.copy()
    for col in [
        "ingreso_gbp",
        "precio_promedio",
        "precio_mediano",
        "pct_ingreso_producto",
        "pct_acumulado_ingreso",
        "pct_codigos_acumulado",
        "pct_unidades_producto",
    ]:
        prod_out[col] = prod_out[col].round(4)
    prod_out.to_csv(OUTPUTS_DIR / "p2_pareto_productos.csv", index=False, encoding="utf-8")

    top15_rev = prod_out.head(15).copy()
    top15_rev.to_csv(OUTPUTS_DIR / "p2_top_productos_ingreso.csv", index=False, encoding="utf-8")

    top15_units = prod_out.sort_values("unidades", ascending=False).head(15).copy()
    top15_units["rank_unidades"] = np.arange(1, len(top15_units) + 1)
    top15_units.to_csv(OUTPUTS_DIR / "p2_top_productos_unidades.csv", index=False, encoding="utf-8")

    def _pareto_threshold(df_sorted: pd.DataFrame, col_cum: str, pct: float) -> dict:
        idx = int(df_sorted[df_sorted[col_cum] >= pct].index[0])
        count = idx + 1
        return {
            "codigos": count,
            "pct_codigos": round(count / len(df_sorted) * 100, 2),
        }

    pareto_50 = _pareto_threshold(prod_agg, "pct_acumulado_ingreso", 50.0)
    pareto_80 = _pareto_threshold(prod_agg, "pct_acumulado_ingreso", 80.0)
    pareto_90 = _pareto_threshold(prod_agg, "pct_acumulado_ingreso", 90.0)

    # ------------------------------------------------------------------
    # P3: MERCADOS / PAISES
    # ------------------------------------------------------------------
    inv_country = (
        v.groupby(["Country", "InvoiceNo"])["TotalAmount"].sum().reset_index()
        .groupby("Country")["TotalAmount"]
        .agg(ticket_promedio_gbp="mean", ticket_mediano_gbp="median")
    )
    c_country = c.groupby("Country").agg(
        cancelaciones_filas=("InvoiceNo", "size"),
        cancelaciones_facturas=("InvoiceNo", "nunique"),
        cancelaciones_gbp=("TotalAmount", "sum"),
    )
    p3 = (
        v.groupby("Country")
        .agg(
            filas=("InvoiceNo", "size"),
            facturas_unicas=("InvoiceNo", "nunique"),
            clientes_unicos_id=("CustomerID", lambda s: int(s.dropna().nunique())),
            unidades=("Quantity", "sum"),
            ingreso_total_gbp=("TotalAmount", "sum"),
        )
        .join(v_prod.groupby("Country")["TotalAmount"].sum().rename("ingreso_producto_gbp"), how="left")
        .join(v_nonp.groupby("Country")["TotalAmount"].sum().rename("ingreso_no_producto_gbp"), how="left")
        .join(inv_country, how="left")
        .join(c_country, how="left")
        .reset_index()
        .sort_values("ingreso_total_gbp", ascending=False)
        .reset_index(drop=True)
    )
    for col in ["ingreso_producto_gbp", "ingreso_no_producto_gbp", "cancelaciones_gbp"]:
        p3[col] = p3[col].fillna(0.0)
    for col in ["cancelaciones_filas", "cancelaciones_facturas"]:
        p3[col] = p3[col].fillna(0).astype(int)

    uk_rev = float(p3.loc[p3["Country"] == "United Kingdom", "ingreso_total_gbp"].sum())
    non_uk_rev = total_ventas_gbp - uk_rev
    p3["pct_ingreso_total"] = (p3["ingreso_total_gbp"] / total_ventas_gbp * 100).round(2)
    p3["pct_sin_uk"] = np.where(
        p3["Country"] == "United Kingdom",
        np.nan,
        (p3["ingreso_total_gbp"] / non_uk_rev * 100).round(2),
    )
    p3["tasa_cancelacion_pct"] = (p3["cancelaciones_gbp"].abs() / p3["ingreso_total_gbp"] * 100).round(2)
    p3["ingreso_neto_gbp"] = (p3["ingreso_total_gbp"] + p3["cancelaciones_gbp"]).round(2)
    p3["etiqueta_especial"] = p3["Country"].map(
        {
            "United Kingdom": "Mercado principal",
            "Unspecified": "Etiqueta no-país",
            "European Community": "Etiqueta regional",
        }
    ).fillna("País internacional")
    for col in [
        "ingreso_total_gbp",
        "ingreso_producto_gbp",
        "ingreso_no_producto_gbp",
        "ticket_promedio_gbp",
        "ticket_mediano_gbp",
        "cancelaciones_gbp",
    ]:
        p3[col] = p3[col].round(2)
    p3.to_csv(OUTPUTS_DIR / "p3_paises.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------
    # P4: CLIENTES IDENTIFICADOS (HasCustomerID == True) Y CANCELACIONES
    # ------------------------------------------------------------------
    clientes_out = clientes.copy()
    for col in ["gasto_total_gbp", "ticket_promedio_gbp", "ticket_mediano_gbp", "cancelaciones_gbp"]:
        clientes_out[col] = clientes_out[col].round(2)
    clientes_out["primera_compra"] = clientes_out["primera_compra"].dt.strftime("%Y-%m-%d")
    clientes_out["ultima_compra"] = clientes_out["ultima_compra"].dt.strftime("%Y-%m-%d")
    clientes_out.to_csv(OUTPUTS_DIR / "p4_clientes.csv", index=False, encoding="utf-8")

    n_cust = len(clientes)
    rec_mask = clientes["es_recurrente"]
    n_rec = int(rec_mask.sum())
    rev_rec = float(clientes.loc[rec_mask, "gasto_total_gbp"].sum())
    n_one = n_cust - n_rec
    rev_one = float(clientes.loc[~rec_mask, "gasto_total_gbp"].sum())

    def _top_cust_share(pct: float) -> dict:
        k = max(1, int(np.ceil(n_cust * pct / 100.0)))
        share = float(clientes.head(k)["gasto_total_gbp"].sum() / total_cust_gbp * 100)
        return {"clientes": k, "pct_gasto": round(share, 2)}

    top1_c = _top_cust_share(1)
    top5_c = _top_cust_share(5)
    top10_c = _top_cust_share(10)
    top20_c = _top_cust_share(20)

    p4_resumen = pd.DataFrame(
        [
            ("Ventas con CustomerID (base P4)", len(v_cust), v_cust["InvoiceNo"].nunique(), n_cust, round(total_cust_gbp, 2), round(total_cust_gbp / total_ventas_gbp * 100, 2)),
            ("Ventas sin CustomerID (excluidas de P4)", len(v_anon), v_anon["InvoiceNo"].nunique(), 0, round(total_anon_gbp, 2), round(total_anon_gbp / total_ventas_gbp * 100, 2)),
            ("Clientes recurrentes (>= 2 pedidos)", int(v_cust["CustomerID"].isin(clientes.loc[rec_mask, "CustomerID"]).sum()), int(clientes.loc[rec_mask, "pedidos_unicos"].sum()), n_rec, round(rev_rec, 2), round(rev_rec / total_cust_gbp * 100, 2)),
            ("Clientes compra única (1 pedido)", int(v_cust["CustomerID"].isin(clientes.loc[~rec_mask, "CustomerID"]).sum()), int(clientes.loc[~rec_mask, "pedidos_unicos"].sum()), n_one, round(rev_one, 2), round(rev_one / total_cust_gbp * 100, 2)),
        ],
        columns=["segmento", "filas", "facturas_unicas", "clientes_unicos", "ingreso_gbp", "pct_sobre_base"],
    )
    p4_resumen.to_csv(OUTPUTS_DIR / "p4_clientes_resumen.csv", index=False, encoding="utf-8")

    # Resumen de cancelaciones
    c_cust = c.loc[c["HasCustomerID"]]
    c_anon = c.loc[~c["HasCustomerID"]]
    c_prod = c.loc[c["ItemCategory"] == "Producto"]
    c_nonp = c.loc[c["ItemCategory"] == "No producto / Ajuste"]
    p4_canc_res = pd.DataFrame(
        [
            ("Total cancelaciones (C*)", len(c), c["InvoiceNo"].nunique(), int(c["Quantity"].abs().sum()), round(total_cancel_gbp, 2), round(abs(total_cancel_gbp) / total_ventas_gbp * 100, 2)),
            ("Con CustomerID", len(c_cust), c_cust["InvoiceNo"].nunique(), int(c_cust["Quantity"].abs().sum()), round(float(c_cust["TotalAmount"].sum()), 2), round(abs(float(c_cust["TotalAmount"].sum())) / total_cust_gbp * 100, 2)),
            ("Sin CustomerID", len(c_anon), c_anon["InvoiceNo"].nunique(), int(c_anon["Quantity"].abs().sum()), round(float(c_anon["TotalAmount"].sum()), 2), round(abs(float(c_anon["TotalAmount"].sum())) / total_anon_gbp * 100, 2)),
            ("De categoría Producto", len(c_prod), c_prod["InvoiceNo"].nunique(), int(c_prod["Quantity"].abs().sum()), round(float(c_prod["TotalAmount"].sum()), 2), round(abs(float(c_prod["TotalAmount"].sum())) / total_prod_gbp * 100, 2)),
            ("De categoría No producto / Ajuste", len(c_nonp), c_nonp["InvoiceNo"].nunique(), int(c_nonp["Quantity"].abs().sum()), round(float(c_nonp["TotalAmount"].sum()), 2), round(abs(float(c_nonp["TotalAmount"].sum())) / total_nonp_gbp * 100, 2)),
        ],
        columns=["segmento", "filas", "facturas_cancel", "unidades_abs", "importe_gbp", "pct_vs_ventas_segmento"],
    )
    p4_canc_res.to_csv(OUTPUTS_DIR / "p4_resumen_cancelaciones.csv", index=False, encoding="utf-8")

    p4_canc_top = (
        c.groupby(["StockCode", "CanonicalDescription", "ItemCategory"], dropna=False)
        .agg(
            filas_cancel=("InvoiceNo", "size"),
            facturas_cancel=("InvoiceNo", "nunique"),
            unidades_cancel_abs=("Quantity", lambda s: int(s.abs().sum())),
            importe_cancel_abs_gbp=("TotalAmount", lambda s: float(s.abs().sum())),
        )
        .reset_index()
        .sort_values("importe_cancel_abs_gbp", ascending=False)
        .head(15)
    )
    p4_canc_top["pct_total_cancelaciones"] = (
        p4_canc_top["importe_cancel_abs_gbp"] / abs(total_cancel_gbp) * 100
    ).round(2)
    p4_canc_top["importe_cancel_abs_gbp"] = p4_canc_top["importe_cancel_abs_gbp"].round(2)
    p4_canc_top.to_csv(OUTPUTS_DIR / "p4_cancelaciones_top_productos.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------
    # VERIFICACIONES INTERNAS DE CONCILIACION
    # ------------------------------------------------------------------
    assert abs(p1_m["ingreso_ventas_gbp"].sum() - total_ventas_gbp) < 0.1
    assert abs(p1_dow["ingreso_ventas_gbp"].sum() - total_ventas_gbp) < 0.1
    assert abs(p1_h["ingreso_ventas_gbp"].sum() - total_ventas_gbp) < 0.1
    assert abs(prod_agg["ingreso_gbp"].sum() - total_prod_gbp) < 0.01
    assert abs(p3["ingreso_total_gbp"].sum() - total_ventas_gbp) < 0.5
    assert abs(clientes["gasto_total_gbp"].sum() - total_cust_gbp) < 0.01
    assert abs(p1_m["cancelaciones_gbp"].sum() - total_cancel_gbp) < 0.1
    assert abs(p3["cancelaciones_gbp"].sum() - total_cancel_gbp) < 0.5

    # Mes pico y mes valle (excluyendo 2011-12 parcial)
    p1_full = p1_m.loc[~p1_m["is_partial_month"]]
    best_m = p1_full.loc[p1_full["ingreso_ventas_gbp"].idxmax()]
    worst_m = p1_full.loc[p1_full["ingreso_ventas_gbp"].idxmin()]
    best_dow = p1_dow.loc[p1_dow["ingreso_ventas_gbp"].idxmax()]
    best_hour = p1_h.loc[p1_h["ingreso_ventas_gbp"].idxmax()]

    # Ticket mediano/promedio global
    inv_non_uk = v.loc[v["Country"] != "United Kingdom"].groupby("InvoiceNo")["TotalAmount"].sum()
    inv_uk = v.loc[v["Country"] == "United Kingdom"].groupby("InvoiceNo")["TotalAmount"].sum()

    metricas = {
        "generado_en": datetime.now().isoformat(timespec="seconds"),
        "fuente_datos": "data/clean/ (Etapa 1 definitiva)",
        "totales": {
            "filas_raw_conciliadas": int(len(v) + len(c) + len(e)),
            "ingreso_neto_raw_gbp": round(float(raw_net_check), 2),
            "ventas_limpias_filas": int(len(v)),
            "ventas_limpias_facturas": int(v["InvoiceNo"].nunique()),
            "ventas_limpias_unidades": int(v["Quantity"].sum()),
            "ventas_limpias_ingreso_gbp": round(total_ventas_gbp, 2),
            "producto_filas": int(len(v_prod)),
            "producto_codigos_unicos": int(v_prod["StockCode"].nunique()),
            "producto_ingreso_gbp": round(total_prod_gbp, 2),
            "producto_pct_ingreso": round(total_prod_gbp / total_ventas_gbp * 100, 2),
            "no_producto_filas": int(len(v_nonp)),
            "no_producto_codigos_unicos": int(v_nonp["StockCode"].nunique()),
            "no_producto_ingreso_gbp": round(total_nonp_gbp, 2),
            "no_producto_pct_ingreso": round(total_nonp_gbp / total_ventas_gbp * 100, 2),
            "cancelaciones_filas": int(len(c)),
            "cancelaciones_facturas": int(c["InvoiceNo"].nunique()),
            "cancelaciones_gbp": round(total_cancel_gbp, 2),
            "tasa_cancelacion_global_pct": round(abs(total_cancel_gbp) / total_ventas_gbp * 100, 2),
            "ingreso_neto_post_limpieza_gbp": round(total_neto_post_limpieza, 2),
            "ticket_promedio_pedido_gbp": round(float(ped_all["valor_pedido_gbp"].mean()), 2),
            "ticket_mediano_pedido_gbp": round(float(ped_all["valor_pedido_gbp"].median()), 2),
        },
        "p1_temporal": {
            "fecha_min": v["InvoiceDate"].min().isoformat(),
            "fecha_max": v["InvoiceDate"].max().isoformat(),
            "meses_completos": int(len(p1_full)),
            "mes_parcial": "2011-12",
            "mes_parcial_filas": int(p1_m.loc[p1_m["is_partial_month"], "filas"].iloc[0]),
            "mes_parcial_ingreso_gbp": float(p1_m.loc[p1_m["is_partial_month"], "ingreso_ventas_gbp"].iloc[0]),
            "mes_pico_completo": str(best_m["YearMonth"]),
            "mes_pico_ingreso_gbp": float(best_m["ingreso_ventas_gbp"]),
            "mes_valle_completo": str(worst_m["YearMonth"]),
            "mes_valle_ingreso_gbp": float(worst_m["ingreso_ventas_gbp"]),
            "dia_pico": str(best_dow["DayOfWeek"]),
            "dia_pico_ingreso_gbp": float(best_dow["ingreso_ventas_gbp"]),
            "sabado_filas": int(p1_dow.loc[p1_dow["DayOfWeek"] == "Sábado", "filas"].iloc[0]),
            "hora_pico": int(best_hour["Hour"]),
            "hora_pico_ingreso_gbp": float(best_hour["ingreso_ventas_gbp"]),
            "rango_horas_activas": f"{int(p1_h['Hour'].min()):02d}:00–{int(p1_h['Hour'].max()):02d}:00",
        },
        "p2_productos": {
            "codigos_producto_unicos": int(len(prod_agg)),
            "pareto_50_pct": pareto_50,
            "pareto_80_pct": pareto_80,
            "pareto_90_pct": pareto_90,
            "top1_codigo": str(prod_agg.iloc[0]["StockCode"]),
            "top1_descripcion": str(prod_agg.iloc[0]["CanonicalDescription"]),
            "top1_ingreso_gbp": round(float(prod_agg.iloc[0]["ingreso_gbp"]), 2),
            "top15_pct_ingreso_producto": round(float(prod_agg.head(15)["pct_ingreso_producto"].sum()), 2),
            "pads_filas_en_ventas": int((v_prod["StockCode"] == "PADS").sum()),
            "pads_ingreso_gbp": round(float(v_prod.loc[v_prod["StockCode"] == "PADS", "TotalAmount"].sum()), 4),
            "vales_regalo_excluidos_filas": int(v_nonp["StockCode"].str.startswith("GIFT_0001_").sum()),
            "vales_regalo_excluidos_gbp": round(float(v_nonp.loc[v_nonp["StockCode"].str.startswith("GIFT_0001_"), "TotalAmount"].sum()), 2),
        },
        "p3_paises": {
            "paises_unicos": int(len(p3)),
            "uk_ingreso_gbp": round(uk_rev, 2),
            "uk_pct_ingreso": round(uk_rev / total_ventas_gbp * 100, 2),
            "uk_ticket_promedio_gbp": round(float(inv_uk.mean()), 2),
            "uk_ticket_mediano_gbp": round(float(inv_uk.median()), 2),
            "internacional_ingreso_gbp": round(non_uk_rev, 2),
            "internacional_pct_ingreso": round(non_uk_rev / total_ventas_gbp * 100, 2),
            "internacional_ticket_promedio_gbp": round(float(inv_non_uk.mean()), 2),
            "internacional_ticket_mediano_gbp": round(float(inv_non_uk.median()), 2),
            "top3_internacionales": p3.loc[p3["Country"] != "United Kingdom", ["Country", "ingreso_total_gbp", "pct_ingreso_total", "ticket_mediano_gbp"]].head(3).to_dict(orient="records"),
        },
        "p4_clientes": {
            "clientes_unicos_id": int(n_cust),
            "ventas_con_id_filas": int(len(v_cust)),
            "ventas_con_id_pct_filas": round(len(v_cust) / len(v) * 100, 2),
            "ventas_con_id_gbp": round(total_cust_gbp, 2),
            "ventas_con_id_pct_ingreso": round(total_cust_gbp / total_ventas_gbp * 100, 2),
            "ventas_sin_id_filas": int(len(v_anon)),
            "ventas_sin_id_gbp": round(total_anon_gbp, 2),
            "clientes_recurrentes": n_rec,
            "tasa_recurrencia_pct": round(n_rec / n_cust * 100, 2),
            "ingreso_recurrentes_pct": round(rev_rec / total_cust_gbp * 100, 2),
            "gasto_mediano_cliente_gbp": round(float(clientes["gasto_total_gbp"].median()), 2),
            "gasto_promedio_cliente_gbp": round(float(clientes["gasto_total_gbp"].mean()), 2),
            "pedidos_medianos_cliente": float(clientes["pedidos_unicos"].median()),
            "pedidos_promedio_cliente": round(float(clientes["pedidos_unicos"].mean()), 2),
            "concentracion_top1_pct": top1_c,
            "concentracion_top5_pct": top5_c,
            "concentracion_top10_pct": top10_c,
            "concentracion_top20_pct": top20_c,
            "cliente_top1_id": int(clientes.iloc[0]["CustomerID"]),
            "cliente_top1_gasto_gbp": round(float(clientes.iloc[0]["gasto_total_gbp"]), 2),
        },
        "checks_etapa2": {
            "p1_mensual_concilia": True,
            "p1_dia_semana_concilia": True,
            "p1_hora_concilia": True,
            "p2_pareto_concilia": True,
            "p2_cero_no_producto_en_ranking": True,
            "p3_paises_concilia": True,
            "p4_clientes_concilia": True,
            "cancelaciones_concilia": True,
        },
    }
    (OUTPUTS_DIR / "metricas_resumen.json").write_text(
        json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("=== ETAPA 2 COMPLETADA Y CONCILIADA ===")
    print(f"Ventas limpias: {len(v):,} filas | {v['InvoiceNo'].nunique():,} facturas | £{total_ventas_gbp:,.2f}")
    print(f"  - Producto: {len(v_prod):,} filas | {v_prod['StockCode'].nunique():,} codigos | £{total_prod_gbp:,.2f} ({total_prod_gbp/total_ventas_gbp*100:.2f}%)")
    print(f"  - No producto / Ajuste: {len(v_nonp):,} filas | {v_nonp['StockCode'].nunique():,} codigos | £{total_nonp_gbp:,.2f} ({total_nonp_gbp/total_ventas_gbp*100:.2f}%)")
    print(f"Cancelaciones (C*): {len(c):,} filas | {c['InvoiceNo'].nunique():,} facturas | £{total_cancel_gbp:,.2f} ({abs(total_cancel_gbp)/total_ventas_gbp*100:.2f}% de ventas limpias)")
    print(f"Neto (ventas limpias + cancelaciones): £{total_neto_post_limpieza:,.2f}")
    print(f"P1 Pico mes completo: {best_m['YearMonth']} (£{best_m['ingreso_ventas_gbp']:,.2f}) | Valle: {worst_m['YearMonth']} (£{worst_m['ingreso_ventas_gbp']:,.2f})")
    print(f"P1 Dia pico: {best_dow['DayOfWeek']} (£{best_dow['ingreso_ventas_gbp']:,.2f}) | Hora pico: {int(best_hour['Hour']):02d}:00 (£{best_hour['ingreso_ventas_gbp']:,.2f})")
    print(f"P2 Pareto: 50%={pareto_50['codigos']} cod. ({pareto_50['pct_codigos']}%) | 80%={pareto_80['codigos']} cod. ({pareto_80['pct_codigos']}%) | 90%={pareto_90['codigos']} cod. ({pareto_90['pct_codigos']}%)")
    print(f"P3 UK: £{uk_rev:,.2f} ({uk_rev/total_ventas_gbp*100:.2f}%) | Ticket mediano UK £{inv_uk.median():,.2f} vs Intl £{inv_non_uk.median():,.2f}")
    print(f"P4 Clientes: {n_cust:,} | Recurrentes: {n_rec:,} ({n_rec/n_cust*100:.2f}% generando {rev_rec/total_cust_gbp*100:.2f}% gasto) | Top 20% = {top20_c['pct_gasto']}% gasto")
    print("Todas las aserciones de conciliacion pasaron (OK).")


if __name__ == "__main__":
    main()
