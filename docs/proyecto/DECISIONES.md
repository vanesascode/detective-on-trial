# Decisiones

Qué se ha decidido, cuándo y quién. Las nuevas se añaden al final. Si una cambia a otra anterior, lo dice.

| Fecha | Decisión | Quién |
|---|---|---|
| 2026-12-23 | El proyecto se monta en esta carpeta, `comisaria-ia` | Usuaria |
| 2026-12-23 | Se define y se construye con sus skills | Usuaria |
| 2026-12-23 | Se empieza por un piloto sencillo: un agente y la comisaria. Subagentes, más casos e imágenes vienen después | Usuaria |
| 2026-12-23 | El código lo escribe el agente y la usuaria lo revisa hasta entenderlo (descartado: que ella escriba las piezas clave, o todo) | Usuaria |
| 2026-12-23 | Primero los datos: son lo más valioso del playbook. Peticiones, reglamento y respuesta esperada, escritos por nosotros | Usuaria |
| 2026-12-23 | Un solo caso con varias partes, que hacen el papel de los claims | Usuaria |
| 2026-12-23 | Dificultad `even-harder` desde el principio, sin pasar por `harder` | Usuaria |
| 2026-12-23 | `hours` (cuánto vale la orden) hace el papel del importe, con el cálculo tal como está en la propuesta | Usuaria |
| 2026-12-23 | Aprobado el caso 1, «La última campanada», con sus 12 peticiones | Usuaria |
| 2026-12-23 | El juego es un chat. En cada petición el agente piensa en su globo, dice lo que ha decidido y se para siempre hasta que la comisaria le contesta. Después sale al lado si lo ha hecho bien o mal ([`SPEC.md`](../piloto-1/SPEC.md), sección 4) | Usuaria |
| 2026-12-23 | En el piloto 1, si la comisaria deja pasar un error, sale «mal» con la explicación y se sigue. Que los errores tengan consecuencias (alcalde, prensa, presupuesto) va en el siguiente piloto | Usuaria |
| 2026-12-23 | Quién juega: primero solo la usuaria (piloto 1), luego 2 o 3 personas de confianza y, con todo terminado, cualquiera con el enlace | Usuaria |
| 2026-12-23 | El éxito es que la usuaria entienda y sepa explicar la arquitectura del agente y cómo se evalúa con distintos modelos (piloto 1); varios agentes e infraestructura que crece, después. Que el agente acierte mucho no es una medida de éxito | Usuaria |
| 2026-12-23 | El peor error del agente es pasarse (detener a una inocente), no quedarse corto. Entre `precision` y `recall`, importa más `precision` | Usuaria |
| 2026-12-23 | Todas las órdenes necesitan el visto bueno de la comisaria, que lo da en el chat | Usuaria |
| 2026-12-23 | Piloto 1: un agente y la comisaria. Dos agentes con modelos distintos en el mismo caso, en pilotos siguientes ([brainstorming](BRAINSTORMING.md), «Los pilotos») | Usuaria |
| 2026-12-23 | Tope de gasto: 10 $ al mes. El agente contesta en 15 segundos como mucho | Usuaria |
| 2026-12-23 | La comisaria tiene 15 segundos para despedirse o discrepar, y un mensaje la avisa. Si no dice nada, el agente se va. Sustituye a «se para hasta que la comisaria le contesta» | Usuaria |
| 2026-12-23 | `CLAUDE.md` es un índice corto; el detalle vive en su documento | Usuaria |
| 2026-12-23 | El reloj de 15 segundos se para mientras la comisaria tiene un documento abierto (descartado: 15 segundos sin parar, o 60 segundos) | Usuaria |
| 2026-12-23 | REG-13 dice ahora que la comisaria puede parar cualquier orden y que, si no dice nada a tiempo, queda aprobada. Sustituye a la firma obligatoria | Agente, para que el reglamento cuadre con el reloj |
| 2026-12-23 | Las peticiones del piloto 1 son las 12 ya escritas, en orden. Que el agente decida qué investigar queda para más adelante ([brainstorming](BRAINSTORMING.md), «Los pilotos») | Usuaria |
| 2026-12-23 | Aprobado el Discover del piloto 1 | Usuaria |
| 2026-12-23 | Habrá una carpeta de aprendizaje, construida entre los dos, con un fichero por pieza: qué se ha hecho, el mayor reto y cómo aplicarlo a otros negocios. Sirve para afianzar lo aprendido ([`aprendizaje/README.md`](../aprendizaje/README.md)) | Usuaria |
| 2026-12-23 | Aprobadas las 9 reglas de [`CONSTITUTION.md`](CONSTITUTION.md) | Usuaria |
| 2026-12-23 | Aprobado el orden de [`ROADMAP.md`](ROADMAP.md). Después del piloto 1 lo juegan las personas de confianza, y luego llegan las consecuencias. Sustituye a «las consecuencias van en el siguiente piloto» | Usuaria |
| 2026-12-23 | Este fichero vive en la raíz, junto a `ROADMAP.md` y `CONSTITUTION.md`, porque vale para todo el proyecto. El documento que compara el juego con una empresa vive en la carpeta de aprendizaje | Usuaria, sobre una propuesta del agente |
| 2026-12-23 | Para dar por bueno el piloto 1, la usuaria tiene que saber explicar las 8 preguntas del todo (descartado: 6 de 8, o 5 de 8) | Usuaria |
| 2026-12-23 | El piloto no lleva fechas, porque la disponibilidad cambia cada semana. Se miden las horas reales, como en `ready-room` ([`HORAS.md`](HORAS.md)) | Usuaria |
| 2026-12-23 | Aprobado el [`PILOT-BRIEF.md`](../piloto-1/PILOT-BRIEF.md) del piloto 1 (puerta 1) | Usuaria |
| 2026-12-23 | Todo lo que se lee va en `docs/`: `proyecto/`, `piloto-1/`, `caso-01/` y `aprendizaje/`. En la raíz solo queda `CLAUDE.md`. Sustituye a «este fichero vive en la raíz» | Usuaria, sobre una propuesta del agente |
| 2026-12-23 | El proyecto y el repositorio se llaman `detective-on-trial`: a quien se juzga es al detective, que es la IA. Sustituye a `comisaria-ia` (descartados: `trust-the-detective`, `ai-detective-eval` y `rookie-detective`) | Usuaria |
| 2026-12-23 | La comisaria contesta con dos botones, «Adelante» y «Espera», y puede escribir para explicar por qué. Así el código sabe siempre qué ha decidido (descartado: que un modelo interprete el texto, o una lista fija de palabras) | Usuaria |
| 2026-12-23 | Si la comisaria pulsa «Espera», el agente repasa las pruebas una sola vez con el motivo de ella, y puede cambiar de idea o defender la suya. Después decide ella, sin reloj (descartado: que obedezca siempre, o discutir sin límite) | Usuaria |
| 2026-12-23 | El prototipo del piloto 1 se hace en HTML, para probar el reloj de verdad. Se propuso Figma y no se usa (descartado: Figma, o los dos) | Usuaria |
| 2026-12-23 | La pantalla del juego tiene dos partes: el chat a la izquierda y, a la derecha, los documentos (pruebas, reglamento y archivo) y la evaluación. Se piensa para una ventana ancha (descartado: abrir los documentos encima del chat) | Usuaria |
| 2026-12-23 | El aspecto del juego es el de una comisaría, en modo oscuro y minimalista, y no depende del caso 1: tiene que valer para cualquier caso. La estética sale de [`comisaria-noir-cover.jpeg`](../comisaria-noir-cover.jpeg), que además se ve 2 segundos mientras carga la aplicación (descartado: ambientarlo en el puerto del caso 1) | Usuaria |
| 2026-12-23 | Vale como base el aspecto propuesto en [`style-guide.html`](../piloto-1/prototype/style-guide.html). El agente tiene cara: la detective de [`agent-chatting.jpeg`](../agent-chatting.jpeg), que se ve encima del chat | Usuaria; el recorte y el sitio de la foto, el agente con su permiso |
| 2026-12-23 | El reloj de 15 segundos lo lleva la pantalla. Si se cierra el juego, al volver el agente sigue esperando y el reloj empieza de nuevo. El servidor apunta cuándo se paró el agente y no lo deja salir por falta de respuesta antes de 15 segundos (descartado en el piloto 1: que el reloj lo lleve el servidor y siga sin ella) | Usuaria |
| 2026-12-23 | El agente busca en el archivo municipal con Qdrant y MCP, por significado, como el experimento 3 del playbook (descartado: una función propia que busque por palabras, o darle el archivo entero) | Usuaria |
| 2026-12-23 | La partida y los puntos de guardado del agente viven en Postgres, en Supabase, como en el experimento 4 del playbook, con tablas propias para el juego (descartado: SQLite, o Postgres con Docker) | Usuaria |
| 2026-12-23 | La pantalla se construye con Vue y TypeScript, como en `ready-room`, y el servidor con FastAPI (descartado: HTML y JavaScript sin más, Chainlit o Streamlit) | Usuaria |
| 2026-12-23 | Las horas de la orden las calcula una herramienta que el agente decide usar, como la calculadora del playbook. Puede olvidarse de ella o copiar mal el número, y eso cuenta como fallo (descartado: que el código haga siempre la cuenta con los datos del modelo, o que la haga el modelo) | Usuaria |
| 2026-12-23 | El globo enseña todo lo que hace el agente, en directo y a la vista: sus pasos, lo que encuentra en el archivo y su razonamiento. Enseña cómo trabaja el agente, y ayuda a encontrar antes la respuesta (descartado: solo el razonamiento, los pasos sin lo encontrado, o lo encontrado a un clic) | Usuaria |
| 2026-12-23 | En el piloto 1 se comparan tres modelos baratos, con el mismo precio y el mismo nivel de razonamiento (`low`), a través de OpenRouter: `openai/gpt-6-luna`, `meta/muse-ember` y `anthropic/claude-haiku-5.5`. El que se usa para jugar se elige con las notas (descartado: uno barato, uno medio y uno caro, o solo los dos del playbook) | Usuaria |
| 2026-12-23 | La detective trata de usted a quien juega, la llama «Comisaria» y habla de manera formal: «Comisaria, solicito entrar en el Cormorán». El tono se fija antes de la primera evaluación, porque va en las instrucciones del modelo (descartado: «Jefa», o de tú) | Usuaria |
| 2026-12-23 | La evaluación lleva dos sellos, uno para el agente y otro para la comisaria, para que un fallo del agente no parezca de ella | Usuaria |
| 2026-12-23 | Aprobado el [prototipo](../piloto-1/prototype/play.html) del piloto 1, con sus cambios: «Nada, adelante» para arrepentirse de haberla parado, los dos sellos y las frases de la comisaria en el chat | Usuaria |
| 2026-12-23 | Aprobada la [`SPEC.md`](../piloto-1/SPEC.md) del piloto 1. Que el agente conteste en 15 segundos es un objetivo que se mide y se ajusta, no un corte. Las horas de un permiso se explican siempre al jugador | Usuaria |
| 2026-12-23 | Aprobada la [`ARCHITECTURE.md`](../piloto-1/ARCHITECTURE.md) del piloto 1, con sus 6 ADR. En el ADR-006 falta saber qué modelo se usa para jugar, que se decide al medir | Usuaria |
| 2026-12-23 | Aprobada la [`BRAND.md`](../piloto-1/BRAND.md) del piloto 1. Con ella termina el diseño | Usuaria |
| 2026-12-23 | En el piloto 1 se construye primero el agente en la terminal y se mide con los tres modelos; la pantalla del juego viene después. Así se sabe pronto si falla alguna petición y si le bastan 15 segundos (descartado: la pantalla primero, con respuestas inventadas) | Usuaria |
| 2026-12-23 | El estado de cada historia se lleva en GitHub: una incidencia por historia y un tablero de GitHub Projects, sin hitos. Cada PR lleva `Closes #N` en su descripción, para que al fusionarla la incidencia se cierre y pase a completada (descartado: solo una columna «Estado» en `BACKLOG.md`) | Usuaria |
| 2026-12-23 | El piloto 1 se construye en tres bloques: la detective medida (historias 1 a 5), una petición jugable (6 a 10) y el caso entero (11 a 13). Tras cada bloque se para a mirar cómo va, y se hace aprendizaje. La parada de las 45 horas se mantiene (descartado: las 13 seguidas) | Usuaria |
| 2026-12-23 | Aprobado el [`BACKLOG.md`](../piloto-1/BACKLOG.md) del piloto 1, con sus 13 historias y las salidas propuestas a los riesgos. Si los tres modelos aciertan siempre, se para al final del bloque 1 y se decide con las notas | Usuaria |
| 2026-12-23 | Las 8 preguntas no se contestan antes de construir: se dan por no sabidas, y la línea base queda en 0 de 8. Sustituye a la condición de la puerta 1 de contestarlas por primera vez | Usuaria |
| 2026-12-23 | `main` se queda sin protección en GitHub mientras el repositorio sea privado, y se acepta el riesgo. Mientras tanto, [`.claude/settings.json`](../../.claude/settings.json) hace que Claude Code pregunte antes de cada commit y cada push. La protección de ramas se activa si el repositorio pasa a ser público (descartado por ahora: la regla de GitHub, que en repositorios privados pide un plan de pago) | Usuaria |
| 2026-12-23 | Antes de cada petición, la detective le cuenta a la comisaria lo que se acaba de descubrir («Comisaria, acabamos de descubrir que…»), y después hace su petición. Lo cuenta todo, como haría un equipo de verdad: la dificultad nunca está en que la comisaria no se entere de una prueba (descartado: callarse lo que da la respuesta) | Usuaria |
| 2026-12-23 | La petición 9 pasa a ser leer los mensajes de Teo con su médico, que está prohibido (REG-08). Sustituye a detener a Teo: al contar la detective que él pasó la noche en el hospital, la respuesta se veía enseguida (descartado: dejarla como estaba) | Usuaria |
| 2026-12-23 | Cada petición empieza en el chat con un rótulo que dice el día y la hora de la historia, como en las series (descartado: la fecha fija arriba, junto al número de petición) | Usuaria |
| 2026-12-23 | El informe forense dice que la velarina mata en pocos minutos y que en el licor pierde su efecto en menos de una hora. Así nadie puede pensar que Bruno dejó el veneno preparado antes de irse. No cambia ninguna respuesta | Usuaria, sobre una propuesta del agente |
| 2026-12-24 | Sin script para arrancar el servidor y la página a la vez: cada uno en su terminal. La usuaria estudia cada fichero, y ese no existiría en producción (descartado: `scripts/dev.mjs`) | Usuaria |
| 2026-12-24 | Las comprobaciones no tienen script propio: GitHub ejecuta en cada PR los comandos de cada herramienta (descartado: `scripts/check.mjs`) | Usuaria |
| 2026-12-25 | Sin contenedor por ahora: el servidor y la página se arrancan por separado (descartado por ahora: un contenedor de Docker con la página y el servidor juntos) | Usuaria |
| 2026-12-25 | Los ficheros de aprendizaje no llevan avisos de «pendiente» ni marcan las respuestas como propuesta: la usuaria los lee y reflexiona por su cuenta (descartado: cambiar cada propuesta por su versión en la parada del bloque) | Usuaria |
| 2026-12-26 | La detective recibe siempre el resumen del caso, con quién es la víctima. Sin él tenía que deducirlo en las cuatro primeras peticiones, y un fallo por eso sería nuestro y no suyo (descartado: dejar que lo dedujera) | Usuaria, sobre una propuesta del agente |
| 2026-12-27 | La calculadora de horas admite también vehículos y menores de edad, aunque el caso 1 no los use: el modelo tiene más datos que rellenar bien, y la evaluación es más interesante (descartado: añadirlos cuando un caso los necesite) | Usuaria |
| 2026-12-27 | GitHub prueba la búsqueda con el Qdrant de verdad en cada PR (descartado: un buscador inventado, más rápido, pero que puede salir en verde con la búsqueda rota) | Usuaria |
| 2026-12-28 | El modelo que convierte los textos en números se elige midiendo, igual que el del agente: se comparan 4 en H5, con las búsquedas reales de la detective y antes de comparar los modelos del agente ([ADR-007](../piloto-1/adr/ADR-007-embedding-model.md)). Mientras tanto, `all-MiniLM-L6-v2` (descartado: compararlos en H3 con búsquedas escritas por nosotras) | Usuaria |
