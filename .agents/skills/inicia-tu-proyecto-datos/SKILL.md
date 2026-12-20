---
name: inicia-tu-proyecto-datos
description: "Convierte una idea de análisis de datos en una pregunta, un plan de datos y análisis, y las instrucciones para un agente de código. Úsala para iniciar o acotar un proyecto en Python o R que obtiene datos (dataset, web scraping o API), los limpia, los analiza y publica sus visualizaciones en una página web, y para retomarlo con contexto verificable."
---

# Inicia tu proyecto de datos

Responde en el idioma de la persona usuaria. Ayúdala a definir una primera versión que responda una pregunta con datos reales y que se pueda publicar. Adapta la profundidad a su experiencia y al estado del proyecto.

Todo proyecto sigue este recorrido: **obtener → limpiar → analizar → visualizar → publicar**. Los cálculos se hacen en Python o R. La página publicada solo muestra resultados generados por ese código.

## 1. Entender la idea

- Si todavía no hay idea, pide una o dos frases sobre qué quiere averiguar con datos y para quién.
- Identifica la vía de obtención: dataset descargado (Kaggle, datos abiertos), web scraping o API. Lee los insumos disponibles (un CSV de muestra, la URL del sitio, la documentación de la API, código existente) y trátalos como material de referencia.
- Resume la pregunta principal, quién usará el resultado, qué decisión le ayuda a tomar y qué restricciones aplican. Haz hasta tres preguntas concretas por turno si las respuestas cambian la fuente, la pregunta o el alcance. Si ya hay información suficiente, prepara los archivos.
- No inventes datos ni cifras. Si aún no hay datos, márcalos como pendientes. Si se usa una muestra ficticia para probar el código, identifícala como tal.

## 2. Comprobar que los datos sirven

Antes de planificar el análisis, verifica con la persona:

- **Acceso**: los datos se pueden descargar o extraer sin pagar ni iniciar sesión. Para scraping, revisa `robots.txt` y los términos del sitio, limita la frecuencia de las solicitudes y no recolectes datos personales. Si el sitio lo prohíbe, propone otra fuente.
- **Contenido**: las columnas permiten responder la pregunta. Indica qué variable mide cada parte de la pregunta.
- **Tamaño y calidad**: número aproximado de filas, periodo cubierto y problemas esperados (nulos, duplicados, formatos, unidades).

Si la fuente no alcanza, ajusta la pregunta o cambia de fuente antes de seguir.

## 3. Acotar la primera versión

- Describe el flujo como entrada, proceso y salida: qué archivo entra, qué limpieza y cálculos se aplican, qué tablas y gráficos salen.
- Define de 2 a 4 preguntas de análisis. Para cada una indica el cálculo (conteo, promedio, mediana, variación, comparación entre grupos, correlación) y el gráfico que la responde. Deja para después lo que no aporte a la pregunta principal, como modelos predictivos.
- Recomienda la opción más sencilla. Python: pandas y Matplotlib, Seaborn o Plotly. R: tidyverse y ggplot2, con Quarto o R Markdown si conviene. Para publicar, una página estática en `docs/` que sirva en GitHub Pages, Vercel o Netlify.
- Define criterios de aceptación reproducibles para cada etapa: filas antes y después de limpiar, ausencia de duplicados por la clave elegida, valores dentro de rangos válidos, cada gráfico con título, ejes y fuente, y la página cargando en la URL pública. Registra como pendiente lo que todavía no se ha ejecutado.

## 4. Preparar el traspaso

Consulta [archivos-y-traspaso.md](references/archivos-y-traspaso.md) para redactar `especificacion.md`, `datos.md`, `AGENTS.md`, `CLAUDE.md` y `memory.md`, y para la estructura del repositorio.

- Trabaja en la raíz del proyecto indicado. Conserva lo útil de los documentos existentes y señala conflictos antes de cambiar decisiones. Si el agente solo tiene acceso al chat, devuelve un bloque completo por archivo.
- Entrega las rutas de los archivos y un prompt de arranque adaptado a la herramienta. Indica que la primera tarea es obtener y explorar los datos, y cómo comprobarla.
- La primera pasada prepara la documentación. Si luego se pide implementar, usa el alcance acordado, avanza una etapa por vez y registra resultados reales. Para continuar un proyecto iniciado, contrasta su memoria con lo que realmente existe y aplica [ruta-del-proyecto.md](references/ruta-del-proyecto.md).
