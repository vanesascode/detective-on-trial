# Constitución: Detective on Trial

Fecha: 2026-12-23 · Responsable: la usuaria · Estado: aprobada por la usuaria el 2026-12-23

## Propósito

Que la usuaria entienda y sepa explicar cómo se construye y se evalúa un agente de IA, con un juego que es idea suya y la divierte.

## Principios no negociables

| # | Principio | Origen | Cómo se comprueba | Quién lo vigila |
|---|---|---|---|---|
| P1 | El agente nunca ve la solución, ni pruebas posteriores al momento en que decide | [Verificado] ([`DISCOVERY.md`](../piloto-1/DISCOVERY.md), sección 4; [`CASO-Y-JUEGO.md`](../caso-01/CASO-Y-JUEGO.md), sección 3) | Una prueba automática revisa todo lo que recibe el agente en cada petición | Agente que programa |
| P2 | El agente avisa antes de actuar, y la comisaria siempre puede pararlo. Lo garantiza el código, no el modelo | [Verificado] ([`SPEC.md`](../piloto-1/SPEC.md), sección 4); que lo garantice el código, [Verificado] (la usuaria, 2026-12-23) | Una prueba automática: ninguna orden se lleva a cabo sin aviso y espera | Agente que programa |
| P3 | Una orden no se lleva a cabo dos veces, aunque el programa se corte | [Verificado] ([`BRAINSTORMING.md`](BRAINSTORMING.md), «Reglas») | Una prueba automática que corta el programa a mitad | Agente que programa |
| P4 | La nota del agente es la de su primera decisión, sin ayuda de la comisaria, y la pone el código | [Verificado] (`SPEC.md`, sección 4) | Se guarda la primera decisión, y la nota se calcula con ella | Agente que programa |
| P5 | Al mejorar el agente se cambia una sola cosa cada vez, y se mide antes y después | [Verificado] (la usuaria, 2026-12-23), tomado del playbook | Cada versión nueva dice qué cambia y con cuál se compara | Usuaria |
| P6 | Nada que cueste dinero se lanza sin que la usuaria lo pida | [Verificado] (sus normas generales) | Se dice cuánto puede costar y se le da el comando | Usuaria |
| P7 | Cualquiera entiende los textos del juego sin saber del oficio | [Verificado] (`DISCOVERY.md`, sección 4) | La usuaria los lee: si una palabra la hace parar, se cambia | Usuaria |
| P8 | La usuaria entiende cada trozo de código antes de pasar al siguiente | [Verificado] ([`DECISIONES.md`](DECISIONES.md)) | Lo explica con sus palabras al terminar cada tramo, y cada pieza terminada tiene su fichero en [`docs/aprendizaje/`](../aprendizaje/README.md) | Usuaria |
| P9 | Todo es inventado: personas, empresas, venenos y leyes. Sin escenas explícitas | [Verificado] (`BRAINSTORMING.md`, «El reglamento y el código penal» y «Las imágenes»); que incluya empresas y venenos, [Verificado] (la usuaria, 2026-12-23) | Se revisa cada caso nuevo antes de usarlo | Usuaria |

## Límites de coste, privacidad y seguridad

| Límite | Valor | Origen |
|---|---|---|
| Gasto en modelos, sumando juego y evaluaciones | 10 $ al mes como máximo | [Verificado] (`DISCOVERY.md`, sección 4) |
| Datos personales | Ninguno mientras solo juegue la usuaria. Antes de invitar a nadie se decide qué se guarda | [Verificado] (`DISCOVERY.md`, sección 9) |
| Claves | Solo en `.env`, que no se abre ni se sube | [Verificado] (sus normas generales) |

## Restricciones heredadas

- Se define y se construye con las skills de la usuaria, en el orden de [`AGENT-PROCESS-GUIDE.md`](https://github.com/vanesascode/ai-engineering-skills/blob/main/AGENT-PROCESS-GUIDE.md).
- Conversación y documentos en español; código, ficheros y campos en inglés.

## Cómo se cambia

Un principio solo cambia si la usuaria lo aprueba, y se anota en el registro de replanificación de [`ROADMAP.md`](ROADMAP.md). Al terminar cada piloto se comprueba cada uno con pruebas.
