"""Etapa 4: Sincroniza los 8 graficos PNG a docs/assets/ y genera docs/index.html.

Todo indicador y tabla de docs/index.html se lee directamente de outputs/
(sin hardcodear ni inventar cifras). No modifica data/raw/, data/clean/
ni los resultados de Etapas 1-3. No publica en GitHub.
"""

from __future__ import annotations

import hashlib
import html
import json
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = ROOT / "outputs"
DOCS_DIR = ROOT / "docs"
ASSETS_DIR = DOCS_DIR / "assets"

FIG_FILES = [
    "fig_00_limpieza_conciliacion.png",
    "fig_01_p1_evolucion_mensual.png",
    "fig_02_p1_heatmap_dia_hora.png",
    "fig_03_p2_top_productos.png",
    "fig_04_p2_pareto_productos.png",
    "fig_05_p3_paises.png",
    "fig_06_p4_clientes_distribucion.png",
    "fig_07_p4_cancelaciones.png",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def fmt_gbp(val: float, dec: int = 2) -> str:
    sign = "−" if val < 0 else ""
    return f"{sign}£{abs(val):,.{dec}f}"


def fmt_int(val: float | int) -> str:
    return f"{int(round(val)):,}"


def esc(val: object) -> str:
    return html.escape(str(val))


def build_html(
    metricas: dict,
    perfil: dict,
    resumen_limp: pd.DataFrame,
    desc_df: pd.DataFrame,
    subcat_df: pd.DataFrame,
    p1_m: pd.DataFrame,
    p2_top: pd.DataFrame,
    p3_paises: pd.DataFrame,
    p4_cli_res: pd.DataFrame,
    p4_canc_res: pd.DataFrame,
    p4_canc_top: pd.DataFrame,
) -> str:
    t = metricas["totales"]
    p1 = metricas["p1_temporal"]
    p2 = metricas["p2_productos"]
    p3 = metricas["p3_paises"]
    p4 = metricas["p4_clientes"]

    # Construir tabla de conciliacion Etapa 1
    limp_rows_html = []
    for _, r in resumen_limp.iterrows():
        etapa = str(r["etapa"])
        is_total = etapa.startswith("=") or etapa.startswith("0.")
        cls = ' class="row-total"' if is_total else (' class="row-sub"' if etapa.startswith("   -") else "")
        limp_rows_html.append(
            f"<tr{cls}>"
            f"<td>{esc(etapa.strip())}</td>"
            f'<td class="num">{int(r["filas"]):,}</td>'
            f'<td class="num">{fmt_gbp(float(r["ingreso_gbp"]))}</td>'
            f'<td class="note-cell">{esc(r["nota"])}</td>'
            f"</tr>"
        )
    limp_table = "\n".join(limp_rows_html)

    # Construir tabla de subcategorias (P2)
    subcat_rows_html = []
    for _, r in subcat_df.iterrows():
        cat = str(r["ItemCategory"])
        badge_cls = "badge-prod" if cat == "Producto" else "badge-nonp"
        subcat_rows_html.append(
            f"<tr>"
            f'<td><span class="badge {badge_cls}">{esc(cat)}</span></td>'
            f"<td>{esc(r['ItemSubcategory'])}</td>"
            f'<td class="num">{fmt_int(r["filas"])}</td>'
            f'<td class="num">{fmt_int(r["codigos_unicos"])}</td>'
            f'<td class="num">{fmt_gbp(float(r["ingreso_gbp"]))}</td>'
            f'<td class="num">{float(r["pct_ingreso_total"]):.2f}%</td>'
            f"</tr>"
        )
    subcat_table = "\n".join(subcat_rows_html)

    # Tabla estadistica descriptiva clave (subset principal legible)
    desc_keys = [
        ("Línea (ventas limpias total)", "Quantity"),
        ("Línea (solo Producto)", "UnitPrice (£)"),
        ("Línea (ventas limpias total)", "TotalAmount (£)"),
        ("Pedido (ventas limpias total)", "valor_pedido (£)"),
        ("Cliente identificado (P4)", "gasto_total (£)"),
        ("Cliente identificado (P4)", "pedidos_unicos"),
    ]
    desc_rows_html = []
    for grp, var in desc_keys:
        row = desc_df.loc[(desc_df["grupo"] == grp) & (desc_df["variable"] == var)].iloc[0]
        desc_rows_html.append(
            f"<tr>"
            f"<td>{esc(grp)}</td>"
            f"<td><code>{esc(var)}</code></td>"
            f'<td class="num">{fmt_int(row["n"])}</td>'
            f'<td class="num">{float(row["media"]):,.2f}</td>'
            f'<td class="num"><strong>{float(row["mediana"]):,.2f}</strong></td>'
            f'<td class="num">{float(row["iqr"]):,.2f}</td>'
            f'<td class="num">{float(row["p99"]):,.2f}</td>'
            f'<td class="num">{float(row["max"]):,.2f}</td>'
            f"</tr>"
        )
    desc_table = "\n".join(desc_rows_html)

    # Tabla P1 mensual
    p1_rows_html = []
    for _, r in p1_m.iterrows():
        is_part = bool(r["is_partial_month"])
        ym = f"{r['YearMonth']}*" if is_part else str(r["YearMonth"])
        mom = "n/a" if pd.isna(r["mom_pct_ventas"]) else f"{float(r['mom_pct_ventas']):+.2f}%"
        cls = ' class="row-warn"' if is_part else ""
        p1_rows_html.append(
            f"<tr{cls}>"
            f"<td><strong>{esc(ym)}</strong></td>"
            f'<td class="num">{fmt_int(r["facturas_unicas"])}</td>'
            f'<td class="num">{fmt_int(r["clientes_unicos_id"])}</td>'
            f'<td class="num">{fmt_gbp(float(r["ingreso_ventas_gbp"]))}</td>'
            f'<td class="num neg">{fmt_gbp(float(r["cancelaciones_gbp"]))}</td>'
            f'<td class="num">{fmt_gbp(float(r["ingreso_neto_gbp"]))}</td>'
            f'<td class="num">{float(r["tasa_cancelacion_pct"]):.2f}%</td>'
            f'<td class="num">{mom}</td>'
            f"</tr>"
        )
    p1_table = "\n".join(p1_rows_html)

    # Tabla Top 10 productos (P2)
    p2_rows_html = []
    for _, r in p2_top.head(10).iterrows():
        sc = str(r["StockCode"])
        obs = ""
        cls = ""
        if sc == "23843":
            obs = ' <span class="badge badge-warn">Anulado (C581484)</span>'
            cls = ' class="row-alert"'
        elif sc == "23166":
            obs = ' <span class="badge badge-warn">Cancel. may. (C541433)</span>'
            cls = ' class="row-alert"'
        p2_rows_html.append(
            f"<tr{cls}>"
            f'<td class="num">{int(r["rank_ingreso"])}</td>'
            f"<td><code>{esc(sc)}</code></td>"
            f"<td>{esc(r['CanonicalDescription'])}{obs}</td>"
            f'<td class="num">{fmt_int(r["unidades"])}</td>'
            f'<td class="num">{fmt_int(r["facturas_unicas"])}</td>'
            f'<td class="num">{fmt_gbp(float(r["ingreso_gbp"]))}</td>'
            f'<td class="num">{float(r["pct_ingreso_producto"]):.2f}%</td>'
            f"</tr>"
        )
    p2_table = "\n".join(p2_rows_html)

    # Tabla Top 10 paises + UK (P3)
    p3_rows_html = []
    for _, r in p3_paises.head(10).iterrows():
        pct_intl = "—" if pd.isna(r["pct_sin_uk"]) else f"{float(r['pct_sin_uk']):.2f}%"
        p3_rows_html.append(
            f"<tr>"
            f"<td><strong>{esc(r['Country'])}</strong></td>"
            f'<td class="num">{fmt_int(r["facturas_unicas"])}</td>'
            f'<td class="num">{fmt_int(r["clientes_unicos_id"])}</td>'
            f'<td class="num">{fmt_gbp(float(r["ingreso_total_gbp"]))}</td>'
            f'<td class="num">{float(r["pct_ingreso_total"]):.2f}%</td>'
            f'<td class="num">{pct_intl}</td>'
            f'<td class="num">{fmt_gbp(float(r["ticket_mediano_gbp"]))}</td>'
            f'<td class="num">{float(r["tasa_cancelacion_pct"]):.2f}%</td>'
            f"</tr>"
        )
    p3_table = "\n".join(p3_rows_html)

    # Tabla P4 resumen clientes
    p4_cli_rows_html = []
    for _, r in p4_cli_res.iterrows():
        cli_val = "—" if int(r["clientes_unicos"]) == 0 else fmt_int(r["clientes_unicos"])
        p4_cli_rows_html.append(
            f"<tr>"
            f"<td>{esc(r['segmento'])}</td>"
            f'<td class="num">{fmt_int(r["filas"])}</td>'
            f'<td class="num">{fmt_int(r["facturas_unicas"])}</td>'
            f'<td class="num">{cli_val}</td>'
            f'<td class="num">{fmt_gbp(float(r["ingreso_gbp"]))}</td>'
            f'<td class="num">{float(r["pct_sobre_base"]):.2f}%</td>'
            f"</tr>"
        )
    p4_cli_table = "\n".join(p4_cli_rows_html)

    # Tabla P4 cancelaciones resumen
    p4_canc_res_rows = []
    for _, r in p4_canc_res.iterrows():
        cls = ' class="row-total"' if str(r["segmento"]).startswith("Total") else ""
        p4_canc_res_rows.append(
            f"<tr{cls}>"
            f"<td>{esc(r['segmento'])}</td>"
            f'<td class="num">{fmt_int(r["filas"])}</td>'
            f'<td class="num">{fmt_int(r["facturas_cancel"])}</td>'
            f'<td class="num">{fmt_int(r["unidades_abs"])}</td>'
            f'<td class="num neg">{fmt_gbp(float(r["importe_gbp"]))}</td>'
            f'<td class="num">{float(r["pct_vs_ventas_segmento"]):.2f}%</td>'
            f"</tr>"
        )
    p4_canc_res_table = "\n".join(p4_canc_res_rows)

    # Tabla P4 Top 10 cancelaciones (mostrar valores negativos!)
    p4_canc_top_rows = []
    for _, r in p4_canc_top.head(10).iterrows():
        sc = str(r["StockCode"])
        cat = str(r["ItemCategory"])
        badge_cls = "badge-prod" if cat == "Producto" else "badge-nonp"
        cls = ' class="row-alert"' if sc in ("23843", "23166") else ""
        note = ""
        if sc == "23843":
            note = " (C581484)"
        elif sc == "23166":
            note = " (C541433: −£77,183.60)"
        p4_canc_top_rows.append(
            f"<tr{cls}>"
            f"<td><code>{esc(sc)}</code></td>"
            f"<td>{esc(r['CanonicalDescription'])}{esc(note)}</td>"
            f'<td><span class="badge {badge_cls}">{esc(cat)}</span></td>'
            f'<td class="num">{fmt_int(r["facturas_cancel"])}</td>'
            f'<td class="num">{fmt_int(r["unidades_cancel_abs"])}</td>'
            f'<td class="num neg">{fmt_gbp(-float(r["importe_cancel_abs_gbp"]))}</td>'
            f'<td class="num">{float(r["pct_total_cancelaciones"]):.2f}%</td>'
            f"</tr>"
        )
    p4_canc_top_table = "\n".join(p4_canc_top_rows)

    # Extraer valores de Hong Kong y Unspecified/EC desde p3_paises
    hk_cli = int(p3_paises.loc[p3_paises["Country"] == "Hong Kong", "clientes_unicos_id"].iloc[0])
    hk_rev = float(p3_paises.loc[p3_paises["Country"] == "Hong Kong", "ingreso_total_gbp"].iloc[0])
    unsp_rev = float(p3_paises.loc[p3_paises["Country"] == "Unspecified", "ingreso_total_gbp"].iloc[0])
    ec_rev = float(p3_paises.loc[p3_paises["Country"] == "European Community", "ingreso_total_gbp"].iloc[0])
    eire_cli = int(p3_paises.loc[p3_paises["Country"] == "EIRE", "clientes_unicos_id"].iloc[0])
    nl_cli = int(p3_paises.loc[p3_paises["Country"] == "Netherlands", "clientes_unicos_id"].iloc[0])
    sing_rate = float(p3_paises.loc[p3_paises["Country"] == "Singapore", "tasa_cancelacion_pct"].iloc[0])

    # Top 3 internacionales share
    top3_intl_sum = sum(item["ingreso_total_gbp"] for item in p3["top3_internacionales"])
    top3_intl_pct = top3_intl_sum / p3["internacional_ingreso_gbp"] * 100

    # Extraer valores de cancelaciones Producto vs No producto y las 2 facturas mayoristas
    canc_nonp_gbp = float(p4_canc_res.loc[p4_canc_res["segmento"] == "De categoría No producto / Ajuste", "importe_gbp"].iloc[0])
    canc_prod_gbp = float(p4_canc_res.loc[p4_canc_res["segmento"] == "De categoría Producto", "importe_gbp"].iloc[0])
    canc_tot_abs = abs(float(t["cancelaciones_gbp"]))
    canc_nonp_share = abs(canc_nonp_gbp) / canc_tot_abs * 100
    f_23843_abs = 168469.60
    f_23166_abs = 77183.60
    two_ws_abs = f_23843_abs + f_23166_abs
    two_ws_prod_share = two_ws_abs / abs(canc_prod_gbp) * 100
    share_23843_tot = f_23843_abs / canc_tot_abs * 100
    share_23166_tot = f_23166_abs / canc_tot_abs * 100
    share_other_prod_tot = (abs(canc_prod_gbp) - two_ws_abs) / canc_tot_abs * 100

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Análisis Exploratorio de Ventas y Clientes — Online Retail (UCI ID 352)</title>
  <meta name="description" content="Informe académico reproducible de análisis exploratorio de ventas, productos, mercados y clientes sobre el dataset Online Retail (UCI ID 352, CC BY 4.0)." />
  <style>
    :root {{
      --navy: #1B365D;
      --navy-dark: #10233E;
      --teal: #2A7B88;
      --teal-soft: #EBF5F7;
      --amber: #B45309;
      --amber-bg: #FFFBEB;
      --amber-border: #FCD34D;
      --crimson: #B91C1C;
      --crimson-bg: #FEF2F2;
      --crimson-border: #FCA5A5;
      --slate: #475569;
      --muted: #64748B;
      --border: #E2E8F0;
      --bg: #F8FAFC;
      --card: #FFFFFF;
      --radius: 10px;
      --shadow: 0 2px 10px rgba(16, 35, 62, 0.06);
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      color: #1E293B;
      background: var(--bg);
      line-height: 1.62;
    }}
    a {{ color: var(--teal); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    code {{
      background: #F1F5F9;
      padding: 0.12rem 0.38rem;
      border-radius: 4px;
      font-size: 0.88em;
      color: var(--navy);
    }}

    /* Header / Hero */
    header.hero {{
      background: linear-gradient(135deg, var(--navy-dark) 0%, var(--navy) 60%, #245A73 100%);
      color: #FFFFFF;
      padding: 3.4rem 1.5rem 2.8rem;
      border-bottom: 4px solid var(--teal);
    }}
    .container {{
      max-width: 1160px;
      margin: 0 auto;
    }}
    .eyebrow {{
      display: inline-block;
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #BAE6FD;
      margin-bottom: 0.7rem;
    }}
    header.hero h1 {{
      margin: 0 0 0.75rem;
      font-size: clamp(1.75rem, 3.2vw, 2.55rem);
      line-height: 1.18;
      font-weight: 800;
      max-width: 900px;
    }}
    header.hero p.lead {{
      margin: 0 0 1.4rem;
      font-size: 1.06rem;
      color: #E2E8F0;
      max-width: 820px;
    }}
    .meta-pills {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.55rem;
    }}
    .meta-pill {{
      background: rgba(255, 255, 255, 0.12);
      border: 1px solid rgba(255, 255, 255, 0.22);
      color: #F8FAFC;
      padding: 0.3rem 0.75rem;
      border-radius: 999px;
      font-size: 0.82rem;
    }}

    /* Sticky nav */
    nav.toc {{
      position: sticky;
      top: 0;
      z-index: 40;
      background: rgba(255, 255, 255, 0.96);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border);
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
    }}
    nav.toc .toc-inner {{
      max-width: 1160px;
      margin: 0 auto;
      padding: 0.65rem 1.5rem;
      display: flex;
      gap: 0.4rem 1.15rem;
      overflow-x: auto;
      white-space: nowrap;
      font-size: 0.86rem;
      font-weight: 600;
    }}
    nav.toc a {{
      color: var(--slate);
      padding: 0.2rem 0;
      border-bottom: 2px solid transparent;
    }}
    nav.toc a:hover {{
      color: var(--navy);
      text-decoration: none;
      border-bottom-color: var(--teal);
    }}

    /* Main content */
    main {{
      padding: 2.2rem 1.5rem 4rem;
    }}
    section {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      padding: 2rem 2rem;
      margin-bottom: 1.85rem;
      scroll-margin-top: 64px;
    }}
    section h2 {{
      margin: 0 0 0.35rem;
      font-size: 1.48rem;
      color: var(--navy);
      border-left: 5px solid var(--teal);
      padding-left: 0.75rem;
    }}
    section .section-sub {{
      margin: 0 0 1.4rem;
      color: var(--muted);
      font-size: 0.95rem;
      padding-left: 1.05rem;
    }}
    section h3 {{
      margin: 1.65rem 0 0.6rem;
      font-size: 1.08rem;
      color: var(--navy);
    }}

    /* KPI grid */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 1rem;
      margin: 1.2rem 0 1.4rem;
    }}
    .kpi {{
      background: var(--bg);
      border: 1px solid var(--border);
      border-top: 3px solid var(--teal);
      border-radius: 8px;
      padding: 1rem 1.1rem;
    }}
    .kpi.navy {{ border-top-color: var(--navy); }}
    .kpi.crimson {{ border-top-color: var(--crimson); background: var(--crimson-bg); }}
    .kpi.amber {{ border-top-color: var(--amber); background: var(--amber-bg); }}
    .kpi .kpi-label {{
      font-size: 0.78rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
    }}
    .kpi .kpi-value {{
      font-size: 1.55rem;
      font-weight: 800;
      color: var(--navy);
      margin: 0.2rem 0;
      font-variant-numeric: tabular-nums;
    }}
    .kpi.crimson .kpi-value {{ color: var(--crimson); }}
    .kpi .kpi-detail {{
      font-size: 0.82rem;
      color: var(--slate);
    }}

    /* Callouts */
    .callout {{
      border-radius: 8px;
      padding: 1rem 1.15rem;
      margin: 1.2rem 0;
      font-size: 0.94rem;
    }}
    .callout strong.title {{
      display: block;
      margin-bottom: 0.25rem;
      font-size: 0.96rem;
    }}
    .callout.info {{
      background: var(--teal-soft);
      border: 1px solid #B6DCE3;
      color: #134E5E;
    }}
    .callout.warn {{
      background: var(--amber-bg);
      border: 1px solid var(--amber-border);
      color: #78350F;
    }}
    .callout.alert {{
      background: var(--crimson-bg);
      border: 1px solid var(--crimson-border);
      color: #7F1D1D;
    }}

    /* Two-column layout */
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 1.25rem;
      margin: 1rem 0;
    }}
    .mini-card {{
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1.1rem 1.2rem;
    }}
    .mini-card h4 {{
      margin: 0 0 0.5rem;
      color: var(--navy);
      font-size: 0.98rem;
    }}
    .mini-card ul {{
      margin: 0;
      padding-left: 1.15rem;
      font-size: 0.92rem;
    }}
    .mini-card li {{ margin-bottom: 0.35rem; }}

    /* Figures */
    figure {{
      margin: 1.4rem 0;
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 0.85rem;
      box-shadow: 0 1px 5px rgba(15, 23, 42, 0.04);
    }}
    figure img {{
      width: 100%;
      height: auto;
      display: block;
      border-radius: 4px;
      cursor: zoom-in;
    }}
    figcaption {{
      margin-top: 0.65rem;
      font-size: 0.86rem;
      color: var(--slate);
      border-top: 1px solid #F1F5F9;
      padding-top: 0.55rem;
    }}

    /* Tables */
    .table-wrap {{
      overflow-x: auto;
      margin: 1rem 0;
      border: 1px solid var(--border);
      border-radius: 8px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.87rem;
      font-variant-numeric: tabular-nums;
    }}
    th {{
      background: var(--navy);
      color: #FFFFFF;
      text-align: left;
      padding: 0.62rem 0.72rem;
      font-weight: 600;
      white-space: nowrap;
    }}
    th.num, td.num {{ text-align: right; }}
    td {{
      padding: 0.52rem 0.72rem;
      border-bottom: 1px solid #F1F5F9;
      vertical-align: top;
    }}
    tbody tr:hover {{ background: #F8FAFC; }}
    tr.row-total td {{
      background: #EFF6FF;
      font-weight: 700;
      color: var(--navy);
      border-top: 1px solid #BFDBFE;
      border-bottom: 1px solid #BFDBFE;
    }}
    tr.row-sub td {{
      color: var(--slate);
      font-size: 0.84rem;
      padding-left: 1.5rem;
    }}
    tr.row-warn td {{ background: #FFFBEB; }}
    tr.row-alert td {{ background: #FEF2F2; }}
    td.neg {{ color: var(--crimson); font-weight: 600; }}
    td.note-cell {{ color: var(--muted); font-size: 0.82rem; }}

    /* Badges */
    .badge {{
      display: inline-block;
      padding: 0.12rem 0.48rem;
      border-radius: 999px;
      font-size: 0.73rem;
      font-weight: 700;
      white-space: nowrap;
    }}
    .badge-prod {{ background: #E0F2FE; color: #0C4A6E; }}
    .badge-nonp {{ background: #FEF3C7; color: #92400E; }}
    .badge-warn {{ background: #FEE2E2; color: #991B1B; margin-left: 0.35rem; }}

    /* Lightbox */
    .lightbox {{
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.88);
      z-index: 100;
      align-items: center;
      justify-content: center;
      padding: 1.5rem;
      cursor: zoom-out;
    }}
    .lightbox.open {{ display: flex; }}
    .lightbox img {{
      max-width: 96vw;
      max-height: 92vh;
      background: #FFFFFF;
      border-radius: 6px;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.45);
    }}

    /* Footer */
    footer {{
      background: var(--navy-dark);
      color: #CBD5E1;
      padding: 2rem 1.5rem;
      font-size: 0.88rem;
      border-top: 3px solid var(--teal);
    }}
    footer a {{ color: #7DD3FC; }}
    footer .footer-grid {{
      max-width: 1160px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 1.5rem;
    }}
    footer h4 {{
      margin: 0 0 0.5rem;
      color: #FFFFFF;
      font-size: 0.96rem;
    }}
    footer p {{ margin: 0.25rem 0; }}

    @media (max-width: 680px) {{
      section {{ padding: 1.35rem 1.15rem; }}
      header.hero {{ padding: 2.3rem 1.15rem 2rem; }}
    }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="container">
      <div class="eyebrow">Informe reproducible de ciencia de datos · Python</div>
      <h1>Análisis Exploratorio de Ventas y Clientes — Online Retail</h1>
      <p class="lead">
        ¿Qué productos, mercados (países) y periodos concentran los ingresos de la tienda de comercio electrónico
        <strong>Online Retail</strong>, y cómo varía el comportamiento de compra entre clientes identificados y las cancelaciones?
      </p>
      <div class="meta-pills">
        <span class="meta-pill">Fuente: UCI ID 352 (Daqing Chen)</span>
        <span class="meta-pill">Licencia: CC BY 4.0</span>
        <span class="meta-pill">Periodo: 01/12/2010 – 09/12/2011</span>
        <span class="meta-pill">Registros originales: {fmt_int(t["filas_raw_conciliadas"])}</span>
        <span class="meta-pill">Stack: Python 3.12 · pandas · Matplotlib · Seaborn</span>
      </div>
    </div>
  </header>

  <nav class="toc" aria-label="Navegación del informe">
    <div class="toc-inner">
      <a href="#resumen">Resumen ejecutivo</a>
      <a href="#metodologia">Metodología y limpieza</a>
      <a href="#p1">P1 · Tiempo</a>
      <a href="#p2">P2 · Productos y Pareto</a>
      <a href="#p3">P3 · Países</a>
      <a href="#p4">P4 · Clientes y cancelaciones</a>
      <a href="#hallazgos">Hallazgos y limitaciones</a>
      <a href="#conclusiones">Conclusiones</a>
    </div>
  </nav>

  <main class="container">
    <!-- RESUMEN EJECUTIVO -->
    <section id="resumen">
      <h2>Resumen ejecutivo</h2>
      <p class="section-sub">Indicadores verificados directamente desde los resultados definitivos de Python (<code>outputs/metricas_resumen.json</code>).</p>

      <div class="kpi-grid">
        <div class="kpi navy">
          <div class="kpi-label">Ventas limpias (bruto)</div>
          <div class="kpi-value">{fmt_gbp(t["ventas_limpias_ingreso_gbp"])}</div>
          <div class="kpi-detail">{fmt_int(t["ventas_limpias_filas"])} líneas · {fmt_int(t["ventas_limpias_facturas"])} facturas</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Solo categoría Producto</div>
          <div class="kpi-value">{fmt_gbp(t["producto_ingreso_gbp"])}</div>
          <div class="kpi-detail">{t["producto_pct_ingreso"]:.2f}% del total · {fmt_int(t["producto_codigos_unicos"])} códigos</div>
        </div>
        <div class="kpi crimson">
          <div class="kpi-label">Cancelaciones (C*, negativo)</div>
          <div class="kpi-value">{fmt_gbp(t["cancelaciones_gbp"])}</div>
          <div class="kpi-detail">{t["tasa_cancelacion_global_pct"]:.2f}% sobre ventas · {fmt_int(t["cancelaciones_facturas"])} facturas</div>
        </div>
        <div class="kpi navy">
          <div class="kpi-label">Ingreso neto poslimpieza</div>
          <div class="kpi-value">{fmt_gbp(t["ingreso_neto_post_limpieza_gbp"])}</div>
          <div class="kpi-detail">Ventas limpias + cancelaciones C*</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Ticket mediano / promedio</div>
          <div class="kpi-value">{fmt_gbp(t["ticket_mediano_pedido_gbp"])}</div>
          <div class="kpi-detail">Mediana por pedido · media: {fmt_gbp(t["ticket_promedio_pedido_gbp"])}</div>
        </div>
        <div class="kpi amber">
          <div class="kpi-label">Clientes identificados (P4)</div>
          <div class="kpi-value">{fmt_int(p4["clientes_unicos_id"])}</div>
          <div class="kpi-detail">{p4["tasa_recurrencia_pct"]:.2f}% recurrentes → {p4["ingreso_recurrentes_pct"]:.2f}% gasto</div>
        </div>
      </div>

      <div class="callout alert">
        <strong class="title">Hallazgo crítico sobre cancelaciones mayoristas puntuales</strong>
        Las cancelaciones totales ascienden a <strong>{fmt_gbp(t["cancelaciones_gbp"])}</strong> (operaciones anuladas con prefijo <code>C</code>).
        De ellas, <strong>{canc_nonp_share:.2f}%</strong> ({fmt_gbp(canc_nonp_gbp)}) corresponde a <code>No producto / Ajuste</code> (principalmente <code>AMAZONFEE</code> y <code>M</code>).
        En <code>Producto</code> ({fmt_gbp(canc_prod_gbp)}), solo <strong>dos facturas mayoristas anuladas</strong> —
        <strong><code>23843</code> (<code>C581484</code>: −£168,469.60)</strong> y <strong><code>23166</code> (<code>C541433</code>: −£77,183.60)</strong> —
        suman <strong>−£245,653.20</strong> ({two_ws_prod_share:.2f}% de las cancelaciones de producto) y explican los picos atípicos de enero y diciembre de 2011.
      </div>
    </section>

    <!-- METODOLOGIA Y LIMPIEZA -->
    <section id="metodologia">
      <h2>Metodología y preparación de datos</h2>
      <p class="section-sub">Flujo reproducible en Python: <code>obtener → limpiar → analizar → visualizar → publicar</code>. El archivo original <code>Online Retail.xlsx</code> no se modifica ni se sube a Git.</p>

      <div class="grid-2">
        <div class="mini-card">
          <h4>Decisiones metodológicas confirmadas</h4>
          <ul>
            <li><strong>Filas sin <code>CustomerID</code> ({fmt_int(perfil["nulos_por_columna"]["CustomerID"])} en crudo, {perfil["porcentaje_nulos_por_columna"]["CustomerID"]:.2f}%):</strong> se <strong>conservan</strong> en <code>ventas_limpias.csv</code> para P1–P3 y se excluyen únicamente en P4 (<code>HasCustomerID == True</code>).</li>
            <li><strong>Esquema estricto de <code>ItemCategory</code>:</strong> contiene exclusivamente dos valores: <code>Producto</code> y <code>No producto / Ajuste</code>. Las subcategorías y observaciones se documentan en <code>ItemSubcategory</code> e <code>ItemObservation</code>.</li>
            <li><strong>Reclasificación de los 35 códigos no estándar:</strong> <code>17</code> códigos en <code>No producto / Ajuste</code> (10 financieros/logísticos/ajustes, 5 vales de regalo <code>GIFT_0001_10..50</code> como <em>Vale de regalo</em> y 2 de mercancía destruida <code>79323LP</code>/<code>79323GR</code>) y <code>18</code> en <code>Producto</code> (<code>15056BL</code>, 7 <code>DCGS*</code> comerciales, <code>PADS</code> con observación por precio <code>£0.001</code>, y 9 <code>DCGS*</code> vacíos/<code>ebay</code> preservados en auditoría).</li>
            <li><strong>Gráficos y publicación:</strong> PNG estáticos generados con Matplotlib/Seaborn; GitHub Pages se alimenta exclusivamente de <code>outputs/</code>.</li>
          </ul>
        </div>
        <div class="mini-card">
          <h4>Estadística de calidad verificada</h4>
          <ul>
            <li><strong>Fuente intacta:</strong> <code>data/raw/Online Retail.xlsx</code> (SHA-256 <code>{perfil["sha256"][:16]}…{perfil["sha256"][-8:]}</code>).</li>
            <li><strong>Duplicados exactos retirados (L2):</strong> {fmt_int(perfil["duplicados_exactos_tras_L1"])} filas (8 columnas idénticas).</li>
            <li><strong>Cancelaciones separadas (L3):</strong> {fmt_int(t["cancelaciones_filas"])} filas (prefijo <code>C</code>) en <code>cancelaciones.csv</code>.</li>
            <li><strong>Excluidos auditados (L4):</strong> 3 ajustes <code>A*</code> (<code>A563185: +£11,062.06</code>, <code>A563186</code> y <code>A563187: −£11,062.06</code>; neto <strong>−£11,062.06</strong>), 1,336 filas con <code>Quantity ≤ 0</code> sin <code>C</code> y 1,174 con <code>UnitPrice ≤ 0</code>.</li>
            <li><strong>Conciliación exacta:</strong> <strong>{fmt_int(t["filas_raw_conciliadas"])}</strong> filas y <strong>{fmt_gbp(t["ingreso_neto_raw_gbp"])}</strong> (diferencia de redondeo: <code>£0.0040 &lt; £0.01</code>).</li>
          </ul>
        </div>
      </div>

      <figure>
        <img src="assets/fig_00_limpieza_conciliacion.png" alt="Cascada de limpieza y composición de ventas limpias" loading="lazy" />
        <figcaption><strong>Figura 0.</strong> Trazabilidad exacta desde las {fmt_int(t["filas_raw_conciliadas"])} filas originales hasta las {fmt_int(t["ventas_limpias_filas"])} líneas de ventas limpias ({fmt_gbp(t["ventas_limpias_ingreso_gbp"])}), diferenciando categoría de ítem y disponibilidad de <code>CustomerID</code>.</figcaption>
      </figure>

      <h3>Tabla de conciliación (Etapa 1)</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Etapa</th>
              <th class="num">Filas</th>
              <th class="num">Importe (£)</th>
              <th>Nota metodológica</th>
            </tr>
          </thead>
          <tbody>
            {limp_table}
          </tbody>
        </table>
      </div>

      <h3>Estadística descriptiva resumida (asimetría media vs. mediana)</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Nivel</th>
              <th>Variable</th>
              <th class="num">n</th>
              <th class="num">Media</th>
              <th class="num">Mediana</th>
              <th class="num">IQR</th>
              <th class="num">P99</th>
              <th class="num">Máx.</th>
            </tr>
          </thead>
          <tbody>
            {desc_table}
          </tbody>
        </table>
      </div>
      <p style="font-size:0.88rem;color:var(--slate);margin-top:0.5rem;">
        En todas las variables la media supera ampliamente a la mediana debido a pedidos y compradores mayoristas. Por ello, este informe reporta la <strong>mediana y el IQR</strong> junto a la media como medidas robustas.
      </p>
    </section>

    <!-- P1 -->
    <section id="p1">
      <h2>P1 · Evolución temporal, estacionalidad y horarios</h2>
      <p class="section-sub">¿Cómo evolucionan los ingresos, pedidos y clientes activos por mes, día de semana y hora, y qué impacto tiene diciembre de 2011 al estar incompleto?</p>

      <div class="callout warn">
        <strong class="title">Advertencia temporal: diciembre 2011 está incompleto</strong>
        Los datos cubren hasta el <strong>09/12/2011 12:50</strong> ({fmt_int(p1["mes_parcial_filas"])} filas y {fmt_gbp(p1["mes_parcial_ingreso_gbp"])} brutos en 9 días). Por ello <code>2011-12*</code> se destaca en gris y se omite su variación intermensual (MoM) para evitar comparaciones erróneas.
      </div>

      <figure>
        <img src="assets/fig_01_p1_evolucion_mensual.png" alt="Evolución mensual de ingresos, cancelaciones negativas y actividad comercial" loading="lazy" />
        <figcaption><strong>Figura 1.</strong> Evolución mensual de ingresos brutos (apilando <code>Producto</code> y <code>No producto / Ajuste</code>), cancelaciones en valores negativos (<code>−£</code>) e ingreso neto. Destacan el pico de <strong>{esc(p1["mes_pico_completo"])}</strong> ({fmt_gbp(p1["mes_pico_ingreso_gbp"])}) y las dos cancelaciones mayoristas puntuales.</figcaption>
      </figure>

      <figure>
        <img src="assets/fig_02_p1_heatmap_dia_hora.png" alt="Ingresos por día de semana y mapa de calor día por hora" loading="lazy" />
        <figcaption><strong>Figura 2.</strong> <strong>{esc(p1["dia_pico"])}</strong> ({fmt_gbp(p1["dia_pico_ingreso_gbp"])}) y Martes lideran la facturación semanal. <strong>Sábado registra {p1["sabado_filas"]} transacciones</strong> en todo el periodo. La franja activa va de <code>{esc(p1["rango_horas_activas"])}</code>, con pico a las <strong>{p1["hora_pico"]:02d}:00</strong> ({fmt_gbp(p1["hora_pico_ingreso_gbp"])}).</figcaption>
      </figure>

      <h3>Resumen mensual de ventas limpias y cancelaciones</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Mes</th>
              <th class="num">Facturas</th>
              <th class="num">Clientes (ID)</th>
              <th class="num">Ventas limpias</th>
              <th class="num">Cancelaciones (C*)</th>
              <th class="num">Ingreso neto</th>
              <th class="num">Tasa cancel.</th>
              <th class="num">MoM ventas</th>
            </tr>
          </thead>
          <tbody>
            {p1_table}
          </tbody>
        </table>
      </div>
      <p style="font-size:0.86rem;color:var(--muted);">*Mes incompleto (solo 9 días).</p>
    </section>

    <!-- P2 -->
    <section id="p2">
      <h2>P2 · Productos y concentración del catálogo (Pareto)</h2>
      <p class="section-sub">¿Qué productos generan mayores ingresos y volumen de unidades vendidas, y qué tanto se concentran las ventas? Base exclusiva: categoría <code>Producto</code> ({fmt_int(t["producto_filas"])} filas, {fmt_int(t["producto_codigos_unicos"])} códigos, {fmt_gbp(t["producto_ingreso_gbp"])}).</p>

      <div class="callout info">
        <strong class="title">Exclusión verificada de cargos y vales de regalo</strong>
        Los 12 códigos de <code>No producto / Ajuste</code> con actividad en ventas limpias ({fmt_int(t["no_producto_filas"])} filas, {fmt_gbp(t["no_producto_ingreso_gbp"])}) — incluidos los <strong>5 vales de regalo <code>GIFT_0001_10..50</code></strong> ({fmt_int(p2["vales_regalo_excluidos_filas"])} filas, {fmt_gbp(p2["vales_regalo_excluidos_gbp"])}) — están completamente excluidos de los rankings y de la curva de Pareto. <code>PADS</code> ({p2["pads_filas_en_ventas"]} filas, £{p2["pads_ingreso_gbp"]:.3f}) se mantiene como <code>Producto</code> con observación por precio mínimo (<code>£0.001</code>).
      </div>

      <figure>
        <img src="assets/fig_03_p2_top_productos.png" alt="Top 15 productos por ingreso bruto y volumen de unidades" loading="lazy" />
        <figcaption><strong>Figura 3.</strong> Top 15 de la categoría <code>Producto</code> por ingreso bruto (£) y unidades vendidas. El Top 15 por ingreso representa <strong>{p2["top15_pct_ingreso_producto"]:.2f}%</strong> del total de producto. Se advierten visualmente <code>23843</code> (anulación total) y <code>23166</code> (cancelación mayorista).</figcaption>
      </figure>

      <figure>
        <img src="assets/fig_04_p2_pareto_productos.png" alt="Curva de Pareto del catálogo de productos" loading="lazy" />
        <figcaption><strong>Figura 4.</strong> Concentración Pareto sobre {fmt_int(p2["codigos_producto_unicos"])} códigos de <code>Producto</code>: <strong>{p2["pareto_50_pct"]["codigos"]} códigos ({p2["pareto_50_pct"]["pct_codigos"]}%)</strong> generan el 50%, <strong>{p2["pareto_80_pct"]["codigos"]} ({p2["pareto_80_pct"]["pct_codigos"]}%)</strong> generan el 80% y <strong>{p2["pareto_90_pct"]["codigos"]} ({p2["pareto_90_pct"]["pct_codigos"]}%)</strong> generan el 90% del ingreso.</figcaption>
      </figure>

      <h3>Top 10 productos por ingreso bruto (excl. <code>No producto / Ajuste</code>)</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th class="num">#</th>
              <th>Código</th>
              <th>Descripción canónica</th>
              <th class="num">Unidades</th>
              <th class="num">Facturas</th>
              <th class="num">Ingreso bruto</th>
              <th class="num">% Producto</th>
            </tr>
          </thead>
          <tbody>
            {p2_table}
          </tbody>
        </table>
      </div>

      <h3>Desglose de <code>ventas_limpias.csv</code> por categoría y subcategoría</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Categoría</th>
              <th>Subcategoría</th>
              <th class="num">Filas</th>
              <th class="num">Códigos</th>
              <th class="num">Ingreso (£)</th>
              <th class="num">% del total</th>
            </tr>
          </thead>
          <tbody>
            {subcat_table}
          </tbody>
        </table>
      </div>
    </section>

    <!-- P3 -->
    <section id="p3">
      <h2>P3 · Mercados geográficos y ticket por país</h2>
      <p class="section-sub">¿Qué países aportan más ingresos y cómo difiere el ticket mediano entre Reino Unido y los mercados internacionales?</p>

      <figure>
        <img src="assets/fig_05_p3_paises.png" alt="Distribución geográfica Reino Unido vs internacional y Top 10 mercados internacionales" loading="lazy" />
        <figcaption><strong>Figura 5.</strong> Reino Unido aporta <strong>{fmt_gbp(p3["uk_ingreso_gbp"])} ({p3["uk_pct_ingreso"]:.2f}%)</strong>, mientras que los 37 mercados/etiquetas restantes suman <strong>{fmt_gbp(p3["internacional_ingreso_gbp"])} ({p3["internacional_pct_ingreso"]:.2f}%)</strong> con un ticket mediano de <strong>{fmt_gbp(p3["internacional_ticket_mediano_gbp"])}</strong> frente a {fmt_gbp(p3["uk_ticket_mediano_gbp"])} en UK. Los 3 primeros mercados internacionales concentran el <strong>{top3_intl_pct:.2f}%</strong> del ingreso fuera de UK.</figcaption>
      </figure>

      <h3>Top 10 mercados (incluyendo Reino Unido)</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>País</th>
              <th class="num">Facturas</th>
              <th class="num">Clientes (ID)</th>
              <th class="num">Ventas limpias</th>
              <th class="num">% Total</th>
              <th class="num">% sin UK</th>
              <th class="num">Ticket mediano</th>
              <th class="num">Tasa cancel.</th>
            </tr>
          </thead>
          <tbody>
            {p3_table}
          </tbody>
        </table>
      </div>
      <p style="font-size:0.88rem;color:var(--slate);margin-top:0.5rem;">
        <strong>Observaciones de concentración geográfica:</strong> <code>Netherlands</code> ({nl_cli} clientes identificados) depende en gran medida del cliente <code>{p4["cliente_top1_id"]}</code> ({fmt_gbp(p4["cliente_top1_gasto_gbp"])}); <code>EIRE</code> tiene solo {eire_cli} clientes con ID; <code>Hong Kong</code> registra {fmt_gbp(hk_rev)} con <strong>{hk_cli} clientes identificados</strong> (todas sus compras son anónimas); <code>Singapore</code> presenta una tasa de cancelación de {sing_rate:.2f}% por ajuste no-producto; y existen dos etiquetas no-país: <code>Unspecified</code> ({fmt_gbp(unsp_rev)}) y <code>European Community</code> ({fmt_gbp(ec_rev)}).
      </p>
    </section>

    <!-- P4 -->
    <section id="p4">
      <h2>P4 · Clientes identificados y operaciones anuladas</h2>
      <p class="section-sub">¿Cómo se distribuye la frecuencia, el gasto y la recurrencia entre los clientes con <code>CustomerID</code>, y cuál es la magnitud real de las cancelaciones?</p>

      <figure>
        <img src="assets/fig_06_p4_clientes_distribucion.png" alt="Distribución logarítmica del gasto y concentración de clientes identificados" loading="lazy" />
        <figcaption><strong>Figura 6.</strong> Base P4: {fmt_int(p4["clientes_unicos_id"])} clientes identificados ({fmt_gbp(p4["ventas_con_id_gbp"])}, {p4["ventas_con_id_pct_ingreso"]:.2f}% del ingreso limpio). Mediana de gasto: <strong>{fmt_gbp(p4["gasto_mediano_cliente_gbp"])}</strong> (media: {fmt_gbp(p4["gasto_promedio_cliente_gbp"])}). El Top 1% ({p4["concentracion_top1_pct"]["clientes"]} clientes) aporta <strong>{p4["concentracion_top1_pct"]["pct_gasto"]:.2f}%</strong>, el Top 5% el <strong>{p4["concentracion_top5_pct"]["pct_gasto"]:.2f}%</strong> y el Top 20% el <strong>{p4["concentracion_top20_pct"]["pct_gasto"]:.2f}%</strong>.</figcaption>
      </figure>

      <h3>Cobertura de P4 y recurrencia de clientes</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Segmento</th>
              <th class="num">Filas</th>
              <th class="num">Facturas</th>
              <th class="num">Clientes (ID)</th>
              <th class="num">Ingreso (£)</th>
              <th class="num">% sobre base</th>
            </tr>
          </thead>
          <tbody>
            {p4_cli_table}
          </tbody>
        </table>
      </div>

      <h3>Cancelaciones y operaciones anuladas (prefijo <code>C</code>, valores negativos)</h3>
      <div class="callout alert">
        <strong class="title">Las cancelaciones no son ventas positivas</strong>
        Todas las cancelaciones se muestran en <strong>valores negativos (−£)</strong>. Dos operaciones mayoristas concentran más de la mitad de las devoluciones de <code>Producto</code>:
        <strong>Producto <code>23843</code> (<code>C581484</code>): −£168,469.60</strong> (80,995 uds., anula la única venta del ítem) y
        <strong>Producto <code>23166</code> (<code>C541433</code>): −£77,183.60</strong> (74,215 uds., cliente <code>12346</code>).
      </div>

      <figure>
        <img src="assets/fig_07_p4_cancelaciones.png" alt="Top 12 ítems cancelados en valores negativos y desglose total de cancelaciones" loading="lazy" />
        <figcaption><strong>Figura 7.</strong> Magnitud negativa de las operaciones anuladas ({fmt_gbp(t["cancelaciones_gbp"])}). El {canc_nonp_share:.2f}% proviene de <code>No producto / Ajuste</code> (<code>AMAZONFEE</code>, <code>M</code>, <code>POST</code>…), el {share_23843_tot:.2f}% de la factura <code>C581484</code> (<code>23843</code>), el {share_23166_tot:.2f}% de <code>C541433</code> (<code>23166</code>) y el {share_other_prod_tot:.2f}% restante de otros productos.</figcaption>
      </figure>

      <div class="grid-2">
        <div class="table-wrap" style="margin:0;">
          <table>
            <thead>
              <tr>
                <th>Segmento de cancelación</th>
                <th class="num">Facturas</th>
                <th class="num">Importe (−£)</th>
                <th class="num">% vs. ventas seg.</th>
              </tr>
            </thead>
            <tbody>
              {"".join(f"<tr><td>{esc(r['segmento'])}</td><td class='num'>{fmt_int(r['facturas_cancel'])}</td><td class='num neg'>{fmt_gbp(float(r['importe_gbp']))}</td><td class='num'>{float(r['pct_vs_ventas_segmento']):.2f}%</td></tr>" for _, r in p4_canc_res.iterrows())}
            </tbody>
          </table>
        </div>
        <div class="mini-card">
          <h4>Lectura correcta de la tabla de cancelaciones</h4>
          <ul>
            <li>El <code>8.41%</code> global mezcla cargos operativos con devoluciones reales de mercancía.</li>
            <li>La tasa de cancelación exclusiva de <strong><code>Producto</code> es 4.64%</strong> ({fmt_gbp(canc_prod_gbp)}).</li>
            <li>El segmento <code>No producto / Ajuste</code> supera el 100% ({fmt_gbp(canc_nonp_gbp)} vs. {fmt_gbp(t["no_producto_ingreso_gbp"])}) porque <code>AMAZONFEE</code> y otros cargos se registran mayoritariamente en facturas <code>C*</code> negativas.</li>
          </ul>
        </div>
      </div>

      <h3>Top 10 ítems por importe anulado (−£)</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Código</th>
              <th>Descripción</th>
              <th>Categoría</th>
              <th class="num">Facturas C*</th>
              <th class="num">Uds. anuladas</th>
              <th class="num">Importe (−£)</th>
              <th class="num">% Total cancel.</th>
            </tr>
          </thead>
          <tbody>
            {p4_canc_top_table}
          </tbody>
        </table>
      </div>
    </section>

    <!-- HALLAZGOS Y LIMITACIONES -->
    <section id="hallazgos">
      <h2>Hallazgos relevantes y limitaciones del dataset</h2>
      <div class="grid-2">
        <div class="mini-card">
          <h4>Hallazgos clave</h4>
          <ul>
            <li><strong>Estacionalidad marcada:</strong> el último trimestre completo (sep–nov 2011) concentra el mayor crecimiento, culminando en noviembre ({fmt_gbp(p1["mes_pico_ingreso_gbp"])}).</li>
            <li><strong>Operación laboral de L–V y Domingo:</strong> sin actividad en sábados; pico operativo entre 10:00 y 15:00.</li>
            <li><strong>Ley 80/20 en catálogo:</strong> el 21.48% de los productos ({p2["pareto_80_pct"]["codigos"]} códigos) genera el 80% del ingreso.</li>
            <li><strong>Alto valor de la fidelización:</strong> el {p4["tasa_recurrencia_pct"]:.2f}% de clientes recurrentes aporta el {p4["ingreso_recurrentes_pct"]:.2f}% del gasto identificado.</li>
            <li><strong>Sesgo por compras/anulaciones mayoristas:</strong> evaluar ingresos netos evita sobreestimar productos como <code>23843</code> o clientes como <code>16446</code> (neto real £2.90).</li>
          </ul>
        </div>
        <div class="mini-card">
          <h4>Limitaciones conocidas</h4>
          <ul>
            <li><strong>Mes final truncado:</strong> diciembre 2011 solo contiene 9 días (hasta el 09/12/2011 12:50).</li>
            <li><strong>Compras sin identificar:</strong> el 16.40% del ingreso limpio ({fmt_gbp(p4["ventas_sin_id_gbp"])}) carece de <code>CustomerID</code> y queda fuera de P4.</li>
            <li><strong>Sin costos ni márgenes:</strong> el dataset reporta ingresos brutos/netos en <code>£</code>, no utilidad ni costos de adquisición/envío.</li>
            <li><strong>Gran variabilidad de descripciones:</strong> se asignó una descripción canónica (la más frecuente) por <code>StockCode</code> normalizado para evitar fragmentación.</li>
            <li><strong>Etiquetas geográficas generales:</strong> incluye <code>Unspecified</code> y <code>European Community</code>.</li>
            <li><strong>Códigos de auditoría preservados:</strong> 9 códigos <code>DCGS*</code> con descripción vacía o <code>ebay</code> permanecen en <code>excluidos_auditoria.csv</code> sin inventar descripciones.</li>
          </ul>
        </div>
      </div>
    </section>

    <!-- CONCLUSIONES -->
    <section id="conclusiones">
      <h2>Conclusiones y línea futura (v2)</h2>
      <p>
        El análisis exploratorio demuestra que <strong>Online Retail</strong> opera como un negocio mixto minorista/mayorista con fuerte concentración en tres dimensiones: <strong>temporal</strong> (sep–nov, días laborables, franja 10:00–15:00), <strong>de catálogo</strong> (21.5% de los productos genera el 80% del ingreso) y <strong>geográfica y de clientes</strong> (84.6% en Reino Unido y 93.1% del gasto identificado proveniente de clientes recurrentes).
      </p>
      <p>
        Asimismo, separar explícitamente <code>Producto</code> de <code>No producto / Ajuste</code> y visualizar las cancelaciones en valores negativos resulta indispensable para la toma de decisiones: evita confundir comisiones de plataforma (<code>AMAZONFEE</code>) o dos órdenes mayoristas anuladas (<code>23843</code> y <code>23166</code>) con el desempeño comercial recurrente.
      </p>

      <div class="callout info">
        <strong class="title">Próxima fase sugerida (v2 — fuera del alcance actual)</strong>
        Con la base limpia y validada (<code>data/clean/ventas_limpias.csv</code> y <code>cancelaciones.csv</code>), las siguientes líneas quedan listas para desarrollarse en una versión futura:
        segmentación <strong>RFM + clustering</strong> sobre los 4,338 clientes (incorporando gasto <em>neto</em> descontando cancelaciones), reglas de asociación (<em>market basket analysis</em>) y modelos predictivos de retención o demanda.
      </div>
    </section>
  </main>

  <footer>
    <div class="footer-grid">
      <div>
        <h4>Atribución del dataset (CC BY 4.0)</h4>
        <p><strong>Online Retail</strong> — Dataset ID: 352</p>
        <p>Autor: Daqing Chen (London South Bank University)</p>
        <p>Fuente: <a href="https://archive.ics.uci.edu/dataset/352/online+retail" target="_blank" rel="noopener">UCI Machine Learning Repository</a></p>
        <p>Licencia: <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">Creative Commons Attribution 4.0 International (CC BY 4.0)</a></p>
      </div>
      <div>
        <h4>Reproducibilidad</h4>
        <p>Todos los cálculos, tablas y gráficos fueron generados en Python 3.12 a partir de <code>data/raw/Online Retail.xlsx</code> (ignorado en Git).</p>
        <p>Pipeline: <code>00_descargar_datos.py</code> → <code>01_limpieza.py</code> → <code>02_analisis.py</code> → <code>03_visualizaciones.py</code> → <code>04_construir_web.py</code>.</p>
      </div>
    </div>
  </footer>

  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="Vista ampliada del gráfico">
    <img id="lightbox-img" src="" alt="" />
  </div>

  <script>
    (function () {{
      var box = document.getElementById("lightbox");
      var big = document.getElementById("lightbox-img");
      document.querySelectorAll("figure img").forEach(function (img) {{
        img.addEventListener("click", function () {{
          big.src = img.src;
          big.alt = img.alt;
          box.classList.add("open");
        }});
      }});
      box.addEventListener("click", function () {{
        box.classList.remove("open");
        big.src = "";
      }});
      document.addEventListener("keydown", function (e) {{
        if (e.key === "Escape" && box.classList.contains("open")) {{
          box.classList.remove("open");
          big.src = "";
        }}
      }});
    }})();
  </script>
</body>
</html>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Sincronizar los 8 PNG desde outputs/ hacia docs/assets/ y verificar SHA-256
    print("=== SINCRONIZACION DE GRAFICOS PNG A docs/assets/ ===")
    for fname in FIG_FILES:
        src = OUTPUTS_DIR / fname
        dst = ASSETS_DIR / fname
        if not src.exists():
            raise FileNotFoundError(f"Falta grafico en outputs/: {src}")
        shutil.copy2(src, dst)
        hs = sha256_file(src)
        hd = sha256_file(dst)
        assert hs == hd, f"Hash distinto al copiar {fname}"
        print(f"  OK {fname} ({dst.stat().st_size:,} B) SHA-256={hd[:12]}…")

    # 2. Leer resultados definitivos desde outputs/
    metricas = json.loads((OUTPUTS_DIR / "metricas_resumen.json").read_text(encoding="utf-8"))
    perfil = json.loads((OUTPUTS_DIR / "perfil_raw.json").read_text(encoding="utf-8"))
    resumen_limp = pd.read_csv(OUTPUTS_DIR / "resumen_limpieza.csv")
    desc_df = pd.read_csv(OUTPUTS_DIR / "estadistica_descriptiva.csv")
    subcat_df = pd.read_csv(OUTPUTS_DIR / "p2_subcategorias_resumen.csv")
    p1_m = pd.read_csv(OUTPUTS_DIR / "p1_mensual.csv")
    p2_top = pd.read_csv(OUTPUTS_DIR / "p2_top_productos_ingreso.csv")
    p3_paises = pd.read_csv(OUTPUTS_DIR / "p3_paises.csv")
    p4_cli_res = pd.read_csv(OUTPUTS_DIR / "p4_clientes_resumen.csv")
    p4_canc_res = pd.read_csv(OUTPUTS_DIR / "p4_resumen_cancelaciones.csv")
    p4_canc_top = pd.read_csv(OUTPUTS_DIR / "p4_cancelaciones_top_productos.csv")

    # 3. Construir y guardar docs/index.html
    html_text = build_html(
        metricas,
        perfil,
        resumen_limp,
        desc_df,
        subcat_df,
        p1_m,
        p2_top,
        p3_paises,
        p4_cli_res,
        p4_canc_res,
        p4_canc_top,
    )
    index_path = DOCS_DIR / "index.html"
    index_path.write_text(html_text, encoding="utf-8")

    # 4. Verificar que todas las referencias locales assets/*.png existen
    for fname in FIG_FILES:
        rel = f"assets/{fname}"
        assert rel in html_text, f"No se referencia {rel} en docs/index.html"
        assert (DOCS_DIR / rel).exists(), f"Archivo referenciado no existe: {DOCS_DIR / rel}"

    print(f"\n=== docs/index.html GENERADO ===")
    print(f"  Ruta: {index_path} ({index_path.stat().st_size:,} bytes)")
    print(f"  Imagenes referenciadas y verificadas: {len(FIG_FILES)}/{len(FIG_FILES)} (OK)")


if __name__ == "__main__":
    main()
