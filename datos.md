# Diccionario y calidad de datos — Online Retail

## 1. Fuente y licencia

- **Archivo local**: `Online Retail.xlsx` (actualmente en la raíz del proyecto; `23,715,344` bytes / `22.62 MiB`).
- **SHA-256**: `43465A06F2CCF7C8B5BD2892BC7DEFB52F97487934FE93B16AE4C3936424676D`
- **Metadatos internos del `.xlsx`**: creado y modificado el `2015-11-06` (`docProps/core.xml`), aplicación Microsoft Excel `15.0300`, 1 sola hoja llamada `Online Retail`.
- **Origen de referencia**: [UCI Machine Learning Repository — Online Retail (Dataset ID: 352)](https://archive.ics.uci.edu/dataset/352/online+retail) (autor: Daqing Chen, London South Bank University).
- **Licencia**: Creative Commons Attribution 4.0 International (**CC BY 4.0**). Se debe dar atribución al autor y fuente en el `README.md` y en la web.
- **Método de obtención**: archivo local ya provisto en el proyecto (sin necesidad de scraping ni API). Al iniciar la implementación se recomienda colocarlo en `data/raw/Online Retail.xlsx` sin modificarlo.
- **Fecha de inspección**: `2026-12-19` (mediante script de lectura streaming XML en Python).

## 2. Resumen dimensional y temporal

- **Filas de datos**: `541,909`
- **Columnas**: `8`
- **Periodo cubierto**: `2010-12-01 08:26:00` a `2011-12-09 12:50:00` (0 fallos de fecha).
  - Nota: `2011-12` solo cubre **9 días** (`25,525` filas frente a `42,481` en `2010-12`).
- **Facturas únicas (`InvoiceNo`)**: `25,900` (de las cuales `3,836` son cancelaciones con prefijo `C`).
- **Clientes únicos identificados (`CustomerID`)**: `4,372` (rango `12346`–`18287`).
- **Países únicos (`Country`)**: `38` (Reino Unido concentra `495,478` filas = `91.43%`).
- **Totales brutos de referencia (`Quantity × UnitPrice`, sin limpiar)**:
  - Neto (todas las filas): `£9,747,747.93`
  - Solo cancelaciones (`InvoiceNo` empieza por `C`, `9,288` filas): `-£896,812.49`
  - Solo filas con `Quantity > 0`, `UnitPrice > 0` y sin prefijo `C`: `£10,666,684.54` (incluye `A563185` por `+£11,062.06`)
  - Ajustes de deuda incobrable (`A563185: +£11,062.06`, `A563186: -£11,062.06`, `A563187: -£11,062.06`): neto **`-£11,062.06`**

## 3. Diccionario de variables (inspección real del archivo original)

| Columna | Tipo en Excel (conteo) | Tipo sugerido en pandas | Nulos (%) | Significado y observaciones |
| --- | --- | --- | --- | --- |
| `InvoiceNo` | mixto: `int` (532,618), `str` (9,291) | `string` | `0` (`0.00%`) | Número de factura (6 dígitos). Prefijo `C` = cancelación (9,288 filas); prefijo `A` = ajuste contable (3 filas). |
| `StockCode` | mixto: `int` (487,036), `str` (54,873) | `string` | `0` (`0.00%`) | Código de producto. Mayormente 5 dígitos (+ letra opcional). Incluye 37 códigos no estándar (3,385 filas) y variantes de mayúsculas/minúsculas. |
| `Description` | mixto: `str` (540,454), `int` (1) | `string` | `1,454` (`0.27%`) | Nombre del producto o nota interna. Unidad: texto. Hay 4,223 valores únicos crudos; 113,452 filas tienen espacios al inicio/final. |
| `Quantity` | `int` (541,909) | `Int64` / `int64` | `0` (`0.00%`) | Unidades por línea de factura (negativas en devoluciones/ajustes). Rango: `-80,995` a `80,995`; mediana `3`; promedio `9.55`. |
| `InvoiceDate` | serial Excel `builtin:22` (541,909) | `datetime64[ns]` | `0` (`0.00%`) | Fecha y hora de emisión de la factura. Sin errores de conversión. |
| `UnitPrice` | `float` (537,406), `int` (4,503) | `float64` | `0` (`0.00%`) | Precio unitario en libras esterlinas (`£`). Rango: `-11,062.06` a `38,970.00`; mediana `2.08`; promedio `4.61`. |
| `CustomerID` | `int` (406,829) | `string` o `Int64` | `135,080` (`24.93%`) | Identificador numérico único del cliente (5 dígitos). Al cargar con pandas se convierte a float si no se tipa como `Int64`/`string`. |
| `Country` | `str` (541,909) | `string` / `category` | `0` (`0.00%`) | País del cliente (38 valores; incluye etiquetas generales como `Unspecified` y `European Community`, además de `EIRE` y `RSA`). |

## 4. Problemas de calidad e inconsistencias detectados

1. **Valores perdidos**:
   - `CustomerID`: `135,080` filas (`24.93%`).
   - `Description`: `1,454` filas (`0.27%`). **Las 1,454 filas sin `Description` también carecen de `CustomerID`** (`0` filas tienen `CustomerID` y carecen de `Description`).
2. **Duplicados exactos**:
   - `5,268` filas duplicadas en exceso (comparando las 8 columnas exactas), agrupadas en `4,879` grupos (`536,641` filas únicas exactas).
   - Solo `43` de esas filas duplicadas no tienen `CustomerID`.
3. **Cancelaciones y cantidades negativas**:
   - `10,624` filas con `Quantity < 0` (`0` filas con `Quantity == 0`, `0` no enteras).
   - `9,288` corresponden a facturas `C*` (`3,836` facturas únicas; ninguna factura `C*` tiene `Quantity > 0`).
   - `1,336` filas tienen `Quantity < 0` **sin** prefijo `C` (en las muestras vistas: sin `Description`, sin `CustomerID` y con `UnitPrice == 0`, compatibles con ajustes de inventario/mermas).
4. **Precios unitarios cero o negativos**:
   - `UnitPrice == 0`: `2,515` filas (`40` con `CustomerID` y `2,475` sin `CustomerID`).
   - `UnitPrice < 0`: `2` filas exactas: `A563186` y `A563187` (`StockCode = 'B'`, `Description = 'Adjust bad debt'`, `UnitPrice = -11062.06`, `CustomerID = nulo`, `Country = 'United Kingdom'`).
5. **Códigos no estándar / cargos operativos (`StockCode`)**:
   - Tras normalizar mayúsculas/espacios (`M`/`m` → `M`, `15056BL`/`15056bl` → `15056BL`), existen **`35` códigos únicos no estándar** (`3,385` filas, ingreso neto crudo `-£28,299.28`) que no siguen el patrón de 5 dígitos + letra opcional.
   - **Clasificación definitiva**:
     - **`No producto / Ajuste` (`17` códigos)**: 10 financieros/logísticos/ajustes (`POST`, `DOT`, `M`, `C2`, `D`, `S`, `BANK CHARGES`, `AMAZONFEE`, `CRUK`, `B`), 5 vales de regalo (`GIFT_0001_10`–`50`, subcategoría `"Vale de regalo"`) y 2 de mercancía destruida (`79323LP`, `79323GR`).
     - **`Producto` (`18` códigos)**: `15056BL`, `7` `DCGS*` con descripción comercial identificable, `PADS` (con observación por precio unitario bajo `£0.001`) y `9` `DCGS*` con descripción vacía/`ebay` conservados en auditoría (`excluidos_auditoria.csv`, `Quantity < 0`, `UnitPrice = 0`) sin inventar descripción.
6. **Inconsistencias en `Description`**:
   - `1` celda aparece con tipo numérico (`int`) en lugar de texto.
   - `113,452` filas tienen espacios en blanco iniciales o finales.
   - `647` valores de `StockCode` se asocian a más de una `Description` (tras `strip()`).
   - Existen notas operativas en minúsculas/mixtas (`manual`: 572, `check`: 162, `?`: 81, `discount`: 77, `damaged`: 65, `bank`: 37, `found`: 37, `adjust`: 34, `throw`: 23, `wrong`: 19, `wet`: 16, `missing`: 11, `unsaleable`: 10).
7. **Valores extremos (outliers)**:
   - `Quantity`: mínimo `-80,995`, P1 `-2`, P25 `1`, mediana `3`, P75 `10`, P99 `100`, máximo `80,995`.
   - `UnitPrice`: mínimo `-11,062.06`, P1 `0.19`, P25 `1.25`, mediana `2.08`, P75 `4.13`, P99 `18.00`, máximo `38,970.00`.
8. **Distribución geográfica y cobertura temporal**:
   - `United Kingdom`: `91.43%` de las filas y `£8,187,806.36` (`84.00%` del ingreso neto total).
   - Etiquetas no-país en `Country`: `Unspecified`, `European Community`.
   - `2011-12` es un mes parcial (hasta el día 9).

## 5. Desglose mensual de referencia (datos crudos)

| Mes | Filas | Clientes únicos (no nulos) | Ingreso neto (todas) | Ingreso bruto (`Q>0`, `P>0`, sin `C*`) |
| --- | ---: | ---: | ---: | ---: |
| `2010-12` | 42,481 | 948 | £748,957.02 | £823,746.14 |
| `2011-01` | 35,147 | 783 | £560,000.26 | £691,364.56 |
| `2011-02` | 27,707 | 798 | £498,062.65 | £523,631.89 |
| `2011-03` | 36,748 | 1,020 | £683,267.08 | £717,639.36 |
| `2011-04` | 29,916 | 899 | £493,207.12 | £537,808.62 |
| `2011-05` | 37,030 | 1,079 | £723,333.51 | £770,536.02 |
| `2011-06` | 36,874 | 1,051 | £691,123.12 | £761,739.90 |
| `2011-07` | 39,518 | 993 | £681,300.11 | £719,221.19 |
| `2011-08` | 35,284 | 980 | £682,680.51 | £759,138.38 |
| `2011-09` | 50,226 | 1,302 | £1,019,687.62 | £1,058,590.17 |
| `2011-10` | 60,742 | 1,425 | £1,070,704.67 | £1,154,979.30 |
| `2011-11` | 84,711 | 1,711 | £1,461,756.25 | £1,509,496.33 |
| `2011-12`* | 25,525 | 686 | £433,668.01 | £638,792.68 |

*\* Mes incompleto: solo hasta el `2011-12-09 12:50`.*

## 6. Reglas de limpieza (v1 — plan de Etapa 1)

| # | Regla | Efecto esperado | Estado |
| --- | --- | --- | --- |
| L1 | Convertir `InvoiceNo`, `StockCode`, `Description`, `Country` a `string` (aplicar `strip()` y `upper()` en `StockCode` y `strip()` en `Description`), `InvoiceDate` a `datetime64`, `CustomerID` a `Int64` (conservando nulos) | Elimina tipos mixtos y unifica `15056bl`/`15056BL` y `m`/`M` | Confirmada (plan) |
| L2 | Eliminar duplicados exactos (manteniendo primera ocurrencia) tras normalizar espacios/mayúsculas y registrar el conteo exacto y ejemplos | Retira ~`5,268` filas duplicadas exactas (recalcular exacto tras L1) | Confirmada (plan) |
| L3 | Separar facturas `C*` (`9,288` filas en crudo) a `data/clean/cancelaciones.csv` | Permite calcular tasa de cancelación y ventas brutas vs netas sin mezclarlas | Confirmada (plan) |
| L4 | Separar y auditar filas no aptas para venta válida: `Quantity <= 0` (sin `C*`), `UnitPrice <= 0` y prefijo `A` (`Adjust bad debt`) en `data/clean/excluidos_auditoria.csv` con columna `motivo_exclusion` | No se pierde trazabilidad; evita distorsiones por ajustes de inventario, muestras/precios `0` y deuda incobrable | Confirmada (plan) |
| L5 | Crear `TotalAmount = Quantity × UnitPrice`, `HasCustomerID`, `ItemCategory` (`"Producto"` vs `"No producto / Ajuste"`, **exclusivamente esos 2 valores**), `ItemSubcategory`, `ItemObservation`, `is_non_product` y variables temporales (`YearMonth`, `Date`, `DayOfWeek`, `Hour`) | Base directa para P1–P4, auditoría completa y filtrado transparente | **Confirmada y aplicada** |
| L6 | Conservar filas sin `CustomerID` en `data/clean/ventas_limpias.csv` para P1–P3 y excluirlas únicamente en el análisis de clientes (P4) mediante `HasCustomerID == True` | Evita perder `24.93%` de registros de ventas válidas | **Confirmada y aplicada** |
| L7 | Clasificar los `35` códigos no estándar en `ItemCategory` (`17` `"No producto / Ajuste"` y `18` `"Producto"`): los 10 códigos financieros/logísticos/ajustes (`POST`, `DOT`, `C2`, `M`, `D`, `S`, `BANK CHARGES`, `AMAZONFEE`, `CRUK`, `B`), los 5 vales de regalo (`GIFT_0001_10..50`, subcategoría `"Vale de regalo"`) y los 2 de mercancía destruida (`79323LP`, `79323GR`) como `"No producto / Ajuste"`; mantener `15056BL` y los `DCGS*` comerciales como `"Producto"`; mantener `PADS` como `"Producto"` con observación por precio unitario bajo (`£0.001`); conservar los 9 `DCGS*` vacíos/`ebay` en auditoría sin inventar descripción ni eliminarlos adicionalmente | Permite reportar ventas generales y rankings de productos excluyendo vales de regalo y ajustes | **Confirmada y aplicada** |
| L8 | Para análisis de productos (P2), asignar una descripción canónica (`CanonicalDescription`, la más frecuente) por `StockCode` normalizado | Evita dividir un mismo producto en múltiples filas por cambios menores de texto | **Confirmada y aplicada** |
