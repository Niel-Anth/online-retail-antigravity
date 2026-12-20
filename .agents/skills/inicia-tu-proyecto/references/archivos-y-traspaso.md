# Archivos de arranque

| Archivo | Contenido |
| --- | --- |
| `especificacion.md` | Propósito, usuarios, alcance inicial, qué queda para después, flujo principal, entradas, reglas, salidas, supuestos y criterios de aceptación. |
| `AGENTS.md` | Tecnología y convenciones confirmadas. Indica que se lean la especificación y la memoria, se proponga un plan antes de cambios que alteren el alcance y se verifique el resultado. Mantén las instrucciones breves y específicas del proyecto. |
| `CLAUDE.md` | Para un archivo nuevo, escribe una sola línea con `@AGENTS.md`. Si ya existe, conserva sus instrucciones e integra la referencia donde corresponda. |
| `memory.md` | Estado actual, decisiones confirmadas, pruebas ejecutadas, preguntas abiertas y próximo paso. Registra lo que se comprobó y qué queda pendiente. |

Para las pruebas usa estas columnas cuando ayuden: **Caso**, **Entrada o acción**, **Resultado esperado** y **Estado**. Usa valores fijos cuando haya tiempo o azar. Si la carpeta será pública, usa datos ficticios o autorizados para compartir.

## Abrir el proyecto en un agente

Abre la raíz del proyecto. En Codex, Antigravity y OpenCode conserva `AGENTS.md` ahí. En Claude Code conserva también `CLAUDE.md`. Con otro agente, pide que lea los archivos por su nombre. En un chat sin acceso a la carpeta, adjunta o pega el contenido de los Markdown.

**Para arrancar**

> Lee AGENTS.md, especificacion.md y memory.md. Resume la acción principal, señala las dudas que afectan la primera funcionalidad y propón un plan con los archivos a tocar y los casos que deberían pasar. Por ahora presenta el plan sin editar.

**Para retomar**

> Contrasta memory.md con la especificación y los archivos del proyecto. Dime qué quedó verificado, qué sigue pendiente y cuál es la siguiente tarea que puedo comprobar.
