# ADR-005: Vue con TypeScript, y FastAPI

Fecha: 2026-12-23 · Estado: aceptada (la usuaria, 2026-12-23)

## Contexto

Hace falta una pantalla con chat, reloj y documentos, y un servidor que la una con el agente, que está en Python.

## Opciones consideradas

1. **HTML y JavaScript sin más:** el prototipo se convierte en la pantalla, y hay poco que entender / cuesta ordenarlo si crece.
2. **Vue con TypeScript:** es lo de `ready-room`, y ordena mejor una pantalla que crece / hay que rehacer el prototipo, y se añaden herramientas.
3. **Chainlit o Streamlit:** un chat muy rápido / poco control del reloj, la foto y los documentos.

## Decisión

La 2. El agente que programa recomendó la 1. El servidor es FastAPI, que también usa `ready-room`. No se hizo un estudio de mercado: pesó más que la usuaria ya las tiene en otro proyecto.

## Consecuencias

- Positivas: se reutilizan su configuración y sus comprobaciones. Preparada para dos agentes a la vez (F4).
- Riesgos: más código que no trata del agente. Ninguna de las 8 preguntas es sobre la pantalla, así que se construye después del agente.

## Cuándo reabrirla

No se prevé.
