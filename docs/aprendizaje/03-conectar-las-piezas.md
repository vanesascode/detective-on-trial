# Conectar las piezas: página, servidor y base de datos

Fecha: 2026-12-25 · Preguntas de [`DISCOVERY.md`](../piloto-1/DISCOVERY.md) a las que ayuda: ninguna por sí sola. Prepara la 3 (los cortes)

## Hechos

### Qué hemos hecho

La versión más pequeña del juego que pasa por todas sus piezas: una página que dice si hay conexión con la base de datos. Se llama **esqueleto que anda** (*walking skeleton*). Sirve para descubrir pronto si las piezas encajan, cuando arreglarlo es barato.

### El recorrido

```
Navegador ──/api/health──► Vite (5180) ──reenvía──► servidor (8010) ──► Supabase
 App.vue                   el proxy                 api.py               Postgres
 gameApi.ts                                         database.py
```

| Pieza | Fichero | Qué hace |
|---|---|---|
| Pantalla | `web/src/App.vue` | Pregunta al abrirse y escribe el resultado |
| Puerta al servidor | `web/src/gameApi.ts` | El único que habla con el servidor |
| Servidor | `server/src/detective_on_trial/api.py` | Contesta si hay conexión, o qué mirar |
| Base de datos | `database.py` | Abre la conexión, y la cierra al terminar |
| Claves | `settings.py` | Lee `.env`. Si falta una, dice cuál y el servidor no arranca |
| Comprobaciones | `.github/workflows/check.yml` | GitHub lo revisa todo en cada PR |

### Falta una clave, o falla la base de datos

| Qué pasa | Qué hace el servidor | Por qué |
|---|---|---|
| Falta una clave en `.env` | No arranca, y dice cuál | Sin ella no puede funcionar |
| La base de datos no contesta | Arranca, y avisa en cada petición | Puede ser temporal: al volver, funciona sin reiniciar |

### Los códigos de error

| Código | Quién lo dice | En el juego |
|---|---|---|
| 500 | El servidor: «he tenido un error» | Un fallo en el código de Python |
| 502 | Un intermediario: «el de detrás no me ha dado una respuesta válida» | Vite funciona y el servidor está parado |
| 503 | El servidor: «ahora mismo no puedo atenderte» | No llega a la base de datos |

### Atrapar solo los errores que se saben explicar

En `api.py`, `except` significa «si ocurre un error de este tipo, haz esto en vez de romperte». Se atrapan dos:

```python
except (psycopg.Error, UnicodeError) as error:
```

| Error | Quién lo da | Cuándo |
|---|---|---|
| `psycopg.Error` | La librería de la base de datos | Contraseña mal, Supabase en pausa, sin internet |
| `UnicodeError` | El propio Python, antes de intentar conectarse | El nombre del servidor está mal escrito, por ejemplo con dos puntos seguidos |

Al principio solo estaba el primero. Con esa errata salía un 500, y la página decía «El servidor no contesta», que no era verdad. Ahora sale un 503 y dice que se mire `DATABASE_URL`.

**Por qué no atraparlos todos** con `except Exception`: escondería los fallos del código. La página diría «mire si Supabase está en pausa», y se buscaría donde no es.

### Origen, CORS y proxy

- **Origen:** la dirección de la que sale la página. Son el protocolo, el dominio y el puerto. Si cambia uno, es otro origen.
- **Política del mismo origen:** el portero del navegador. No deja que una página lea lo que contesta otro origen. Así, una web maliciosa no puede leer los datos de tu banco, aunque tengas la sesión abierta en el navegador.
- **CORS:** el permiso que da el servidor para saltarse esa regla. No añade seguridad, la relaja. Olvidarlo es seguro; lo peligroso es dárselo a todo el mundo. No protege el servidor de quien lo llama sin navegador.
- **Por qué el portero está en el navegador:** ahí se guardan las **cookies**, que son como la pulsera que dice «esta persona ya se ha identificado». Una web maliciosa abierta en otra pestaña podría aprovecharlas para pedir tus datos al banco. Desde otro ordenador no tendría tu pulsera.
- **Lo que no cubre:** el portero impide leer la respuesta, pero algunas peticiones llegan igual. Intentar así que el banco haga algo, como una transferencia, se llama **CSRF**, y se evita con otras protecciones.
- **Proxy:** un intermediario que reenvía. Aquí es Vite: la página pregunta a su propio origen, y él lo pasa al servidor. Por eso no hace falta CORS.

