# ADR-001: un grafo con dos herramientas

Fecha: 2026-12-23 · Estado: aceptada (la usuaria, 2026-12-23)

## Contexto

El agente tiene que buscar datos, calcular horas, pararse a esperar a la comisaria y seguir donde estaba si el programa se corta. Falta decidir quién calcula las horas de la orden.

## Opciones consideradas

1. **El código hace siempre la cuenta** con los datos que da el modelo: nunca falla la suma y ahorra una llamada / es distinto del playbook.
2. **Una calculadora que el modelo decide usar:** igual que el playbook, y se practican las herramientas / una llamada más, y puede olvidarla o copiar mal el número.
3. **El modelo hace la cuenta:** nada que construir / fallaría sumas, y eso no divierte.

## Decisión

La 2. El grafo es de LangGraph, como el experimento 4 del playbook, con dos herramientas: el buscador y la calculadora. El agente que programa recomendó la 1.

## Consecuencias

- Positivas: se parece al playbook, y lo aprendido allí sirve aquí. La pausa y la recuperación vienen hechas.
- Riesgos: la llamada de más gasta parte de los 15 segundos. Los fallos de cuenta bajan la nota, y por eso se distinguen de los fallos de decisión.

## Cuándo reabrirla

Si el agente falla horas a menudo aunque acierte la decisión, o si por esa llamada no llega a los 15 segundos.
