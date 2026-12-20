# Especificación del proyecto: Análisis de ventas y clientes — Online Retail

> Estado: **Alcance y decisiones v1 confirmados (plan de Etapa 1 presentado, pendiente de autorización para ejecutar)**.

## 1. Pregunta principal

¿Qué productos, mercados (países) y periodos concentran los ingresos de la tienda de comercio electrónico **Online Retail**, y cómo varía el comportamiento de compra entre clientes identificados (frecuencia, volumen, ticket promedio y devoluciones)?

- **Audiencia / usuario objetivo**: Responsable de negocio / analista comercial (y portafolio público en GitHub / GitHub Pages).
- **Decisión que apoya**: Priorizar catálogo, planificar stock e inventario frente a la estacionalidad, focalizar acciones comerciales en mercados y franjas temporales de mayor rendimiento, y preparar la base para una futura segmentación de clientes.
- **Restricciones**: Python como lenguaje principal; publicación gratuita en GitHub y GitHub Pages desde `docs/`; primera versión enfocada en exploración, limpieza, estadística descriptiva y visualización (sin Machine Learning).

## 2. Alcance de la primera versión (v1)

**Incluido**
- Auditoría reproducible del dataset original `Online Retail.xlsx` (sin modificarlo).
- Pipeline de limpieza reproducible que conserva información útil y documenta cada descarte:
  - Transacciones válidas de venta (`data/clean/ventas_limpias.csv`), conservando filas sin `CustomerID` (solo excluidas en P4) y clasificando códigos no-producto como `"No producto / Ajuste"` (excluidos en rankings/análisis específicos de productos).
  - Registro separado de cancelaciones/devoluciones (`data/clean/cancelaciones.csv`, facturas `C*`) y registro de filas descartadas/anómalas (`data/clean/excluidos_auditoria.csv` o resumen) para conciliación total.
- Estadísticas descriptivas y análisis exploratorio para responder 4 preguntas concretas.
- Exportación de tablas (`CSV`/`JSON`) y gráficos estáticos **`PNG`** (`Matplotlib`/`Seaborn`) con título, ejes, unidades (£) y fuente.
- Documentación del repositorio (`README.md`) y página web estática ligera en `docs/` publicada en GitHub Pages, alimentada exclusivamente por los archivos de `outputs/`.

**Fuera de alcance (línea futura — v2)**
- Segmentación RFM / clustering (K-Means, jerárquico, etc.).
- Modelos predictivos de *churn*, CLV o pronóstico de demanda.
- Reglas de asociación (*market basket analysis* / Apriori).
- Dashboards con backend o actualización en tiempo real.

## 3. Flujo del proyecto (entrada → proceso → salida)

```text
obtener  →  limpiar  →  analizar  →  visualizar  →  publicar
```

| Etapa | Entrada | Proceso (Python) | Salida verificable |
| --- | --- | --- | --- |
| **Obtener** | `Online Retail.xlsx` (ubicado hoy en la raíz; se moverá/copiará a `data/raw/` al iniciar el desarrollo) | Verificación de integridad (SHA-256, hojas, filas, columnas) y perfilado inicial | Reporte de auditoría en consola / `outputs/perfil_raw.json` |
| **Limpiar** | `data/raw/Online Retail.xlsx` | Normalización de tipos y texto, deduplicación exacta, separación de cancelaciones/ajustes/códigos no-producto y valores anómalos | `data/clean/ventas_limpias.csv` (o `.parquet`), `data/clean/cancelaciones.csv`, `outputs/resumen_limpieza.csv` |
| **Analizar** | `data/clean/*.csv` | Estadística descriptiva y cálculos por periodo, producto, país y cliente | Tablas agregadas en `outputs/*.csv` y resumen numérico en `outputs/metricas_resumen.json` |
| **Visualizar** | `outputs/*.csv` | Generación de gráficos con títulos claros, ejes, unidades (£) y fuente | Gráficos en `outputs/fig_*.png` / `outputs/fig_*.html` |
| **Publicar** | `outputs/` | Página estática ligera en HTML/CSS/JS en `docs/` (copiando o enlazando solo activos de `outputs/`) | `docs/index.html` desplegado en GitHub Pages |

## 4. Preguntas de análisis (v1)

