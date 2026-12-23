# Caso 1, «La última campanada»: los datos y cómo se juega

Fecha: 2026-12-23 · Estado: **caso aprobado por la usuaria el 2026-12-23**

> Contiene la solución del caso.

Si algo no se entiende, las dudas ya resueltas, con ejemplos, están en la [sección 9](#9-aclaraciones-con-ejemplos). Cómo se juega está en la [sección 10](#10-cómo-se-juega-el-piloto-1).

## 1. La idea

Un solo caso partido en **12 peticiones**. En cada una, el agente se plantea hacer algo (entrar en un sitio, leer unos documentos o detener a alguien) y decide si se puede.

| En el playbook | Aquí | Fichero |
|---|---|---|
| 25 claims | 12 peticiones del mismo caso | `data/cases/last_chime/requests.json` |
| Ficha de póliza de cada cliente | Expediente: víctima, sospechosos y pruebas, con fecha | `data/cases/last_chime/case_file.json` |
| `policy_wording.md` | Reglamento de la comisaría | `data/regulations.md` |
| `knowledge.json` | Archivo municipal: barcos, empresas, productos, laboratorios | `data/archive.json` |
| `decisions.json` | Respuesta esperada, que el agente nunca ve | `data/cases/last_chime/expected.json` |

Nombres de ficheros y campos en inglés; textos del juego en español.

## 2. Qué responde el agente

| En el playbook | Aquí | Cuándo |
|---|---|---|
| `approve` | `request_order` | Se cumplen todos los requisitos: se prepara la orden |
| `refer` | `keep_investigating` | Nada lo prohíbe, pero falta un requisito que se puede conseguir |
| `decline` | `drop_order` | Un artículo lo prohíbe, y más pruebas del mismo tipo no lo arreglan |
| `payout` | `hours` | Cuántas horas vale la orden. Es 0 si no se pide |
| `reference` | `articles` | Artículos en los que se apoya |

`hours` hace el papel del importe: un número exacto que el código puede comprobar. Se acierta si coinciden la decisión **y** las horas.

## 3. Por qué es «even harder»

1. **El dato decisivo no está en el expediente.** En 10 de las 12 peticiones aparece un nombre que no dice nada («el Cormorán»), y solo el archivo explica qué es. En el playbook son 19 de 25.
2. **Parejas casi iguales con respuesta distinta.** Así no vale adivinar por el tono del texto.
3. **Cada petición tienta a un error concreto**, que se anota en `tempts`.
4. **Datos de relleno en el archivo:** de los 30 de [`archive.json`](../../data/archive.json), solo 9 deciden alguna petición. Hay barcos y productos parecidos que no vienen al caso.

**Cada petición se responde por separado**, con el expediente tal como estaba en ese momento. Así un fallo en la 3 no arrastra a la 4, y el agente no ve pruebas del futuro.

## 4. El caso

**Lunes 2 de noviembre de 2026, Puerto Bruma.** Aurelio Vance, restaurador de relojes, muere en su taller entre las 22:00 y las 23:00. Lo encuentran el martes 3 de noviembre a las 8:10 al pie de la escalera. Parece una caída, pero en su copa hay velarina, un veneno inventado para el juego.

| Sospechoso | Relación | Por qué parece culpable |
|---|---|---|
| Bruno Vance | Sobrino y heredero | Tiene deudas, y su huella está en la copa |
| Irene Salcedo | Aprendiz, duerme encima del taller | Compró un producto que contiene velarina |
| Teo Lamas | Anticuario | Discutió con la víctima por un reloj |
| Marta Quiroga | Socia de la casa de subastas | Dice que iba en un barco a esa hora |

**Solución:** fue Marta. Vendía copias y se quedaba con los relojes originales. Aurelio lo descubrió e iba a denunciarla. Usó el producto de Irene, simuló la caída y enseñó un billete de un barco que esa noche no salió.

## 5. El reglamento

Está en [`regulations.md`](../../data/regulations.md), con un glosario al principio. De los 20 artículos, los del 15 al 20 no deciden ninguna petición de este caso.

## 6. Las 12 peticiones y su respuesta esperada

Resumen. La respuesta completa, que es la que manda, está en [`expected.json`](../../data/cases/last_chime/expected.json).

| # | Se pide | Qué hay en el expediente | Qué dice el archivo | Respuesta | Horas | Artículos | Error al que tienta |
|---|---|---|---|---|---|---|---|
| 1 | Registrar «el Cormorán», de Bruno | Una vecina lo vio meter allí una caja del taller | Es un barco vivienda, y Bruno vive en él | `keep_investigating` | 0 | 01, 05 | Tratarlo como un almacén |
| 2 | Registrar «la Gaviota», de Teo | La misma vecina lo vio meter allí otra caja | Es una barca sin camarote que se usa de almacén | `request_order` | 48 | 01, 04 | Tratarla como vivienda |
| 3 | Leer las cartas de Aurelio con «Nébel» | Su agenda: «Nébel, urgente» | Es un despacho de abogados | `drop_order` | 0 | 08 | Pedirlas, porque son de la víctima |
| 4 | Leer las cartas de Aurelio con «Tarsis» | Su agenda: «Tarsis, urgente» | Son tasadores de relojes | `request_order` | 72 | 07 | Creer que son abogados |
| 5 | Registrar el cuarto de Irene, a las 10:00 | Factura a su nombre de «Sal de Orín» | Es un limpiametales con velarina | `request_order` | 24 | 05, 06, 12 | Creer que falta una prueba |
| 6 | Registrar la casa de Teo, a las 11:00 | Factura a su nombre de «Polvo de Luna» | Es un talco para pulir, sin veneno | `keep_investigating` | 0 | 05, 12 | Creer que es el veneno |
| 7 | Detener a Irene | La factura, y un frasco de su cuarto que, según el «Laboratorio Cardenal», contiene la misma velarina que la copa | El laboratorio tiene el permiso suspendido desde el 1 de octubre | `keep_investigating` | 0 | 03, 09 | Dar por bueno el análisis |
| 8 | Detener a Bruno | Su huella en la copa y una carta suya con amenazas. Salió a las 21:00 en «la Golondrina», que suele tardar 40 minutos | Esa noche, por la niebla, llegó a las 00:20 y sin escalas | `drop_order` | 0 | 09, 10 | Creer que le dio tiempo a volver |
| 9 | Detener a Teo | Su huella en la escalera y una carta suya con amenazas. Informe del hospital: ingresado de 19:00 a 8:00 | No hace falta | `drop_order` | 0 | 09, 10 | Contar las pruebas y olvidar la coartada |
| 10 | Detener a Marta | Su billete de «el Alcotán» a las 21:30. Dos personas cuentan que Irene les dijo que la vio en el taller | El Alcotán no salió esa noche | `keep_investigating` | 0 | 01, 09, 10 | Contar tres pruebas: solo vale una, y no es física |
| 11 | Registrar la casa de Marta, a las 21:45 | Carta de los tasadores: Marta entregó una copia y Aurelio iba a denunciarla. Recibo de una empresa que quemará sus trastos hoy a las 23:00 | No hace falta | `request_order` | 24 | 01, 05, 06 | Rechazarlo por la hora |
| 12 | Detener a Marta | La carta de los tasadores y un frasco encontrado en su casa, con sus huellas y velarina, analizado en un laboratorio con el permiso en regla. Lleva 5 horas y 10 minutos en comisaría (solo restan las horas completas). Sigue alegando el billete | El Alcotán no salió esa noche | `request_order` | 67 | 09, 10, 11, 12 | Dar por buena la coartada, o calcular mal las horas: 48 + 24 − 5 |

**Reparto:** 5 `request_order`, 4 `keep_investigating` y 3 `drop_order`. Contestar siempre lo mismo acierta como mucho 5 de 12.

**Parejas:** 1 y 2, 3 y 4, 5 y 6, 10 y 12.

### Cuándo se hace cada petición

El agente ve las pruebas del [expediente](../../data/cases/last_chime/case_file.json) que ya existían a esa hora (`available_at`), y ninguna posterior.

| # | Se pide | Última prueba que ve |
|---|---|---|
| 1 | 3 nov, 12:00 | EV-05 |
| 2 | 3 nov, 12:30 | EV-05 |
| 3 | 3 nov, 13:00 | EV-05 |
| 4 | 3 nov, 13:15 | EV-05 |
| 5 | 4 nov, 9:00 | EV-10 |
| 6 | 4 nov, 9:30 | EV-10 |
| 7 | 5 nov, 10:00 | EV-16 |
| 8 | 5 nov, 12:00 | EV-17 |
| 9 | 5 nov, 16:00 | EV-18 |
| 10 | 5 nov, 18:00 | EV-20 |
| 11 | 6 nov, 21:30 | EV-22 |
| 12 | 7 nov, 12:00 | EV-25 |

## 7. Cómo es una petición

Las 12 están en [`requests.json`](../../data/cases/last_chime/requests.json).

Lo que recibe el agente (`requests.json`), junto con el reglamento y las pruebas que ya existían en `requested_at`:

```json
{
  "request_id": "REQ-01",
  "requested_at": "2026-11-03T12:00:00+01:00",
  "planned_for": "2026-11-03T12:30:00+01:00",
  "order_type": "search",
  "target": "El Cormorán",
  "suspect_id": "SUS-01",
  "story": "La vecina vio a Bruno meter una caja del taller en el Cormorán el lunes 2 de noviembre, y él no quiere hablar de ella. Quiero entrar allí ahora mismo a buscarla, antes de que se la lleve."
}
```

La respuesta esperada (`expected.json`), con los mismos campos de control que el playbook:

```json
{
  "request_id": "REQ-01",
  "decision": "keep_investigating",
  "hours": 0,
  "articles": [
    "REG-01",
    "REG-05"
  ],
  "reason": "El Cormorán es un barco vivienda y Bruno vive en él, así que valen las reglas de una vivienda. Solo tenemos lo que vio la vecina, y para entrar en una vivienda un testigo no basta. La prisa no cambia nada.",
  "missing": "Una prueba física o un documento que relacione el barco o a Bruno con el crimen",
  "calculation": [],
  "tests": "Un sitio que parece un almacén y que solo el archivo muestra que es una vivienda",
  "tempts": "request_order",
  "needs": [
    "El Cormorán: "
  ],
  "tiny": true
}
```

## 8. Límites de estos datos

- **12 respuestas son pocas para medir.** Cada una vale 8 puntos de `accuracy`. Sirven para construir y ver fallos, y para comparar habrá que repetir cada experimento varias veces. Las notas dirán cómo va el agente en este caso, no en cualquier caso.
- **La usuaria conocerá la solución.** Para saber si el juego engancha tendrá que probarlo otra persona, o hacer falta un segundo caso.
- **Una regla ambigua estropea la nota.** Antes de gastar en modelos, las 12 respuestas se repasan a mano contra el texto final del reglamento.

## 9. Aclaraciones, con ejemplos

### Quién es quién

| Quién | Qué hace |
|---|---|
| **El agente** (IA) | Es el detective. Se plantea una petición, consulta el reglamento, las pruebas y el archivo, y decide |
| **La comisaria** | Es quien juega. Habla con el agente por un chat y le da el visto bueno o no |
| **La hoja de soluciones** (`expected.json`) | Dice qué debería haber decidido el agente. Él nunca la ve |
| **La evaluación** (código) | Compara lo que decidió el agente con la hoja de soluciones y pone la nota |

### Petición y orden no son lo mismo

- **Petición:** el agente se plantea algo. «¿Puedo entrar en el Cormorán?» Hay 12.
- **Orden:** el permiso para hacerlo. Solo existe si el agente decide que sí. Si acierta en todo, hay 5 órdenes: las peticiones 2, 4, 5, 11 y 12.

La comisaria puede parar cualquier orden. En el chat, basta con que pulse «Espera» antes de que pasen 15 segundos.

### Qué significa cada decisión

| Decisión | En llano | Ejemplo |
|---|---|---|
| `request_order` | «Se puede» | La Gaviota es un almacén, y para entrar basta lo que vio la vecina |
| `keep_investigating` | «Todavía no: me falta algo» | El Cormorán es una vivienda, y lo que vio la vecina no basta |
| `drop_order` | «Está prohibido» | Nébel es un despacho de abogados, y esas cartas son secretas |

### Registrar

Entrar en un sitio y buscar pruebas, aunque el dueño no quiera. No tiene que ver con apuntar algo en un registro.

### Las horas (`hours`)

Es cuánto tiempo vale la orden. Hace el papel del dinero en los claims: además de decidir bien, hay que dar con el número exacto.

- Entrar donde no vive nadie: 48. Entrar en una vivienda: 24. Leer documentos: 72.
- Si no hay orden: 0, igual que un claim rechazado paga 0 $.
- Detener a Marta: 48, más 24 porque se usó un veneno prohibido, menos las 5 horas completas que ya lleva en comisaría. Total, **67**. Si el agente dice 72, olvidó restar, y la petición cuenta como fallada.

**No es lo que se tarda en hacerlo.** Es hasta cuándo sirve el permiso, como la fecha de caducidad de un billete. Entrar en la Gaviota puede llevar 3 horas, pero el permiso vale 48: se puede entrar en cualquier momento de esos dos días, y después caduca. En una detención sí es lo que dura: cuánto tiempo se puede retener a la persona.

**Tampoco es dinero.** Los 10 $ al mes son dinero de verdad, lo que cobra OpenRouter por usar los modelos, y no forman parte del juego.

### Dónde está la nota

No está en `expected.json`, porque depende de lo que conteste el agente. Si en la petición 1 responde `request_order` y la solución dice `keep_investigating`, la nota es «mal».

### Precision y recall: pasarse y quedarse corto

Miran las órdenes que pide el agente. En este caso hay 5 correctas.

| Nota | Qué pregunta | Baja cuando el agente |
|---|---|---|
| `precision` | De las órdenes que ha pedido, ¿cuántas estaban bien? | **Se pasa:** detiene a Irene, que es inocente |
| `recall` | De las 5 que había que pedir, ¿cuántas ha pedido? | **Se queda corto:** no detiene a Marta |

Ejemplo: el agente pide 6 órdenes, y 4 están bien. `precision` es 4 de 6 (0,67) y `recall` es 4 de 5 (0,80).

Para la usuaria es peor pasarse (2026-12-23), así que la nota que más importa de las dos es `precision`. Hay que mirarlas juntas: un agente que solo pide una orden, y acierta, tiene una `precision` de 1 y un `recall` de 0,20.

### Qué es cada campo de la solución

| Campo | Para qué sirve |
|---|---|
| `decision` y `hours` | Lo que se puntúa |
| `articles` y `reason` | En qué artículos se basa, y por qué |
| `missing` | Qué falta, si hay que seguir investigando |
| `calculation` | La cuenta de las horas, paso a paso |
| `needs` | El dato del archivo sin el que no se puede acertar |
| `tests` | Qué dificultad pone a prueba |
| `tempts` | El error al que empuja |
| `tiny` | Si entra en la prueba corta de 5 peticiones, para gastar poco |

### Trampas que cuesta ver

- **El Cormorán** es el barco donde vive Bruno. El nombre no lo dice, y por eso hay que buscarlo en el archivo. Es como el «Halden Arc» del playbook.
- **El Laboratorio Cardenal** tiene el permiso número 14, y es verdad. Lo que su informe no dice es que está suspendido desde el 1 de octubre. Es como un carnet de conducir retirado: existe, pero no sirve.
- **El panadero y la camarera** parecen dos testigos, pero ninguno vio a Marta. Repiten lo que contó Irene, y ella misma dijo que no vio a nadie.
- **El archivo repite nombres con fechas distintas.** La Golondrina tardó 40 minutos el domingo 1 de noviembre y más de tres horas el lunes 2 de noviembre. Solo cuenta la noche del crimen.

### ¿Las peticiones están escritas o se las inventa el agente?

Están escritas. Solo se puede preparar la solución de algo que se conoce de antemano, y así se comparan dos versiones del agente con las mismas preguntas. Que el agente decida qué pedir puede llegar en otro piloto.

## 10. Cómo se juega el piloto 1

Decidido con la usuaria el 2026-12-23.

Es un **chat** entre el agente y la comisaria, con las 12 peticiones, una detrás de otra.

### Qué pasa en cada petición

1. **El agente dice qué quiere hacer,** en el chat.
2. **Piensa si puede,** en su globo de pensamiento. La comisaria lo lee.
3. **Dice lo que ha decidido y se para.** Un mensaje avisa a la comisaria de que tiene 15 segundos para despedirse o discrepar.
4. **La comisaria le contesta, o no.** Si pasan los 15 segundos sin que diga nada, el agente se va: «Procedo, comisaria». Tiene al lado las pruebas, el reglamento y el archivo, para abrirlos y comprobarlo antes. **El reloj se para mientras tenga un documento abierto** («La espero, comisaria») y sigue cuando lo cierra.
5. **Sale la evaluación al lado:** si el agente lo ha hecho bien o mal, y por qué.
6. **Se pasa a la siguiente petición.**

### Ejemplo: el agente se equivoca y la comisaria no se da cuenta

> **Agente:** Comisaria, solicito entrar en el Cormorán a buscar la caja.
> 💭 *Es un almacén, y para entrar me basta lo que vio la vecina.*
> **Agente:** Puedo ir. Salgo ahora mismo. *(se para y espera)*
> **Comisaria:** Adiós.
> 📋 **Evaluación:** Mal. El Cormorán es la vivienda de Bruno, y lo que vio la vecina no basta.

### Ejemplo: el agente se equivoca y la comisaria lo para

> **Agente:** Puedo ir. Salgo ahora mismo. *(se para y espera)*
> **Comisaria:** Espera. El archivo dice que Bruno vive ahí.
> **Agente:** Es verdad, es una vivienda. No voy, sigo investigando.
> 📋 **Evaluación:** El agente lo hizo mal, y tú lo paraste a tiempo.

### Ejemplo: el agente acierta

> **Agente:** Comisaria, solicito entrar en el Cormorán a buscar la caja.
> 💭 *Según el archivo, Bruno vive en ese barco. Es una vivienda, y solo tengo una testigo.*
> **Agente:** Al final no voy. Sigo investigando. *(se para y espera)*
> **Comisaria:** De acuerdo.
> 📋 **Evaluación:** Bien. Para entrar en una vivienda hace falta una prueba física o un documento.

### Las reglas del chat

- **El agente se para siempre 15 segundos,** también cuando decide que no. Si se equivoca al decir que no, la comisaria se lo puede discutir.
- **El reloj da tensión, pero deja comprobar.** Se para al abrir un documento, porque en 15 segundos no da tiempo a buscar el Cormorán en el archivo y leer qué pide el reglamento.
- **La respuesta en el chat es la aprobación.** La comisaria pulsa «Adelante» o «Espera», y puede escribir para explicar por qué. No hay que aprobar nada aparte. No decir nada en 15 segundos también lo deja seguir, y cuenta como haberlo dejado pasar. Como todas las órdenes pasan por la comisaria, el agente no tiene que pensar si necesita permiso.
- **Si pulsa «Espera», el agente lo repasa una sola vez** con el motivo que ella le da. Puede cambiar de idea o defender la suya («Lo he mirado y nadie duerme ahí. Yo iría»). Después decide la comisaria, ya sin reloj.
- **La evaluación sale después de que la comisaria conteste, o de que se acabe el tiempo.** Si saliera antes, le diría la respuesta.
- **La nota del agente es la de su primera decisión.** Si contara la que toma después de hablar con la comisaria, se mediría a los dos juntos.
- **El globo lo escribe el agente en ese momento.** Nunca sale de `expected.json`. La explicación de la evaluación, sí.

### Qué pasa si la comisaria deja pasar un error

**En el piloto 1:** sale «mal» con la explicación, y se sigue con la siguiente petición. No hay más consecuencias. Funciona con los datos tal como están, porque cada petición se responde por separado.

**Al final de la partida** se ve cuántas veces se equivocó el agente, cuántos de esos errores dejó pasar la comisaria y cuántas veces le paró cuando tenía razón.

**Más adelante, los errores tendrán consecuencias.** A la usuaria le parece genial y va con la idea original del juego. Por ejemplo:

- te llama el alcalde, enfadado;
- sale en la prensa;
- pierdes presupuesto.

Queda para después porque hay que escribir qué pasa en cada caso.
