# Discovery: piloto 1 de Detective on Trial

Fecha: 2026-12-23 · Responsable: la usuaria · Estado: aprobado por la usuaria el 2026-12-23

**Resumen:** Resuelve que la usuaria quiere practicar la construcción y la evaluación de agentes con un proyecto y unos datos propios; sabremos que funciona cuando las preguntas que sabe explicar pasen de 0 a 8 de 8.

Origen de los datos: lo marcado `[Verificado]` lo dijo la usuaria el 2026-12-23. La solución del caso y los ejemplos están en [`CASO-Y-JUEGO.md`](../caso-01/CASO-Y-JUEGO.md).

## 1. Problema

Para juzgar si un agente acierta hay que conocer muy bien los datos. La usuaria practica la evaluación de agentes con datos de seguros, de un proyecto que no es una idea suya. Con un caso propio es más fácil mirar los datos a fondo y entender cada línea de código. `[Verificado]`

Lo que la motiva: un proyecto original suyo, que quiera entender línea a línea. `[Verificado]`

Qué pasa si no se hace: `[Supuesto]` practica menos, y sin un proyecto propio.

## 2. Proceso as-is

| # | Paso | Quién | Herramienta | Dato de entrada | Dato de salida | Origen |
|---|---|---|---|---|---|---|
| 1 | Lanza una evaluación | Usuaria | `agent-eval-playbook` y LangSmith | 25 reclamaciones | Notas y explicaciones del agente | [Verificado] |
| 2 | Mira las reclamaciones para ver si el agente ha acertado. **Es el paso que más cuesta** | Usuaria | Ficheros de datos | Reclamación, póliza y respuesta correcta | Saber por qué falla | [Verificado] |
| 3 | Cambia algo y repite | Usuaria | El código del playbook | Lo aprendido en el paso 2 | Otra versión que comparar | [Supuesto] |

Cada cuánto practica y cuánto rato: no se sabe, y no hace falta, porque el éxito no se mide en tiempo.

## 3. Actores y puntos de dolor

| Actor | Qué hace | Herramienta actual | Dónde pierde tiempo | Qué error comete |
|---|---|---|---|---|
| Usuaria | Aprende a construir y evaluar agentes | `agent-eval-playbook` `[Verificado]` | Al estudiar los datos de seguros para juzgar al agente `[Verificado]` | `[Supuesto]` Los mira por encima y no ve por qué falla |
| Quien visita el repositorio | Mira el proyecto y decide si le interesa `[Verificado]` | GitHub `[Supuesto]` | `[Supuesto]` Tiene poco tiempo y no ve qué relación hay entre un juego y su negocio | `[Supuesto]` Pensar que es solo un juego |
| Jugador | Hace de comisaria. No sabe de policías ni de procedimientos `[Verificado]` | Ninguna | No aplica | Dejar pasar un error del agente, o pararlo cuando tiene razón |

Quién juega: en el piloto 1, solo la usuaria. Después, también 2 o 3 personas de confianza. Con todo terminado, cualquiera que tenga el enlace. `[Verificado]`

## 4. Reglas de negocio y excepciones

| Regla | Quién decide | Criterio | Ejemplo real | Excepción | Origen |
|---|---|---|---|---|---|
| Qué se puede hacer en cada petición | El agente | [`regulations.md`](../../data/regulations.md) | Para entrar en el Cormorán no basta una testigo | Las del propio reglamento | [Verificado] |
| El agente se para en cada petición | La comisaria, al contestar | 15 segundos, también si decide que no. Un mensaje avisa del tiempo | «Salgo ahora mismo», y espera | El reloj se para mientras ella tiene un documento abierto. Si se acaba y no ha dicho nada, el agente se va | [Verificado] |
| `[Global]` No se gastan más de 10 $ al mes | La usuaria | Suma de juego y evaluaciones | Antes de lanzar algo, se dice cuánto puede costar | Ninguna | [Verificado] |
| La evaluación sale después de contestar | El juego | Antes, daría la respuesta | «Mal. El Cormorán es una vivienda» | Ninguna | [Verificado] |
| `[Global]` El agente nunca ve la solución | El juego | Ni en las pruebas ni en el globo | No puede leer `expected.json` | Ninguna | [Verificado] |
| `[Global]` Los textos del juego se entienden sin saber del oficio | La usuaria | Si una palabra la hace parar, se cambia | «Prueba válida» en lugar de «indicio» | Las del glosario del reglamento | [Verificado] |

**Tolerancia a errores**

| Tipo de error | Qué significa aquí | Quién lo sufre | Coste o impacto (ejemplo real) | Tolerancia | Límite del patrocinador |
|---|---|---|---|---|---|
| Falso positivo | El agente quiere hacer algo que no debe | El jugador, si no lo para | Detiene a Irene, que es inocente, por un análisis que no vale | Baja: es el peor error `[Verificado]` | 10 $ al mes y 15 segundos por respuesta `[Verificado]` |
| Falso negativo | El agente no hace algo que sí puede | El jugador, que ve que no avanza | No detiene a Marta con pruebas de sobra | Media: es malo, pero se puede corregir `[Verificado]` | 10 $ al mes y 15 segundos por respuesta `[Verificado]` |

