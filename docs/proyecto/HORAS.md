# Horas reales

Fecha: 2026-12-23 · Responsable: la usuaria

Cuánto tiempo lleva el proyecto. Las horas no recortan lo que se construye: solo se miden.

`scripts/hours.mjs` suma el tiempo entre mensajes de las conversaciones de Claude Code y descarta las pausas de más de 20 minutos. No cuenta lo que se hace fuera de ellas, como leer un documento durante media hora, y sí cuenta el rato en que el agente trabaja. No gasta dinero.

```
node scripts/hours.mjs --from 2026-12-24
node scripts/hours.mjs --from 2026-12-24 --to 2026-12-31
```

**Abre Claude Code en la carpeta `detective-on-trial`.** El programa reconoce las conversaciones por la carpeta donde se abrieron. Las que se abren en `learning-2027` se mezclan con las de otros proyectos y hay que contarlas aparte.

## Por fase

Se anota al cerrar cada fase, y al construir, por historia.

| Fase | Horas | Fechas | Nota |
|---|---|---|---|
| Datos del caso, Discover, roadmap, primera pieza de aprendizaje y brief | 3,5 | 2026-12-23 | Solo esta conversación, que se abrió en `learning-2027`. Medido al aprobar el brief |
| Diseño: spec, arquitectura, marca y prototipo | 1,8 | 2026-12-23 | Medido al aprobar la marca. Incluye el rato en que el agente trabajaba |
| Backlog: historias, incidencias y tablero | 1,0 | 2026-12-23 | Medido al decidir cómo se protege `main`. Solo esta conversación |
| H1, «Todo encaja» | 3,5 | 2026-12-24 a 2026-12-26 | Medido antes de abrir la PR, con las revisiones y sus arreglos. No incluye el plan ni los pasos 1 y 2, que son del 2026-12-23. Incluye las explicaciones y dudas |
| H2, «Lo que ve la detective» | 1,7 | 2026-12-26 a 2026-12-27 | Medido antes de abrir la PR, con las revisiones y sus arreglos. Incluye el plan, las explicaciones, y el cierre de H1 en GitHub |
| H3, «Sus herramientas» | 3,3 | 2026-12-27 a 2026-12-28 | Medido antes de abrir la PR, con las revisiones y sus arreglos. Incluye el plan y las explicaciones. Es el total desde el 2026-12-24 menos H1 y H2 |
| H4, «La detective decide» | 9,0 | 2026-12-28 a 2026-12-29 | Medido antes de abrir la PR, con las revisiones y sus arreglos. Incluye el plan, la explicación del código capa a capa y dos cambios en las skills. Es el total desde el 2026-12-24 menos H1, H2 y H3 |
| H5, «Comparar modelos» | 7,0 | 2026-12-29 a 2026-12-30 | Medido antes de abrir la PR, con las revisiones y sus arreglos. Incluye el plan, las evaluaciones de los modelos, las explicaciones y la ficha de aprendizaje. Es el total desde el 2026-12-24 menos H1, H2, H3 y H4 |
