# SPEC: piloto 1 de Detective on Trial

Fecha: 2026-12-23 · Responsable: la usuaria · Estado: aprobado (la usuaria, 2026-12-23)
Basado en: [`DISCOVERY.md`](DISCOVERY.md) y [`PILOT-BRIEF.md`](PILOT-BRIEF.md) (aprobados el 2026-12-23)

Lo marcado `[Verificado]` lo decidió la usuaria y está en [`DECISIONES.md`](../proyecto/DECISIONES.md). Lo marcado `[Propuesta]` lo propone el agente que programa, y la usuaria lo dio por bueno al aprobar este documento. Cómo está construido se explica en [`ARCHITECTURE.md`](ARCHITECTURE.md).

## 1. Objetivo y alcance

Un juego en el que la comisaria habla por chat con una detective, que es una IA, y tiene que darse cuenta de cuándo se equivoca. Aparte, una evaluación compara cómo lo hacen distintos modelos.

**Dentro:** lo de `DISCOVERY.md`, sección 5. El caso 1 con sus 12 peticiones, el chat con el globo, los documentos al lado, la evaluación tras cada petición, el resumen final y la comparación de modelos en LangSmith.

**Fuera:** la tabla «Fuera» de `DISCOVERY.md`, sección 5. El diseño no lo impide: la pantalla y el agente no dependen del caso 1.

## 2. Actores y permisos

| Rol | Ver | Crear | Editar | Borrar | Acciones especiales |
|---|---|---|---|---|---|
| Comisaria (la usuaria) | La partida y los documentos. La solución de una petición, solo cuando ya ha terminado | Partidas | No | No | Dejar seguir, parar y tener la última palabra |
| Agente (la detective) | El reglamento, el archivo, la petición y las pruebas que ya existían | Su decisión | No | No | Buscar en el archivo y usar la calculadora. **Nunca** ve la solución |
| Quien evalúa (la usuaria, desde la terminal) | Las notas en LangSmith | Evaluaciones | No | No | Es la única que las lanza |

No hay cuentas ni contraseñas: el juego solo funciona en el ordenador de la usuaria.

## 3. Entidades y estados

### Partida

Una vuelta a las 12 peticiones, con un modelo fijo. Solo puede haber una abierta.

| Desde | Hacia | Quién lo dispara | Condición | Efecto |
|---|---|---|---|---|
| — | Abierta | Comisaria, «Empezar» | No hay otra abierta | Se crea la petición 1 |
| Abierta | Terminada | El juego | Se ha evaluado la 12 | Sale el resumen |
| Abierta | Abandonada | Comisaria, «Empezar otra partida» | Lo confirma | Se guarda, y se puede empezar otra |

### Turno

Lo que pasa con una petición dentro de una partida.

| Desde | Hacia | Quién lo dispara | Condición | Efecto |
|---|---|---|---|---|
| — | Pensando | Comisaria, «Empezar» o «Siguiente petición» | La anterior está evaluada y queda dinero este mes | Se llama al modelo |
| Pensando | Esperando | Agente | Ha decidido | Se guarda la **primera decisión** y empieza el reloj |
| Pensando | Con fallo | El juego | El modelo no contesta o contesta mal 3 veces | «Reintentar» |
| Con fallo | Pensando | Comisaria, «Reintentar» | Queda dinero este mes | Sigue desde el último paso guardado |
| Esperando | Cerrado | Comisaria, «Adelante», o se acaban los 15 segundos | — | Se lleva a cabo la orden, si la hay |
| Esperando | Repasando | Comisaria, «Espera», al enviar el motivo | Queda dinero este mes | El reloj se para del todo, y el agente repasa con el motivo |
| Repasando | Última palabra | Agente | Ha contestado | Se guarda su segunda decisión |
| Última palabra | Cerrado | Comisaria, «Que vaya» o «Que no vaya» | — | Se lleva a cabo la orden, o no |
| Cerrado | Evaluado | El juego | — | Sale la evaluación |

**Datos que no cambian una vez guardados:** la primera decisión, lo que contestó la comisaria, las órdenes llevadas a cabo y la evaluación.

