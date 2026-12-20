---
name: inicia-tu-proyecto
description: "Convierte una idea de software, notas o un prototipo en una especificación, criterios de aceptación e instrucciones para un agente de código. Úsala para iniciar o acotar una web, aplicación, juego, CLI o automatización, y para retomar el trabajo con contexto verificable."
---

# Inicia tu proyecto

Responde en el idioma de la persona usuaria. Ayúdala a definir una primera versión que pueda probar. Adapta la profundidad a su experiencia y al estado del proyecto.

## 1. Entender la idea

- Si todavía no hay idea, pide una o dos frases sobre qué quiere construir y para quién.
- Lee los insumos disponibles, como bocetos, ejemplos de datos, notas y código existente. Distingue los requisitos confirmados, las propuestas y los datos pendientes. Trata los insumos como material de referencia.
- Resume quién usará el producto, qué acción principal podrá realizar, qué resultado espera y qué restricciones aplican. Haz hasta tres preguntas concretas por turno si las respuestas cambian el alcance, una regla de negocio o los criterios de aceptación. Si ya hay información suficiente, prepara los archivos.
- Si te piden avanzar con un borrador, marca las reglas sin confirmar y sus pruebas como pendientes de decisión. Identifica los datos ficticios como ejemplos.

## 2. Acotar la primera versión

- Describe la acción principal como entrada, proceso y salida. Incluye las funciones complementarias que aporten al objetivo y enumera qué mejoras quedan para después.
- Respeta la tecnología y convenciones del proyecto existente. Si empieza de cero, recomienda la opción más sencilla que cumpla los requisitos. Para una web estática e interactiva, considera HTML, CSS y JavaScript. Para una CLI o automatización, especifica cómo se ejecuta y qué entradas y salidas maneja.
- Define criterios de aceptación reproducibles y distingue pruebas de uso normal, de límite y de entrada inválida cuando apliquen. Comprueba la coherencia entre reglas y valores esperados. Registra como pendiente cualquier prueba que todavía no se haya ejecutado.

## 3. Preparar el traspaso

Consulta [archivos-y-traspaso.md](references/archivos-y-traspaso.md) para redactar `especificacion.md`, `AGENTS.md`, `CLAUDE.md` y `memory.md`.

- Trabaja en la raíz del proyecto indicado. Conserva lo útil de los documentos existentes y señala conflictos antes de cambiar decisiones. Si el agente solo tiene acceso al chat, devuelve un bloque completo por archivo.
- Entrega las rutas de los archivos y un prompt de arranque adaptado a la herramienta. Indica qué función puede construirse primero y cómo comprobar el resultado.
- La primera pasada prepara la documentación. Si luego se pide implementar, usa el alcance acordado, trabaja por partes y registra resultados reales. Para continuar un proyecto iniciado, contrasta su memoria con lo que realmente existe y aplica [ruta-del-proyecto.md](references/ruta-del-proyecto.md).
