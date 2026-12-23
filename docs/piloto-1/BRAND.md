# BRAND: Detective on Trial

Fecha: 2026-12-23 · Responsable: la usuaria · Estado: aprobado (la usuaria, 2026-12-23)
Origen: las dos fotos que aportó la usuaria y sus respuestas del 2026-12-23
Fuente de verdad visual: [`prototype/style.css`](prototype/style.css)
Guía de estilo: [`prototype/style-guide.html`](prototype/style-guide.html)

**Lo que respondió la usuaria:** es una comisaría, y no depende del caso 1. Modo oscuro, minimalista, con la estética de su foto, que se ve 2 segundos al cargar. La detective se ve sobre el chat. Trata de usted, dice «Comisaria» y es formal. Ventana ancha. Lo demás lo propuso el agente que programa, y ella lo aprobó.

## 1. Identidad y tono

- **Personalidad:** sobria, segura de sí misma, con un punto de humor seco en la evaluación.
- **Idioma y tratamiento:** español, de usted. Palabras corrientes (P7).
- **La detective:** frases cortas, dos como mucho por mensaje. Empieza por «Comisaria» cuando pide algo. No dice que es una IA ni lo segura que está en porcentajes.
- **Errores:** qué ha pasado, si se ha perdido algo y qué hacer. «El modelo no ha contestado. No se ha perdido nada: al reintentar, sigue donde estaba.»
- **Vacíos:** «No sale nada con esa palabra. Pruebe con otra.»

| Momento | Frase |
|---|---|
| Documento abierto | «La espero, comisaria.» |
| Se acaba el tiempo y va | «Procedo, comisaria.» |
| Se acaba el tiempo y no va | «Lo dejo así, comisaria.» |
| Tarda más de 15 segundos | «Necesito un momento más, comisaria.» |

Lo que dice la comisaria en el chat al dar la última palabra:

| Botón | Si coincide con la detective | Si le lleva la contraria |
|---|---|---|
| «Que vaya» | «Perfecto, adelante.» | «Aun así, adelante.» |
| «Que no vaya» | «Perfecto, déjalo.» | «Aun así, déjalo.» |

«La espero» y «Procedo» sustituyen a «Vale, le espero» y «Bueno, me voy», que eran menos formales.

## 2. Sistema visual

El contraste es el menor que tiene sobre los tres fondos. El mínimo recomendado para leer bien es 4,5.

| Color | Valor | Uso | Contraste |
|---|---|---|---|
| `night` | `#0e0f0c` | Fondo | |
| `panel` | `#171712` | Parte derecha | |
| `raised` | `#24221b` | Mensajes y documento abierto | |
| `line` | `#3d362c` | Bordes | |
| `paper` | `#e6dfd0` | Texto | 12,0 |
| `smoke` | `#a39c8d` | Texto secundario y globo | 5,8 |
| `lamp` | `#e5b567` | Botón principal y reloj en marcha | 8,4 |
| `rain` | `#93a9b1` | Mensajes de la comisaria y reloj parado | 6,5 |
| `right` | `#9db47e` | «BIEN» | 7,0 |
| `wrong` | `#df7a62` | «MAL» | 5,4 |

- **Letras:** Segoe UI a 16 px para leer, y 14 px para lo secundario. Courier New en negrita, solo en títulos y sellos. Las dos vienen con Windows: en otro sistema sale una parecida.
- **Espacio:** múltiplos de 4 px, con 32 px a los lados. **Esquinas:** 4 px. **Sombras:** ninguna.

## 3. Interfaz y movimiento

- El amarillo señala lo que hay que atender ahora. No se usa para decorar.
- **Animación:** la línea de carga, el reloj y un fundido de 0,4 segundos. Se quitan si el ordenador pide menos movimiento.
- **Iconos:** ninguno.
- **Fotos:** [`comisaria-noir-cover.jpeg`](../comisaria-noir-cover.jpeg) en la carga, y [`agent-chatting.jpeg`](../agent-chatting.jpeg) sobre el chat, recortada del sombrero a la libreta y fundida por abajo. El recorte lo hace la página.

## 4. Tamaños

- **Anchos:** 1024 (mínimo), 1366 y 1920 px. Por debajo de 900 px, los documentos pasan debajo del chat.
- **Dos mitades iguales** que se adaptan. La foto ocupa como mucho un 34 % del alto, y la conversación se desplaza por dentro.
- **Teclado:** todo se alcanza con el tabulador, y Escape cierra el documento.

## 5. Qué no hacer

- Nada del caso 1 en el aspecto: ni barcos, ni relojes, ni puerto.
- Lo que está bien o mal, nunca solo con color: siempre con la palabra, y diciendo de quién se habla («AGENTE: MAL», «COMISARIA: BIEN»).
- Ni degradados de adorno, ni brillos, ni emojis.
- Nada que delate la solución antes de tiempo.