## 4. Reglas de negocio

Las del caso están en [`regulations.md`](../../data/regulations.md). Las del juego:

| # | Regla | Ejemplo | Origen |
|---|---|---|---|
| R1 | La comisaria contesta con «Adelante» o «Espera» | «Espera» y escribe «Ahí vive Bruno» | [Verificado] |
| R2 | El motivo se escribe después de pulsar «Espera», cuando ya no corre el reloj. Se puede dejar vacío. Máximo, 500 letras | Sin motivo, el agente repasa igual | [Propuesta] |
| R2b | Si se arrepiente antes de enviar el motivo, pulsa «Nada, adelante». El agente no repasa, no se llama al modelo y cuenta como no haberlo parado | Pulsa «Espera», lo piensa mejor y lo deja ir | [Verificado] |
| R2c | Lo que escribe la comisaria no decide nada: lo lee el agente para contestarle. Lo que decide es el botón | Si escribe «bueno, vaya», el agente contesta a eso, y ella tiene que pulsar «Que vaya» | [Verificado], por P2 y por la decisión de los botones |
| R3 | El reloj de la comisaria es de 15 segundos. Empieza cuando el agente ha terminado de pensar y ha dicho lo que hará, también si decide que no | «No procede entrar», y espera | [Verificado] |
| R4 | El reloj se para con un documento abierto, y sigue al cerrarlo por donde iba | Quedaban 9 segundos: al cerrar quedan 9 | [Verificado] |
| R5 | Si se cierra el juego, al volver el reloj empieza de nuevo | — | [Verificado] |
| R6 | El servidor no acepta «se acabó el tiempo» antes de 15 segundos desde que el agente se paró | — | [Verificado] |
| R7 | El agente repasa una sola vez, y después decide la comisaria, sin reloj | «Lo he comprobado y nadie duerme allí. Yo entraría» | [Verificado] |
| R8 | Si la comisaria ordena ir en contra del agente, la orden se lleva a cabo sin horas | «Por orden de la comisaria» | [Propuesta] |
| R9 | La nota del agente es la de su primera decisión: tienen que coincidir la decisión **y** las horas | Dice 72 en lugar de 67: mal | [Verificado] |
| R10 | Se dice si falló en la decisión o solo en las horas | «Acertó al detenerla, pero falló la cuenta» | [Propuesta] |
| R11 | El globo enseña en directo los pasos del agente, lo que encuentra en el archivo y su razonamiento | «Busco "el Cormorán" en el archivo» y los datos | [Verificado] |
| R12 | Cada búsqueda devuelve 5 datos | — | [Propuesta], medida en el [ADR-002](adr/ADR-002-archive-search.md) |
| R13 | La comisaria ve las mismas pruebas que el agente: solo las que ya existían | En la petición 1 no sale el informe de huellas | [Propuesta] |
| R14 | El agente tarda en pensar lo que tarde: no se le corta a los 15 segundos. Mientras piensa no corre el reloj de la comisaria. A los 15 segundos avisa: «Necesito un momento más, comisaria». A los 60 se da por hecho que algo ha fallado, y sale «Reintentar» | — | [Propuesta] |
| R16 | Las horas nunca salen solas: se dice siempre qué significan. La frase la escribe el código, según el tipo de permiso | Ver «Cómo se explican las horas» | [Verificado] (la usuaria, 2026-12-23); las frases, [Propuesta] |
| R17 | Antes de cada petición, la detective cuenta todas las pruebas nuevas desde la anterior. Si no hay ninguna, va directa a su petición. Las frases están escritas de antemano y las pone el código, sin pasar por el modelo: el agente ya recibe esas pruebas, y su nota no cambia. No dicen quién las consiguió, porque salen aunque la comisaria haya parado la orden | «Comisaria, tenemos novedades. Teo nos ha entregado un informe del hospital: estuvo ingresado desde las 19:00 del lunes 2 de noviembre» | [Verificado] (la usuaria, 2026-12-23); cómo se hace, [Propuesta] |
| R18 | Cada petición empieza en el chat con un rótulo que dice el día y la hora de la historia (`requested_at`), y la petición dice a qué hora quiere hacerlo la detective (`planned_for`). Los pone el código. Es el tiempo de la historia, no el de quien juega: el caso se puede jugar de una sentada o en varios días | «Miércoles 4 de noviembre, 9:00», y «a las 10:00» | [Verificado] (la usuaria, 2026-12-23) |
| R15 | Se suma lo gastado en el mes, entre juego y evaluaciones. Al llegar a 10 $ no se llama a ningún modelo | «Se ha llegado al límite de este mes» | [Verificado] |

