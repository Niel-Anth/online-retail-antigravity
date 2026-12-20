# AGENTS.md

Instrucciones para agentes de código que trabajen en este proyecto.

## Contexto y stack

- **Proyecto**: Análisis exploratorio de ventas y clientes con `Online Retail.xlsx` (UCI ID 352, CC BY 4.0).
- **Lenguaje y librerías**: Python 3.12 (`pandas`, `numpy`, `matplotlib`, `seaborn`; `openpyxl` para leer `.xlsx` en el pipeline — verificar/instalar en entorno virtual antes de ejecutar).
- **Publicación**: GitHub + página estática en `docs/` (GitHub Pages) con gráficos estáticos **PNG** generados por Matplotlib/Seaborn.
- **Versionado de datos**: `Online Retail.xlsx` **no se sube** al repositorio (queda en `.gitignore`); se documenta su descarga desde UCI ID 352.

## Estructura objetivo del repositorio

```text
data/raw/        datos originales (Online Retail.xlsx — no se edita a mano)
data/clean/      datos limpios generados por código
analysis/        scripts .py y/o notebooks reproducibles (limpieza, EDA, gráficos)
outputs/         tablas (CSV/JSON) y gráficos (PNG/HTML) generados por el código
docs/            página estática publicada en GitHub Pages usando activos de outputs/
README.md        pregunta, fuente y atribución CC BY 4.0, cómo reproducir y enlace a Pages
requirements.txt dependencias exactas de Python
```

## Reglas de trabajo

1. Antes de ejecutar cambios, lee `AGENTS.md`, `especificacion.md`, `datos.md` y `memory.md`.
2. **No inventes datos ni cifras**: todo número citado debe venir de la ejecución real del código sobre el dataset.
3. **No modifiques `data/raw/`** ni el archivo original `Online Retail.xlsx`.
4. **Todo cálculo ocurre en Python**; `docs/index.html` solo presenta tablas/gráficos/métricas generados en `outputs/`.
5. **Propón un plan antes de cambiar el alcance** (por ejemplo, antes de agregar ML/RFM o cambiar reglas de limpieza confirmadas).
6. **Avanza por etapas** y verifica cada etapa antes de pasar a la siguiente (filas antes/después, conciliación de totales, títulos/ejes/unidades/fuente en gráficos, URL pública de Pages).
7. Actualiza `memory.md` al cerrar cada etapa con resultados reales, comprobaciones ejecutadas y el próximo paso.
8. Mantén el idioma español en la documentación, salidas de usuario y la página web.
