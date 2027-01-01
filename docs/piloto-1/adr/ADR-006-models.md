# ADR-006: tres modelos candidatos

Fecha: 2026-12-23 · Estado: aceptada (la usuaria, 2026-12-23). Para jugar, `openai/gpt-6-luna` sin razonar (`none`) (la usuaria, 2026-12-30)

## Contexto

El brief pide comparar al menos dos modelos. Los límites son 10 $ al mes y 15 segundos por respuesta. El peor error es pasarse.

Precios de OpenRouter consultados el 2026-12-23, por millón de fichas (*tokens*).

## Opciones consideradas

1. **Tres baratos, de tres empresas:** cuestan lo mismo, así que se compara solo cómo aciertan y cuánto tardan / no dice si pagar más compensa.
2. **Uno barato, uno medio y uno caro** (`gpt-6-luna`, `gpt-6.1-terra` y `claude-sonnet-5.6`): dice si pagar más compensa / unos 1,42 $ por vuelta.
3. **Los dos del playbook:** lo mínimo.

## Decisión

La 1, los tres con razonamiento `low`, que todos admiten.

Lo previsto antes de medir:

| Modelo | Lee / escribe | Coste de 12 peticiones | Se pasa | Se queda corto | Tiempo |
|---|---|---|---|---|---|
| `openai/gpt-6-luna` | 0,10 dólares / 0,50 dólares | 0,05 dólares `[Propuesta]` | Sin medir | Sin medir | Sin medir |
| `meta/muse-ember` | 0,10 dólares / 0,50 dólares | 0,05 dólares `[Propuesta]` | Sin medir | Sin medir | Sin medir |
| `anthropic/claude-haiku-5.5` | 0,10 dólares / 0,50 dólares | 0,05 dólares `[Propuesta]` | Sin medir | Sin medir | Sin medir |

El coste es una estimación: 4 llamadas por petición, con 7.000 fichas de lectura cada una, y 2.000 de escritura por petición. Tres vueltas con los tres serían unos 0,41 $.

Cambiado el 2026-12-30 (la usuaria): el esfuerzo de razonar va junto a cada modelo en la lista `MODELS` de `model_client.py`: una línea, una evaluación. El mínimo que admite cada uno, según OpenRouter ese día:

| Modelo | Mínimo |
|---|---|
| `openai/gpt-6-luna` | `none` |
| `meta/muse-ember` | `minimal`: no se puede apagar |
| `anthropic/claude-haiku-5.5` | `none` |

### Lo medido, y el elegido

Las 12 peticiones, tres veces cada uno, el 2026-12-30:

| | Luna `none` | Luna `low` | Ember `minimal` | Haiku `none` |
|---|---|---|---|---|
| `precision` | 13 de 13 | 13 de 13 | 15 de 15 | 9 de 9 |
| `accuracy` | 33 de 36 | 34 de 35 | 36 de 36 | 28 de 36 |
| `recall` | 13 de 15 | 13 de 14 | 15 de 15 | 9 de 15 |
| Falla en | 8 y 11 | 12 | Ninguna | 4, 5, 8, 11 y 12 |
| Sin respuesta | 0 | 1 | 0 | 0 |
| En 15 segundos o menos | 36 de 36 | 35 de 36 | 36 de 36 | 35 de 36 |
| Tiempo (mediana) | 5,1 s | 6,6 s | 4,8 s | 9,3 s |
| Coste de las 36, en dólares | 0,040 | 0,042 | 0,039 | 0,108 |

**Se juega con Luna `none`** (la usuaria), y es el que se usa si no se dice otro. Falla más o menos una vez por partida, contesta deprisa y es barato.

- **Ember no**, aunque es el que más acierta y el más barato: no habría nada que pillar. En una aplicación de empresa sería el elegido.
- **Luna `low` no:** falla una vez cada tres partidas y tarda algo más.
- **Haiku no:** falla de sobra, pero cuesta casi el triple y tarda casi el doble.

La regla está en `SPEC.md`, sección 5. La anterior, el que más acertara, habría dado Luna `low`.

## Consecuencias

- Positivas: comparación justa y muy lejos del límite de gasto.
- Luna `none` falla sobre todo en la petición 11, así que el fallo es previsible mientras no haya peticiones nuevas.
- Riesgos: pueden acertar todos lo mismo, y con 12 peticiones una diferencia pequeña puede ser suerte. Por eso se repite tres veces. El agente que programa es un modelo de Anthropic, igual que uno de los candidatos: deciden las notas.

## Cuándo reabrirla

Cuando haya peticiones más difíciles: entonces puede servir un modelo mejor. Y cada pocos meses, para probar los modelos nuevos.

Si ninguno contesta a tiempo, si todos aciertan o fallan siempre, o si sale un modelo que interese probar: añadirlo es una línea.
