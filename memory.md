# memory.md

Memoria operativa del proyecto de datos **Online Retail**.

## Estado actual

- **Fase**: **Proyecto completado — Etapas 1 a 5 finalizadas, publicadas y verificadas en vivo.**
- **Repositorio GitHub**: `https://github.com/Niel-Anth/online-retail-antigravity` (público, rama `main`, commit inicial `cd11373`).
- **Informe web (GitHub Pages)**: `https://niel-anth.github.io/online-retail-antigravity/` (`main` / `/docs`, Enforce HTTPS activado).
- **Fecha de última actualización**: `2026-12-20`.
- **Entorno**: `.venv` (Python `3.12.10`, `pandas==3.0.1`, `numpy==2.4.3`, `matplotlib==3.10.8`, `seaborn==0.13.2`, `openpyxl==3.1.5`).
- **Archivos de Etapa 1**: `.gitignore`, `requirements.txt`, `data/raw/Online Retail.xlsx`, `data/clean/{ventas_limpias,cancelaciones,excluidos_auditoria}.csv`, `analysis/{00_descargar_datos,01_limpieza}.py`, `outputs/{perfil_raw.json,resumen_limpieza.csv,revision_stockcodes_no_estandar.csv}`.
- **Archivos de Etapa 2**: `analysis/02_analisis.py`, `outputs/{estadistica_descriptiva,p1_mensual,p1_dia_semana,p1_hora,p1_heatmap_dia_hora,p2_categorias_resumen,p2_subcategorias_resumen,p2_top_productos_ingreso,p2_top_productos_unidades,p2_pareto_productos,p3_paises,p4_clientes,p4_clientes_resumen,p4_resumen_cancelaciones,p4_cancelaciones_top_productos}.csv`, `outputs/metricas_resumen.json`.
- **Archivos de Etapa 3**: `analysis/03_visualizaciones.py`, `outputs/fig_00..07*.png`.
- **Archivos de Etapa 4**: `analysis/04_construir_web.py`, `docs/index.html` (`54,481` B), `docs/assets/fig_00..07*.png` (copia exacta SHA-256), `README.md` final.
- **Archivos de Etapa 5 (preparación)**: `docs/.nojekyll` (desactiva Jekyll en GitHub Pages). Decisión confirmada: **incluir `.agents/`** (`6` archivos Markdown) en el repositorio público.

## Decisiones confirmadas

- Usar **Python** como lenguaje de análisis.
- Primera versión (v1) centrada en: revisión, limpieza, estadística descriptiva/exploratoria y visualizaciones.
- Segmentación de clientes y modelos de Machine Learning quedan explícitamente para una **fase futura (v2)**.
- **Filas sin `CustomerID` (`135,080` / `24.93%`)**: conservarlas en el dataset limpio general para P1–P3 y excluirlas únicamente en el análisis de clientes (P4).
- **Códigos no estándar (35 códigos tras normalizar)**:
  - **`"No producto / Ajuste"` (17 códigos)**: 10 financieros/logísticos/ajustes (`POST`, `DOT`, `C2`, `M`, `D`, `S`, `BANK CHARGES`, `AMAZONFEE`, `CRUK`, `B`), 5 vales de regalo (`GIFT_0001_10..50`, subcategoría `"Vale de regalo"`) y 2 de mercancía destruida (`79323LP`, `79323GR`).
  - **`"Producto"` (18 códigos)**: `15056BL`, `7` `DCGS*` con descripción comercial identificable, `PADS` (con observación por precio unitario bajo `£0.001`) y `9` `DCGS*` vacíos/`ebay` conservados en auditoría (`excluidos_auditoria.csv`) sin inventar descripción.
  - **`ItemCategory`** contiene **exclusivamente** `"Producto"` y `"No producto / Ajuste"`; las subcategorías y observaciones van en `ItemSubcategory` e `ItemObservation`.
- **GitHub y gráficos**: **no subir** `Online Retail.xlsx` al repositorio (mantenerlo en `.gitignore` y documentar descarga desde UCI ID 352); generar gráficos estáticos **PNG** con **Matplotlib/Seaborn** para GitHub Pages (`docs/`).
- No modificar el archivo original `Online Retail.xlsx`.

