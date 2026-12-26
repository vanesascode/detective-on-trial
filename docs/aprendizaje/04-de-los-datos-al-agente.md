# De los datos al agente: JSON, objetos y texto

Fecha: 2026-12-26 · Preguntas de [`DISCOVERY.md`](../piloto-1/DISCOVERY.md) a las que ayuda: 4 (qué decide el modelo y qué decide el código)

## Hechos

### Qué hemos hecho

Preparar la carpeta que recibe la detective antes de pensar: el reglamento, el resumen del caso, la petición, los sospechosos y las pruebas que ya existían. Los mismos datos pasan por tres formas:

```
JSON  ──►  objetos  ──►  texto
guardar    trabajar      que lo lea el modelo
```

**Con un ejemplo:** es como cocinar. El JSON es la despensa, los objetos son los ingredientes ya elegidos y lavados, y el texto es el plato. De los mismos ingredientes pueden salir dos platos: uno para la detective y otro para la pantalla.

### El diagrama completo

```
 data/                                    FICHEROS (JSON y Markdown)
 ┌───────────────┐ ┌────────────────┐ ┌────────────────┐
 │ requests.json │ │ case_file.json │ │ regulations.md │
 └───────┬───────┘ └───────┬────────┘ └───────┬────────┘
         │                 │                  │
═════════╪═════════════════╪══════════════════╪═══════════ case_reader.py
         ▼                 │                  │
   load_requests()         │                  │
   lee y comprueba         │                  │
         │                 │                  │
         ▼                 │                  │
   list[Request]           │                  │
         │ se elige una    │                  │
         ▼                 ▼                  ▼
   ┌──────────────────────────────────────────────┐
   │ load_situation(request)                      │
   │  1. lee el caso y lo comprueba → CaseFile    │
   │  2. quita las pruebas futuras                │
   │  3. lee el reglamento                        │
   │  4. lo junta todo                            │
   └──────────────────────┬───────────────────────┘
                          ▼
                 ┌─────────────────┐
                 │    Situation    │      OBJETOS: datos para el código
                 │  summary        │
                 │  request        │
                 │  suspects       │
                 │  evidence       │
                 │  regulations    │
                 └───┬─────────┬───┘
                     │         │
        ┌────────────┘         └─────────────┐
════════╪═══════ agent/context.py            ╎ (H9, sin construir)
        ▼                                    ╎
  build_context(situation)                   ▼
   ├─ _describe_request()                   api.py
   ├─ _describe_suspect()                   los convierte otra vez en JSON
   ├─ _describe_evidence()                   ╎
   └─ _format_moment()                       ╎
        │                                    ▼
        ▼                                 pantalla (Vue)
  TEXTO para la detective                 DATOS para la app
        │
        ├──► terminal.py: show-request lo enseña (hoy)
        └──► el modelo lo lee (H4)
```

Lo que está con línea discontinua no existe todavía.

### La misma prueba, en las tres formas

**1. JSON,** en `case_file.json`:

```json
{
  "evidence_id": "EV-03",
  "available_at": "2026-11-03T10:30:00+01:00",
  "kind": "document",
  "title": "Agenda de la víctima",
  "content": "Página del martes 3 de noviembre..."
}
```

**2. Objeto,** en Python. La fecha ya no es un texto, es una fecha:

```python
Evidence(
    evidence_id="EV-03",
    available_at=datetime(2026, 11, 3, 10, 30, ...),
    kind="document",
    title="Agenda de la víctima",
    content="Página del martes 3 de noviembre...",
)
```

**3. Texto,** para el modelo:

```
## EV-03. Agenda de la víctima
Documento · martes 3 de noviembre de 2026, 10:30
Página del martes 3 de noviembre...
```

### Por qué cada forma

