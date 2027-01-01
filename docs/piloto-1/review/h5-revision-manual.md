# Revisión manual: H5, «Comparar modelos»

Fecha: 2026-12-30 · Revisa: la usuaria · Estado: en curso. Bien las pruebas 1 a 4 (2026-12-30); la 5, el jueves 31 de diciembre

## 1️⃣ Cómo arrancar

1. 💻 Abre una terminal en la raíz del repositorio y entra en la carpeta del servidor: `cd server`
2. 🗂️ No hay que preparar datos: se usan las evaluaciones que ya están en LangSmith.

> Las pruebas 1 y 4 necesitan el `.env` relleno y **gastan**: menos de una décima de céntimo la 1, y alrededor de un céntimo la 4. Las demás son gratis.
> No contestes `s` para dejar que termine una evaluación de una sola vuelta: en la tabla sustituiría a la de tres.

## 2️⃣ Ya lo comprueban las pruebas automáticas (no lo repitas)

- **A9** Si acierta la decisión pero calcula mal las horas, sale mal y dice que falló en las horas.
- **A12** Con los 10 dólares del mes gastados, no llama a ningún modelo y lo explica.
- **A13** Una evaluación que no cabe en lo que queda del mes no empieza.
- **A15** Con 12 respuestas perfectas, `accuracy`, `precision` y `recall` valen 1.
- **P1** La detective nunca recibe la solución.
- 👀 **Lo que las pruebas no ven y verás tú:** si los textos se entienden, si los colores ayudan, si las columnas quedan rectas en tu terminal y si todo funciona con OpenRouter y LangSmith de verdad.

## 3️⃣ Camino normal

### 🟢 Prueba 1: te dice cuánto puede costar antes de lanzar nada · 💰

1. Escribe `uv run evaluate-model openai/gpt-6-luna none --times 3`
2. Lee la pantalla como si no conocieras el proyecto.
3. Contesta `n`.

➜ 👀 Debes ver:

- Lo normal, unos 0,06 dólares, y como mucho, unos 0,26, con las cifras en rosa.
- En gris, la frase que empieza por «(Es barato.», que lo compara con Haiku (unos 0,11 dólares), y la que empieza por «(Referencia:».
- Que Luna corta el texto en unas 2969 fichas. Es la primera vez que esta prueba se hace con un modelo de verdad: si sale otro número, apúntalo.
- Después del `n`: «No se ha lanzado nada.» y lo gastado, una cifra muy pequeña que no es cero.

☑ ✅ bien   ☐ ❌ mal

### 🟢 Prueba 2: los modelos, uno al lado del otro

1. Escribe `uv run compare-models`
2. Busca la columna de `gpt-6-luna` con `none`.
3. Lee «Cómo se elige», al final.

➜ 👀 Debes ver:

- Cuatro columnas rectas: Luna `none`, Luna `low`, Ember y Haiku.
- En Luna `none`: `accuracy` 0,92 (33 de 36), `precision` 1,00 y 36 peticiones.
- En Luna `low`, «Sin respuesta: 1», y en REQ-04 una marca ➖. Debajo de la primera tabla, el aviso de que el coste no cuenta esa petición.
- Que con «Cómo se elige» puedes explicar por qué no se eligió Haiku.

☑ ✅ bien   ☐ ❌ mal

## 4️⃣ Si algo falla

### 🔴 Prueba 3: pides un modelo con un esfuerzo que no está en la lista

1. Escribe `uv run evaluate-model openai/gpt-6-luna minimal`

➜ 👀 Debes ver: «no está en la lista MODELS de model_client.py. Elige una:» y las cuatro opciones. No pregunta nada ni gasta.

☑ ✅ bien   ☐ ❌ mal

### 🔴 Prueba 4: cortas una evaluación a medias · 💰

1. Escribe `uv run evaluate-model openai/gpt-6-luna none --times 3`
2. Contesta `s`.
3. Espera unos 30 segundos y pulsa Ctrl+C.
4. Escribe `uv run compare-models`

➜ 👀 Debes ver:

- Al cortar: «Evaluación cortada. Sus notas no valen: faltan peticiones.» y lo gastado, alrededor de un céntimo o menos.
- En la tabla, Luna `none` sigue igual que en la prueba 2: 33 de 36 y 36 peticiones.

☑ ✅ bien   ☐ ❌ mal

### 🔴 Prueba 5: las evaluaciones siguen saliendo al día siguiente

1. El jueves 31 de diciembre, después de las 16:30, escribe `uv run compare-models`

➜ 👀 Debes ver: las mismas cuatro columnas que en la prueba 2. Antes del arreglo habría dicho que no hay evaluaciones, porque LangSmith solo miraba las últimas 24 horas.

☐ ✅ bien   ☐ ❌ mal →

## 5️⃣ Lo que no se pudo comprobar

- **La llamada de prueba y el corte con Ctrl+C, con servicios de verdad:** gastan, así que los lanzas tú en las pruebas 1 y 4.
- **Una evaluación entera después de los últimos arreglos:** las cuatro que hay son de antes. Los cambios están probados con servicios inventados, y repetir una de tres vueltas costaría unos 0,04 dólares.
- **Que una corrección en una petición llegue al LangSmith de verdad:** hoy no hay ninguna que corregir, y probarlo cambiaría los datos.
- **Qué cobra OpenRouter por una llamada cortada a los 15 segundos:** no lo dice.
