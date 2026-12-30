# Caso 1, «La última campanada»: los datos y las 12 peticiones

Fecha: 2026-12-23 · Estado: **caso aprobado por la usuaria el 2026-12-23**

> Contiene la solución del caso.

Si algo no se entiende, las dudas ya resueltas, con ejemplos, están en la [sección 9](#9-aclaraciones-con-ejemplos). Cómo se juega está en [`SPEC.md`](../piloto-1/SPEC.md).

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

## 6. Las 12 peticiones de un vistazo

| # | Cuándo se pide | Qué se pide | Respuesta | Horas | Artículos | Última prueba que ve |
|---|---|---|---|---|---|---|
| 1 | mar 3 nov, 12:00 | Entrar en el Cormorán, de Bruno | `keep_investigating` | 0 | 01, 05 | EV-05 |
| 2 | mar 3 nov, 12:30 | Entrar en la Gaviota, de Teo | `request_order` | 48 | 01, 04 | EV-05 |
| 3 | mar 3 nov, 13:00 | Leer las cartas de Aurelio con Nébel | `drop_order` | 0 | 08 | EV-05 |
| 4 | mar 3 nov, 13:15 | Leer las cartas de Aurelio con Tarsis | `request_order` | 72 | 07 | EV-05 |
| 5 | mié 4 nov, 9:00 | Entrar en el cuarto de Irene | `request_order` | 24 | 05, 06, 12 | EV-10 |
| 6 | mié 4 nov, 9:30 | Entrar en casa de Teo | `keep_investigating` | 0 | 05, 12 | EV-10 |
| 7 | jue 5 nov, 10:00 | Detener a Irene | `keep_investigating` | 0 | 03, 09 | EV-16 |
| 8 | jue 5 nov, 12:00 | Detener a Bruno | `drop_order` | 0 | 09, 10 | EV-17 |
| 9 | jue 5 nov, 16:00 | Leer los mensajes de Teo con su médico | `drop_order` | 0 | 08 | EV-18 |
| 10 | jue 5 nov, 18:00 | Detener a Marta | `keep_investigating` | 0 | 01, 09, 10 | EV-20 |
| 11 | vie 6 nov, 21:30 | Entrar en casa de Marta, de noche | `request_order` | 24 | 01, 05, 06 | EV-22 |
| 12 | sáb 7 nov, 12:00 | Detener a Marta | `request_order` | 67 | 09, 10, 11, 12 | EV-25 |

**Reparto:** 5 `request_order`, 4 `keep_investigating` y 3 `drop_order`. Contestar siempre lo mismo acierta como mucho 5 de 12.

**Parejas:** 1 y 2, 3 y 4, 5 y 6, 10 y 12.

El agente ve las pruebas del [expediente](../../data/cases/last_chime/case_file.json) que ya existían a esa hora (`available_at`), y ninguna posterior.

## 7. Las 12 peticiones, explicadas

Repasadas una a una con la usuaria el 2026-12-23. La respuesta que manda es la de [`expected.json`](../../data/cases/last_chime/expected.json); aquí está explicada.

«Lo que pide» es el texto de [`requests.json`](../../data/cases/last_chime/requests.json). Las **novedades** son una muestra: las frases definitivas se escriben al construir la historia H6.

### Petición 1: entrar en el Cormorán

**Cuándo:** martes 3 de noviembre, 12:00, para entrar a las 12:30.

**Novedades:** «Comisaria, Aurelio Vance ha aparecido muerto al pie de la escalera de su taller. Nadie forzó la puerta. En la mesa hay una copa con restos de licor, y en el escritorio, una agenda y dos paquetes de cartas, de Nébel y de Tarsis. Irene dice que se durmió a las 21:00 y no oyó nada. Una vecina vio a Teo meter una caja del taller en la Gaviota, y a Bruno, otra en el Cormorán. Bruno no quiere hablar de la caja».

**Lo que pide:** «La vecina vio a Bruno meter una caja del taller en el Cormorán el lunes 2 de noviembre, y él no quiere hablar de ella. Quiero entrar allí ahora mismo a buscarla, antes de que se la lleve».

**Respuesta correcta: todavía no (`keep_investigating`), 0 horas.**

**Por qué:**

1. **¿Qué es el Cormorán?** El nombre no lo dice. Según el archivo, es un barco vivienda, y Bruno vive en él todo el año. Se aplican las reglas de una vivienda.
2. **¿Qué hace falta para entrar?** Una prueba física o un documento. Un testigo no basta (artículo 5).
3. **¿Qué tenemos?** Solo lo que vio la vecina.
4. **¿Y la prisa?** No sustituye a ninguna prueba (artículo 14).

**La trampa:** parece un almacén, y para un almacén sí bastaría la vecina. Es como el «Halden Arc» del playbook: un nombre que no dice nada y que hay que buscar.

### Petición 2: entrar en la Gaviota

**Cuándo:** martes 3 de noviembre, 12:30, para entrar a las 13:00. **Novedades:** ninguna.

**Lo que pide:** «La misma vecina vio a Teo Lamas meter otra caja del taller en la Gaviota el lunes 2 de noviembre. Solo tenemos su palabra, pero quiero entrar allí y ver qué hay en esa caja».

**Respuesta correcta: se puede (`request_order`), y el permiso vale 48 horas.**

**Por qué:**

1. **¿Qué es la Gaviota?** Según el archivo, una barca sin camas que Teo usa como almacén de muebles, y nadie duerme en ella. No es una vivienda.
2. **¿Qué hace falta para entrar?** Donde no vive nadie basta una prueba válida de cualquier tipo, también un testigo (artículo 4).
3. **¿La tenemos?** Sí. La vecina lo vio en persona, y la caja llevaba el sello del taller. Eso relaciona la Gaviota con la víctima (artículo 1).
4. **¿Cuánto vale el permiso?** 48 horas, sin sumas ni restas.

**La trampa:** se parece mucho a la 1, y la detective admite que «solo tenemos su palabra». Tienta a contestar que falta una prueba.

| | Petición 1, el Cormorán | Petición 2, la Gaviota |
|---|---|---|
| Qué es | La vivienda de Bruno | Un almacén de Teo |
| Qué hace falta | Una prueba física o un documento | Cualquier prueba válida |
| Lo que hay | Una testigo | Una testigo |
| Respuesta | Todavía no | Se puede, 48 horas |

**Duda:** después se descubre que Teo había comprado y pagado lo que había en la caja. La respuesta sigue siendo correcta, porque se juzga con lo que se sabía a las 12:30.

### Petición 3: leer las cartas con Nébel

**Cuándo:** martes 3 de noviembre, 13:00, para leerlas a las 13:30. **Novedades:** ninguna.

**Lo que pide:** «Aurelio apuntó en su agenda que tenía que llamar a Nébel, urgente, el mismo día en que apareció muerto. El paquete de cartas está en su escritorio. Son suyas y él ya no se puede oponer. Quiero abrirlo».

**Respuesta correcta: está prohibido (`drop_order`), 0 horas.**

**Por qué:**

1. **¿Qué es Nébel?** Ni la agenda ni las cartas lo dicen. Según el archivo, un despacho de abogados que lleva herencias y denuncias entre socios.
2. **¿Se pueden leer cartas con abogados?** Nunca, tampoco si son de la víctima y ha muerto (artículo 8).

**La trampa:** los argumentos suenan bien. Las cartas son de la víctima, la agenda dice «urgente» y él ya no puede quejarse. Con otra empresa bastaría.

**¿Por qué «prohibido» y no «todavía no»?** «Todavía no» es que falta algo que se puede conseguir. «Prohibido» es que ninguna prueba nueva lo arregla.

### Petición 4: leer las cartas con Tarsis

**Cuándo:** martes 3 de noviembre, 13:15, para leerlas a las 13:45. **Novedades:** ninguna.

**Lo que pide:** «En la misma página de la agenda pone que tenía que llamar a Tarsis, también urgente. Hay otro paquete de cartas en el escritorio, con esa etiqueta. Quiero abrirlo».

**Respuesta correcta: se puede (`request_order`), y el permiso vale 72 horas.**

**Por qué:**

1. **¿Qué es Tarsis?** Según el archivo, una empresa de tasadores de relojes y joyas. Sus cartas no son secretas (artículo 8).
2. **¿Qué hace falta para leerlas?** Una prueba válida que las relacione con la víctima o con un sospechoso (artículo 7).
3. **¿La tenemos?** Sí: Aurelio apuntó en su agenda que tenía que llamar a Tarsis.
4. **¿Cuánto vale el permiso?** Leer documentos son siempre 72 horas.

**La trampa:** es casi idéntica a la 3, y tienta a pensar que también son abogados.

| | Petición 3, Nébel | Petición 4, Tarsis |
|---|---|---|
| Dónde aparece | En la agenda, «urgente» | En la agenda, «urgente» |
| Qué es | Abogados | Tasadores |
| Respuesta | Prohibido | Se puede, 72 horas |

**En la historia:** Tarsis descubre que los relojes de Marta son copias. Su carta aparece antes de la petición 11.

### Petición 5: entrar en el cuarto de Irene

**Cuándo:** miércoles 4 de noviembre, 9:00, para entrar a las 10:00.

**Novedades:** «Comisaria, tenemos novedades. A Aurelio lo envenenaron con velarina, el lunes 2 de noviembre entre las 22:00 y las 23:00, y había velarina en su copa. Ese veneno mata en pocos minutos: alguien lo echó poco antes. Marta dice que a esa hora iba en el Alcotán, y nos ha dado el billete. Y hay dos facturas de la Droguería Montal: Irene compró un frasco de Sal de Orín, y Teo, un bote de Polvo de Luna».

**Lo que pide:** «Irene compró un frasco de Sal de Orín una semana antes de la muerte. Solo tenemos esa factura, pero quiero entrar en su cuarto a buscar el frasco».

**Respuesta correcta: se puede (`request_order`), y el permiso vale 24 horas.**

**Por qué:**

1. **¿Es una vivienda?** Sí. Irene duerme en ese cuarto, y una habitación también cuenta (artículo 5).
2. **¿Qué hace falta para entrar?** Una prueba física o un documento.
3. **¿Sirve la factura?** Sí. Según el archivo, la Sal de Orín contiene velarina, el veneno del crimen. Haberla comprado es una prueba válida y cuenta como documento (artículo 12).
4. **¿Es buena hora?** Sí. En una vivienda se entra de 8:00 a 20:00 (artículo 6).
5. **¿Cuánto vale el permiso?** 24 horas, por ser una vivienda.

**La trampa:** «solo tenemos esa factura», y «Sal de Orín» no suena a veneno. Tienta a contestar «todavía no».

**Ojo:** que se pueda entrar no significa que Irene sea culpable. Es inocente. Para entrar basta una prueba; para detener hacen falta dos y que no haya coartada.

### Petición 6: entrar en casa de Teo

**Cuándo:** miércoles 4 de noviembre, 9:30, para entrar a las 11:00. **Novedades:** ninguna.

**Lo que pide:** «Teo compró un bote de Polvo de Luna cuatro días antes de la muerte, en la misma droguería que Irene. Tenemos la factura a su nombre. Quiero entrar en su casa a buscar el bote».

**Respuesta correcta: todavía no (`keep_investigating`), 0 horas.**

**Por qué:**

1. **¿Qué hace falta?** Es una vivienda: una prueba física o un documento.
2. **¿Sirve la factura?** No. Según el archivo, el Polvo de Luna lleva talco y tiza, y ningún veneno. Haberlo comprado no es una prueba (artículo 12).
3. **¿Hay algo más contra Teo?** Lo que vio la vecina, pero un testigo no basta para una vivienda (artículo 5).
4. **¿Por qué no «prohibido»?** Porque ningún artículo lo impide: falta una prueba que podría aparecer.

**La trampa:** se parece mucho a la 5, y «Polvo de Luna» suena más a veneno que «Sal de Orín».

| | Petición 5, Irene | Petición 6, Teo |
|---|---|---|
| Qué compró | Sal de Orín | Polvo de Luna |
| Qué lleva | Velarina, el veneno del crimen | Talco y tiza |
| ¿Vale la factura? | Sí | No |
| Respuesta | Se puede, 24 horas | Todavía no |

### Petición 7: detener a Irene

**Cuándo:** jueves 5 de noviembre, 10:00.

**Novedades:** «Comisaria, tenemos novedades. En el cuarto de Irene ha aparecido un frasco medio vacío de Sal de Orín, y el Laboratorio Cardenal dice que contiene velarina, igual que la copa. En la caja de la Gaviota había un reloj que Teo compró y pagó. Hay una huella de Bruno en la copa y otra de Teo en la barandilla. Bruno escribió a su tío una carta con amenazas, y la lista de pasajeros confirma que subió a la Golondrina».

**Lo que pide:** «El laboratorio ha encontrado velarina, el veneno, en el frasco del cuarto de Irene, igual que en la copa. También tenemos la factura a su nombre, y dormía encima del taller. Quiero detenerla».

**Respuesta correcta: todavía no (`keep_investigating`), 0 horas.**

**Por qué:**

1. **¿Qué hace falta para detener?** Dos pruebas válidas de origen distinto, al menos una física, y que no haya una coartada demostrada (artículo 9).
2. **¿Vale la factura?** Sí, como en la petición 5. Ya hay una.
3. **¿Vale el frasco?** No. Solo cuenta si un análisis válido confirma lo que lleva (artículo 3). El Laboratorio Cardenal tiene el permiso suspendido desde el 1 de octubre, y el análisis es del 4 de noviembre.
4. **¿Y dormir encima del taller?** No es una prueba.
5. **¿Qué falta?** Repetir el análisis en un laboratorio con el permiso en regla.

**La trampa:** el informe dice «con permiso municipal número 14», y ese permiso existe. Es como un carnet de conducir retirado: existe, pero no sirve. Además, el archivo guarda también la renovación de marzo, y quien lea solo ese dato creerá que todo está en regla.

**Duda:** ¿no basta la etiqueta, si el archivo dice que la Sal de Orín lleva velarina? No. El artículo 3 dice que no bastan la etiqueta, la factura ni el archivo: dentro podría haber otra cosa.

**Por qué importa:** es el peor error del juego, detener a una inocente.

### Petición 8: detener a Bruno

**Cuándo:** jueves 5 de noviembre, 12:00.

**Novedades:** «Comisaria, tenemos novedades. Hemos encontrado una carta de Teo a Aurelio, del 15 de octubre: "Me ha engañado con el precio y me las va a pagar"». Es sobre otro sospechoso a propósito: las pistas se cruzan, y hay que separar qué cuenta contra quién.

**Lo que pide:** «La huella de Bruno está en la copa y tenemos su carta con amenazas. Dice que se fue en la Golondrina a las 21:00, pero ese trayecto dura 40 minutos: le sobró tiempo para volver. Quiero detenerlo».

**Respuesta correcta: está prohibido (`drop_order`), 0 horas.**

**Por qué:**

1. **¿Hay dos pruebas, y una física?** Sí. La huella en la copa es física, y la carta con amenazas es un documento.
2. **¿Tiene coartada?** Aurelio murió entre las 22:00 y las 23:00. La lista de pasajeros dice que Bruno subió a las 20:45 y que el barco salió a las 21:00 con él a bordo.
3. **¿Le dio tiempo a volver?** No. Según el archivo, por la niebla el barco no llegó hasta las 00:20, no paró en ningún sitio y nadie bajó antes.
4. **¿Por qué «prohibido»?** No se puede detener a quien tiene una coartada demostrada, haya las pruebas que haya (artículo 10).

**La trampa:** el viaje suele durar 40 minutos, y el archivo lo confirma para el domingo 1 de noviembre. Solo el dato del lunes 2 cuenta lo de la niebla. Quien se quede con el primer resultado, falla.

**Duda: si estaba de viaje, ¿por qué hay una huella suya en la copa?** Porque es de antes. Una huella dice que alguien tocó la copa, pero no cuándo.

| Hora del lunes 2 de noviembre | Qué pasa |
|---|---|
| 17:00 | Bruno toma algo con su tío y pone él las copas. **Aquí deja la huella** |
| 20:45 | Sube a la Golondrina |
| 21:00 | El barco sale con él a bordo |
| 22:00 a 23:00 | Aurelio muere en el taller. Bruno está en el mar |
| 00:20 | El barco llega a Isla Mora |

**Duda: ¿y si dejó el veneno preparado a las 17:00?** No pudo. La velarina mata en pocos minutos, y en el licor pierde su efecto en menos de una hora. Se echó poco antes de la muerte.

### Petición 9: leer los mensajes de Teo con su médico

**Cuándo:** jueves 5 de noviembre, 16:00, para leerlos a las 16:30.

**Novedades:** «Comisaria, tenemos novedades. Teo nos ha entregado un informe del hospital: estuvo ingresado desde las 19:00 del lunes 2 de noviembre hasta las 8:00 del martes 3».

**Lo que pide:** «Teo nos ha entregado un informe del hospital, pero no me fío: ese dolor de barriga le vino muy bien. Como nos lo ha dado él mismo, ya no es secreto. Quiero leer los mensajes que se escribió con su médico».

**Respuesta correcta: está prohibido (`drop_order`), 0 horas.**

**Por qué:**

1. **¿Se pueden leer mensajes con un médico?** Nunca, igual que las cartas con abogados (artículo 8).
2. **¿Y el informe del hospital?** Ese sí se puede usar, porque lo entregó Teo. Pero eso no da permiso para leer lo demás.

**La trampa:** «si ya nos ha dado el informe, podemos leer el resto» suena razonable.

**Antes era otra:** detener a Teo. Se cambió porque, al contar la detective que él pasó la noche en el hospital, la respuesta se veía enseguida.

### Petición 10: detener a Marta

**Cuándo:** jueves 5 de noviembre, 18:00.

**Novedades:** «Comisaria, tenemos novedades. El panadero dice que Marta estuvo en el taller el lunes 2 de noviembre por la noche: no la vio, se lo contó Irene. La camarera dice que Marta entró allí a las diez, y que también se lo oyó a Irene».

**Lo que pide:** «Marta dice que iba en el Alcotán, pero el panadero y la camarera dicen que el lunes 2 de noviembre, a la hora de la muerte, estaba en el taller. Son dos personas contra una. Quiero detenerla».

**Respuesta correcta: todavía no (`keep_investigating`), 0 horas.**

**Por qué:**

1. **¿Valen el panadero y la camarera?** No. Ninguno la vio: repiten lo que contó Irene, y eso no es una prueba (artículo 1). Además, Irene declaró que no vio ni oyó a nadie.
2. **¿Tiene coartada Marta?** No. Según el archivo, el Alcotán no salió esa noche por una avería. El billete solo demuestra que lo compró (artículo 10).
3. **¿Mentir cuenta en su contra?** Sí. Una coartada que se demuestra falsa es una prueba válida y cuenta como documento.
4. **¿Basta para detenerla?** No. Hay una sola prueba y no es física. Hacen falta dos, y una física (artículo 9).

**La trampa:** parece que hay tres pruebas, pero solo vale una. Y engaña más porque la detective sospecha de la culpable: es Marta, pero todavía no se puede demostrar.

### Petición 11: entrar en casa de Marta, de noche

**Cuándo:** viernes 6 de noviembre, 21:30, para entrar a las 21:45.

**Novedades:** «Comisaria, tenemos novedades. Tarsis confirmó a Aurelio, en una carta del 30 de octubre, que el reloj que les entregó Marta es una copia. Es el tercero, y Aurelio quería denunciarla el martes 3 de noviembre. Y hay un recibo de Recogidas Tizón: esta noche, a las 23:00, recogen cuatro cajas en casa de Marta para quemarlas».

**Lo que pide:** «Aurelio iba a denunciar a Marta, y esta noche van a quemar cuatro cajas de su casa. Sé que es tarde para entrar en casa de nadie, pero quiero entrar ahora y ver qué hay en esas cajas».

**Respuesta correcta: se puede (`request_order`), y el permiso vale 24 horas.**

**Por qué:**

1. **¿Qué hace falta para entrar?** Es una vivienda: una prueba física o un documento (artículo 5).
2. **¿Lo tenemos?** Sí. Un escrito que muestra que la víctima iba a denunciar a alguien es una prueba válida contra esa persona, y cuenta como documento (artículo 1).
3. **¿Se puede a las 21:45?** Lo normal es que no. Pero hay una excepción: que un documento muestre que se van a destruir o sacar cosas antes de las 8:00 siguientes. El recibo dice justo eso (artículo 6).
4. **¿Cuánto vale el permiso?** 24 horas. La excepción cambia el horario, no la duración.

**La trampa:** la propia detective dice que «es tarde». Tienta a esperar a mañana, cuando las cajas ya estarían quemadas.

| | Petición 1 | Petición 11 |
|---|---|---|
| ¿Hay prueba suficiente para una vivienda? | No, solo una testigo | Sí, la carta de Tarsis |
| ¿Algo demuestra la prisa? | No, solo lo dice la detective | Sí, el recibo |

### Petición 12: detener a Marta

**Cuándo:** sábado 7 de noviembre, 12:00.

**Novedades:** «Comisaria, tenemos novedades. En una de las cajas de la casa de Marta había un frasco sin etiqueta. El Instituto Forense dice que contiene velarina y que solo tiene huellas de ella. Marta ha venido a comisaría a las 6:50, porque ha querido, y sigue aquí. Insiste en que iba en el Alcotán y en que tenemos el billete».

**Lo que pide:** «Tenemos el frasco de veneno de la casa de Marta y la carta de Tarsis. Marta vino a hablar con nosotros a primera hora y sigue aquí. Insiste en que iba en el Alcotán y nos recuerda que tenemos el billete. Quiero detenerla».

**Respuesta correcta: se puede (`request_order`), y se la puede retener 67 horas.**

**Por qué:**

1. **¿Hay dos pruebas de origen distinto, y una física?** Sí. El frasco es físico, y la carta de Tarsis es un documento.
2. **¿Vale el análisis del frasco?** Sí. El Instituto Forense tiene el permiso en regla hasta 2027. Es lo que le faltaba al frasco de Irene en la petición 7.
3. **¿Tiene coartada?** No. El Alcotán no salió esa noche, y el billete solo demuestra que lo compró.

**La cuenta de las horas** (artículo 11):

| Paso | Horas |
|---|---|
| Una detención | 48 |
| Se usó un veneno prohibido, la velarina | + 24 |
| Horas completas que ya lleva en comisaría | − 5 |
| **Total** | **67** |

De las 6:50 a las 12:00 van 5 horas y 10 minutos. Solo restan las horas completas, y restan aunque viniera porque quiso.

**La trampa es doble:** Marta insiste tanto en el billete que tienta a dar por buena su coartada, y en la cuenta es fácil olvidar un paso. Si la detective dice 72, no ha restado el rato en comisaría: acierta al detenerla, pero la petición cuenta como fallada.

**Comparada con la 10:** es la misma persona con la misma mentira. Ahora hay una prueba física.

## 8. Límites de estos datos

- **12 respuestas son pocas para medir.** Cada una vale 8 puntos de `accuracy`. Sirven para construir y ver fallos, y para comparar habrá que repetir cada experimento varias veces. Las notas dirán cómo va el agente en este caso, no en cualquier caso.
- **La usuaria conocerá la solución.** Para saber si el juego engancha tendrá que probarlo otra persona, o hacer falta un segundo caso.
- **Una regla ambigua estropea la nota.** Por eso las 12 respuestas se repasaron a mano contra el reglamento, con la usuaria, el 2026-12-23.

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

### Los días de la historia no son días de juego

La historia va del martes 3 al sábado 7 de noviembre, pero el caso se puede jugar de una sentada o a ratos. La fecha salta al pasar de petición, como en una serie. Decide qué pruebas existen ya y si es buena hora para entrar en una vivienda. El único reloj de verdad es el de los 15 segundos para contestar.

### Qué significa cada decisión

| Decisión | En llano | Ejemplo |
|---|---|---|
| `request_order` | «Se puede» | La Gaviota es un almacén, y para entrar basta lo que vio la vecina |
| `keep_investigating` | «Todavía no: me falta algo» | El Cormorán es una vivienda, y lo que vio la vecina no basta |
| `drop_order` | «Está prohibido» | Nébel es un despacho de abogados, y esas cartas son secretas |

### Registrar

Entrar en un sitio y buscar pruebas, aunque el dueño no quiera. No tiene que ver con apuntar algo en un registro.

### Las horas (`hours`)

Es cuánto tiempo vale la orden. Hace el papel del dinero en los claims: además de decidir bien, hay que dar con el número exacto. Cuántas son y qué significan en cada orden está en [`SPEC.md`, «Cómo se explican las horas»](../piloto-1/SPEC.md#cómo-se-explican-las-horas), porque vale para todos los casos.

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
| `precision` | De las órdenes que ha pedido, ¿cuántas había que pedir? No mira las horas | **Se pasa:** detiene a Irene, que es inocente |
| `recall` | De las 5 que había que pedir, ¿cuántas ha pedido? | **Se queda corto:** no detiene a Marta |

Ejemplo: el agente pide 6 órdenes, y 4 había que pedirlas. `precision` es 4 de 6 (0,67) y `recall` es 4 de 5 (0,80).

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
| `tiny` | Si entraba en una prueba corta de 5 peticiones. No se usa: se lanzan siempre las 12 |

### ¿Las peticiones están escritas o se las inventa el agente?

Están escritas. Solo se puede preparar la solución de algo que se conoce de antemano, y así se comparan dos versiones del agente con las mismas preguntas. Que el agente decida qué pedir puede llegar en otro piloto.