## Decisiones abiertas

- Ninguna pendiente para la versión v1 (las 5 etapas están cerradas y verificadas).
- *Línea futura opcional (v2)*: segmentación RFM / clustering sobre gasto neto, reglas de asociación o modelos predictivos.

## Comprobaciones ejecutadas

| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| Preparación | Inspección del repositorio `santiagozevallosq/inicia-tu-proyecto` y skills locales | Ambas skills presentes y actualizadas en `.agents/skills/` | Verificado |
| Entorno | Revisión de Python, paquetes instalados y `git` | Python 3.12.10, pandas 3.0.1, numpy 2.4.3, matplotlib 3.10.8, seaborn 0.13.2, lxml 6.1.3, git 2.55.0 (`openpyxl` aún **no instalado**) | Verificado |
| Obtención (auditoría inicial) | SHA-256, metadatos internos y lectura completa de las 541,909 filas de `Online Retail.xlsx` | 1 hoja (`Online Retail`), 541,909 filas, 8 columnas, SHA-256 `43465A06...4676D`, conciliación exacta de ingresos (`£10,666,684.54 − £896,812.49 − £22,124.12 = £9,747,747.93`) | Verificado |
| Verificación pre-Etapa 1 | Re-verificación de existencia, tamaño, SHA-256, hoja, dimensión XML y encabezados | `EXISTS: True`, `23,715,344` bytes, SHA-256 `43465A06...4676D`, hoja `Online Retail`, rango `A1:H541910` (541,909 filas + encabezado), 8 columnas exactas | Verificado |
| Estructura del repo | Crear `data/raw/`, `data/clean/`, `analysis/`, `outputs/`, `docs/`, `requirements.txt`, `README.md`, `.gitignore` y `.venv` | Carpetas creadas, `Online Retail.xlsx` copiado a `data/raw/` (SHA-256 idéntico) e ignorado por Git (`!! Online Retail.xlsx`, `!! data/`, `!! .venv/`) | **Verificado** |
| Limpieza (Etapa 1 definitiva) | `analysis/01_limpieza.py` regenerado con las 7 decisiones de códigos no estándar y validado desde disco | `ItemCategory` estrictamente 2 valores en los 4 archivos; `524,877 + 9,251 + 7,781 = 541,909` filas; ingresos `£10,631,048.74 + (-£893,979.73) + £10,678.92 = £9,747,747.93` (dif. `£0.0040 < £0.01`); `0` duplicados; `0` fugas en ranking `Producto` (`522,540` filas, `3,799` códigos, `£10,247,219.32`); `No producto / Ajuste` (`2,337` filas, `12` códigos, `£383,829.42`); `PADS` con observación; `DCGS*` auditoría (`9` filas) preservados en `excluidos_auditoria.csv` | **Verificado** |
| Análisis (Etapa 2) | `analysis/02_analisis.py` ejecutado en `.venv` exclusivamente sobre `data/clean/` | 16 archivos regenerados en `outputs/` (`metricas_resumen.json` + 15 CSV); `checks_etapa2` = 8/8 `true`; `0` códigos no-producto/vales en ranking `Producto` (`3,799` códigos); conciliación exacta en P1, P2, P3, P4 y cancelaciones | **Verificado** |
| Visualización (Etapa 3) | `analysis/03_visualizaciones.py` ejecutado en `.venv` sobre tablas definitivas de Etapa 2 + inspección visual de los 8 PNG | 8 gráficos PNG generados en `outputs/` (`fig_00`–`fig_07`), títulos/ejes/unidades (£)/notas/fuente completos, cancelaciones en negativo (`−£`), `C581484` (`23843`, `−£168,469.60`) y `C541433` (`23166`, `−£77,183.60`) verificadas y destacadas, 0 solapes ni recortes tras pulido visual | **Verificado** |
| Web local y docs (Etapa 4) | `analysis/04_construir_web.py` + `README.md` + validación de enlaces, imágenes, hashes e indicadores | `8/8` PNG en `docs/assets/` con SHA-256 idéntico a `outputs/`; `8/8` `<img>` y `8/8` anclas internas válidas; `0` rutas inválidas (`../`, `file:///`); `18/18` indicadores contrastados con `metricas_resumen.json` y CSV | **Verificado (local)** |
| Publicación (Etapa 5) | Commit inicial (`cd11373`), `push` a `origin/main` y verificación en vivo de GitHub Pages (`main` / `/docs`, HTTPS) | `56` archivos publicados (`0` prohibidos); `HTTP 200 OK` en la URL pública; redirección `http:// → https://`; `8/8` PNG cargando con tamaño exacto; `9` tablas y `8` secciones; navegación y *lightbox* funcionales; `0` errores 4xx/5xx ni de consola | **Verificado (en vivo)** |