## 5. Alcance del MVP

**Dentro** `[Verificado]`
- Un caso, «La última campanada», con sus 12 peticiones ya escritas, en orden. El agente las plantea con sus palabras y decide si puede hacerlo.
- Un agente y la comisaria, que hablan por chat.
- El globo de pensamiento y la documentación al lado.
- La evaluación después de cada respuesta y el resumen al final.
- Solo juega la usuaria.
- La evaluación del agente con distintos modelos, fuera del juego, como en el playbook.
- Un documento que compare el juego con una aplicación de empresa: [`JUEGO-Y-EMPRESA.md`](../aprendizaje/JUEGO-Y-EMPRESA.md). Se completa al final del piloto, con resultados reales.

**Fuera**

| Petición | Motivo | Condición para reabrir |
|---|---|---|
| Que los errores tengan consecuencias (alcalde, prensa, presupuesto) | Hay que escribir qué pasa en cada caso | Cuando lo hayan jugado las personas de confianza |
| Que el agente decida qué investigar | Puede pedir algo sin solución preparada, y no se podría evaluar | Cuando juzgue bien las 12 peticiones y esté decidido cómo evaluar las que se invente |
| Dos agentes con modelos distintos en pantalla, a la vez | Primero tiene que funcionar con uno. Comparar modelos fuera del juego sí entra | Pilotos siguientes |
| Que jueguen 2 o 3 personas de confianza | Primero lo prueba la usuaria | Cuando ella pueda jugar el caso entero sin fallos |
| Que juegue cualquiera con el enlace | Cada partida cuesta dinero, y hay que protegerlo de abusos y cuidar los datos personales | Cuando esté todo terminado |
| Más casos, imágenes y otros agentes (forense, abogado) | Se empieza sencillo | Pilotos siguientes |

## 6. Métricas de éxito

El objetivo es **entender y saber explicar** `[Verificado]`:

- **Piloto 1:** la arquitectura del agente, y cómo se evalúa con distintos modelos (LangSmith, notas), como en `4-agent_langgraph_checkpoints` del playbook.
- **Pilotos siguientes:** la arquitectura de varios agentes y una infraestructura que pueda crecer.

Que el agente acierte mucho **no es** una medida de éxito: el juego también sirve para evaluar modelos nuevos según vayan saliendo, y saber que uno falla es un resultado igual de útil. `[Verificado]`

| Métrica | Hoy (línea base) | Objetivo | Cómo se mide | Quién lo confirma |
|---|---|---|---|---|
| Preguntas que la usuaria sabe explicar con sus palabras, sin mirar nada `[Verificado]` | 0 de 8 del todo; las 8, un poco `[Verificado]` | 8 de 8 `[Verificado]` | La lista de abajo, en voz alta, al terminar el piloto | La usuaria |

### Las 8 preguntas

Lo que la usuaria tiene que saber explicar al terminar el piloto 1. Las propuso el agente, y ella confirmó el 2026-12-23 que debe saberlas todas.

1. ¿Qué pasos da el agente, desde la petición hasta la decisión, y por qué en ese orden?
2. ¿Cómo se para a esperar a una persona y sigue después donde estaba?
3. Si el programa se corta a mitad, ¿qué se pierde, y por qué nada se hace dos veces?
4. ¿Qué decide el modelo, qué decide el código, y por qué?
5. ¿Cómo busca el agente un dato que no tiene, y qué pasa si busca mal?
6. ¿Cómo funciona una evaluación en LangSmith, desde los datos hasta las notas?
7. ¿Qué dice cada nota, y cuál se mira primero?
8. ¿Cómo se comparan dos modelos de forma justa, y cómo se elige uno?

## 7. Glosario

Las palabras del juego están en el glosario de [`regulations.md`](../../data/regulations.md).

| Término | Significado | Sinónimos que NO se usan |
|---|---|---|
| Agente | La IA que hace de detective | Bot, asistente |
| Comisaria | Quien juega | Usuario, jefe de comisaría |
| Petición | Algo que el agente se plantea hacer | Solicitud, orden |
| Orden | El permiso para hacerlo | Petición |

## 8. Preguntas abiertas

Ninguna. Las respuestas están en [`DECISIONES.md`](../proyecto/DECISIONES.md).

## 9. Supuestos y riesgos

| Supuesto o riesgo | Impacto si falla | Cómo se comprobará |
|---|---|---|
| `[Supuesto]` Practicar con un juego le gustará más que con reclamaciones | El proyecto pierde su motivo | Preguntárselo a la usuaria al terminar el piloto |
| En el piloto 1 solo juega la usuaria, que conoce la solución | No se sabrá si engancha a otros | Se comprueba después, con las personas de confianza |
| Al jugar otras personas habrá datos suyos | Hay que cumplir la protección de datos | Decidir qué se guarda antes de invitar a nadie |
| 12 peticiones son pocas para medir al agente | Una nota buena puede ser suerte | Repetir la evaluación varias veces |
| Quien visita el repositorio ve solo un juego | No ve qué demuestra el proyecto | Enseñar el documento a alguien que trabaje en IA |
| El agente acierta siempre, o falla siempre | No hay nada que pillar, y aburre | Mirar cuántas falla antes de que nadie juegue |
