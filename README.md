# Análisis exploratorio de ventas y clientes — Online Retail

Proyecto reproducible de ciencia de datos en Python sobre el dataset transaccional **Online Retail** (comercio electrónico minorista y mayorista del Reino Unido, **01/12/2010 – 09/12/2011**). Incluye auditoría y limpieza con conciliación contable exacta, análisis estadístico descriptivo y exploratorio (**P1–P4**), visualizaciones estáticas **PNG** de nivel académico e informe web estático en `docs/` preparado para **GitHub Pages**.

> **Informe web publicado (GitHub Pages)**: [https://niel-anth.github.io/online-retail-antigravity/](https://niel-anth.github.io/online-retail-antigravity/)
>
> **Estado**: Etapas 1–5 completadas y verificadas (repositorio y sitio web publicados en GitHub Pages).

---

## Pregunta principal

¿Qué productos, mercados (países) y periodos concentran los ingresos de la tienda de comercio electrónico **Online Retail**, y cómo varía el comportamiento de compra entre clientes identificados (frecuencia, volumen, ticket promedio y devoluciones)?

## Resumen de resultados verificados

- **Conciliación exacta**: `541,909` filas originales y `£9,747,747.93` netos crudos conciliados (diferencia de redondeo `£0.0040 < £0.01`).
- **Ventas limpias**: `524,877` líneas · `19,959` facturas · **`£10,631,048.74`** brutos (`Producto`: `£10,247,219.32`, `96.39%`; `No producto / Ajuste`: `£383,829.42`, `3.61%`).
- **Cancelaciones (`C*`, valores negativos)**: `9,251` líneas · `3,836` facturas · **`−£893,979.73`** (`8.41%` de ventas limpias). El `46.77%` corresponde a `No producto / Ajuste` (`AMAZONFEE`, `M`, `POST`…); en `Producto`, solo **dos cancelaciones mayoristas** — **`23843` (`C581484`: `−£168,469.60`)** y **`23166` (`C541433`: `−£77,183.60`)** — explican el `51.62%` de las devoluciones de mercancía.
- **P1 (Tiempo)**: pico completo en **`2011-11`** (`£1,503,866.78`) y valle en **`2011-02`** (`£522,545.56`). `2011-12` está incompleto (9 días). Jueves es el día pico (`£2,199,292.57`); Sábado registra `0` transacciones; hora pico `10:00` (`£1,444,814.77`).
- **P2 (Productos y Pareto)**: sobre `3,799` códigos de `Producto` (excluyendo `No producto / Ajuste` y los 5 vales de regalo `GIFT_0001_10..50`), `234` códigos (`6.16%`) generan el `50%`, `816` (`21.48%`) el `80%` y `1,319` (`34.72%`) el `90%` del ingreso.
- **P3 (Países)**: Reino Unido concentra **`£8,990,682.03` (`84.57%`)** con ticket mediano de `£299.94`, frente a `£1,640,366.71` (`15.43%`) en los 37 mercados/etiquetas internacionales con ticket mediano de **`£424.06`** (`+41.4%`).
- **P4 (Clientes identificados)**: `4,338` clientes (`83.60%` del ingreso limpio). Los clientes recurrentes (`≥ 2` pedidos: **`65.58%`**) generan **`93.09%`** del gasto identificado; el Top `20%` (`868` clientes) concentra el **`74.68%`**.

> **Línea futura (v2 — fuera del alcance actual)**: segmentación RFM / clustering sobre gasto neto y modelos predictivos de retención o demanda.

---

## Fuente y atribución (CC BY 4.0)

- **Dataset**: *Online Retail* (Dataset ID: 352)
- **Autor**: Daqing Chen (London South Bank University)
- **Repositorio**: [UCI Machine Learning Repository — Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail)
- **Licencia**: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

El archivo original `Online Retail.xlsx` (`22.62 MiB`) **no se versiona** en Git (está incluido en `.gitignore`), así como tampoco los CSV derivados en `data/clean/`.

---

## Requisitos e instalación

- **Python**: `3.12` (probado con `3.12.10`)
- **Dependencias exactas** (en [requirements.txt](requirements.txt)): `pandas==3.0.1`, `numpy==2.4.3`, `matplotlib==3.10.8`, `seaborn==0.13.2`, `openpyxl==3.1.5`.

```powershell
# 1. Crear y activar entorno virtual
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependencias
pip install -r requirements.txt
```

## Cómo reproducir el pipeline completo

```powershell
# 1. Descargar Online Retail.xlsx a data/raw/ (verifica SHA-256)
python analysis/00_descargar_datos.py

# 2. Etapa 1: auditoría y limpieza reproducible -> data/clean/ y outputs/
python analysis/01_limpieza.py

# 3. Etapa 2: estadística descriptiva y análisis P1-P4 -> outputs/
python analysis/02_analisis.py

# 4. Etapa 3: generación de 8 gráficos estáticos PNG -> outputs/
python analysis/03_visualizaciones.py

# 5. Etapa 4: sincronización PNG y generación de docs/index.html
python analysis/04_construir_web.py
```

Para ver el informe web en local, abre `docs/index.html` en tu navegador (es un sitio estático autocontenido con rutas relativas a `docs/assets/*.png`).

---

## Estructura del repositorio

```text
data/raw/        Online Retail.xlsx (ignorado en Git — no editar a mano)
data/clean/      ventas_limpias.csv, cancelaciones.csv, excluidos_auditoria.csv (ignorados en Git)
analysis/        scripts reproducibles (00_descargar_datos.py ... 04_construir_web.py)
outputs/         tablas CSV/JSON de auditoría y resultados P1-P4 + 8 gráficos PNG
docs/            informe web estático (index.html + assets/*.png) listo para GitHub Pages
README.md        descripción, atribución CC BY 4.0, instalación y reproducción
requirements.txt dependencias exactas de Python
```

## Documentación técnica

- [especificacion.md](especificacion.md) — pregunta principal, alcance v1, preguntas P1–P4 y criterios de aceptación.
- [datos.md](datos.md) — fuente, SHA-256, diccionario de variables, calidad y reglas definitivas de limpieza.
- [AGENTS.md](AGENTS.md) — convenciones de trabajo para agentes de código.
- [memory.md](memory.md) — estado actual, comprobaciones ejecutadas y registro de IA.

## Publicación en GitHub Pages

- **Sitio público**: [https://niel-anth.github.io/online-retail-antigravity/](https://niel-anth.github.io/online-retail-antigravity/)
- **Repositorio**: [https://github.com/Niel-Anth/online-retail-antigravity](https://github.com/Niel-Anth/online-retail-antigravity)
- **Configuración**: `Settings → Pages → Deploy from a branch → main / /docs` (HTTPS forzado activado).