### Qué llega a producción

`npm run build` convierte la página en ficheros fijos: HTML, CSS y JavaScript. Vite y su proxy no llegan; el servidor de Python, sí. Si el mismo servidor entregara también la página, habría un solo origen, y tampoco haría falta CORS.

### Seguridad: cómo se puede escapar una contraseña

La contraseña de la base de datos vive en `.env`, que no se sube a GitHub. Pero guardarla bien no basta: también puede salir por otros sitios. Los dos primeros los encontró un agente revisor cuando todo «funcionaba».

| Por dónde se escapa | Cómo ocurre | Cómo se ha cerrado |
|---|---|---|
| **Los errores de las pruebas** | Al fallar una prueba, pytest enseña los datos que recibió, y uno era la dirección con la contraseña. Basta con copiar ese error en un chat | `addopts = "--tb=short"` en `pyproject.toml`: vale siempre, sin acordarse de nada |
| **El viaje por la red** | Por defecto, el programa intenta cifrar la conexión, pero si no puede, sigue sin cifrar y no avisa. En un wifi manipulado, alguien podría hacerse pasar por Supabase y recibirla | `?sslmode=require` al final de `DATABASE_URL`: o va cifrada, o no se conecta |
| **Los mensajes del servidor** | El error completo de la base de datos puede llevar parte de la dirección | `api.py` apunta solo el tipo de error, y una prueba lo vigila |

- **La idea común:** lo seguro tiene que ser lo que pasa por defecto. Si depende de acordarse de una opción, algún día se olvida.
- **Si una contraseña se escapa,** no basta con borrar el mensaje: hay que cambiarla.

### El cifrado con la base de datos, paso a paso

**Qué es SSL:** una forma de cifrar lo que viaja entre dos programas. Quien mire por el camino solo ve letras sin sentido. Es el candado de `https://`. Hoy se usa su versión moderna, **TLS**, pero el nombre antiguo se ha quedado, y por eso el ajuste se llama `sslmode`.

**Dónde ocurre:** no está escrito en el proyecto. Al llamar a `connect(...)` en `database.py`, lo hace por dentro `libpq`, la pieza oficial de Postgres que usa `psycopg`. Lee `sslmode` del final de `DATABASE_URL`.

```
Servidor de Python                          Al otro lado (Supabase)
        │ ── «¿Podemos cifrar?» ──────────────► │
        │ ◄───────────── «Sí» ───────────────── │
        │ ══ se ponen de acuerdo para cifrar ══ │
        │ ══ usuario y contraseña, cifrados ══► │
```

| `sslmode` | Si contestan «sí» | Si contestan «no» |
|---|---|---|
| `prefer`, el de fábrica | Cifra y se conecta | Se conecta **sin cifrar** y no avisa |
| `require`, el del proyecto | Cifra y se conecta | **No se conecta**, y la contraseña no sale |
| `verify-full` | Cifra, y además comprueba con un certificado que es Supabase | No se conecta |

**Quién puede contestar «no»:** un Postgres sin cifrado configurado, como el temporal de GitHub, o alguien que se ha puesto en medio, por ejemplo en un wifi manipulado, para que la contraseña salga sin cifrar.

**Con un ejemplo:** es como mandar la contraseña por carta. Si no quedan sobres, `prefer` la manda como postal, a la vista de todos. `require` no la manda.

**Lo que `require` no cubre:** si el impostor contesta «sí», cifra y le manda la contraseña, porque no comprueba quién es. Para eso está `verify-full`.

**Fallar cerrado** (*fail closed*): ante la duda, no seguir. Es lo que hace `require`, y también el servidor cuando falta una clave.

### Pruebas que no dependen de la anterior

Si se cortaban a mitad, dejaban una tabla en la base de datos, y la siguiente vez fallaba una prueba aunque el código estuviera bien. No es un problema de seguridad, sino de confianza: si las pruebas fallan sin motivo, se les deja de hacer caso, también cuando avisan de algo de verdad. Ahora se limpia antes de empezar y al terminar.

### Lo que se decidió, y qué otras opciones había