| Forma | Para qué es buena | Para qué es mala |
|---|---|---|
| **JSON** | Guardar. Lo leen las personas y cualquier lenguaje, y git enseña qué cambió | Trabajar: todo son textos y números sueltos, y nadie comprueba que estén bien |
| **Objetos** | Trabajar: cada dato tiene su tipo, y el editor avisa si te equivocas de nombre | Mandarlos fuera: solo existen mientras el programa está abierto |
| **Texto** | Que lo lea el modelo, con títulos y frases | Que lo use el código: para sacar una fecha habría que buscarla entre las palabras |

El reglamento no es JSON, sino Markdown, porque ya es un texto para leer. El código no necesita separar sus artículos, así que pasa entero.

### Paso a paso

#### 1. De JSON a objetos: `load_requests` y `load_situation`

Las clases (`Request`, `Suspect`, `Evidence`) dicen **qué forma deben tener los datos**. Pydantic, la librería que las hace funcionar, compara el JSON con ellas al leerlo:

| Error en el JSON | Qué dice Pydantic |
|---|---|
| `"order_type": "serch"` | `Input should be 'search', 'read_documents' or 'detention'` |
| Una fecha sin zona horaria | `Input should have timezone info` |
| `"story": null` | `Input should be a valid string` |

**Lo que se gana:** una errata se descubre al leer el fichero, con el nombre del campo. Sin esto, saldría más tarde y en otro sitio, o no saldría: la detective decidiría con un dato malo.

Se comprueba **una vez, en la entrada**. El resto del código ya se fía. Se llama *validar en los bordes*.

**Ojo:** Pydantic no avisa si el JSON trae campos que la clase no tiene; los ignora. Aquí pasa con `suspect_id` y con la ficha de la víctima, que no usamos.

#### 2. Reunir y filtrar: `load_situation`

La línea más importante de la historia:

```python
evidence=[item for item in case_file.evidence if item.available_at <= request.requested_at]
```

Se queda solo con las pruebas que ya existían. En la petición 9, la detective pide a las 16:00 para ir a las 16:30, y a las 16:30 llega lo que cuenta el panadero. No lo ve, porque cuando decide todavía no existe.

**Aquí se nota para qué sirven los tipos.** Con dos fechas, `<=` pregunta «¿es antes?». Con dos textos, compara letra a letra: `"9:30" <= "12:00"` da falso, porque el 9 va detrás del 1.

#### 3. `Situation`: todo lo que se sabe en ese momento

Junta las cinco cosas en un solo objeto. Así, quien lo usa recibe un paquete ya filtrado y no puede olvidarse de quitar las pruebas futuras.

#### 4. De objetos a texto: `build_context`

Es la única función que decide **cómo se lo contamos** al modelo. Hace tres cosas:

- **Ordena:** primero el reglamento, que nunca cambia, y al final las pruebas.
- **Traduce:** `"search"` pasa a ser «Entrar en un sitio».
- **Completa las fechas** con el día de la semana, como en el resto del juego: «martes 3 de noviembre».

Las cuatro funciones que empiezan por `_` son ayudantes: cada una escribe un trozo. El guion bajo avisa de que solo se usan dentro de ese fichero.

### Cómo está arquitectado

**Cada fichero tiene un solo trabajo:**

| Fichero | Decide | No sabe |
|---|---|---|
| `case_reader.py` | **Qué** se puede saber en cada momento | Que existe un modelo de IA |
| `agent/context.py` | **Cómo** se le cuenta al modelo | De qué ficheros salen los datos |
| `terminal.py` | Qué petición enseñar | Nada de lo anterior: solo llama a los otros |

**Las flechas van en una sola dirección:** `terminal` → `agent/context` → `case_reader`. El lector no conoce a nadie, así que cambiar el texto del modelo no puede romper los datos.

**El camino se divide en `Situation`, y no antes.** La pantalla y la detective tienen que ver las mismas pruebas (regla R13 de [`SPEC.md`](../piloto-1/SPEC.md)). Como las dos partirán del mismo objeto, el filtro está escrito una sola vez. Si cada una leyera el JSON por su cuenta, habría dos filtros, y algún día dejarían de coincidir.

