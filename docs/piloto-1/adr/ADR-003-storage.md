# ADR-003: Postgres en Supabase

Fecha: 2026-12-23 · Estado: aceptada (la usuaria, 2026-12-23)

## Contexto

Hay que guardar los puntos de guardado del agente y lo que pasa en cada partida, y nada puede hacerse dos veces (P3).

## Opciones consideradas

1. **Postgres en Supabase:** ya lo conoce por el playbook, y vale cuando jueguen otros / necesita internet, y el plan gratuito se pausa tras una semana sin uso.
2. **SQLite:** un fichero, sin configurar nada / habría que cambiarlo cuando jueguen otros desde su casa.
3. **Postgres con Docker:** sin pausas ni internet / instalar Docker y arrancarlo cada vez.

## Decisión

La 1, con un esquema propio (`detective_on_trial`) y tablas propias unidas por claves foráneas, como aconseja el playbook. En la evaluación, los puntos de guardado se quedan en memoria `[Propuesta]`: allí nadie espera, y así la velocidad medida es la del modelo.

## Consecuencias

- Positivas: la base de datos impide una segunda orden en un turno, o una orden de un turno que no existe.
- Riesgos: cada paso guardado viaja por la red. Si Supabase está pausado, no se puede jugar hasta reactivarlo.

## Cuándo reabrirla

Si guardar cada paso hace que no se llegue a los 15 segundos, o si las pausas molestan de verdad.