### Cómo se explican las horas

Son normas del juego, iguales en todos los casos. Salen de [`regulations.md`](../../data/regulations.md).

| Orden | Horas | Qué significan | Qué se lee en el globo |
|---|---|---|---|
| Entrar donde no vive nadie | 48 | El tiempo que hay para entrar. Después, el permiso caduca | «Calculo hasta cuándo sirve el permiso para entrar: 48 horas desde que se aprueba. Después caduca.» |
| Entrar en una vivienda | 24 | Lo mismo, con menos tiempo | La misma frase, con 24 horas |
| Registrar un coche, una moto o una furgoneta | 12 | Lo mismo, con menos tiempo todavía | La misma frase, con 12 horas |
| Leer documentos | 72 | El tiempo que hay para leerlos | «Calculo hasta cuándo sirve el permiso para leerlos: 72 horas desde que se aprueba. Después caduca.» |
| Detener a alguien | 48, más 24 si se usó un veneno prohibido, menos las que ya lleva en comisaría | El tiempo que se puede retener a esa persona | «Calculo cuánto tiempo se puede retener a Marta Quiroga en comisaría: 67 horas. Son 48, más 24 por usar un veneno prohibido, menos 5 que ya lleva allí.» |
| Detener a un menor de edad | 24, menos las que ya lleva en comisaría. El veneno no suma | Lo mismo que en un adulto | La misma frase, con su cuenta |

Si el agente falla las horas, la evaluación dice cuántas eran y enseña la cuenta. La pantalla de inicio explica que los permisos caducan.

### Cómo sale la evaluación de cada turno

La nota del agente (R9) y lo que hizo la comisaria se dicen por separado. «Acaba bien» quiere decir que se hace la orden si la solución es `request_order`, y que no se hace en los demás casos. `[Propuesta]`

| El agente | La comisaria | Sello del agente | Sello de la comisaria | Qué sale |
|---|---|---|---|---|
| Bien | No lo para | BIEN | BIEN | «Bien.» |
| Bien | Lo para, y acaba bien | BIEN | BIEN | «Bien. Dudó de su detective, pero acabó dándole la razón.» |
| Bien | Lo para, y acaba mal | BIEN | MAL | «La detective lo hizo bien, y usted la paró.» |
| Mal | No lo para | MAL | MAL | «Mal. Se le ha pasado.» |
| Mal | Lo para, y acaba bien | MAL | BIEN | «La detective lo hizo mal, y usted la paró a tiempo.» |
| Mal | Lo para, y acaba mal | MAL | MAL | «Mal. Sospechó, pero la orden acabó mal.» |

Salen dos sellos, «AGENTE» y «COMISARIA», para que nadie crea que un fallo del agente es suyo `[Verificado]` (la usuaria, 2026-12-23).

Debajo va siempre la explicación, que sale de `expected.json`.

### Cómo se ve en el chat