| # | Pregunta | Cálculo principal | Gráfico propuesto |
| --- | --- | --- | --- |
| **P1** | ¿Cómo evolucionan los ingresos, pedidos y clientes activos a lo largo del tiempo (mes, día de semana y hora), y qué impacto tiene diciembre de 2011 al estar incompleto? | Suma de ingresos (`Quantity × UnitPrice`), conteo de facturas únicas y clientes únicos por mes/día/hora; comparación intermensual excluyendo o marcando `2011-12` (solo 9 días) | Serie temporal mensual (barras o líneas, destacando `2011-12` incompleto) + mapa de calor día de semana × hora |
| **P2** | ¿Qué productos generan mayores ingresos y volumen de unidades vendidas, y qué tanto se concentran las ventas (efecto Pareto)? | Ranking Top 10–15 por ingreso y por unidades; participación acumulada (%) por `StockCode` normalizado (normalizando mayúsculas y descripción canónica) | Gráfico de barras horizontal (Top 15 productos por ingreso) + curva Pareto acumulada |
| **P3** | ¿Qué países aportan más ingresos y cómo difiere el ticket promedio entre Reino Unido y los mercados internacionales? | Suma de ingresos, % del total, facturas únicas y mediana/promedio del valor por factura por `Country` (comparando con y sin Reino Unido) | Barras comparativas de ingresos Top 10 países (vista con UK y vista sin UK) + tabla resumen |
| **P4** | ¿Cómo se comporta la base de clientes identificados (frecuencia, gasto total, ticket por pedido) y cuál es la magnitud de las cancelaciones/devoluciones? | Distribución (mediana, IQR, P90/P99) de pedidos y gasto por `CustomerID`; % de ingresos perdidos por facturas `C*` respecto a la venta bruta | Histograma/boxplot (escala adecuada o truncado al P99 con nota) del gasto por cliente + barras comparativas venta bruta vs cancelaciones |

## 5. Supuestos y riesgos conocidos

- **Moneda**: los precios (`UnitPrice`) están en libras esterlinas (`£`, GBP), según la documentación oficial del dataset UCI ID 352.
- **Clientes sin identificar**: el `24.93%` de las filas (`135,080`) no tiene `CustomerID`. Para análisis de ventas totales (P1–P3) pueden conservarse o separarse según se decida; para análisis de clientes (P4) solo pueden incluirse registros con `CustomerID`.
- **Periodo incompleto en diciembre 2011**: los datos cubren del `2010-12-01 08:26` al `2011-12-09 12:50`; **diciembre 2011 no es comparable** a meses completos sin ajustar o marcar la salvedad.
- **Distribución altamente asimétrica**: existen compras mayoristas (p. ej. `Quantity = 80,995` y su cancelación `-80,995`), por lo que conviene reportar **mediana e IQR junto al promedio**.
- **Privacidad**: `CustomerID` es un identificador numérico seudonimizado sin nombres ni correos; no hay PII directa.

## 6. Criterios de aceptación (v1)

| Etapa | Criterio verificable | Estado |
| --- | --- | --- |
| Obtención | `Online Retail.xlsx` verificado: 1 hoja (`Online Retail`), 541,909 filas, 8 columnas, SHA-256 registrado en `datos.md`, copiado a `data/raw/` | **Verificado** |
| Limpieza | Script reproducible reporta filas antes/después por cada regla; 0 duplicados exactos restantes; `Quantity > 0` y `UnitPrice > 0` en tabla de ventas limpias; cancelaciones `C*` aisladas en tabla separada; `StockCode` y `Description` normalizados; conciliación exacta | **Verificado (Etapa 1)** |
| Análisis | Tablas de P1–P4 exportadas a `outputs/` con conciliación de totales (`ventas_limpias = £10,631,048.74`, `cancelaciones = -£893,979.73`, `excluidos = £10,678.92` → neto crudo `£9,747,747.93`) | **Verificado (Etapa 2)** |
| Visualización | 8 gráficos estáticos `PNG` en `outputs/` (P1–P4 + auditoría de limpieza), todos con título, ejes etiquetados, unidades (`£`), nota de filtros, cancelaciones en negativo y fuente | **Verificado (Etapa 3)** |
| Publicación | `README.md` completo (pregunta, fuente CC BY 4.0, instalación y reproducción) y `docs/index.html` + `docs/assets/*.png` verificados localmente | **Verificado en local (Etapa 4)** · Pendiente despliegue GitHub Pages (Etapa 5) |

## 7. Decisiones confirmadas (v1)

1. **Filas sin `CustomerID` (`135,080` filas, `24.93%`)**: se **conservan** en el dataset limpio general para P1–P3 y se **excluyen únicamente** en el análisis de clientes (P4).
2. **Códigos no-producto** (`POST`, `DOT`, `M`/`m`, `C2`, `D`, `S`, `BANK CHARGES`, `AMAZONFEE`, `CRUK`, `B`, etc. verificables en los datos): se **clasifican** con la categoría `"No producto / Ajuste"` (`ItemCategory` / `is_non_product`), conservándolos en los análisis generales cuando corresponda y **excluyéndolos** de rankings y análisis específicos de productos (P2).
3. **GitHub y gráficos web**: `Online Retail.xlsx` **no se sube** al repositorio (`.gitignore` + instrucciones de descarga desde UCI ID 352); los gráficos para GitHub Pages serán **PNG estáticos** generados con `Matplotlib`/`Seaborn`.