| Decisión | Se descartó | Por qué |
|---|---|---|
| Arrancar cada programa en su terminal | Un script que arranca los dos | No existiría en producción, y es un fichero más que estudiar |
| Sin contenedor por ahora | Docker con la página y el servidor juntos | De momento basta con arrancarlos por separado. Se verá al publicar el juego |
| En GitHub, un Postgres temporal con claves inventadas | Usar Supabase | Las claves no salen del ordenador, y una pausa de Supabase no pone la PR en rojo |

### Problemas que salieron, y cómo se resolvieron

| Problema | Quién lo vio | Solución |
|---|---|---|
| Un script de arranque que sobraba | La usuaria | Quitarlo, y quitar del plan otro parecido |
| Una prueba imitaba el servidor parado con un 500, y Vite contesta 502 | La usuaria, al probarlo en el navegador | Corregir la prueba. La página ya lo trataba bien |
| La contraseña podía salir en un error, o viajar sin cifrar | Un agente revisor | Ver «Seguridad», más arriba |
| Una ejecución cortada hacía fallar la siguiente | Un agente revisor | Limpiar antes de empezar |
| De pronto fallaban dos pruebas | Las propias pruebas | La contraseña de `.env` seguía cambiada de un ensayo. El código estaba bien |

### Límites

- Las comprobaciones de GitHub no se han ejecutado todavía: lo harán al abrir la PR.
- Supabase en pausa no se ha probado de verdad. Se imita con una dirección en la que no contesta nadie.

## Reflexión

### ¿Cómo se lo explicarías a alguien que no lo conoce?

Antes de construir una casa, compruebas que llegan la luz y el agua. Aquí igual: hice una página casi vacía que pregunta al servidor, y este a la base de datos. No hace nada útil para quien juega, pero demuestra que todo está conectado, y lo que venga después se apoya en eso.

### ¿Cuál ha sido el mayor reto, y cómo se ha resuelto?

Que cada fallo diga qué pasa de verdad. «No funciona» puede ser que falte una clave, que el servidor esté parado o que la base de datos no conteste, y cada cosa se arregla de una forma. Por eso hay un mensaje para cada caso, y ninguno enseña la contraseña.

### ¿En qué otro negocio serviría, y qué cambiaría?

En cualquier aplicación. Una tienda, por ejemplo, tendría una dirección como `/api/health` para que un programa la consulte cada minuto y avise si algo se cae. Cambiaría que ahí el mensaje detallado lo vería solo el equipo: a un cliente no se le habla de la base de datos.

### ¿Qué harías distinto la próxima vez?

Antes de crear un fichero, preguntar si existirá en producción o si lo exige una herramienta. Y comprobar los códigos de error en el navegador antes de escribirlos en una prueba.

## En resumen

**Me pueden preguntar:** «¿Cómo empiezas un proyecto con varias piezas?»

**En resumen:** Empiezo por lo más pequeño que las atraviesa todas. En mi juego fue una página que dice si hay conexión con la base de datos: pasa por la pantalla en Vue, el servidor en FastAPI y Postgres. Así vi desde el primer día que encajaban. A la vez puse las comprobaciones: en cada PR, GitHub pasa el formato, los tipos y las pruebas en una máquina limpia, con un Postgres temporal y sin claves reales. Lo que venga después ya nace vigilado.

**Otras preguntas sobre esta pieza:**

| Pregunta | Frase |
|---|---|
| ¿Qué es CORS? | «El navegador no deja que una página lea lo que contesta otro origen. CORS es el permiso para hacerlo, y lo doy solo a los orígenes que lo necesitan» |
| ¿Por qué no lo usas? | «Porque la página y la API comparten origen: mientras programo, con el proxy de Vite» |
| ¿Cómo proteges las claves? | «Fuera del repositorio, y además cuido por dónde pueden escaparse: los errores de las pruebas, los registros y la red. Lo seguro va puesto por defecto, para no depender de acordarme» |
| ¿Para qué sirve `sslmode=require`? | «Por defecto, Postgres intenta cifrar, pero si no puede, se conecta igual. Con `require` obligo a cifrar: si no se puede, no se conecta y la contraseña no llega a salir» |
| ¿Por qué pytest? | «Las pruebas se leen casi como frases, y con *fixtures* y *parametrize* cubro muchos casos sin repetir código» |
| ¿Y para probar a la detective? | «Pytest sirve cuando la respuesta correcta es siempre la misma. La detective puede contestar distinto cada vez, así que su acierto se mide aparte, con evaluaciones» |

**Lo que todavía no sé explicar:** pendiente. Lo dice la usuaria.
