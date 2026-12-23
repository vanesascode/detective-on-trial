# ADR-006: tres modelos candidatos

Fecha: 2026-12-23 · Estado: aceptada (la usuaria, 2026-12-23). Cuál se usa para jugar: pendiente de medir

## Contexto

El brief pide comparar al menos dos modelos. Los límites son 10 $ al mes y 15 segundos por respuesta. El peor error es pasarse.

Precios de OpenRouter consultados el 2026-12-23, por millón de fichas (*tokens*).

## Opciones consideradas

1. **Tres baratos, de tres empresas:** cuestan lo mismo, así que se compara solo cómo aciertan y cuánto tardan / no dice si pagar más compensa.
2. **Uno barato, uno medio y uno caro** (`gpt-6-luna`, `gpt-6.1-terra` y `claude-sonnet-5.6`): dice si pagar más compensa / unos 1,42 $ por vuelta.
3. **Los dos del playbook:** lo mínimo.

## Decisión

La 1, los tres con razonamiento `low`, que todos admiten.

| Modelo | Lee / escribe | Coste de 12 peticiones | Se pasa | Se queda corto | Tiempo |
|---|---|---|---|---|---|
| `openai/gpt-6-luna` | 0,10 $ / 0,50 $ | 0,05 $ `[Propuesta]` | Sin medir | Sin medir | Sin medir |
| `meta/muse-ember` | 0,10 $ / 0,50 $ | 0,05 $ `[Propuesta]` | Sin medir | Sin medir | Sin medir |
| `anthropic/claude-haiku-5.5` | 0,10 $ / 0,50 $ | 0,05 $ `[Propuesta]` | Sin medir | Sin medir | Sin medir |

El coste es una estimación: 4 llamadas por petición, con 7.000 fichas de lectura cada una, y 2.000 de escritura por petición. Tres vueltas con los tres serían unos 0,41 $.

El modelo para jugar se elige con la regla de `SPEC.md`, sección 5.

## Consecuencias

- Positivas: comparación justa y muy lejos del límite de gasto.
- Riesgos: pueden acertar todos lo mismo, y con 12 peticiones una diferencia pequeña puede ser suerte. Por eso se repite tres veces. El agente que programa es un modelo de Anthropic, igual que uno de los candidatos: deciden las notas.

## Cuándo reabrirla

Si ninguno contesta a tiempo, si todos aciertan o fallan siempre, o si sale un modelo que interese probar: añadirlo es una línea.
