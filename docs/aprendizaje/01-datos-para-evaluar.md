# Crear los datos para evaluar a un agente

Fecha: 2026-12-23 · Preguntas de [`DISCOVERY.md`](../piloto-1/DISCOVERY.md) a las que ayuda: 6 (cómo funciona una evaluación) y 7 (qué dice cada nota)

> Contiene la solución del caso.

## Hechos

### Qué hemos hecho

Un examen para el agente, antes de escribir una línea de código. Son cinco ficheros:

| Fichero | Qué papel tiene en el examen |
|---|---|
| `regulations.md` | El temario: las reglas que el agente tiene que aplicar |
| `archive.json` | Los apuntes que puede consultar: 30 datos, de los que solo 9 deciden algo |
| `case_file.json` | La información del caso: 25 pruebas, cada una con la hora en que aparece |
| `requests.json` | Las 12 preguntas |
| `expected.json` | Las 12 respuestas correctas, con su porqué. El agente nunca las ve |

Los tres últimos están en `data/cases/last_chime/`, y los dos primeros, en `data/`.

### Qué hace que el examen sea bueno

- **El dato que decide no está a la vista** en 10 de las 12 preguntas. «El Cormorán» no dice que sea la vivienda de Bruno.
- **Hay parejas casi iguales con respuesta distinta:** el Cormorán y la Gaviota, Nébel y Tarsis. Así no se acierta por el tono del texto.
- **Las respuestas están repartidas:** 5, 4 y 3. Contestar siempre lo mismo acierta 5 de 12 como mucho.
- **Cada pregunta se responde por separado,** con las pruebas que había a esa hora. Un fallo no arrastra a los demás.
- **Hay un número exacto que comprobar,** las horas. Descubre al agente que acierta sin haber aplicado bien las reglas.

### Problemas que salieron, y cómo se resolvieron

| Problema | Solución |
|---|---|
| Si heredar contara como prueba, la respuesta de la petición 1 habría sido la contraria | Una regla nueva: heredar, tener deudas o discutir no es una prueba |
| Los textos usaban palabras de policía que un jugador no conoce («registrar», «indicio») | Lo vio la usuaria. Se reescribió todo en palabras corrientes, con un glosario |
| «Nébel y Ros» parecía dos personas | Lo vio la usuaria. Un solo nombre por empresa |
| Un campo, `needs_signature`, confundía más que ayudaba | Salió de una pregunta de la usuaria. Se quitó |

### Qué otras opciones había

- **Aprovechar los datos de seguros del playbook.** Era gratis, pero no eran una idea propia, y para juzgar a un agente hay que conocer muy bien los datos.
- **Pedir a un modelo que inventara muchos casos.** Más cantidad, pero habría que comprobar uno a uno que la solución es correcta.
- **Empezar por casos fáciles.** Más rápido, pero un buen modelo los acertaría todos y no se aprendería nada.

### Límites

- 12 preguntas de un solo caso son pocas para asegurar que un agente funciona en general.
- Las reglas y las soluciones las redactó el agente, y la usuaria las revisó. Falta que las lea alguien de fuera.

## Reflexión

> **Pendiente:** las respuestas son una propuesta del agente. La usuaria tiene que explicarlas con sus palabras.

### ¿Cómo se lo explicarías a alguien que no lo conoce?

**Lo que dijo la usuaria:** «Hemos preparado un dataset para ayudarnos a definir cómo funcionará el programa y para saber qué tendremos que evaluar una vez tengamos el agente de IA funcionando.»

**Propuesta:** Hemos preparado un examen para la IA: doce preguntas sobre un crimen inventado, las reglas que tiene que aplicar y las respuestas correctas ya escritas. Lo hicimos antes de programar por dos motivos. Al escribirlo tuvimos que decidir cómo iba a funcionar el juego. Y con las soluciones decididas de antemano, no podemos engañarnos dando por bueno lo que diga la IA.

### ¿Cuál ha sido el mayor reto, y cómo se ha resuelto?

**Propuesta:** Que cada pregunta tuviera una sola respuesta correcta. Una regla poco clara cambia la solución. Por ejemplo, si heredar contara como prueba, se podría entrar en el barco de Bruno, y nosotros decíamos que no. Lo resolvimos repasando cada pregunta con el reglamento delante y añadiendo reglas donde había dudas. El otro reto fue que se entendiera sin saber de policías: leí los textos como lo haría un jugador, y se cambió lo que me hacía parar.

### ¿En qué otro negocio serviría, y qué cambiaría?

**Propuesta:** En cualquiera donde una IA aplique normas y haya respuestas correctas. Por ejemplo:

- **Devoluciones de una tienda:** el reglamento sería la política de devoluciones; el archivo, las fichas de los productos; y el número exacto, el dinero que se devuelve.
- **Gastos de empleados:** el reglamento sería la política de gastos, y las respuestas serían aprobar, rechazar o pedir el recibo que falta.
- **Atención en un hospital o un banco:** igual, pero equivocarse es más grave, así que haría falta más revisión humana.

Lo que cambiaría es de dónde salen los datos. En una empresa ya hay casos reales resueltos: se eligen los más útiles, se quitan los datos personales y un experto del negocio confirma cada solución. Aquí hubo que inventarlos.

### ¿Qué harías distinto la próxima vez?

**Propuesta:** Decidir antes quién va a leer los textos, porque hubo que reescribirlos todos en palabras corrientes. Y pedir a alguien de fuera que resuelva las preguntas sin ver las soluciones: si contesta otra cosa y tiene razón, la regla no está clara.

## En resumen

> **Pendiente:** la respuesta es una propuesta del agente. La usuaria tiene que explicarla con sus palabras.

**Me pueden preguntar:** «¿Cómo sabes que tu agente funciona?»

**En resumen:** Antes de programarlo preparé un examen con las respuestas correctas ya decididas: doce casos en los que el agente tiene que aplicar un reglamento. Son difíciles a propósito: en diez de los doce, el dato que decide no está a la vista y hay que buscarlo, y hay parejas casi iguales con respuesta distinta, para que no acierte por casualidad. No miro solo cuántas acierta, también en qué falla, porque no todos los errores son igual de graves: detener a un inocente es peor que tardar más. Y sé qué límite tiene: con doce casos veo fallos y comparo versiones, pero no puedo asegurar que funcione siempre.

**Quién lo escribió:** los textos los redactó una IA. Yo decidí el enfoque, la dificultad y cómo se juega, los revisé y corregí lo que no se entendía.

**Lo que todavía no sé explicar:** pendiente. Lo dice la usuaria.