## Registro de IA

| Fecha | Qué se pidió | Qué se hizo / aceptó | Cómo se comprobó |
| --- | --- | --- | --- |
| `2026-12-19` | Revisar e instalar skills de `santiagozevallosq/inicia-tu-proyecto` | Se verificó contra la API de GitHub que ambas skills ya estaban instaladas y actualizadas en `.agents/skills/` (solo difieren saltos de línea CRLF/LF). | Comparación archivo por archivo contra `raw.githubusercontent.com`. |
| `2026-12-19` | `/inicia-tu-proyecto-datos`: revisar `Online Retail.xlsx` y elaborar propuesta inicial antes de desarrollar | Se inspeccionó el `.xlsx` completo con un script streaming (`lxml`), se verificó origen UCI ID 352 (CC BY 4.0) y se redactaron `especificacion.md`, `datos.md`, `AGENTS.md`, `CLAUDE.md` y `memory.md`. | Lectura de las 541,909 filas, SHA-256 y conciliación contable exacta de totales (`£0.00` de diferencia). |

| `2026-12-19` | Confirmación de las 3 decisiones y solicitud del plan de Etapa 1 | Se actualizó la documentación (`AGENTS.md`, `especificacion.md`, `datos.md`, `memory.md`), se re-verificó la integridad/dimensión del `.xlsx` sin transformarlo y se presentó el plan detallado de la Etapa 1. | Verificación directa en Python (`A1:H541910`, SHA-256 idéntico). |

| `2026-12-19` | Ejecución exclusiva de la Etapa 1 y parada antes de la Etapa 2 | Se configuró `.venv` con Python 3.12.10 y `openpyxl==3.1.5`, se copió `Online Retail.xlsx` a `data/raw/` sin tocar el original, se creó `.gitignore`/`requirements.txt`/`README.md` base, se inicializó Git y se ejecutó `analysis/01_limpieza.py` generando los CSV limpios y auditorías. Se detectó además que las 3 facturas `A*` (`A563185` `+£11,062.06`, `A563186` y `A563187` `-£11,062.06`) netean `-£11,062.06`. | Verificación independiente en Python sobre los CSV en disco (`5/5` comprobaciones OK) y `git status --short --ignored`. |

| `2026-12-20` | Aplicación definitiva de los 7 ajustes de clasificación en códigos no estándar | Se actualizó `analysis/01_limpieza.py` (añadiendo `ItemSubcategory` e `ItemObservation`, reclasificando `GIFT_0001_10..50` y `79323LP`/`79323GR` a `"No producto / Ajuste"`, documentando `PADS` y conservando `DCGS*` vacíos/`ebay`), se regeneraron `data/clean/*.csv` y las auditorías de `outputs/`, y se actualizaron `datos.md` y `memory.md`. | Validación independiente en Python sobre los 4 CSV (`ItemCategory` 2 valores, filas `541,909`, ingresos dif. `£0.0040`, `0` duplicados, `0` fugas en rankings de producto). |

