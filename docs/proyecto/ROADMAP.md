# Roadmap: Detective on Trial

Fecha: 2026-12-23 · Responsable: la usuaria · Estado: aprobado por la usuaria el 2026-12-23
Reglas del proyecto: [CONSTITUTION.md](CONSTITUTION.md)

## Estado actual

- **Funcionalidad en curso:** F1, piloto 1
- **Fase:** Build, bloque 1. H1, «Todo encaja», terminada. H2, «Lo que ve la detective», terminada. H3, «Sus herramientas», terminada. H4, «La detective decide», terminada. H5, «Comparar modelos», terminada: juega `gpt-6-luna` sin razonar. Con ella acaba el bloque 1. Las historias están en las [incidencias de GitHub](https://github.com/vanesascode/detective-on-trial/issues?q=is%3Aissue)
- **Siguiente paso:** la parada del bloque 1, en [`BACKLOG.md`](../piloto-1/BACKLOG.md): la usuaria repasa las piezas de aprendizaje, practica las preguntas y hace la retrospectiva. Después, `build-implementation` con H6, «Verla pensar», cuando ella lo diga
- **Próxima puerta:** puerta 2, decidir al terminar el piloto. Sin fecha
- **Última actualización:** 2026-12-30, al cerrar H5

## Funcionalidades

El orden lo aprobó la usuaria el 2026-12-23, y se revisa al terminar cada piloto. Cada idea está explicada en [`BRAINSTORMING.md`](BRAINSTORMING.md).

| ID | Funcionalidad | Hipótesis o valor (una línea) | Depende de | Estado | Condición para empezar | Documentos |
|---|---|---|---|---|---|---|
| F1 | Piloto 1: un agente, un caso y el chat | Con datos que le importan, la usuaria entiende y sabe explicar el agente y su evaluación | — | Build | Discover aprobado | [carpeta](../piloto-1/) |
| F2 | Lo juegan 2 o 3 personas de confianza, en el ordenador de la usuaria | Se sabe si se entiende y engancha a quien no conoce la solución | F1 (Go) | Idea | F1 se juega entero sin fallos. No se guardan datos suyos | — |
| F3 | Los errores tienen consecuencias: alcalde, prensa y presupuesto | Dejar pasar un error duele, y dan más ganas de comprobar | F2 | Idea | Visto en qué se atascan las personas de confianza | — |
| F4 | Dos agentes con modelos distintos, a la vez en pantalla | Comparar modelos se convierte en el propio juego | F1 (Go) | Idea | Al menos dos modelos evaluados con el caso 1 | — |
| F5 | El agente decide qué investigar | Cada partida es distinta y se ve cómo investiga | F1 (Go) | Idea | Juzga bien las 12 peticiones y está decidido cómo evaluar las que se invente | — |
| F6 | Más casos, con imágenes | Hay motivo para volver a jugar, y la nota vale para más de un caso | F2 | Idea | A las personas de confianza les apetece otro caso | — |
| F7 | Varios agentes que colaboran (forense, abogado) e infraestructura que crece | La usuaria aprende y enseña arquitectura de varios agentes | F5 | Idea | Un solo agente empieza a fallar por abarcar demasiado, y las notas lo muestran | — |
| F8 | Abierto a cualquiera con el enlace | Cualquiera puede jugar | F2 | Idea | Hay cuentas, límite de gasto por persona y protección de datos | — |

## Siguiente funcionalidad en detalle

**F1, piloto 1.** Va primero porque todo lo demás se apoya en un agente que se pueda evaluar. Los datos del caso ya están escritos, y Discover no tiene preguntas abiertas. La desbloquea aprobar el pilot brief: qué se prueba, durante cuánto tiempo y qué resultado hace seguir, revisar o parar.

Lo primero que hay que saber al construirlo es cuántas peticiones falla el agente. Si las acierta todas, no hay nada que pillar.

## Descartado o aplazado

Lo aplazado son las funcionalidades F2 a F8. No hay nada descartado.

## Registro de replanificación

| Fecha | Qué lo provocó | Qué cambió en el roadmap | Constitución respetada | Mejoras de proceso propuestas | Decisión |
|---|---|---|---|---|---|
| — | — | — | — | — | — |
