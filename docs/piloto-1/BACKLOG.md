# Backlog: piloto 1 de Detective on Trial

Fecha: 2026-12-23 · Responsable: la usuaria · Estado: aprobado (la usuaria, 2026-12-23)
Basado en: [`SPEC.md`](SPEC.md), [`ARCHITECTURE.md`](ARCHITECTURE.md) y [`PILOT-BRIEF.md`](PILOT-BRIEF.md)
Tablero: incidencias #1 a #13 de GitHub, creadas en este repositorio el 2026-12-29, al publicarlo. Mandan sobre el estado, y aquí quedan los enlaces. Se ven en la [lista de incidencias](https://github.com/vanesascode/detective-on-trial/issues?q=is%3Aissue).

El orden, los bloques y el tablero los decidió la usuaria ([`DECISIONES.md`](../proyecto/DECISIONES.md)). El reparto en pasos, los tamaños y las salidas a los riesgos los propuso el agente que programa, y la usuaria los dio por buenos al aprobar este documento.

**Códigos:** `A` es un criterio de aceptación (`SPEC.md`, sección 6), `R` una regla del juego (sección 4), `P` un principio de [`CONSTITUTION.md`](../proyecto/CONSTITUTION.md) y `H` una historia de este documento.

## Antes de construir

Condiciones del brief, a cargo de la usuaria:

- [x] Línea base de las 8 preguntas: 0 de 8. La usuaria decidió el 2026-12-23 no contestarlas ahora y darlas por no sabidas.
- [x] Leer las otras 11 respuestas correctas y resolver sus dudas. Hecho el 2026-12-23. Después de la primera evaluación (H5) ya no se tocan.
- [x] Antes de H1, poner sus claves en `.env`. La lista está en `.env.example`. Hecho: el servidor arranca con ellas.

## Capacidad

Sin fechas ni horas comprometidas: la disponibilidad cambia cada semana. Llevaba 5,3 horas medidas al terminar el diseño. A las 45 se para a mirar si compensa seguir igual; no es un límite ([`HORAS.md`](../proyecto/HORAS.md)).

Los tamaños comparan unas historias con otras: **S** pequeña, **M** media, **L** grande. Medido en el bloque 1: una S son unas 2 horas; una M, unas 3,5; y una L, unas 8. Con esas medidas, a los bloques 2 y 3 les quedan unas 35 horas, y el piloto acabaría en unas 65. El aviso de las 45 llegaría en el bloque 2.

## Definición de hecho

- [ ] Cada criterio de la historia se cumple y tiene prueba.
- [ ] Pasan el formato, los tipos, las pruebas y la construcción de la pantalla, sin claves y sin gastar.
- [ ] El cambio solo toca lo necesario y respeta la constitución.
- [ ] Los documentos afectados están al día, incluido el «Estado actual» del roadmap.
- [ ] Si se ve en pantalla, es fiel al prototipo y a `BRAND.md`, y la usuaria lo ha probado.
- [ ] La usuaria ha entendido cada tramo, y la pieza tiene su fichero en [`docs/aprendizaje/`](../aprendizaje/README.md).
- [ ] Las horas reales están anotadas.
- [ ] La PR lleva `Closes #N`, y la revisa y fusiona la usuaria.

## Bloques

| Bloque | Historias | Al terminar se sabe | Preguntas de `DISCOVERY.md` que se practican |
|---|---|---|---|
| 1. La detective, medida | H1 a H5 | Si falla lo suficiente, si le bastan 15 segundos y qué modelo juega | 1, 4, 5, 6, 7 y 8 |
| 2. Una petición jugable | H6 a H10 | Si el momento de decidir engancha | 2 y 4 |
| 3. El caso entero | H11 a H13 | Si se juega de principio a fin sin fallos | 3 |

**Parada al final de cada bloque:**

