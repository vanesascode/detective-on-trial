# Juego de comisaria con IA: brainstorming

## Objetivo

Un juego web en el que un agente de IA investiga crímenes ficticios y la persona es la comisaria. El agente reúne pruebas y propone órdenes, citando el reglamento. La comisaria comprueba si tiene razón y firma o rechaza. Quiero que el jugador sea el mandamás absoluto, lidiando tanto con detectives como con el presupuesto municipal, la prensa y los políticos. La idea es que haya mucho HITL. 

Es un proyecto personal, para mostrar un agente evaluado y en producción. No busca ser rentable: importan que sea divertido, barato y fácil de mantener. Se empieza sencillo un agente y jefe de comisaria (e iremos añadiendo complejidad (varios subagentes: otro agente, el forense, el abogado, fiscalia, periodistas, etc.) y más casos, con imágenes y un reglamento más largo.

## Cómo empieza una partida

1. La persona entra con su cuenta y ve tres noticias breves: la del caso de hoy y dos de días anteriores que aún no ha jugado. Por ejemplo, «Hombre apuñalado en su casa». (en la primera version trabajamos solo con un caso para testear)
2. Elige una. Si no le gusta ninguna, pulsa un botón y salen otras de días anteriores (esto no entra en la primera versión).
3. El caso ya está creado y comprobado, así que la partida empieza al momento.
4. El agente recibe solo el principio. Lo demás lo descubre con sus herramientas y con las órdenes que firma la comisaria.

Los casos son los mismos para todo el mundo: cada uno se paga una sola vez y se pueden comparar resultados entre jugadores.

## Flujo

```
La persona elige una noticia -> se abre una partida con ese caso
   |
   v
detective <-> tools (interrogar, comprobar coartada, laboratorio,
   |                 buscar en el reglamento, buscar en el archivo)
   |
decide: seguir | registro | detención | caso sin resolver
   |-- seguir ---------------> vuelve a detective
   |-- registro, detención --> comprobar citas (código)
   |                             |-- alguna no existe --> vuelve a detective
   |                             v
   |                           firma: la comisaria lee los artículos citados
   |                             |-- rechaza, con una nota --> vuelve a detective
   |                             |-- aprueba --> ejecutar la orden, una sola vez
   |                                               |-- registro --> vuelve con lo hallado
   |                                               |-- detención -> veredicto
   |-- caso sin resolver ----> fin
```

## Piezas

| Pieza | Tecnología | Por qué |
| --- | --- | --- |
| Agente | LangGraph (Python) | Pasos explícitos, pausas y recuperación |
| Estado de la partida | Postgres en Supabase | Checkpoints: se puede seguir otro día |
| Datos del juego | Tablas en Supabase | `cases`, `case_solutions`, `games`, `orders`, con fechas y claves foráneas |
| Texto de las leyes | Tabla `law_articles` en Supabase | La versión oficial: la leen la web y la comprobación de citas |
| Búsqueda (RAG) | Qdrant, como servicio, por MCP | Encuentra artículos y fichas del archivo por su significado |
| Modelo | Vía OpenRouter | Cambiar de modelo sin tocar el código |
| Creación de casos | Un trabajo programado, cada noche (Supabase Cron o GitHub Actions) | Nadie espera mientras se crea y se comprueba |
| Cuentas | Supabase Auth | Entrar con correo o con Google, y contar las partidas de cada persona |
| Imágenes | Modelo generativo, en una cola aparte | Retratos y escenas, sin hacer esperar a la partida |
| Archivos de imagen | Supabase Storage | Cada imagen se crea una vez y se reutiliza |
| Web | Pestañas: expediente, reglamento, archivo y órdenes por firmar | Es lo primero que se ve |
| Evaluación y trazas | LangSmith | Comparar versiones y depurar |

## El reglamento y el código penal

- Son ficticios y están escritos para el juego. Así cada caso tiene una respuesta clara, y nadie los confunde con asesoramiento legal.
- Se trocean por artículo, no por número de palabras. Cada trozo lleva su identificador, por ejemplo `REG-14`.
- El agente tiene que citar el identificador y la frase exacta en la que se apoya.
- El código comprueba que el artículo existe y que la frase está en él, antes de pedir la firma.
- La comisaria tiene los mismos textos en la pestaña «Reglamento». Al pulsar una cita se abre el artículo, con la frase marcada.
- Que una cita exista no significa que se aplique bien. Eso lo juzga la comisaria, y es parte del juego: a veces el agente se equivoca.

## Cómo se crean los casos

1. El modelo propone los datos, no el relato: culpable, horarios, lugares, coartadas y pistas, en un formato fijo.
2. El código comprueba que no hay contradicciones y que solo hay una solución posible. Si falla, se pide otro, con un máximo de intentos.
3. Se anota qué artículos se aplican y qué órdenes son legales en cada momento.
4. El modelo convierte los datos en declaraciones e informes.
5. Se revisa que los textos no contradigan los datos.
6. La solución se guarda en `case_solutions`, una tabla que el agente no puede leer. Las pistas se revelan una a una, según lo que haga.

Esta es la parte más difícil del proyecto: si el caso es obvio o contradictorio, el juego no funciona.

## El trabajo de cada noche

```
crear los datos del caso -> ¿hay una sola solución y ninguna contradicción?
   ^                          |-- no --> otro intento (máximo 5)
   +--------------------------+
                              |-- sí --> noticia y relato -> imágenes -> revisión -> "preparado"

Cada mañana se publica el siguiente caso "preparado"
```

- **Una semana de reserva.** El trabajo repone los casos que faltan hasta tener 7 preparados. Si una noche falla, el juego sigue.
- **Revisión de una persona.** Al principio, cada caso se lee antes de darlo por preparado. El código detecta contradicciones, pero no si un caso es aburrido.
- **Sin duplicados.** La fecha de publicación es única en la base de datos. Lanzar el trabajo dos veces no crea ni publica dos casos para el mismo día.
- **Retomar, no repetir.** Cada paso se guarda. Si fallan las imágenes, se continúa desde ahí, sin volver a pagar el relato.
- **Límites.** Un máximo de intentos y de gasto por noche.
- **Avisos.** Si el trabajo falla, si no se ejecuta o si quedan menos de 3 casos preparados.
- **Registro.** Cada ejecución guarda cuándo empezó, cómo terminó, cuántos intentos hizo y cuánto costó.

Estados de un caso: `creating` -> `to_review` -> `ready` -> `published`, o `rejected` si no pasa la comprobación o la revisión.

## Las imágenes

- Un retrato fijo por sospechoso, que sirve de referencia para que tenga siempre la misma cara.
- Tres o cuatro escenas por caso: el lugar del crimen, un interrogatorio, la petición de detención y el final.
- El modelo de imágenes no sabe quién es el culpable, para no delatarlo sin querer.
- Sin escenas explícitas y sin personas reales.
- Si una imagen tarda o falla, la partida sigue sin ella.

## La burbuja del detective

- De la cabeza del detective sale una burbuja con lo que está haciendo: «Voy a comprobar la coartada de Marta».
- Cada frase sale de un paso real de LangGraph, no de un texto decorativo.
- Un botón enseña el detalle técnico: el paso, la herramienta y lo que devolvió. Es lo que más interesa a quien quiere saber cómo funciona.
- Nunca muestra datos de la solución.

## Cuentas y límites

- Una partida nueva al día por cuenta. Seguir una ya empezada no cuenta, porque puede durar varios días.
- El límite lo aplica el servidor, no la web, y se cuenta al abrir la partida.
- Un límite de gasto diario para todo el juego, porque una persona puede crear varias cuentas. Al llegar a él no se abren partidas nuevas hasta el día siguiente.
- Una partida grabada que se puede ver sin cuenta y sin gastar, para quien llega con prisa.
- De cada persona se guarda lo mínimo. Al guardar correos hay que cumplir la protección de datos: decir para qué se usan y permitir borrar la cuenta.

Crear un caso y sus imágenes se paga una vez por caso. Lo que se paga en cada partida son solo las llamadas del detective.

## Precio

La primera versión es gratis. Una partida suelta a 0,50 € deja unos 0,15 € después del IVA y la comisión de pago (Stripe, 1,5 % + 0,25 € con tarjeta europea estándar), y de ahí aún hay que pagar los modelos. Un paquete de 5 partidas a 3 € deja unos 0,44 € por partida.

Antes de cobrar el primer euro hay que consultar con una gestoría el alta en Hacienda, el IVA y si toca darse de alta como autónoma.

## Reglas

1. El código, no el modelo, decide qué órdenes necesitan firma.
2. El agente nunca tiene acceso a la solución.
3. Cada caso tiene un presupuesto de acciones y un límite de gasto real.
4. Una orden no se puede ejecutar dos veces.
5. Cada orden cita pruebas del expediente y artículos del reglamento que existen.
6. Una partida nueva al día por cuenta, y un límite de gasto diario para todo el juego.

## Evaluación

- **Datos:** unos 50 casos con solución conocida, de fácil a difícil, y algunos sin pruebas suficientes, donde lo correcto es no acusar a nadie.
- **Firmas:** durante la evaluación las da un programa con reglas fijas.
- **Notas de la investigación:** culpable acertado, inocentes acusados, pruebas inventadas, acciones usadas y coste por caso.
- **Notas de las leyes:** artículo correcto encontrado, citas inventadas y órdenes ilegales propuestas.
- **Notas de los casos creados:** cuántos pasan la comprobación a la primera y cuánto cuesta cada uno.
- **Comparación por capas:** una llamada con todo el expediente, + herramientas, + RAG, + grafo.
- **Pruebas aparte:** pausa, corte a mitad y orden duplicada.

## Fases

1. Cinco casos y un reglamento corto escritos a mano, y la evaluación con una sola llamada al modelo.
2. Herramientas y RAG.
3. Grafo, checkpoints, comprobación de citas y firmas.
4. Web con cuentas, límites, la burbuja del detective y la partida grabada. Es la primera versión pública, con los casos hechos a mano.
5. El trabajo de cada noche: casos creados con modelos, comprobados por código y revisados por una persona.
6. Imágenes.

## Qué se practica en cada parte

`[Propuesta]` Correspondencia entre el playbook y el juego. Se confirma al especificar.

| En el playbook | En el juego |
|---|---|
| `0-llm_call`: una sola llamada, como punto de partida | Una llamada con todo el expediente |
| `1-agent_1_tool` y `2-agent_2_tools`: agente con herramientas | Interrogar, comprobar coartadas, laboratorio |
| `3-agent_3_tools_rag`: Qdrant por MCP | Buscar artículos en el reglamento y fichas en el archivo |
| `4-agent_langgraph_checkpoints`: pausa, firma y recuperación | El agente se para hasta que la comisaria contesta; una orden no se ejecuta dos veces |
| Dataset con respuestas conocidas, notas y comparación en LangSmith | Casos con solución conocida: culpable acertado, inocentes acusados, citas inventadas |

Del playbook se toma también la forma de trabajar: añadir **una sola cosa cada vez** y medir si mejora.

## Los pilotos

El orden está en [`ROADMAP.md`](ROADMAP.md).

### Piloto 1: un agente y la comisaria

Es un chat: el agente se plantea cada petición, dice lo que ha decidido y se para hasta que la comisaria le contesta. Luego sale la evaluación. Está explicado, con ejemplos, en [`SPEC.md`](../piloto-1/SPEC.md), sección 4.

### Los errores tienen consecuencias

Si la comisaria deja pasar un error del agente, pasa algo: la llama el alcalde, sale en la prensa o pierde presupuesto. Así entran en el juego los políticos, la prensa y el dinero, que son parte de la idea original. Hay que escribir qué pasa en cada caso.

### Dos agentes con el mismo caso

Dos agentes investigan el mismo caso a la vez, cada uno con un modelo de IA distinto (por ejemplo, el agente gpt-astra y el agente gemini-flash). La comisaria los ve lado a lado y compara cómo piensan y en qué se equivocan. Es una forma divertida de evaluar varios modelos a la vez.

Ideas por decidir:

- Decir qué modelo es cada agente desde el principio, o descubrirlo al final para no juzgar por el nombre.
- Guardar dos notas distintas: la del examen (la respuesta frente a la solución) y la de la comisaria (de cuál se fía más). Compararlas puede ser lo más interesante.
- Cada partida costaría las llamadas de los dos modelos.

### El agente decide qué investigar

En el piloto 1 las 12 peticiones están escritas. Más adelante, al agente se le ocurren a él, y cada partida es distinta. Hay que resolver dos cosas:

- **Qué encuentra.** Lo que hay en cada sitio tiene que estar escrito en el caso, también en los sitios que no importan. El agente no se lo puede inventar.
- **Cómo se evalúa,** si no hay una solución por petición: si detiene a la culpable, si acusa a inocentes, si pide algo prohibido y cuántos pasos necesita. Las 12 peticiones escritas siguen sirviendo como examen.

## Cómo podría crecer

Se empieza con una sola aplicación, bien dividida por dentro (casos, órdenes, reglamento y agente), más un proceso aparte que ejecuta el agente y una cola entre los dos. Cada técnica nueva entra cuando aparece la señal que la justifica, no antes.

| Técnica | Para qué serviría aquí | Señal de que hace falta |
| --- | --- | --- |
| Cola de trabajos | La web no espera a que termine la investigación | Desde la primera versión pública |
| Tiempo real | Ver al detective trabajar en directo | Desde la primera versión pública, si mirar una espera aburre |
| Eventos internos | «Orden firmada» avisa al agente, al historial y a las notificaciones | Una misma acción tiene que avisar a tres o más partes |
| Webhooks | Avisar en Telegram o Discord de una orden por firmar | Las partidas se quedan paradas porque nadie vuelve a la web |
| ERP de la comisaría | Presupuesto, turnos, detectives y varios casos a la vez | La gente termina los casos y pide más |
| Varios agentes | Detective, forense y abogado, cada uno con lo suyo | Un solo agente empieza a fallar por tener demasiadas herramientas, y las notas lo muestran |
| Microservicios | Separar una parte que crece o falla de forma distinta | Una parte necesita más máquinas, o se cae y arrastra a las demás |
| Microfrontends | Que varios equipos publiquen su parte de la web por separado | Hay varios equipos y se bloquean unos a otros al publicar |
| App de móvil | Jugar desde el teléfono. Se puede empaquetar la misma web de Vue con Capacitor, después de adaptar la pantalla; el servidor no cambia | El juego está abierto a cualquiera (F8) y la gente lo pide en el móvil |
| Contenedor (Docker) | Empaquetar el servidor y la página ya construida, para que funcionen igual en cualquier ordenador. El servidor entrega también la página: una sola dirección, sin proxy ni CORS | El juego se va a publicar (F8) |
| CORS | Dejar que la página lea las respuestas de un servidor que está en otro dominio o puerto. Solo se da permiso a las direcciones propias, nunca a todas | La página y el servidor se publican en direcciones distintas, o la app de móvil llama al servidor. Si comparten dirección, no hace falta |

### Si se cobra: que el tope de gasto no dependa de un solo contador

Hoy hay respuestas rotas cuyo coste no se puede apuntar (`ARCHITECTURE.md`, «Coste que no se ve»). En un día normal es una parte pequeña del gasto. El riesgo es otro: si un proveedor pasa horas devolviendo respuestas rotas y las cobra, cada paso se repite 3 veces, nuestra tabla dice 0 y **el tope no salta**. Con muchos jugadores a la vez, solo se vería en la factura.

| Protección | Para qué serviría aquí | Señal de que hace falta |
| --- | --- | --- |
| Límite de gasto en la clave de OpenRouter | Corta aunque falle nuestro contador | Desde ya: se pone en su web, sin código |
| Aviso si suben de golpe las respuestas rotas | Enterarse en minutos, no con la factura | Juega gente que no es la usuaria |
| Comparar cada día nuestra tabla con lo que ha cobrado OpenRouter | Ver cuánto se escapa de verdad | Se cobra por jugar |
| Límite por jugador | Que una sola cuenta no agote el gasto de todos | Se cobra por jugar |

### MLOps: mantener la IA funcionando una vez publicada

Este proyecto usa modelos ya hechos y no entrena ninguno, así que casi todo lo que toca es la rama llamada **LLMOps**. Lo que se aprende es lo mismo: versionar, medir, publicar y vigilar.

| Técnica | Para qué serviría aquí | Señal de que hace falta |
| --- | --- | --- |
| Versionar juntos instrucciones, modelo y datos | Saber con qué versión exacta se sacó cada nota | Desde la primera comparación de modelos |
| Evaluación automática en cada PR | Que un cambio no empeore al agente sin que nadie lo vea. Gasta dinero: usar la prueba corta de 5 peticiones | Un cambio empeora la nota y se descubre tarde |
| Publicar poco a poco y poder volver atrás | Probar un agente nuevo con pocas partidas antes que con todas | Juega gente que no es la usuaria |
| Vigilar en producción | Ver aciertos, coste, tiempo de respuesta y errores, con avisos | Juega gente que no es la usuaria |
| Repetir la evaluación cada cierto tiempo | Detectar que un proveedor ha cambiado el modelo sin avisar | El agente depende de un modelo que no controlamos |
| Probar los modelos nuevos cada pocos meses, con las mismas peticiones | Elegir siempre entre los que nadie supera a la vez en aciertos y en precio (*Pareto frontier*), dentro del presupuesto. Cómo se hace: [`07-comparar-modelos.md`](../aprendizaje/07-comparar-modelos.md#comparar-varios-modelos) | Sale un modelo interesante, o han pasado unos tres meses |
| Peticiones más difíciles | Que la detective falle lo justo para que el juego enganche, también con modelos mejores | Los modelos aciertan casi todo |
| Convertir los fallos reales en casos de prueba | Que cada error encontrado al jugar no se repita | Hay partidas de otras personas, con su permiso |
| Entrenar o ajustar un modelo propio | Aprender MLOps completo: datos, entrenamiento, registro de modelos y despliegue. Por ejemplo, un modelo pequeño que haga la tarea más barato | Hay cientos de decisiones corregidas y los modelos normales salen caros o lentos |

Cada decisión se anota en un documento corto (ADR): qué opciones había, cuál se eligió, por qué y qué haría cambiar de idea. También se anota lo que se decide no hacer.

Para saber si aparece una señal hay que medir desde el principio: coste por partida, tiempo de respuesta, aciertos del agente, errores y partidas a la vez.

## Dudas abiertas

- **Alguien puede contar el final.** Es el precio de compartir los casos. ¿Basta con pedir que no se haga, o conviene cambiar algún detalle entre jugadores?
- **Tamaño de los textos.** Si el reglamento cabe entero en una llamada, el RAG puede no mejorar nada. La evaluación por capas lo dirá.
- **El máximo de 6 usos de herramientas puede ser un cuello de botella si el juego crece.** La petición 12 ya gasta 5: cuatro búsquedas y la calculadora. Con casos más largos o más herramientas, la detective podría quedarse sin calculadora y echar las cuentas de cabeza. Salidas posibles: subir el tope, contar aparte las búsquedas y la calculadora, o que una sola búsqueda admita varias preguntas. Las notas de H5 dirán si alguna de las 12 peticiones llega al tope.

## Preguntas para quien lo revise

1. ¿Es divertido? ¿Qué haría que quisieras jugar otro caso?
2. ¿Compensa Qdrant con MCP, o bastaría pgvector en Supabase?
3. ¿Cómo harías que los casos no parezcan todos iguales?
4. ¿Qué fallo grave no está previsto?
5. ¿Qué quitarías de la primera versión?
