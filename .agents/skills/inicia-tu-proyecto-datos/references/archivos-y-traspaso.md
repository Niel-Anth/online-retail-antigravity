# Archivos de arranque

| Archivo | Contenido |
| --- | --- |
| `especificacion.md` | Pregunta principal, usuario y decisión que apoya, alcance inicial, qué queda para después, flujo obtener → limpiar → analizar → visualizar → publicar, preguntas de análisis con su cálculo y su gráfico, supuestos y criterios de aceptación. |
| `datos.md` | Fuente (URL, fecha de descarga o de extracción), licencia o términos de uso, método de obtención, diccionario de variables (nombre, tipo, significado, unidad), problemas de calidad detectados y reglas de limpieza. |
| `AGENTS.md` | Lenguaje, librerías y estructura confirmados. Reglas: leer la especificación, `datos.md` y la memoria; no inventar datos ni cifras; hacer todo cálculo en Python o R; que la página solo muestre lo generado en `outputs/`; no modificar `data/raw/`; proponer un plan antes de cambiar el alcance; verificar cada etapa. Mantén las instrucciones breves y específicas del proyecto. |
| `CLAUDE.md` | Para un archivo nuevo, escribe una sola línea con `@AGENTS.md`. Si ya existe, conserva sus instrucciones e integra la referencia donde corresponda. |
| `memory.md` | Estado actual, decisiones confirmadas, comprobaciones ejecutadas, preguntas abiertas y próximo paso. Incluye un **registro de IA**: qué se pidió al agente, qué se aceptó o se cambió y cómo se comprobó. |

Para las comprobaciones usa estas columnas cuando ayuden: **Etapa**, **Comprobación**, **Resultado esperado** y **Estado**.

## Estructura del repositorio

```
data/raw/        datos originales o salida directa del scraping (no se editan a mano)
data/clean/      datos limpios generados por el código
analysis/        notebook o scripts .py / .R: obtención, limpieza, análisis y gráficos
outputs/         tablas y gráficos generados (CSV, JSON, PNG, HTML de Plotly)
docs/            página publicada (index.html) que usa lo que está en outputs/
README.md        pregunta, fuente, cómo ejecutar el análisis y enlace al despliegue
requirements.txt o lista de paquetes de R
```

Si los datos pesan mucho o su licencia no permite compartirlos, guarda solo el script de descarga y una muestra. Si el repositorio será público, no incluyas datos personales.

## Abrir el proyecto en un agente

Abre la raíz del proyecto. En Codex, Antigravity y OpenCode conserva `AGENTS.md` ahí. En Claude Code conserva también `CLAUDE.md`. Con otro agente, pide que lea los archivos por su nombre. En un chat sin acceso a la carpeta, adjunta o pega el contenido de los Markdown.

**Para arrancar**

> Lee AGENTS.md, especificacion.md, datos.md y memory.md. Resume la pregunta principal y la fuente, señala las dudas sobre los datos y propón un plan por etapas con los archivos a crear y las comprobaciones de cada etapa. Por ahora presenta el plan sin editar.

**Para retomar**

> Contrasta memory.md con la especificación y los archivos del proyecto. Dime qué etapa quedó verificada, qué sigue pendiente y cuál es la siguiente tarea que puedo comprobar.