| `2026-12-20` | Autorización y ejecución exclusiva de la Etapa 2 (P1–P4) | Se creó y ejecutó `analysis/02_analisis.py` leyendo exclusivamente `data/clean/*.csv`, regenerando `estadistica_descriptiva.csv`, las tablas P1–P4 y `metricas_resumen.json` en `outputs/`. Se identificaron dos cancelaciones mayoristas puntuales (`C581484`/`23843` en `2011-12` por `-£168,469.60` y `C541433`/`23166` en `2011-01` por `-£77,183.60`), así como que `No producto / Ajuste` explica el `46.77%` del valor cancelado. | 8/8 aserciones internas de conciliación + lectura y verificación cruzada de los CSV y JSON generados. |

| `2026-12-20` | Autorización y ejecución exclusiva de la Etapa 3 (visualizaciones PNG) | Se creó y ejecutó `analysis/03_visualizaciones.py` generando 8 gráficos PNG académicos en `outputs/` (auditoría + P1–P4). Las cancelaciones se representan en eje negativo (`−£`), destacando `23843` (`C581484: −£168,469.60`) y `23166` (`C541433: −£77,183.60`). Se inspeccionaron visualmente y se corrigieron solapes/recortes en `fig_00`, `fig_01`, `fig_03`, `fig_05`, `fig_06` y `fig_07`. | Aserciones exactas sobre `C581484`/`C541433` + inspección visual directa de los 8 PNG regenerados. |
| `2026-12-20` | Autorización y ejecución exclusiva de la Etapa 4 (informe web y `README.md`) | Se creó y ejecutó `analysis/04_construir_web.py` para sincronizar los 8 PNG definitivos a `docs/assets/` y generar `docs/index.html` exclusivamente desde `outputs/`. Se finalizó `README.md` con descripción, hallazgos, estructura, instalación, pipeline y atribución CC BY 4.0. | Verificación Python: `8/8` SHA-256 idénticos, `8/8` `<img>` y anclas internas OK, `18/18` indicadores verificados, `0` rutas rotas, sin remoto ni push. |

| `2026-12-20` | Autorización de Etapa 4 (web) + preparación de Etapa 5 (GitHub Pages) | Se añadió `docs/.nojekyll`, se auditó el árbol Git (`Online Retail.xlsx`, `data/` y `.venv/` ignorados), se escanearon los archivos de texto (0 correos, 0 tokens, 0 rutas locales `C:\Users`) y se verificó `README.md` (0 enlaces rotos). No se hizo commit (faltan `user.name`/`user.email` en Git) ni `push` (sin remoto). | `git status --short --ignored`, escaneo regex en Python y verificación de tamaño (`~4.71 MiB`). |
| `2026-12-20` | Confirmación de incluir `.agents/` en el repo público (sin commit ni push aún) | Se mantuvieron los `56` archivos preparados en *staging* (incluida `.agents/`). Se re-verificó la exclusión de `Online Retail.xlsx`, `data/` y `.venv/`. | `git diff --cached --name-only` + `git check-ignore -v`. |
| `2026-12-20` | Publicación del repositorio y verificación de GitHub Pages (Etapa 5) | Se configuraron `user.name` (`Niel-Anth`), `user.email` y remoto `origin`; se realizó commit inicial `cd11373` y `git push -u origin main`. Tras activar GitHub Pages (`main` / `/docs`, HTTPS), se verificó la URL pública `https://niel-anth.github.io/online-retail-antigravity/`. | API de GitHub (`56` blobs, `0` excluidos) + HTTP `200` y navegador en vivo (`8/8` PNG, `9` tablas, `0` errores de consola/red). |
| `2026-12-20` | Cierre documental final (`README.md` y `memory.md`) | Se añadió el enlace público de GitHub Pages al inicio y en la sección de publicación de `README.md`, y se registró el cierre de las 5 etapas y las URLs en `memory.md` sin alterar datos, scripts, gráficos ni resultados. | Revisión de `git diff`, verificación de enlaces en `README.md` y comprobación HTTP de GitHub Pages tras el push. |

## Próximo paso concreto

Proyecto v1 finalizado y publicado. Eventuales mejoras futuras (v2): segmentación RFM / clustering sobre gasto neto (descontando cancelaciones) y modelos predictivos de retención o demanda.