**¿Por qué la app no usa el texto?** La pantalla necesita las partes por separado: una lista con los títulos, el contenido al pulsar y un buscador. De un texto seguido no se pueden sacar bien.

**¿Y por qué no darle los objetos al modelo?** Porque un modelo solo recibe texto. Se le podría mandar el JSON tal cual, que también es texto, pero lleva llaves, comillas y códigos en inglés como `"search"`, que no ayudan a decidir.

### Lo que se decidió, y qué otras opciones había

| Decisión | Se descartó | Por qué |
|---|---|---|
| Objetos con Pydantic | Diccionarios de Python, tal como salen del JSON | Un diccionario no comprueba nada, y una errata como `item["avalable_at"]` solo se ve al ejecutarlo |
| Dos funciones: reunir y escribir | Una que lo haga todo | La pantalla necesitará los datos sin el texto |
| Texto con títulos | Mandar el JSON al modelo | Se lee mejor, y se elige qué se cuenta. No hemos medido si con JSON acertaría menos |
| Añadir el resumen del caso | Que dedujera quién es la víctima | Un fallo por eso sería nuestro, y no suyo |
| `case_reader.py` | `cases.py` | El plural hacía pensar que había varios casos |

### Límites

- Ningún modelo ha leído todavía este texto. Se verá en H4 si lo entiende bien.
- La rama de la pantalla está pensada, pero no construida.
- En H4, este texto se partirá en dos mensajes: el reglamento, con las instrucciones, y lo que cambia en cada petición.

## Reflexiones

### ¿Cómo se lo explicarías a alguien que no lo conoce?

Un juez recibe un expediente, y no todo el archivo del juzgado. Alguien antes ha buscado los papeles, ha comprobado que están bien, ha quitado lo que no toca y lo ha ordenado para que se lea. Eso hace este código para la detective.

### ¿Cuál ha sido el mayor reto, y cómo se ha resuelto?

Que la detective no sepa nada que no deba saber. No basta con pedírselo al modelo en las instrucciones: se quita antes, con código. Lo que no está en el texto no lo puede usar.

### ¿En qué otro negocio serviría, y qué cambiaría?

En una aseguradora, para que un agente revise un parte. Los datos saldrían de una base de datos en lugar de ficheros JSON, y se filtraría también por permisos: qué puede ver cada uno. Los tres pasos serían los mismos.

### ¿Qué harías distinto la próxima vez?

Leer antes el texto final como si fuera la detective, sin saber nada del caso. Así se habría visto desde el principio que faltaba decir quién es la víctima.

### ¿Cómo le das los datos a un agente?

**En resumen:** En tres pasos. Los datos están guardados en JSON. Al leerlos, los convierto en objetos con tipos usando Pydantic, que comprueba que estén bien. Con ellos hago lo delicado, que es quitar lo que el agente no debe saber: en mi juego, las pruebas que todavía no existían. Y solo al final los escribo como texto para el modelo. Lo separo porque la pantalla usará los mismos objetos, así que la persona y el agente ven lo mismo, y el filtro está escrito una sola vez.

**Otras preguntas sobre esta pieza:**

| Pregunta | Frase |
|---|---|
| ¿Por qué no pasas el JSON directamente? | «Podría, pero entonces nadie comprueba los datos ni quita lo que el agente no debe ver. Además, elijo cómo se lo cuento» |
| ¿Para qué sirve Pydantic? | «Para describir qué forma deben tener los datos y que se compruebe al leerlos. Si algo está mal, falla ahí y dice qué campo es» |
| ¿Por qué no le dices al modelo que ignore las pruebas futuras? | «Porque podría no hacer caso. Lo que tiene que cumplirse siempre lo hace el código» |
| ¿Cómo compruebas qué recibe el modelo? | «Con un comando que enseña el texto exacto, y con pruebas automáticas que lo revisan» |