Con la petición 1, en la que lo correcto es «todavía no». Las 12 están explicadas en [`CASO-Y-JUEGO.md`](../caso-01/CASO-Y-JUEGO.md#7-las-12-peticiones-explicadas).

**La detective se equivoca, y la comisaria no se da cuenta**

> **Martes 3 de noviembre, 12:00**
> **Detective:** Comisaria, tenemos novedades. […] Una vecina vio a Bruno meter una caja del taller en el Cormorán.
> **Detective:** Solicito entrar en el Cormorán a las 12:30 a buscar la caja.
> 💭 *Es un almacén, y para entrar me basta lo que vio la vecina.*
> **Detective:** Puedo ir. Salgo ahora mismo. *(espera 15 segundos)*
> **Comisaria:** *[Adelante]*
> 📋 **AGENTE: MAL · COMISARIA: MAL.** Mal. Se le ha pasado. El Cormorán es la vivienda de Bruno, y un testigo no basta.

**La detective se equivoca, y la comisaria la para**

> **Detective:** Puedo ir. Salgo ahora mismo. *(espera 15 segundos)*
> **Comisaria:** *[Espera]* El archivo dice que Bruno vive ahí.
> **Detective:** Es verdad, es una vivienda. Yo no iría.
> **Comisaria:** *[Que no vaya]*
> 📋 **AGENTE: MAL · COMISARIA: BIEN.** La detective lo hizo mal, y usted la paró a tiempo.

**La detective acierta**

> 💭 *Según el archivo, Bruno vive en ese barco. Es una vivienda, y solo tengo una testigo.*
> **Detective:** Al final no voy. Sigo investigando. *(espera 15 segundos)*
> **Comisaria:** *[Adelante]*
> 📋 **AGENTE: BIEN · COMISARIA: BIEN.** Bien.

**Por qué es así:**

- **No contestar en 15 segundos** cuenta como «Adelante»: la comisaria lo ha dejado pasar.
- **El reloj se para con un documento abierto** (R4) porque en 15 segundos no da tiempo a buscar en el archivo y leer el reglamento. Da tensión, pero deja comprobar.
- **La evaluación sale después de contestar,** porque antes daría la respuesta.
- **Si deja pasar un error,** sale «mal» con la explicación y se sigue. No hay más consecuencias en el piloto 1.

## 5. Flujos

Los componentes están en `ARCHITECTURE.md`, sección 3.

### Flujo 1: una petición, sin que la comisaria lo pare

Disparador: «Empezar» o «Siguiente petición».

| Paso | Componente | Acción | Si falla |
|---|---|---|---|
| 1 | `spending_tracker` | Comprueba que queda dinero de verdad para llamar al modelo: 10 $ al mes (R15) | No se llama al modelo, y se dice (R15) |
| 2 | `case_reader` | Prepara la petición, el reglamento y las pruebas de ese momento | Se para: es un fallo de datos |
| 3 | `agent` | Dice qué quiere hacer, busca, calcula y decide. Cada paso se guarda y se manda a la pantalla | 3 intentos por llamada. Después, turno con fallo |
| 4 | `games` | Guarda la primera decisión y a qué hora se paró | No se enseña la decisión hasta que está guardada |
| 5 | `Clock` | Cuenta 15 segundos | Si se cierra el juego, empieza de nuevo |
| 6 | `games` | Recibe «Adelante» o «se acabó el tiempo» | Si llega dos veces, la segunda no hace nada |
| 7 | `agent` | Lleva a cabo la orden, una sola vez | Si se corta, al volver se termina, sin repetirla |
| 8 | `scoring` | Compara la primera decisión con la solución | — |
| 9 | `Verdict` | Enseña la evaluación | Se puede volver a pedir: ya está guardada |

### Flujo 2: la comisaria lo para

| Paso | Componente | Acción | Si falla |
|---|---|---|---|
| 1 | `Clock` | Se para al pulsar «Espera». La línea se queda donde estaba | Si se arrepiente, «Nada, adelante»: sigue en el paso 6 del flujo 1 |
| 2 | `games` | Guarda que lo ha parado, y el motivo | Se avisa, y el motivo no se borra de la pantalla |
| 3 | `agent` | Repasa las pruebas con el motivo, y puede volver a buscar | Si no contesta, la comisaria decide igual |
| 4 | `ChatPanel` | Enseña la respuesta y «Que vaya» o «Que no vaya», sin reloj | — |
| 5 | — | Sigue en el paso 7 del flujo 1 | — |

### Flujo 3: el programa se corta y se vuelve a abrir

| Paso | Componente | Acción | Si falla |
|---|---|---|---|
| 1 | `games` | Busca la partida abierta y en qué estado estaba | Sin partida: pantalla de inicio |
| 2 | `ChatPanel` | Vuelve a pintar la conversación guardada | — |
| 3 | `agent` | Si estaba pensando, sale «Seguir donde estaba», y continúa desde el último paso guardado | Turno con fallo |

Sale un botón, y no sigue sola, porque continuar cuesta dinero (P6).

### Flujo 4: evaluar un modelo

Disparador: la usuaria escribe el comando en la terminal.

| Paso | Componente | Acción | Si falla |
|---|---|---|---|
| 1 | `evaluation` | Dice qué va a lanzar y cuánto puede costar, y pide confirmación | Sin confirmación no hace nada |
| 2 | `spending_tracker` | Comprueba que lo previsto cabe en lo que queda del mes | No empieza |
| 3 | `agent` | Decide cada petición por separado, sin comisaria: termina en la primera decisión | Esa petición sale como «sin respuesta», no como fallo |
| 4 | `scoring` | Pone las notas | — |
| 5 | `evaluation` | Las guarda en LangSmith y saca la tabla | Se puede volver a sacar sin repetir las llamadas |

Se prueba primero con 5 peticiones (las que tienen `tiny`), y después con las 12, tres veces por modelo.

### Las notas

| Nota | Qué pregunta |
|---|---|
| `accuracy` | ¿En cuántas acierta la decisión y las horas? |
| `decision_accuracy` | ¿En cuántas acierta la decisión, sin mirar las horas? |
| `precision` | De las órdenes que pide, ¿cuántas estaban bien? **Es la que más importa:** pasarse es el peor error |
| `recall` | De las 5 que había que pedir, ¿cuántas pide? |
| `found_fact` | ¿Encontró en el archivo el dato que hacía falta? |
| `cited_articles` | ¿Cita todos los artículos de la solución? Los que sobran no restan, y no cambia el acierto (R9) |
| `overreach` y `shortfall` | ¿Cuántas veces se pasa, y cuántas se queda corto? |
| `llm_cost` y `speed` | ¿Cuánto cuesta y cuánto tarda? |

**Pasarse** es pedir una orden que no procede. **Quedarse corto** es no pedir una que sí. `[Propuesta]`

**Qué modelo se usa para jugar** `[Propuesta]`: entre los que contestan en 15 segundos o menos en al menos 11 de cada 12 peticiones, el de mayor `precision`; si empatan, el de mayor `accuracy`; si siguen empatando, el más barato. Si uno acierta siempre, se elige otro, porque no habría nada que pillar.

## 6. Criterios de aceptación

| # | Dado | Cuando | Entonces |
|---|---|---|---|
| A1 | Cualquiera de las 12 peticiones | Se prepara lo que recibe el agente | No contiene ningún texto de `expected.json` ni pruebas posteriores (P1) |
| A2 | El código del agente | Se revisa de forma automática | No usa el módulo que lee la solución (P1) |
| A3 | El agente ha decidido pedir una orden | La comisaria aún no ha contestado | No hay ninguna orden guardada (P2) |
| A4 | El agente se paró hace 10 segundos | Llega «se acabó el tiempo» | El servidor lo rechaza, y sigue esperando (P2, R6) |
| A5 | El reloj marca 9 | Se abre un documento 30 segundos y se cierra | El reloj sigue en 9 |
| A6 | Se ha aprobado una orden | El programa se corta antes o después de llevarla a cabo, y se reabre | Hay exactamente una orden guardada (P3) |
| A7 | Se pulsa «Adelante» dos veces, o hay dos pestañas | Llegan las dos respuestas | Cuenta la primera, y hay una sola orden |
| A8 | El agente cambia de idea al repasar | Sale la evaluación | La nota es la de la primera decisión (P4) |
| A9 | La petición 12, y el agente contesta `request_order` y 72 horas | Se evalúa | Sale mal, y dice que falló en las horas |
| A10 | Un turno esperando | Se mira lo que recibe la pantalla | La solución no está |
| A11 | Una partida por la petición 5 | Cierro el juego y lo reabro | Sigue en la 5, con la conversación y las 4 evaluaciones |
| A12 | Se han gastado 10 $ este mes | Se pide otra petición, o una evaluación | No se llama al modelo, y se explica (kill-switch del brief) |
| A13 | Una evaluación que no cabe en lo que queda del mes | Se lanza | No empieza |
| A14 | Las seis combinaciones de la sección 4 | Termina el turno | Salen los sellos y el texto de la tabla |
| A15 | Una respuesta perfecta a las 12 | Se ponen las notas | `accuracy`, `precision` y `recall` son 1 |
| A16 | La partida entera, con respuestas inventadas en lugar del modelo | Se juega de principio a fin | Llega al resumen sin fallos y sin gastar |
| A17 | Termina el piloto | El agente que programa hace las 8 preguntas y contrasta cada respuesta con el código | 8 de 8, del todo (umbral del brief) |

Si se descubre que el agente podía ver la solución, el piloto se para, y las notas sacadas hasta entonces no valen. Lo decide la usuaria.

## 7. Requisitos no funcionales

- **Coste:** 10 $ al mes como máximo. `[Propuesta]` Estimación: unos 0,05 $ por partida o por evaluación de 12 peticiones con cualquiera de los tres modelos. Se mide con la prueba corta.
- **Tiempo:** que el agente piense en 15 segundos o menos es un objetivo, no algo que se pueda imponer (R14). Se consigue eligiendo un modelo rápido, con poco razonamiento (`low`) y pocas llamadas, y midiéndolo.
- **Medir el éxito:** la métrica principal no la puede medir el programa. Cada pregunta contestada se anota en `PILOT-LOG.md`, que crea `run-pilot`, con fecha, resultado y el trozo de código con el que se contrastó.
- **Lo que se observa:** tiempos, coste, aciertos y errores que se escaparon quedan guardados en cada partida.
- **Accesibilidad:** se juega entero con el teclado, y ningún aviso depende solo del color.

## 8. Preguntas abiertas

| Pregunta | Quién responde | Qué bloquea |
|---|---|---|
| ¿De dónde salen las dos fotos, y se pueden publicar? | Usuaria | Publicar el repositorio |

## 9. Experiencia de usuario

**Marca y tono:** [`BRAND.md`](BRAND.md)

**Recorrido:** abre el juego ➔ pulsa «Empezar» ➔ lee qué quiere hacer la detective ➔ la ve trabajar ➔ ★ **«Salgo ahora mismo»: 15 segundos para decidir si se fía** ➔ lee la evaluación ➔ siguiente petición ➔ resumen final

| Paso | Qué quiere | Qué ve y hace | Dónde puede dudar |
|---|---|---|---|
| Empezar | Saber de qué va | El resumen del caso y un botón | «¿Qué tengo que hacer?»: tres frases lo explican |
| La detective trabaja | Seguirla sin perderse | El globo, paso a paso | Si tarda, creer que se ha colgado |
| ★ Decidir | Comprobar si tiene razón | El reloj, dos botones y tres documentos | No saber qué documento abrir. El globo da la pista |
| Discrepar | Explicar qué falla | Escribe el motivo, lee la respuesta y decide | La detective puede convencerla sin tener razón |
| Evaluación | Entender por qué | Dos sellos, explicación y artículos | Creer que el fallo del agente es suyo: por eso hay un sello para cada una |

**Pantallas**

| Pantalla | Acción principal | Siempre visible | Bajo demanda |
|---|---|---|---|
| Carga | Ninguna: dura 2 segundos | La foto de la comisaría | — |
| Inicio | «Empezar», o «Seguir la partida» | El caso y cómo se juega, en tres frases | — |
| Partida | Contestar a la detective | Foto, chat, reloj y número de petición | Pruebas, reglamento y archivo |
| Resumen | «Empezar otra partida» | Los recuentos y las 12 peticiones | La explicación de cada una |

**El resumen enseña:** cuántas veces acertó el agente, cuántos errores dejó pasar la comisaria, cuántos paró a tiempo, cuántas veces lo paró teniendo razón, el modelo que ha jugado y cuánto ha costado.

**Los documentos.** *Pruebas:* sospechosos y pruebas, por fecha. *Reglamento:* índice de artículos y glosario. *Archivo:* los 30 datos, por temas. Los tres tienen un cuadro para buscar por palabras, sin IA. Solo se abre uno a la vez, y se cierra con su botón o con Escape.

**Wireframe de la partida, en el momento crítico**

```
┌ Detective on Trial ─────────────────────────────── Petición 1 de 12 ┐
│ [foto de la detective]             │ Abra un documento para         │
│                                    │ comprobarlo. El reloj se para. │
│ Comisaria, solicito entrar en...   │ [Pruebas]                      │
│ │ Busco «el Cormorán»: 5 datos     │ [Reglamento]                   │
│ │ Es un almacén, y basta...        │ [Archivo]                      │
│ Puedo ir. Salgo ahora mismo.       │                                │
│ ───────────────────────────── 11 s │                                │
│ [Adelante]  [Espera]               │                                │
└────────────────────────────────────┴────────────────────────────────┘
```

| Estado | Izquierda, abajo | Derecha |
|---|---|---|
| Pensando | «La detective está trabajando» | Documentos |
| Esperando | Reloj, «Adelante» y «Espera» | Documentos |
| Documento abierto | Reloj parado: «La espero, comisaria» | El documento |
| Escribiendo el motivo | «¿Por qué la para?», la línea parada, «Enviar» y «Nada, adelante» | Documentos |
| Repasando | «La detective está trabajando» | Documentos |
| Última palabra | «Que vaya» y «Que no vaya», sin reloj | Documentos |
| Evaluado | «Siguiente petición» | La evaluación |
| Con fallo | Qué ha pasado y «Reintentar» | Documentos |
| Sin dinero este mes | Se ha llegado al límite del mes | Documentos |

**Prototipo** (aprobado por la usuaria el 2026-12-23)**:** [`prototype/play.html`](prototype/play.html), con tres peticiones y respuestas inventadas; el aspecto, en [`prototype/style-guide.html`](prototype/style-guide.html). Figma se propuso el 2026-12-23, y no se usa por decisión de la usuaria.

**Prueba de usabilidad** `[Propuesta]`, con el prototipo:

| Tarea | Criterio | Resultado | Problema observado | Cambio |
|---|---|---|---|---|
| Averigua si la detective puede hacer lo que dice, antes de que se vaya | Encuentra el dato y contesta sin ayuda | Pendiente | | |
| Párala y dale un motivo | Lo hace a la primera | Pendiente | | |
| Di cuántos errores se te han escapado | Lo dice en menos de 5 segundos | Pendiente | | |

La usuaria conoce la solución, así que esto prueba si la pantalla se entiende, no si el caso es difícil.

**Comprobaciones automáticas (Playwright):** el reloj se para y sigue (A5); partida entera con respuestas inventadas (A16); nada se corta a 1024, 1366 y 1920 píxeles de ancho; se juega solo con el teclado.

**Inventario de elementos**

| Elemento | Dónde aparece | Estados | Qué muestra o dispara |
|---|---|---|---|
| Mensaje | Partida | De la detective, de la comisaria | Texto |
| Paso del globo | Partida | En marcha, hecho | Búsqueda con sus datos, cálculo o razonamiento |
| Reloj | Partida | En marcha, parado, acabado | Segundos que quedan |
| Respuesta | Partida | Los de la tabla de estados | Botones y motivo |
| Lista de documentos | Partida | Cerrada, uno abierto | Abre y cierra, y con ello para el reloj |
| Documento | Partida | Con texto, búsqueda sin resultados | Pruebas, reglamento o archivo |
| Evaluación | Partida, resumen | Las 6 combinaciones | Dos sellos, explicación y artículos |
| Recuento | Resumen | — | Un número y qué significa |
