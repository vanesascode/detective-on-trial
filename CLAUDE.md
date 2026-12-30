# Detective on Trial: guía para agentes

Juego en el que un agente de IA investiga un crimen ficticio y habla por chat con la comisaria, que es quien juega. Ella lo deja seguir o discrepa, y la evaluación dice si el agente lo hizo bien.

**Para qué existe:** que la usuaria entienda y sepa explicar cómo se construye y se evalúa un agente, con un proyecto suyo que la divierta. Si una opción enseña lo mismo y es más divertida, es la buena.

## Por dónde empezar

1. [`ROADMAP.md`](docs/proyecto/ROADMAP.md), bloque «Estado actual»: en qué punto está y qué skill toca.
2. [`CONSTITUTION.md`](docs/proyecto/CONSTITUTION.md): las reglas que no se rompen.

## Dónde está cada cosa

Todo lo que se lee está en `docs/`; lo que usa el juego, en `data/`; los programas de ayuda, en `scripts/`. Las skills esperan `ROADMAP.md` y `CONSTITUTION.md` en la raíz: aquí están en `docs/proyecto/`.

Lee solo lo que necesites para la tarea.

| Qué | Dónde |
|---|---|
| Qué problema resuelve el piloto 1, qué entra, cómo se mide y qué falta por decidir | [`docs/piloto-1/DISCOVERY.md`](docs/piloto-1/DISCOVERY.md) |
| Qué hace el juego: reglas, pasos, pantallas y cómo se comprueba | [`docs/piloto-1/SPEC.md`](docs/piloto-1/SPEC.md) |
| Cómo está construido, y por qué (los ADR) | [`docs/piloto-1/ARCHITECTURE.md`](docs/piloto-1/ARCHITECTURE.md) |
| Las historias, en qué orden y las paradas de cada bloque | [`docs/piloto-1/BACKLOG.md`](docs/piloto-1/BACKLOG.md) |
| Colores, letras y tono, y el prototipo que se puede jugar | [`docs/piloto-1/BRAND.md`](docs/piloto-1/BRAND.md), [`prototype/play.html`](docs/piloto-1/prototype/play.html) |
| Las 8 preguntas que la usuaria tiene que saber explicar | [`DISCOVERY.md`, sección 6](docs/piloto-1/DISCOVERY.md#las-8-preguntas) |
| El caso con su solución, las 12 peticiones explicadas y las dudas ya aclaradas | [`docs/caso-01/CASO-Y-JUEGO.md`](docs/caso-01/CASO-Y-JUEGO.md) |
| Decisiones, con fecha | [`docs/proyecto/DECISIONES.md`](docs/proyecto/DECISIONES.md) |
| Horas reales, y cómo medirlas. Se anotan al cerrar cada fase o historia | [`docs/proyecto/HORAS.md`](docs/proyecto/HORAS.md) |
| Ideas para más adelante. No es una spec aprobada | [`docs/proyecto/BRAINSTORMING.md`](docs/proyecto/BRAINSTORMING.md) |
| Carpeta de aprendizaje: qué ha aprendido la usuaria de cada pieza, para afianzarlo | [`docs/aprendizaje/README.md`](docs/aprendizaje/README.md) |
| Comparación con una aplicación de empresa | [`docs/aprendizaje/JUEGO-Y-EMPRESA.md`](docs/aprendizaje/JUEGO-Y-EMPRESA.md) |
| Reglamento y archivo municipal | [`data/regulations.md`](data/regulations.md), [`data/archive.json`](data/archive.json) |
| Expediente, peticiones y soluciones. El agente del juego nunca ve `expected.json` | `data/cases/last_chime/` |
| Orden de las skills y qué crea cada una | [`AGENT-PROCESS-GUIDE.md`](https://github.com/vanesascode/ai-engineering-skills/blob/main/AGENT-PROCESS-GUIDE.md) |
| Proyecto del que se aprende | [`agent-eval-playbook`](https://github.com/vanesascode/agent-eval-playbook/blob/main/README_ES.md) |

## Cómo trabajar

- **Decisiones:** son de la usuaria. De una en una, con opciones, costes y una recomendación.
- **Código:** en tramos pequeños. Tras cada uno, para, explícalo en llano, di qué pieza del playbook practica y a cuál de las 8 preguntas de `DISCOVERY.md` (sección 6) ayuda a responder, y haz una pregunta para comprobar que se entiende. No sigas hasta que ella lo diga.
- **Aprendizaje:** al terminar una pieza, escribe su fichero como dice [`docs/aprendizaje/README.md`](docs/aprendizaje/README.md), y resúmeselo para que diga si falta algo.
- **Idioma:** conversación y documentos en español llano; código, ficheros y campos en inglés.
- **Vocabulario de IA:** el término internacional (de LangSmith, de LangChain o general) va entre paréntesis junto al nuestro: «las 12 peticiones con sus soluciones (el *dataset*)», «el modelo que convierte los textos en números (*embedding*)».
- **Dinero:** no lances nada que llame a una API de pago o cree datos en LangSmith sin que lo pida. Escribe el código y dale el comando.
- **Secretos:** no abras nunca un `.env`; usa `.env.example`.
- **Git:** pregunta antes de crear o cambiar de rama y antes de cada commit o push. Pocos commits, y siempre con una PR que ella revisa y fusiona. Tras cada push, crea la PR o actualiza su descripción, y avisa si va a quedar atrasada respecto a `main`. Antes de decir en qué estado está algo, compruébalo en GitHub.
- **Documentos:** ficheros `.md` en esta carpeta, no artifacts.
- **Historias:** «usuaria», nunca su nombre.

## Textos del juego

- El jugador no sabe de policías ni de procedimientos: palabras corrientes, y lo que haga falta explicar, en el glosario de `regulations.md`. La dificultad está en el caso, nunca en el vocabulario.
- Un solo nombre por empresa, lugar o producto.
- Los días, siempre con su fecha: «lunes 2 de noviembre».

## Dónde apuntar lo nuevo

Apunta lo importante durante la conversación, sin esperar a que ella lo pida. Cada dato vive en un solo sitio, y aquí solo van enlaces y normas de trabajo:

- **Una decisión:** `docs/proyecto/DECISIONES.md`, y el documento al que afecte. Lo que solo se ha propuesto no es una decisión.
- **Una idea para después:** `docs/proyecto/BRAINSTORMING.md`.
- **Una pregunta sin responder:** `DISCOVERY.md`, sección 8.
- **Una duda suya sobre el caso:** la aclaración, con su ejemplo, en la sección 9 de `CASO-Y-JUEGO.md`.
