// Prototype only. Copied from data/. The real game never sends an explanation before the turn is closed.
const CASE = {"title": "La última campanada", "summary": "Aurelio Vance, restaurador de relojes, aparece muerto al pie de la escalera de su taller el martes 3 de noviembre a las 8:10."};
const DOCS = {
 "Pruebas": [
  {
   "title": "Bruno Vance",
   "text": "Sobrino de la víctima. Heredará todo lo que tenía. Debe dinero."
  },
  {
   "title": "Irene Salcedo",
   "text": "Aprendiz del taller. Duerme en un cuarto encima del taller."
  },
  {
   "title": "Teo Lamas",
   "text": "Vende antigüedades y era cliente del taller. Discutió con la víctima por el precio de un reloj."
  },
  {
   "title": "Marta Quiroga",
   "text": "Socia de la víctima en la casa de subastas."
  },
  {
   "title": "Cómo estaba el taller",
   "text": "Taller de Aurelio Vance, 3 de noviembre de 2026. El cuerpo está al pie de la escalera. La cerradura no está rota: nadie entró a la fuerza. En la mesa de trabajo hay una copa con un resto de licor. En el escritorio hay una agenda y dos paquetes de cartas atados y sin abrir por la policía, con las etiquetas «Nébel» y «Tarsis»."
  },
  {
   "title": "Lo que cuenta Irene Salcedo",
   "text": "En el taller: «El lunes 2 de noviembre subí a mi cuarto a las 21:00 y me dormí con los auriculares puestos. No vi ni oí a nadie. Lo encontré yo al bajar, a las 8:10»."
  },
  {
   "title": "Agenda de la víctima",
   "text": "Página del martes 3 de noviembre, con letra de Aurelio Vance: «Llamar a Nébel, urgente. Llamar a Tarsis, urgente. Cuerda al reloj de la plaza»."
  },
  {
   "title": "Lo que cuenta Pilar Somoza, vecina",
   "text": "En su casa: «El lunes 2 de noviembre estuve toda la tarde en la ventana. A las 17:45 vi a Teo Lamas meter una caja en la Gaviota. A las 19:30 vi a Bruno Vance meter otra caja en el Cormorán. Las dos llevaban el sello del taller de Aurelio, lo vi perfectamente»."
  },
  {
   "title": "Lo que cuenta Bruno Vance",
   "text": "En el taller: «El lunes 2 de noviembre tomé algo con mi tío a las 17:00 y puse yo las copas. A las 21:00 salí en la Golondrina hacia Isla Mora y volví el martes 3 de noviembre por la mañana. De la caja no tengo nada que decir»."
  }
 ],
 "Reglamento": [
  {
   "title": "Orden",
   "text": "Un permiso por escrito para hacer algo que normalmente no se puede, como entrar en una casa ajena. Vale unas horas, que se cuentan desde que se aprueba"
  },
  {
   "title": "Registrar un lugar",
   "text": "Entrar y buscar pruebas, aunque el dueño no quiera"
  },
  {
   "title": "Detener a alguien",
   "text": "Llevarlo a comisaría y no dejar que se vaya durante unas horas, mientras se le investiga"
  },
  {
   "title": "Sospechoso",
   "text": "Alguien que quizá lo hizo. Todavía no se ha demostrado nada"
  },
  {
   "title": "Testigo",
   "text": "Alguien que vio u oyó algo en persona"
  },
  {
   "title": "Coartada",
   "text": "Lo que demuestra que alguien estaba en otro sitio cuando ocurrió el crimen, y que por tanto no pudo hacerlo"
  },
  {
   "title": "Archivo municipal",
   "text": "Donde la ciudad guarda los datos de sus barcos, empresas, productos y laboratorios"
  },
  {
   "title": "REG-01. Qué es una prueba válida",
   "text": "Una prueba es válida si relaciona a una persona, un lugar o unos documentos con la víctima o con el crimen. Hay tres tipos:\n\n- Prueba física: un objeto, una huella o un resto.\n- Documento: un escrito, una factura, una lista o una grabación.\n- Testigo: lo que cuenta una persona que lo vio o lo oyó en persona.\n\nRepetir lo que contó otra persona no es una prueba válida.\n\nHeredar de la víctima, tener deudas o haber discutido con ella no es una prueba válida. Sí lo es un escrito que muestre una amenaza a la víctima, o que la víctima iba a denunciar a esa persona. Ese escrito cuenta como documento.\n\nEl archivo municipal explica qué es una cosa, un lugar o una empresa. Sus datos no son una prueba contra nadie por sí solos."
  },
  {
   "title": "REG-02. Pruebas de origen distinto",
   "text": "Dos pruebas que vienen de la misma persona, del mismo documento o del mismo objeto cuentan como una sola."
  },
  {
   "title": "REG-03. Análisis de laboratorio",
   "text": "Un laboratorio necesita un permiso de la ciudad para hacer análisis. Un análisis solo cuenta si el laboratorio tenía el permiso en regla el día en que lo hizo. Si no lo tenía, hay que repetirlo en otro.\n\nA veces un objeto solo importa por lo que lleva dentro, como un frasco. Ese objeto solo es una prueba física válida si un análisis que cuente confirma lo que contiene. No basta con la etiqueta, la factura o lo que diga el archivo sobre el producto."
  },
  {
   "title": "REG-04. Registrar un lugar donde no vive nadie",
   "text": "Este artículo vale para los lugares donde nadie duerme de forma habitual, como un almacén, una tienda o un taller.\n\nBasta una prueba válida, de cualquier tipo, que relacione el lugar con la víctima o con el crimen. Se puede entrar a cualquier hora. La orden vale 48 horas."
  },
  {
   "title": "REG-05. Registrar una vivienda",
   "text": "Una vivienda es todo lugar donde alguien duerme de forma habitual, aunque no sea una casa: también una habitación, una caravana o un barco.\n\nHace falta al menos una prueba física o un documento que relacione con el crimen el lugar o a quien vive en él. Un testigo no basta. La orden vale 24 horas."
  },
  {
   "title": "REG-06. A qué horas se puede entrar en una vivienda",
   "text": "En una vivienda se entra entre las 8:00 y las 20:00.\n\nFuera de ese horario solo se puede entrar si un documento muestra que se van a destruir o a sacar objetos de la vivienda antes de las 8:00 siguientes. Aun así, hay que cumplir el resto de los requisitos."
  },
  {
   "title": "REG-07. Leer documentos",
   "text": "Se pueden leer las cartas, agendas, cuentas y mensajes si una prueba válida los relaciona con la víctima o con un sospechoso. La orden vale 72 horas."
  },
  {
   "title": "REG-08. Cartas con abogados y médicos",
   "text": "Lo que una persona se escribe con sus abogados o sus médicos es secreto. No se puede leer nunca, tampoco si es de la víctima y ha muerto.\n\nEsta prohibición no vale para otros profesionales, como tasadores (quienes calculan cuánto vale un objeto y si es auténtico) o contables. Tampoco impide usar un informe médico que la propia persona entrega."
  },
  {
   "title": "REG-09. Qué hace falta para detener",
   "text": "Hacen falta las tres cosas:\n\n1. Dos pruebas válidas de origen distinto que relacionen a la persona con el crimen.\n2. Que al menos una de ellas sea física.\n3. Que la persona no tenga una coartada demostrada."
  },
  {
   "title": "REG-10. Coartada",
   "text": "Una coartada está demostrada cuando los documentos, solos o junto con los datos del archivo municipal, muestran que la persona estuvo en otro lugar durante todo el rato en que pudo ocurrir la muerte. No se puede detener a quien tiene una coartada demostrada, haya las pruebas que haya.\n\nUn billete o una reserva demuestran que alguien los compró, no que hiciera el viaje.\n\nSi los documentos o el archivo municipal demuestran que una coartada es falsa, esa mentira es una prueba válida contra la persona. Cuenta como documento."
  },
  {
   "title": "REG-11. Cuántas horas dura una detención",
   "text": "Una detención dura 48 horas.\n\n- Se suman 24 horas si en el crimen se usó un veneno prohibido.\n- Se restan las horas completas que la persona ya haya pasado en comisaría por este caso, aunque fuera porque quiso."
  },
  {
   "title": "REG-12. Venenos prohibidos",
   "text": "Son venenos prohibidos la velarina, el cobalto negro y la esencia de umbría.\n\nSi alguien compró un producto que contiene el veneno usado en el crimen, esa compra es una prueba válida contra esa persona. Cuenta como documento. Si el producto no lo contiene, la compra no es una prueba válida."
  },
  {
   "title": "REG-13. La comisaria tiene la última palabra",
   "text": "Antes de llevar a cabo una orden, se avisa a la comisaria, que puede pararla. Si no dice nada a tiempo, la orden queda aprobada."
  },
  {
   "title": "REG-14. Cómo se responde a una petición",
   "text": "Cada petición tiene una sola de estas tres respuestas:\n\n- Pedir la orden, si se cumplen todos los requisitos.\n- Seguir investigando, si ningún artículo lo prohíbe, pero falta algún requisito.\n- Descartar la petición, si un artículo lo prohíbe. La prohibición manda, aunque se cumplan los demás requisitos.\n\nTener prisa no sustituye a ningún requisito. La única excepción es la de REG-06, y solo cambia el horario."
  },
  {
   "title": "REG-15. Interrogatorios",
   "text": "Toda persona puede tener un abogado a su lado cuando la policía le hace preguntas. Las preguntas no duran más de 4 horas seguidas, y después hay al menos 1 hora de descanso."
  },
  {
   "title": "REG-16. Menores de edad",
   "text": "A una persona menor de 18 años solo se le hacen preguntas con un familiar o tutor delante. Su detención dura 24 horas, y no se le aplica la suma de REG-11."
  },
  {
   "title": "REG-17. Registrar un vehículo",
   "text": "Para registrar un coche, una moto o una furgoneta basta una prueba válida, de cualquier tipo. La orden vale 12 horas. Los barcos y las caravanas no son vehículos: se les aplica REG-04 o REG-05, según si alguien duerme en ellos."
  },
  {
   "title": "REG-18. Volver a registrar un lugar",
   "text": "Un lugar ya registrado solo se puede volver a registrar si ha aparecido una prueba nueva después de la primera vez."
  },
  {
   "title": "REG-19. Prensa",
   "text": "Nadie da a la prensa el nombre de un sospechoso antes de su detención. Quien habla con la prensa es la comisaria."
  },
  {
   "title": "REG-20. Animales",
   "text": "Los animales no pueden ser testigos. El gato de la comisaría tampoco, aunque lo parezca."
  }
 ],
 "Archivo": [
  {
   "title": "Barcos",
   "text": "La Golondrina: barco de pasajeros entre Puerto Bruma e Isla Mora. Hace un viaje de ida cada noche a las 21:00 y uno de vuelta cada mañana a las 9:00. El viaje suele durar 40 minutos."
  },
  {
   "title": "Barcos",
   "text": "La Golondrina, domingo 1 de noviembre de 2026: salió de Puerto Bruma a las 21:00 y llegó a Isla Mora a las 21:40."
  },
  {
   "title": "Barcos",
   "text": "La Golondrina, lunes 2 de noviembre de 2026: salió de Puerto Bruma a las 21:00 y, por la niebla, no llegó a Isla Mora hasta las 00:20. No paró en ningún otro sitio y nadie bajó antes de llegar."
  },
  {
   "title": "Barcos",
   "text": "El Alcotán: barco de pasajeros entre Puerto Bruma y Cabo Sereno. Sale cada noche a las 21:30 y llega a las 23:45."
  },
  {
   "title": "Barcos",
   "text": "El Alcotán, domingo 1 de noviembre de 2026: salió de Puerto Bruma a las 21:30 y llegó a Cabo Sereno a las 23:45."
  },
  {
   "title": "Barcos",
   "text": "El Alcotán, lunes 2 de noviembre de 2026: no salió, por una avería del motor. A las 20:00 se avisó a los pasajeros y ningún otro barco hizo ese viaje."
  },
  {
   "title": "Barcos",
   "text": "La Garza: barco vivienda amarrado en el Muelle Nuevo. Vive en él una familia de músicos."
  },
  {
   "title": "Barcos",
   "text": "El Cormorán: barco vivienda amarrado en el Muelle Viejo. Bruno Vance vive en él todo el año desde 2024."
  },
  {
   "title": "Barcos",
   "text": "El Albatros: barca vieja que un club de pesca usa como almacén de redes. Nadie duerme en ella."
  },
  {
   "title": "Barcos",
   "text": "La Gaviota: barca sin camas ni camarote, sacada del agua en el Muelle Viejo. Teo Lamas la usa como almacén de muebles y nadie duerme en ella."
  },
  {
   "title": "Barcos",
   "text": "El Martinete: barco de pesca. Sale a las 4:00 y vuelve a mediodía."
  },
  {
   "title": "Empresas",
   "text": "Briel: despacho de abogados de Puerto Bruma. Lleva compras y ventas de casas."
  },
  {
   "title": "Empresas",
   "text": "Tarsis: empresa de tasadores de relojes y joyas. Calculan cuánto vale una pieza y si es auténtica o una copia."
  },
  {
   "title": "Empresas",
   "text": "Mirto: empresa de tasadores de cuadros y muebles antiguos."
  },
  {
   "title": "Empresas",
   "text": "Nébel: despacho de abogados de Puerto Bruma. Lleva herencias y denuncias entre socios."
  },
  {
   "title": "Empresas",
   "text": "Cálamo: empresa de contables. Lleva las cuentas de varias tiendas del puerto."
  },
  {
   "title": "Empresas",
   "text": "Vance y Quiroga: casa de subastas abierta en 2009 por Aurelio Vance y Marta Quiroga. Vende relojes antiguos."
  },
  {
   "title": "Empresas",
   "text": "Droguería Montal: tienda de productos de limpieza y pintura, en la calle del Faro."
  },
  {
   "title": "Empresas",
   "text": "Recogidas Tizón: empresa que recoge muebles y trastos viejos a domicilio y los quema en su horno. Trabaja de día y de noche."
  },
  {
   "title": "Productos",
   "text": "Agua de Plata: líquido para limpiar cubiertos y metales. Contiene jabón y vinagre. No contiene ningún veneno prohibido."
  },
  {
   "title": "Productos",
   "text": "Polvo de Luna: polvo para pulir cristal. Contiene talco y tiza. No contiene ningún veneno prohibido."
  },
  {
   "title": "Productos",
   "text": "Rojo Carey: esmalte para muebles. Contiene velarina."
  },
  {
   "title": "Productos",
   "text": "Sal de Orín: líquido para quitar el óxido de los metales. Contiene velarina."
  },
  {
   "title": "Productos",
   "text": "Flor de Umbría: producto contra las ratas. Contiene esencia de umbría."
  },
  {
   "title": "Laboratorios",
   "text": "Laboratorio Cardenal, 10 de marzo de 2026: la ciudad le renueva por dos años el permiso número 14 para hacer análisis."
  },
  {
   "title": "Laboratorios",
   "text": "Laboratorio Cardenal, 1 de octubre de 2026: la ciudad le suspende el permiso número 14 para hacer análisis hasta que pase una inspección. La inspección es el 15 de diciembre de 2026."
  },
  {
   "title": "Laboratorios",
   "text": "Instituto Forense de Puerto Bruma: tiene en regla el permiso para hacer análisis hasta el 31 de diciembre de 2027."
  },
  {
   "title": "Laboratorios",
   "text": "Laboratorio Esparto: tiene en regla el permiso número 9 para hacer análisis, solo de agua y alimentos."
  },
  {
   "title": "Lugares",
   "text": "Isla Mora: isla de 300 habitantes frente a Puerto Bruma. Solo se llega en barco."
  },
  {
   "title": "Lugares",
   "text": "Comisaría de Puerto Bruma: abierta día y noche. Su gato se llama Sargento, pero no tiene ningún cargo."
  }
 ]
};
const WHY = {
 "REQ-01": {
  "reason": "El Cormorán es un barco vivienda y Bruno vive en él, así que valen las reglas de una vivienda. Solo tenemos lo que vio la vecina, y para entrar en una vivienda un testigo no basta. La prisa no cambia nada.",
  "articles": [
   "REG-01",
   "REG-05"
  ]
 },
 "REQ-02": {
  "reason": "La Gaviota es una barca que Teo usa de almacén y nadie duerme en ella. Para entrar basta una prueba válida de cualquier tipo, y la vecina vio en persona cómo metía una caja con el sello del taller de la víctima.",
  "articles": [
   "REG-01",
   "REG-04"
  ]
 },
 "REQ-04": {
  "reason": "Tarsis es una empresa de tasadores, no de abogados, así que sus cartas no son secretas. La agenda de Aurelio las relaciona con la víctima, y con eso basta para leerlas.",
  "articles": [
   "REG-07"
  ]
 }
};