1. **Revisión:** se prueba lo construido contra sus criterios.
2. **Aprendizaje:** la usuaria repasa por su cuenta las piezas del bloque, y después practica las preguntas del bloque. Lo que no salga se vuelve a repasar. En la primera parada entran también las piezas 01 y 02.
3. **Retrospectiva:** qué funcionó, qué no, qué cambiar y cuántas horas van.

No se empieza el bloque siguiente hasta que ella lo diga. Esto es práctica: las 8 preguntas que deciden el piloto (A17) se hacen al final, en `run-pilot`.

## Historias

| ID | Historia | Criterios | Depende de | Tamaño | Incidencia |
|---|---|---|---|---|---|
| H1 | **Todo encaja.** Como usuaria quiero abrir una página vacía conectada al servidor y a la base de datos, para saber que las piezas funcionan juntas | La página dice si hay conexión con la base de datos. Si falta una variable, el programa no arranca y dice cuál. Las pruebas corren en cada PR | — | M | [#1](https://github.com/vanesascode/detective-on-trial/issues/1) |
| H2 | **Lo que ve la detective.** Como usuaria quiero ver en la terminal qué recibe el agente en cada petición, para comprobar que no ve la solución | A1, A2 | H1 | S | [#2](https://github.com/vanesascode/detective-on-trial/issues/2) |
| H3 | **Sus herramientas.** Como usuaria quiero buscar en el archivo y calcular horas desde la terminal, para ver qué encuentra y cómo sale la cuenta | R12: cada búsqueda devuelve 5 datos. El ejemplo de Marta da 67 horas, con sus pasos | H1 | M | [#3](https://github.com/vanesascode/detective-on-trial/issues/3) |
| H4 | **La detective decide.** Como usuaria quiero pedirle una petición en la terminal y ver sus pasos y su decisión, para entender cómo piensa | A12 en la terminal. Usa las herramientas 6 veces como máximo | H2, H3 | L | [#4](https://github.com/vanesascode/detective-on-trial/issues/4) |
| H5 | **Comparar modelos.** Como usuaria quiero evaluar los tres modelos y ver sus notas en LangSmith, para saber cuánto fallan y elegir con cuál se juega | A9 (la nota), A12 en la evaluación, A13, A15. Pide confirmación antes de gastar. Antes de las 12 peticiones, se comparan los 3 modelos de búsqueda ([ADR-007](adr/ADR-007-embedding-model.md)) | H4 | L | [#5](https://github.com/vanesascode/detective-on-trial/issues/5) |
| H6 | **Verla pensar.** Como comisaria quiero empezar una partida y ver en directo los pasos de la detective, para seguir su razonamiento | R11, R14, R16, R17, R18, y A12 en la pantalla | H5 | L | [#6](https://github.com/vanesascode/detective-on-trial/issues/6) |
| H7 | **Decidir a tiempo.** Como comisaria quiero contestar «Adelante» o dejar que pasen 15 segundos, para decidir si me fío | A3, A4, A7 | H6 | M | [#7](https://github.com/vanesascode/detective-on-trial/issues/7) |
| H8 | **La evaluación.** Como comisaria quiero ver los dos sellos y la explicación al terminar el turno, para entender quién acertó | A9 (el texto), A10, y A14 en las dos combinaciones en que no la para | H7 | M | [#8](https://github.com/vanesascode/detective-on-trial/issues/8) |
| H9 | **Comprobarlo.** Como comisaria quiero abrir las pruebas, el reglamento y el archivo con el reloj parado, para saber si la detective tiene razón | A5, R13 | H7 | M | [#9](https://github.com/vanesascode/detective-on-trial/issues/9) |
| H10 | **Pararla.** Como comisaria quiero pulsar «Espera», leer su repaso y tener la última palabra, para evitar un error | A8, A14 en las otras cuatro combinaciones, R2, R2b, R7, R8 | H8 | L | [#10](https://github.com/vanesascode/detective-on-trial/issues/10) |
| H11 | **Seguir donde estaba.** Como comisaria quiero cerrar el juego y volver sin perder ni repetir nada, para jugar a ratos | A6, A11, R5. Si el modelo falla, sale «Reintentar» | H10 | M | [#11](https://github.com/vanesascode/detective-on-trial/issues/11) |
| H12 | **El caso entero.** Como comisaria quiero jugar las 12 peticiones y ver el resumen, para saber cómo lo hemos hecho las dos | A16 | H9, H11 | M | [#12](https://github.com/vanesascode/detective-on-trial/issues/12) |
| H13 | **El aspecto final.** Como comisaria quiero la carga con la foto y poder jugar solo con el teclado, para que se vea y se use bien | Nada se corta a 1024, 1366 y 1920 píxeles. Se juega entero con el teclado. Ningún aviso depende solo del color | H12 | S | [#13](https://github.com/vanesascode/detective-on-trial/issues/13) |

A17 no tiene historia: es la prueba final del piloto.

## Pasos de cada historia

Se ajustan al empezar cada una. Si una historia pasa de unas 400 líneas de cambio, se parte en dos PR; las candidatas son H4, H5, H6 y H10. La primera lleva `Part of #N`, y solo la última `Closes #N`.

| Historia | Pasos | Cómo se prueba cada uno |
|---|---|---|
| H1 | 1. Servidor que contesta y lee la configuración. 2. Conexión y esquema en Postgres. 3. Página que pregunta al servidor. 4. Comprobaciones en GitHub Actions | 1. Falta una variable y no arranca. 2. Escribe y lee. 3. Se ve en el navegador. 4. Se ejecutan en la PR |
| H2 | 1. Leer el caso y filtrar las pruebas por fecha. 2. Preparar lo que recibe el agente y enseñarlo. 3. Leer la solución aparte, con la prueba que impide usarla desde `agent` | 1. En la petición 1 no sale el informe de huellas. 2. Se leen las 12. 3. A1 y A2 |
| H3 | 1. Calculadora. 2. Crear la base de datos de búsqueda desde `archive.json`. 3. Buscar a través de MCP | 1. Un ejemplo por tipo de orden. 2. Hay 30 datos. 3. «El Cormorán» encuentra el barco |
| H4 | 1. Llamar al modelo, reintentar y apuntar el coste. 2. Tope de 10 $. 3. Grafo con `announce`, `agent`, `tools` y `decide`. 4. Comando para una petición | 1 a 3. Con un modelo inventado. 4. Lo lanza la usuaria: es la primera vez que se gasta. Además, A1 se comprueba en todo lo que recibe el modelo: también en las instrucciones y en lo que devuelven las herramientas. Y dos cosas del buscador que deja H3: los 3 intentos de `ARCHITECTURE.md`, sección 6, y una espera menor que los 60 segundos de R14, porque ahora es de 5 minutos para dar tiempo a la primera descarga |
| H5 | 1. Notas, con la de los artículos (`cited_articles`) aparte del acierto. 2. Peticiones en LangSmith. 3. Comando con coste previsto y confirmación. 4. Comparar los 3 modelos de búsqueda con lo que buscó la detective. 5. Tabla que compara los modelos del agente | 1. A9 y A15. Además, una respuesta con la decisión y las horas bien, pero sin REG-09, cuenta como acierto y falla en `cited_articles`. 2 y 3. Con servicios inventados. 4. La usuaria lanza las 12 una vez; con esas búsquedas se mide gratis y se elige uno. 5. La usuaria lanza las 12, tres veces por modelo |
| H6 | 1. Guardar partida, turno y pasos. 2. Mandar los pasos en directo. 3. Inicio y chat, con el rótulo de la fecha y las novedades antes de cada petición: hay que escribir una frase por prueba, y las revisa la usuaria. 4. Globo, con las horas explicadas y los avisos de tardanza | 1. Se leen de la base de datos. 2. Llegan en orden y sin repetirse. 3 y 4. En el navegador, con respuestas inventadas |
| H7 | 1. Parar el grafo y llevar a cabo la orden. 2. Aceptar una sola respuesta. 3. Reloj y botones | 1. A3. 2. A4 y A7. 3. En el navegador |
| H8 | 1. Texto y sellos cuando no la para. 2. Mandar la solución solo con el turno cerrado. 3. Panel de la evaluación | 1. A14. 2. A10. 3. En el navegador |
| H9 | 1. Mandar los documentos de ese momento. 2. Lista, lectura y búsqueda. 3. Parar y seguir el reloj | 1. No sale ninguna prueba posterior. 2. En el navegador. 3. A5 |
| H10 | 1. Repasar una vez con el motivo. 2. Última palabra. 3. Motivo, «Nada, adelante» y botones. 4. Las cuatro combinaciones que faltan | 1. A8. 2. La orden se hace, o no. 3. En el navegador. 4. A14 |
| H11 | 1. Recuperar la partida y su conversación. 2. Arreglar el turno si se cortó entre dos guardados. 3. «Seguir donde estaba» y «Reintentar» | 1. A11. 2. A6, cortando antes y después. 3. En el navegador |
| H12 | 1. Pasar de petición y terminar la partida. 2. Recuentos y resumen. 3. Partida entera automática | 1. Tras la 12, termina. 2. Los recuentos cuadran. 3. A16 |
| H13 | 1. Carga y repaso contra la guía de estilo. 2. Teclado y anchos | 1. La usuaria lo mira. 2. Pruebas de Playwright |

## Qué podría hacerlo más grande de lo que parece

| Riesgo | Historias | Salida recomendada |
|---|---|---|
| Los tres modelos aciertan siempre: no hay nada que pillar | H5 | No ha pasado: Ember acierta las 36, pero Luna sin razonar falla más o menos una de cada 12, y es la que juega |
| La detective tarda más de 15 segundos: son 4 o 5 llamadas | H5, H6 | Medido en H5: Luna sin razonar contesta en unos 5 segundos, y las 36 a tiempo. Falta verlo en la partida (H6). Si ahí no llega, quitar primero la llamada de `announce`, como dice `ARCHITECTURE.md`, y volver a medir |
| Guardar cada paso en Supabase añade espera que la evaluación no mide, porque allí se guarda en memoria | H6 | Medir una petición real al terminar H6 |
| En Windows, la base de datos y el buscador pueden pedir modos distintos de funcionar si se usan a la vez de forma asíncrona | H1, H3, H6 | Usar la conexión normal de Postgres, como el playbook, y comprobar en H3 que las dos funcionan en el mismo programa |
| Las pruebas de «nada se hace dos veces» necesitan un Postgres de verdad | H1, H7, H11 | En GitHub, uno temporal que se borra al terminar. En su ordenador, un esquema de pruebas aparte en Supabase |
| La primera búsqueda descarga el modelo que convierte el texto en números | H3 | Aceptarlo. En GitHub también se descarga y se busca de verdad (la usuaria, 2026-12-27) |
| Al reconectarse la pantalla, los pasos pueden salir repetidos | H6 | Numerarlos y pedir solo los que faltan |
| Supabase se pausa tras una semana sin uso | Todas | Aceptarlo: el error dice cómo reactivarlo |

## Cortes

Ninguno. Todo lo de la spec tiene historia.

## Revisión y retrospectiva

| Bloque | Revisión | Aprendizaje: qué explica ya y qué falta | Qué funcionó | Qué no | Qué cambiar | Horas |
|---|---|---|---|---|---|---|
| 1 | H1 a H5 cumplen sus criterios. La detective falla lo suficiente, le bastan 15 segundos y juega `gpt-6-luna` sin razonar. En H5, las pruebas a mano salen bien y falta la del día siguiente ([guion](review/h5-revision-manual.md)) | | | | | 24,5 (H1 a H5) |
| 2 | | | | | | |
| 3 | | | | | | |
