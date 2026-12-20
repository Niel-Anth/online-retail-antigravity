# Ruta del proyecto de datos

| Etapa | Resultado que conviene guardar |
| --- | --- |
| Pregunta | Especificación revisada con la pregunta, el usuario, el alcance y los criterios de aceptación. |
| Obtención | Datos en `data/raw/` o script que los descarga o extrae, con fuente y fecha en `datos.md`. |
| Limpieza | Datos en `data/clean/`, filas antes y después, reglas aplicadas y problemas que quedan. |
| Exploración y análisis | Estadísticas descriptivas y cálculos de cada pregunta, con su interpretación en una o dos frases. |
| Visualización | Un gráfico por pregunta en `outputs/`, con título, ejes, unidad y fuente. |
| Publicación | Página en `docs/` desplegada en GitHub Pages, Vercel o Netlify. Comprueba la URL real por separado del repositorio. |
| Comunicación | Hallazgos principales, limitaciones de los datos y próxima mejora. |

Es un ciclo: si al explorar los datos no alcanzan para la pregunta, vuelve a la pregunta o a la obtención y registra el cambio. Al cerrar una sesión, deja un próximo paso concreto en `memory.md`.
