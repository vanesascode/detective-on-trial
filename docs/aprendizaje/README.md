# Carpeta de aprendizaje

La construyen entre los dos: la usuaria y el agente que programa.

## Para qué es

1. **Asentar lo aprendido:** pensar sobre lo que se ha hecho ayuda a entenderlo de verdad.
2. **Reunir ideas y ejemplos propios** que expliquen cómo se construye y se evalúa un agente.

## Qué hay

- **Las piezas numeradas** (`01-`, `02-`…): lo aprendido en cada paso. Son para la usuaria.
- **[`JUEGO-Y-EMPRESA.md`](JUEGO-Y-EMPRESA.md):** compara el juego con una aplicación de empresa. Se completa al final del piloto con lo mejor de las piezas, sobre todo con las respuestas a «¿en qué otro negocio serviría?».

## Cómo se hace

Un fichero por pieza del proyecto, al terminarla. El nombre empieza por un número que dice el orden en que se hizo: `01-datos-para-evaluar.md`, `02-…`.

1. El agente escribe el fichero entero: los hechos y una respuesta a cada pregunta de reflexión.
2. Le resume a la usuaria lo que ha apuntado, y ella dice si falta o sobra algo.
3. Ella lo lee y reflexiona por su cuenta. El fichero no lleva avisos de «pendiente» ni marca las respuestas como propuesta.

Las reflexiones tienen que sonar a ella.

## Plantilla

```markdown
# <Pieza>

Fecha: <AAAA-MM-DD> · Preguntas de DISCOVERY.md a las que ayuda: <números>

## Hechos

- **Qué hemos hecho:** <en llano, con un ejemplo del juego>
- **Dónde está:** <ficheros>
- **Qué otras opciones había y por qué esta:** <opciones>

## Reflexiones

- **¿Cómo se lo explicarías a alguien que no lo conoce?**
- **¿Cuál ha sido el mayor reto, y cómo se ha resuelto?**
- **¿En qué otro negocio serviría, y qué cambiaría?**
- **¿Qué harías distinto la próxima vez?**
- **<Una pregunta sobre la pieza>:** <la respuesta, en resumen>
```

## Piezas

| Paso | Pieza                                                                              | Estado                               |
| ---- | ---------------------------------------------------------------------------------- | ------------------------------------ |
| 01   | [Crear los datos para evaluar a un agente](01-datos-para-evaluar.md)               | Escrita                              |
| 02   | [Diseñar el agente antes de programarlo](02-disenar-el-agente.md)                  | Escrita                              |
| 03   | [Conectar las piezas: página, servidor y base de datos](03-conectar-las-piezas.md) | Escrita                              |
| 04   | [De los datos al agente: JSON, objetos y texto](04-de-los-datos-al-agente.md)      | Escrita                              |
| 05   | [Buscar por significado: Qdrant](05-buscar-por-significado.md)                     | Escrita                              |
| 06   | [La detective decide](06-la-detective-decide.md)                                   | Escrita                              |
| 07   | [Comparar modelos](07-comparar-modelos.md)                                         | Escrita                              |

Se añaden según se construyen.
