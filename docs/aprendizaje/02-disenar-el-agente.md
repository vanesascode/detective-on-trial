# Diseñar el agente antes de programarlo

Fecha: 2026-12-23 · Preguntas de [`DISCOVERY.md`](../piloto-1/DISCOVERY.md) a las que ayuda: 1 (los pasos), 2 (la pausa), 3 (los cortes), 4 (modelo o código), 5 (buscar) y 8 (comparar modelos)

## Hechos

### Qué hemos hecho

Decidir cómo funciona el juego y con qué piezas se construye, sin escribir todavía el programa. Lo que se ve se ha probado en un prototipo sin IA.

| Documento | Qué contesta |
|---|---|
| [`SPEC.md`](../piloto-1/SPEC.md) | Qué hace el juego y cómo se comprueba |
| [`ARCHITECTURE.md`](../piloto-1/ARCHITECTURE.md) y sus 6 fichas | Con qué piezas, y por qué esas |
| [`BRAND.md`](../piloto-1/BRAND.md) | Cómo se ve y cómo habla |
| [`play.html`](../piloto-1/prototype/play.html) | El prototipo: 3 peticiones con respuestas inventadas |

### Quién decide qué

| El modelo (IA) | El código | La comisaria |
|---|---|---|
| Qué buscar, qué decidir y cómo decirlo | Que nadie vea la solución, que se espere, que nada se haga dos veces, la cuenta de las horas y la nota | Si se sigue adelante, con un botón |

### Lo que se decidió, y qué otras opciones había

| Decisión | Se descartó | Por qué |
|---|---|---|
| Botones para dejarla seguir o pararla | Que un modelo interprete lo que se escribe | Si entiende mal una frase, haría algo que no se quería |
| La detective repasa una vez, y decide la comisaria | Que obedezca siempre, o discutir sin límite | Hay conversación, y el gasto tiene un tope |
| El reloj lo lleva la pantalla | Que lo lleve el servidor | Un corte no hace perder la petición |
| Buscar con Qdrant y MCP | Una función propia, o dar el archivo entero | Se practica la búsqueda por significado |
| Una calculadora que el modelo decide usar | Que la cuenta la haga siempre el código | Se practican las herramientas, a cambio de una llamada más |
| Tres modelos del mismo precio | Uno barato, uno medio y uno caro | Se compara solo cómo aciertan y cuánto tardan |

### Problemas que salieron, y cómo se resolvieron

| Problema | Quién lo vio | Solución |
|---|---|---|
| El aspecto se ataba al caso 1 | La usuaria | Una comisaría, que vale para cualquier caso |
| Si se paraba a la detective por error, no había forma de arrepentirse | La usuaria, con el prototipo | El botón «Nada, adelante» |
| El sello rojo de «MAL» parecía reñir a quien juega | La usuaria, con el prototipo | Dos sellos: agente y comisaria |
| «48 horas» no se entendía | La usuaria | Se explica siempre qué significan |
| No se sabía si el buscador funcionaría en español | El agente que programa | 19 búsquedas de prueba, gratis: el dato salió siempre entre los 3 primeros |

### Límites

- No se sabe si 4 o 5 llamadas al modelo caben en unos 15 segundos. Se mide con la prueba corta.
- El prototipo solo lo ha probado la usuaria, que conoce la solución.

## Reflexión

> **Pendiente:** las respuestas son una propuesta del agente. La usuaria tiene que explicarlas con sus palabras.

### ¿Cómo se lo explicarías a alguien que no lo conoce?

**Propuesta:** Antes de programar decidí qué hace la IA, qué hace el código y cuándo manda la persona. La IA piensa y propone. El código se encarga de lo que no puede fallar: esperar a la persona, no repetir una orden y no enseñarle la solución a la IA. Y lo probé con una maqueta sin IA, que es donde más barato sale equivocarse.

### ¿Cuál ha sido el mayor reto, y cómo se ha resuelto?

**Propuesta:** Que una pausa no haga que algo ocurra dos veces. Cuando el agente se para y luego sigue, LangGraph repite desde el principio el paso en el que estaba. Por eso esperar y llevar a cabo la orden son dos pasos distintos, y además la base de datos solo admite una orden por petición.

### ¿En qué otro negocio serviría, y qué cambiaría?

**Propuesta:** En cualquiera donde una IA propone y una persona aprueba:

- **Facturas:** la IA prepara el pago, alguien lo aprueba, y nunca se paga dos veces.
- **Correos a clientes:** la IA redacta, una persona pulsa «Enviar», y no sale dos veces.
- **Pedidos a proveedores:** igual, con un importe exacto que comprobar.

Cambiaría una cosa importante: aquí, si nadie contesta, la orden sigue adelante, porque es un juego. En una empresa, no contestar tendría que querer decir que no.

### ¿Qué harías distinto la próxima vez?

**Propuesta:** Hacer antes el prototipo. Dos de los cinco problemas salieron al jugar, y otros dos al ver o comentar la pantalla. Ninguno salió leyendo documentos.

## En resumen

> **Pendiente:** la respuesta es una propuesta del agente. La usuaria tiene que explicarla con sus palabras.

**Me pueden preguntar:** «¿Cómo evitas que un agente de IA haga algo que no debe?»

**En resumen:** No confío en que la IA se porte bien: lo que no puede fallar lo hace el código. En mi juego, la IA decide si pide una orden, pero no puede llevarla a cabo sola. El programa se para, guarda dónde estaba y espera a la persona, que contesta con un botón y no con una frase que la IA pueda entender mal. La orden se guarda en un paso aparte, y la base de datos no admite dos. Así, si el programa se corta a mitad, sigue donde estaba sin repetir nada. Y una prueba automática vigila que la IA nunca reciba la solución.

**Quién lo hizo:** el diseño lo propuso una IA, con opciones y costes. Yo tomé las decisiones, a veces en contra de lo que recomendaba, probé el prototipo y pedí los cambios.

**Lo que todavía no sé explicar:** pendiente. Lo dice la usuaria.
