# Carpeta de aprendizaje

La construyen entre los dos: la usuaria y el agente que programa.

## Para qué es

1. **Reunir ideas y ejemplos propios** que expliquen cómo se construye y se evalúa un agente.
2. **Asentar lo aprendido:** pensar sobre lo que se ha hecho ayuda a entenderlo de verdad.

## Qué hay

- **Las piezas numeradas** (`01-`, `02-`…): lo aprendido en cada paso. Son para la usuaria.
- **[`JUEGO-Y-EMPRESA.md`](JUEGO-Y-EMPRESA.md):** compara el juego con una aplicación de empresa. Se completa al final del piloto con lo mejor de las piezas, sobre todo con las respuestas a «¿en qué otro negocio serviría?».

Antes de publicar el repositorio hay que decidir si las piezas se publican también: llevan apuntado lo que todavía no sabe explicar.

## Cómo se hace

Un fichero por pieza del proyecto, al terminarla. El nombre empieza por un número que dice el orden en que se hizo: `01-datos-para-evaluar.md`, `02-…`.

1. El agente escribe el fichero entero: los hechos y una **propuesta** de respuesta a cada pregunta de reflexión.
2. Le resume a la usuaria lo que ha apuntado, y ella dice si falta o sobra algo.
3. Cada propuesta queda marcada como **pendiente** hasta que ella la explique con sus palabras. Entonces se cambia por su versión. Se hace, como muy tarde, en la parada de cada bloque ([`BACKLOG.md`](../piloto-1/BACKLOG.md)).

El tercer paso es donde se aprende: tiene que sonar a ella.

## Plantilla

```markdown
# <Pieza>

Fecha: <AAAA-MM-DD> · Preguntas de DISCOVERY.md a las que ayuda: <números>

## Hechos

- **Qué hemos hecho:** <en llano, con un ejemplo del juego>
- **Dónde está:** <ficheros>
- **Qué otras opciones había y por qué esta:** <opciones>

## Reflexión

> **Pendiente:** las respuestas son una propuesta del agente. La usuaria tiene que explicarlas con sus palabras.

- **¿Cómo se lo explicarías a alguien que no lo conoce?**
- **¿Cuál ha sido el mayor reto, y cómo se ha resuelto?**
- **¿En qué otro negocio serviría, y qué cambiaría?**
- **¿Qué harías distinto la próxima vez?**

## En resumen

- **Me pueden preguntar:** <pregunta>
- **En resumen:** <propuesta, y luego la versión de la usuaria>
- **Lo que todavía no sé explicar:** <dudas>
```

## Piezas

| Paso | Pieza | Estado |
|---|---|---|
| 01 | [Crear los datos para evaluar a un agente](01-datos-para-evaluar.md) | Propuesta escrita; falta que la usuaria la explique con sus palabras |
| 02 | [Diseñar el agente antes de programarlo](02-disenar-el-agente.md) | Propuesta escrita; falta que la usuaria la explique con sus palabras |

Se añaden según se construyen.
