"""Etapa 1: Auditoria inicial y limpieza reproducible de Online Retail.xlsx.

Reglas aplicadas (ver datos.md y especificacion.md):
  L1: Normalizacion de tipos y texto (InvoiceNo, StockCode upper/strip, Description strip,
      Country strip, InvoiceDate datetime, CustomerID Int64 nullable).
  L2: Eliminacion de duplicados exactos (8 columnas normalizadas, conserva 1ra ocurrencia),
      exportando conteos y muestra a auditoria.
  L3: Separacion de facturas de cancelacion (prefijo 'C') -> data/clean/cancelaciones.csv.
  L4: Separacion de registros no validos para venta (prefijo 'A', Quantity <= 0 sin 'C',
      UnitPrice <= 0) -> data/clean/excluidos_auditoria.csv con 'motivo_exclusion'.
  L5: Variables derivadas: TotalAmount, HasCustomerID, YearMonth, Date, DayOfWeek,
      DayOfWeekNum, Hour, IsPartialMonth.
  L6: Conservacion de filas sin CustomerID en data/clean/ventas_limpias.csv (para P1-P3).
      Solo se filtran en P4 usando HasCustomerID == True.
  L7: Clasificacion de codigos no-producto en ItemCategory ('Producto' vs
      'No producto / Ajuste') e is_non_product.
  L8: Descripcion canonica (mas frecuente) por StockCode normalizado para P2.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "Online Retail.xlsx"
CLEAN_DIR = ROOT / "data" / "clean"
OUTPUTS_DIR = ROOT / "outputs"

# Clasificacion definitiva aprobada para codigos no estandar (ver datos.md y memory.md):
# 1) 10 codigos financieros, logisticos y de ajustes -> "No producto / Ajuste"
FIN_LOG_ADJ_SUBCATEGORIES = {
    "POST": "Envío / Franqueo",
    "DOT": "Envío / Franqueo",
    "C2": "Envío / Transporte",
    "M": "Ajuste manual",
    "D": "Descuento",
    "S": "Muestras",
    "BANK CHARGES": "Comisión / Cargo financiero",
    "AMAZONFEE": "Comisión / Marketplace",
    "CRUK": "Comisión / Donación",
    "B": "Ajuste contable (bad debt)",
}

# 2) Vales de regalo -> "No producto / Ajuste", subcategoria "Vale de regalo"
GIFT_CODES = {
    "GIFT_0001_10",
    "GIFT_0001_20",
    "GIFT_0001_30",
    "GIFT_0001_40",
    "GIFT_0001_50",
}

# 3) Mercancia destruida / invendible -> "No producto / Ajuste"
DESTROYED_CODES = {"79323LP", "79323GR"}

# 4) Codigos DCGS con descripcion vacia o "ebay" -> conservar para auditoria sin inventar desc.
DCGS_AUDIT_CODES = {
    "DCGS0055",
    "DCGS0071",
    "DCGS0068",
    "DCGS0066P",
    "DCGS0067",
    "DCGS0057",
    "DCGS0073",
    "DCGS0074",
    "DCGS0072",
}

# 5) Conjunto total de codigos "No producto / Ajuste" (17 codigos)
NON_PRODUCT_CODES = set(FIN_LOG_ADJ_SUBCATEGORIES) | GIFT_CODES | DESTROYED_CODES

STANDARD_CODE_RE = re.compile(r"^\d{5}[A-Z]?$")


def classify_stockcode(code: str | None) -> tuple[str, str, str]:
    """Devuelve (ItemCategory, ItemSubcategory, ItemObservation).

    ItemCategory contiene EXCLUSIVAMENTE 'Producto' o 'No producto / Ajuste'.
    """
    if code is None or pd.isna(code):
        return ("Producto", "Auditoría (código vacío)", "Código vacío")
    sc = str(code)
    if sc in FIN_LOG_ADJ_SUBCATEGORIES:
        return ("No producto / Ajuste", FIN_LOG_ADJ_SUBCATEGORIES[sc], "")
    if sc in GIFT_CODES:
        return (
            "No producto / Ajuste",
            "Vale de regalo",
            "Reclasificado desde Producto",
        )
    if sc in DESTROYED_CODES:
        return (
            "No producto / Ajuste",
            "Mercancía destruida / Invendible",
            "Reclasificado desde Producto; descripción indica mercancía destruida",
        )
    if sc == "PADS":
        return (
            "Producto",
            "Producto (código especial)",
            "Observación: precio unitario extremadamente bajo (£0.001)",
        )
    if sc in DCGS_AUDIT_CODES:
        return (
            "Producto",
            "Auditoría (sin desc. comercial / ebay)",
            "Conservar para auditoría sin inventar descripción ni eliminar adicionalmente",
        )
    if not STANDARD_CODE_RE.match(sc):
        return ("Producto", "Producto (código especial)", "")
    return ("Producto", "Producto estándar", "")

DAY_NAMES_ES = {
    0: "Lunes",
    1: "Martes",
    2: "Miércoles",
    3: "Jueves",
    4: "Viernes",
    5: "Sábado",
    6: "Domingo",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def to_clean_string(series: pd.Series) -> pd.Series:
    """Convierte a string preservando nulos reales y aplicando strip()."""
    # En pandas, valores enteros/float como 536365 o 17850 deben evitar '.0'
    def _conv(val):
        if pd.isna(val):
            return pd.NA
        if isinstance(val, float) and val.is_integer():
            return str(int(val)).strip()
        return str(val).strip()

    out = series.map(_conv).astype("string")
    out = out.mask(out == "", pd.NA)
    return out


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    if not RAW_PATH.exists():
        raise FileNotFoundError(
            f"No existe {RAW_PATH}. Coloca 'Online Retail.xlsx' o ejecuta analysis/00_descargar_datos.py."
        )

    print(f"Leyendo {RAW_PATH} con openpyxl ...", flush=True)
    file_hash = sha256_file(RAW_PATH)
    df_raw = pd.read_excel(
        RAW_PATH,
        sheet_name="Online Retail",
        engine="openpyxl",
        dtype=object,
    )

    raw_rows, raw_cols = df_raw.shape
    expected_cols = [
        "InvoiceNo",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "UnitPrice",
        "CustomerID",
        "Country",
    ]
    assert list(df_raw.columns) == expected_cols, (
        f"Columnas inesperadas: {list(df_raw.columns)}"
    )

    # Calculo de referencia crudo antes de normalizar texto
    qty_num = pd.to_numeric(df_raw["Quantity"], errors="raise")
    price_num = pd.to_numeric(df_raw["UnitPrice"], errors="raise")
    raw_total_amount = float((qty_num * price_num).sum())
    raw_nulls = {col: int(df_raw[col].isna().sum()) for col in expected_cols}

    print(f"Filas crudas: {raw_rows:,} | Columnas: {raw_cols} | Ingreso neto crudo: £{raw_total_amount:,.2f}", flush=True)

    # --- L1: Normalizacion de tipos y texto ---
    df = pd.DataFrame()
    df["InvoiceNo"] = to_clean_string(df_raw["InvoiceNo"])
    df["StockCode"] = to_clean_string(df_raw["StockCode"]).str.upper()
    df["Description"] = to_clean_string(df_raw["Description"])
    df["Quantity"] = qty_num.astype("int64")
    df["InvoiceDate"] = pd.to_datetime(df_raw["InvoiceDate"], errors="raise")
    df["UnitPrice"] = price_num.astype("float64")
    cust_num = pd.to_numeric(df_raw["CustomerID"], errors="raise")
    df["CustomerID"] = cust_num.astype("Int64")
    df["Country"] = to_clean_string(df_raw["Country"])

    # Verificar que L1 no altero el total ni creo nulos inesperados en claves obligatorias
    df["TotalAmount"] = (df["Quantity"] * df["UnitPrice"]).round(4)
    l1_total = float((df["Quantity"] * df["UnitPrice"]).sum())
    assert abs(l1_total - raw_total_amount) < 1e-6, "L1 altero TotalAmount!"

    # Clasificacion definitiva vectorizada por StockCode unico (rapida y consistente)
    unique_codes = df["StockCode"].dropna().unique()
    class_map = {sc: classify_stockcode(sc) for sc in unique_codes}
    cat_map = {sc: vals[0] for sc, vals in class_map.items()}
    subcat_map = {sc: vals[1] for sc, vals in class_map.items()}
    obs_map = {sc: vals[2] for sc, vals in class_map.items()}

    df["ItemCategory"] = df["StockCode"].map(cat_map).astype("string")
    df["ItemSubcategory"] = df["StockCode"].map(subcat_map).astype("string")
    df["ItemObservation"] = df["StockCode"].map(obs_map).astype("string")
    df["is_non_product"] = df["ItemCategory"] == "No producto / Ajuste"

    # Registrar auditoria de StockCodes no estandar antes de separar
    non_std_mask = ~df["StockCode"].fillna("").str.match(STANDARD_CODE_RE)
    non_std_df = df.loc[non_std_mask].copy()
    non_std_summary = (
        non_std_df.groupby("StockCode", dropna=False)
        .agg(
            filas=("StockCode", "size"),
            facturas_unicas=("InvoiceNo", "nunique"),
            ingreso_neto_gbp=("TotalAmount", "sum"),
            precio_min=("UnitPrice", "min"),
            precio_max=("UnitPrice", "max"),
            descripcion_frecuente=(
                "Description",
                lambda s: s.dropna().mode().iloc[0] if not s.dropna().empty else "",
            ),
            con_customer_id=("CustomerID", lambda s: int(s.notna().sum())),
        )
        .reset_index()
        .sort_values("filas", ascending=False)
    )
    non_std_summary["ItemCategory"] = non_std_summary["StockCode"].map(cat_map)
    non_std_summary["ItemSubcategory"] = non_std_summary["StockCode"].map(subcat_map)
    non_std_summary["ItemObservation"] = non_std_summary["StockCode"].map(obs_map)
    non_std_summary.to_csv(
        OUTPUTS_DIR / "revision_stockcodes_no_estandar.csv", index=False, encoding="utf-8"
    )

    # Perfil raw JSON
    dup_before_l2 = int(df.duplicated(subset=expected_cols, keep="first").sum())
    perfil_raw = {
        "archivo": "data/raw/Online Retail.xlsx",
        "sha256": file_hash,
        "tamano_bytes": int(RAW_PATH.stat().st_size),
        "hoja": "Online Retail",
        "filas": int(raw_rows),
        "columnas": int(raw_cols),
        "nombres_columnas": expected_cols,
        "nulos_por_columna": raw_nulls,
        "porcentaje_nulos_por_columna": {
            k: round(v / raw_rows * 100, 4) for k, v in raw_nulls.items()
        },
        "duplicados_exactos_tras_L1": dup_before_l2,
        "fecha_min": df["InvoiceDate"].min().isoformat(),
        "fecha_max": df["InvoiceDate"].max().isoformat(),
        "facturas_unicas": int(df["InvoiceNo"].nunique()),
        "stockcodes_unicos_crudo": int(df_raw["StockCode"].astype(str).nunique()),
        "stockcodes_unicos_normalizados": int(df["StockCode"].nunique()),
        "clientes_unicos": int(df["CustomerID"].nunique()),
        "paises_unicos": int(df["Country"].nunique()),
        "ingreso_neto_crudo_gbp": round(raw_total_amount, 2),
        "cantidad_negativa_filas": int((df["Quantity"] < 0).sum()),
        "cantidad_cero_filas": int((df["Quantity"] == 0).sum()),
        "precio_negativo_filas": int((df["UnitPrice"] < 0).sum()),
        "precio_cero_filas": int((df["UnitPrice"] == 0).sum()),
        "facturas_prefijo_C_filas": int(df["InvoiceNo"].str.startswith("C").sum()),
        "facturas_prefijo_A_filas": int(df["InvoiceNo"].str.startswith("A").sum()),
        "stockcodes_no_estandar_unicos": int(non_std_summary.shape[0]),
        "stockcodes_no_estandar_filas": int(non_std_mask.sum()),
    }
    (OUTPUTS_DIR / "perfil_raw.json").write_text(
        json.dumps(perfil_raw, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # --- L2: Duplicados exactos (tras L1) ---
    is_dup = df.duplicated(subset=expected_cols, keep="first")
    df_dups = df.loc[is_dup].copy()
    df_dups["motivo_exclusion"] = "Duplicado exacto (8 columnas)"
    df_dedup = df.loc[~is_dup].copy()

    # Guardar muestra de duplicados para auditoria
    dup_rev = float((df_dups["Quantity"] * df_dups["UnitPrice"]).sum())

    # --- L5/L6/L7: Variables temporales y de cliente (ItemCategory ya asignado) ---
    df_dedup["HasCustomerID"] = df_dedup["CustomerID"].notna()
    df_dedup["YearMonth"] = df_dedup["InvoiceDate"].dt.strftime("%Y-%m")
    df_dedup["Date"] = df_dedup["InvoiceDate"].dt.strftime("%Y-%m-%d")
    df_dedup["DayOfWeekNum"] = df_dedup["InvoiceDate"].dt.dayofweek
    df_dedup["DayOfWeek"] = df_dedup["DayOfWeekNum"].map(DAY_NAMES_ES)
    df_dedup["Hour"] = df_dedup["InvoiceDate"].dt.hour
    df_dedup["IsPartialMonth"] = df_dedup["YearMonth"] == "2011-12"

    # --- L3: Separar cancelaciones (prefijo 'C') ---
    is_cancel = df_dedup["InvoiceNo"].str.startswith("C")
    df_cancel = df_dedup.loc[is_cancel].copy()
    df_no_cancel = df_dedup.loc[~is_cancel].copy()

    # --- L4: Separar ajustes/anomalias (prefijo 'A', Quantity <= 0, UnitPrice <= 0) ---
    is_adj_a = df_no_cancel["InvoiceNo"].str.startswith("A")
    is_neg_qty = (~is_adj_a) & (df_no_cancel["Quantity"] <= 0)
    is_zero_neg_price = (~is_adj_a) & (~is_neg_qty) & (df_no_cancel["UnitPrice"] <= 0)
    is_invalid = is_adj_a | is_neg_qty | is_zero_neg_price

    df_invalid = df_no_cancel.loc[is_invalid].copy()
    motivo = pd.Series("Otro", index=df_invalid.index, dtype="string")
    motivo.loc[is_adj_a.loc[df_invalid.index]] = "Ajuste contable (prefijo A)"
    motivo.loc[is_neg_qty.loc[df_invalid.index]] = "Cantidad <= 0 sin prefijo C"
    motivo.loc[is_zero_neg_price.loc[df_invalid.index]] = "Precio unitario <= 0"
    df_invalid["motivo_exclusion"] = motivo

    df_excluidos = pd.concat([df_dups, df_invalid], ignore_index=True, sort=False)

    # --- L6: Dataset limpio de ventas validas (CONSERVA sin CustomerID y clasifica no-producto) ---
    df_ventas = df_no_cancel.loc[~is_invalid].copy()

    # --- L8: Descripcion canonica por StockCode (basada en ventas validas) ---
    canonical_map = (
        df_ventas.dropna(subset=["Description"])
        .groupby("StockCode")["Description"]
        .agg(lambda s: s.value_counts().index[0])
        .to_dict()
    )
    df_ventas["CanonicalDescription"] = (
        df_ventas["StockCode"].map(canonical_map).fillna(df_ventas["Description"])
    )
    df_cancel["CanonicalDescription"] = (
        df_cancel["StockCode"].map(canonical_map).fillna(df_cancel["Description"])
    )

    # Reordenar columnas de salida
    sales_cols = [
        "InvoiceNo",
        "StockCode",
        "Description",
        "CanonicalDescription",
        "ItemCategory",
        "ItemSubcategory",
        "ItemObservation",
        "is_non_product",
        "Quantity",
        "UnitPrice",
        "TotalAmount",
        "InvoiceDate",
        "YearMonth",
        "Date",
        "DayOfWeekNum",
        "DayOfWeek",
        "Hour",
        "IsPartialMonth",
        "CustomerID",
        "HasCustomerID",
        "Country",
    ]
    df_ventas = df_ventas[sales_cols]
    df_cancel = df_cancel[sales_cols]

    # Guardar archivos limpios y de auditoria
    df_ventas.to_csv(CLEAN_DIR / "ventas_limpias.csv", index=False, encoding="utf-8")
    df_cancel.to_csv(CLEAN_DIR / "cancelaciones.csv", index=False, encoding="utf-8")
    df_excluidos.to_csv(CLEAN_DIR / "excluidos_auditoria.csv", index=False, encoding="utf-8")

    # Tabla resumen de limpieza y conciliacion
    def _rev(frame: pd.DataFrame) -> float:
        if frame.empty:
            return 0.0
        return float((frame["Quantity"] * frame["UnitPrice"]).sum())

    resumen_rows = [
        ("0. Dataset original (crudo)", len(df), _rev(df), "Archivo data/raw/Online Retail.xlsx tras L1 (tipado)"),
        ("1. (-) Duplicados exactos (L2)", -len(df_dups), -_rev(df_dups), "8 columnas identicas; se conserva 1ra ocurrencia (ajuste al neto)"),
        ("= Subtotal unico", len(df_dedup), _rev(df_dedup), "Base sin duplicados exactos"),
        ("2. (-) Cancelaciones prefijo C (L3)", -len(df_cancel), -_rev(df_cancel), "Exportadas a cancelaciones.csv (restar negativo suma al pasar de neto a ventas)"),
        ("3. (-) Ajustes prefijo A (L4)", -int(is_adj_a.sum()), -_rev(df_no_cancel.loc[is_adj_a]), "Adjust bad debt -> excluidos_auditoria.csv (restar negativo suma)"),
        ("4. (-) Cantidad <= 0 sin C (L4)", -int(is_neg_qty.sum()), -_rev(df_no_cancel.loc[is_neg_qty]), "Mermas/ajustes inventario -> excluidos_auditoria.csv"),
        ("5. (-) Precio unitario <= 0 (L4)", -int(is_zero_neg_price.sum()), -_rev(df_no_cancel.loc[is_zero_neg_price]), "Muestras/precios 0 -> excluidos_auditoria.csv"),
        ("= Ventas limpias totales (L6)", len(df_ventas), _rev(df_ventas), "Conserva filas sin CustomerID e incluye 'No producto / Ajuste'"),
        ("   - De ellas: Producto", int((~df_ventas["is_non_product"]).sum()), _rev(df_ventas.loc[~df_ventas["is_non_product"]]), "Base para rankings y analisis de productos (P2)"),
        ("   - De ellas: No producto / Ajuste", int(df_ventas["is_non_product"].sum()), _rev(df_ventas.loc[df_ventas["is_non_product"]]), "Envios, manuales, comisiones, descuentos, muestras, vales de regalo"),
        ("   - De ellas: con CustomerID", int(df_ventas["HasCustomerID"].sum()), _rev(df_ventas.loc[df_ventas["HasCustomerID"]]), "Base para analisis de clientes (P4)"),
        ("   - De ellas: sin CustomerID", int((~df_ventas["HasCustomerID"]).sum()), _rev(df_ventas.loc[~df_ventas["HasCustomerID"]]), "Conservadas en P1-P3, excluidas en P4"),
    ]
    resumen_df = pd.DataFrame(
        resumen_rows, columns=["etapa", "filas", "ingreso_gbp", "nota"]
    )
    resumen_df["ingreso_gbp"] = resumen_df["ingreso_gbp"].round(2)
    resumen_df.to_csv(OUTPUTS_DIR / "resumen_limpieza.csv", index=False, encoding="utf-8")

    # --- Aserciones de aceptacion de la Etapa 1 ---
    total_reconciled_rows = len(df_ventas) + len(df_cancel) + len(df_excluidos)
    total_reconciled_rev = _rev(df_ventas) + _rev(df_cancel) + _rev(df_excluidos)

    assert total_reconciled_rows == raw_rows, (
        f"Descuadre de filas: {total_reconciled_rows} != {raw_rows}"
    )
    assert abs(total_reconciled_rev - raw_total_amount) < 0.01, (
        f"Descuadre contable: {total_reconciled_rev:.2f} != {raw_total_amount:.2f}"
    )
    assert df_ventas.duplicated(subset=expected_cols).sum() == 0, "Quedan duplicados en ventas_limpias!"
    assert (df_ventas["Quantity"] > 0).all(), "Hay Quantity <= 0 en ventas_limpias!"
    assert (df_ventas["UnitPrice"] > 0).all(), "Hay UnitPrice <= 0 en ventas_limpias!"
    assert (~df_ventas["InvoiceNo"].str.startswith(("C", "A"))).all(), "Hay facturas C/A en ventas_limpias!"
    assert set(df_ventas["ItemCategory"].unique()) == {"Producto", "No producto / Ajuste"}
    assert set(df_cancel["ItemCategory"].unique()).issubset({"Producto", "No producto / Ajuste"})
    assert set(df_excluidos["ItemCategory"].unique()).issubset({"Producto", "No producto / Ajuste"})
    assert set(non_std_summary["ItemCategory"].unique()) == {"Producto", "No producto / Ajuste"}
    assert (
        df_ventas.loc[df_ventas["ItemCategory"] == "Producto", "StockCode"]
        .isin(NON_PRODUCT_CODES)
        .sum()
        == 0
    ), "Hay codigos no-producto / vales de regalo en la categoria Producto!"
    assert (df_ventas["HasCustomerID"] == df_ventas["CustomerID"].notna()).all()
    assert (df_cancel["Quantity"] < 0).all(), "Hay cancelaciones con Quantity >= 0!"

    print("\n=== CONCILIACION ETAPA 1 ===")
    print(resumen_df.to_string(index=False))
    print(f"\nCheck filas: {total_reconciled_rows:,} == {raw_rows:,} (OK)")
    print(f"Check ingresos: £{total_reconciled_rev:,.2f} == £{raw_total_amount:,.2f} (dif: £{abs(total_reconciled_rev - raw_total_amount):.4f}) (OK)")
    print(f"Check duplicados en ventas_limpias: 0 (OK)")
    print(f"Check dup revenue: £{dup_rev:,.2f} en {len(df_dups):,} filas")
    print("Etapa 1 completada con exito.")


if __name__ == "__main__":
    main()
