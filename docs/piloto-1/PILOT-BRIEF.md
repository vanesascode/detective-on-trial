# Pilot Brief: piloto 1 de Detective on Trial

Fecha: 2026-12-23 · Responsable: la usuaria · Decide: la usuaria · Estado: aprobado
Basado en: [`DISCOVERY.md`](DISCOVERY.md)

**Resumen:** se prueba si construir, jugar y evaluar un agente con un caso propio hace que la usuaria entienda y sepa explicar cómo funciona. Se decide con [las 8 preguntas](DISCOVERY.md#las-8-preguntas) de `DISCOVERY.md`.

## 1. Hipótesis

Si la usuaria construye el juego por tramos, lo juega y evalúa al agente con distintos modelos, las preguntas que sabe explicar del todo pasarán de 0 a **8 de 8** al terminar el piloto.

Esta hipótesis sería falsa si: al terminar, el juego funciona pero ella sigue sin saber explicar cómo.

## 2. Alcance del piloto

Entra todo lo de `DISCOVERY.md`, sección 5. No hay más recortes.

Un flujo: la usuaria juega el caso 1 entero, con sus 12 peticiones.

## 3. Duración, escala y exposición

Sin fechas: la disponibilidad de la usuaria cambia cada semana `[Verificado]`. En su lugar, se miden las horas reales en [`HORAS.md`](../proyecto/HORAS.md).

| Fase | Empieza cuando | Termina cuando | Quién | Exposición |
|---|---|---|---|---|
| Diseño y construcción (no es piloto) | Se aprueba este brief | El caso se juega entero sin fallos | Usuaria y agente que programa | Ninguna |
| **Piloto:** jugar, evaluar modelos y explicar | Termina la construcción | Ha jugado el caso, ha comparado al menos dos modelos y ha contestado las 8 preguntas | Usuaria | Solo ella, en su ordenador, con datos inventados |
| Decisión | Termina el piloto | — | Usuaria | — |

**Para que no se alargue sin fin** `[Verificado]`: al llegar a 45 horas medidas se para un momento a mirar cómo va y si compensa seguir igual. No es un límite. La cifra sale de las horas previstas para construir `ready-room`.

## 4. Modo de operación y guardrails

- **Modo:** el agente del juego propone, y la comisaria puede pararlo. Si no contesta a tiempo, sigue. Es aceptable porque nada es real: las órdenes solo existen dentro del juego.
- **Límites no negociables:** los de [`CONSTITUTION.md`](../proyecto/CONSTITUTION.md), sobre todo P1 (el agente nunca ve la solución) y P6 (nada de pago sin que ella lo pida).
- **Se para el piloto si** `[Verificado]`: se llega a 10 $ en un mes, o se descubre que el agente podía ver la solución. En el segundo caso, las notas sacadas hasta entonces no valen y se repiten. Lo decide la usuaria.
- **Feedback rápido** `[Verificado]`: lo que falle o aburra al jugar se dice en el chat, y el agente que programa lo apunta en el registro del piloto.

## 5. Prerrequisitos y presupuesto

| Prerrequisito | Responsable | Estado |
|---|---|---|
| Línea base de las 8 preguntas | Usuaria | 0 de 8, sin medir: el 2026-12-23 decidió no contestarlas y darlas por no sabidas |
| Datos del caso 1 | — | Listo |
| Las 12 respuestas correctas, leídas por la usuaria y sin dudas | Usuaria | Hecho el 2026-12-23. Al repasarlas se cambió la petición 9 |
| Claves de OpenRouter y LangSmith | Usuaria | Las tiene para el playbook `[Doc]`; falta ponerlas aquí |

**Techo de coste:** 10 $ al mes `[Verificado]` · **Coste por partida:** no se sabe. Se mide con la prueba corta de 5 peticiones.

## 6. Éxito

| | Métrica | Hoy (línea base) | Umbral de aprobado | Cómo se mide | Quién lo confirma |
|---|---|---|---|---|---|
| **Principal (decide el Go)** | Preguntas que sabe explicar del todo | 0 de 8, a ojo | **8 de 8, del todo** `[Verificado]` (la usuaria, 2026-12-23) | El agente se las hace de una en una y contrasta cada respuesta con el código `[Verificado]` | Usuaria |

**Se observan, pero no deciden** `[Verificado]`: si se ha divertido, cuántos errores del agente se le escaparon, cuánto acierta cada modelo, cuánto cuesta y cuántas horas ha llevado.

**Conjunto de evaluación cerrado:** las 12 peticiones y sus soluciones. No se tocan después de la primera evaluación; si hay que corregir algo, se repiten todas.

**Aciertos del agente:** no hay mínimo, porque no miden el éxito del piloto `[Verificado]`. Se anotan por separado las veces que se pasa y las que se queda corto. Tiempo máximo por respuesta: 15 segundos `[Verificado]`.

## 7. Riesgos y supuestos del piloto

| Riesgo o supuesto | Impacto | Responsable | Qué bloquea |
|---|---|---|---|
| El agente acierta las 12 | No hay nada que pillar | Agente que programa | Se mira antes de construir la pantalla |
| Un modelo que razona mucho tarda más de 15 segundos | No sirve para jugar, solo para evaluar | Agente que programa | Qué modelo se usa en el juego |
| El código lo escribe la IA, y ella lo lee por encima | El juego funciona, pero no aprende | Usuaria | La métrica principal |

## 8. Decisión y salidas

Decide: la usuaria, al terminar el piloto.

| Resultado | Condición | Qué ocurre `[Verificado]` |
|---|---|---|
| **Go** | Llega al umbral, y el caso se juega entero sin fallos | F2: lo juegan las personas de confianza |
| **Revisar** | Se juega, pero no llega al umbral | Se repasan juntos los trozos que no sabe explicar, y se repiten esas preguntas |
| **Parar** | No le compensa seguir, aunque funcione | Se apunta qué se aprendió, y lo hecho se queda en el repositorio |

## 9. Registro de decisión

| Fecha | Puerta (1 brief / 2 piloto) | Decide | Resultado | Condiciones y datos |
|---|---|---|---|---|
| 2026-12-23 | 1 | Usuaria | Aprobado | Con las propuestas incluidas. Antes de construir: leer las otras 11 respuestas correctas y contestar las 8 preguntas por primera vez |

## 10. Preguntas abiertas

Ninguna.
