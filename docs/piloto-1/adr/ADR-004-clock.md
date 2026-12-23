# ADR-004: el reloj lo lleva la pantalla, y el servidor lo vigila

Fecha: 2026-12-23 · Estado: aceptada (la usuaria, 2026-12-23)

## Contexto

LangGraph sabe parar al agente, pero no cuenta el tiempo. Alguien tiene que contar los 15 segundos, pararlos al abrir un documento y avisar cuando se acaban.

## Opciones consideradas

1. **La pantalla:** lo más sencillo, y si se cierra el juego la detective sigue esperando / al recargar, el reloj empieza de nuevo.
2. **El servidor:** más estricto, sigue aunque se cierre la pestaña / la pantalla tiene que avisar de cada documento que se abre, y hace falta algo que cuente sin ella.

## Decisión

La 1. El servidor guarda a qué hora se paró el agente, y rechaza «se acabó el tiempo» si no han pasado 15 segundos. Así P2 la garantiza el código del servidor.

## Consecuencias

- Positivas: un corte no hace perder una petición.
- Riesgos: se puede ganar tiempo recargando. En el piloto no importa, porque abrir un documento hace lo mismo.

## Cuándo reabrirla

Cuando jueguen otras personas y se comparen resultados (F2).
