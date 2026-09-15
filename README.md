# Chat Básico Cliente-Servidor (Sockets + SQLite)

TP de Programación sobre Redes: servidor de sockets TCP que recibe mensajes de
clientes, los persiste en una base de datos SQLite y responde con una
confirmación.

## Estructura

```
pfo_1/
├── server.py   # Servidor: socket TCP + persistencia en SQLite
├── client.py   # Cliente: envío interactivo de mensajes por consola
└── chat.db     # Se genera automáticamente al correr el servidor (no versionado)
```

## Requisitos

- Python 3.x (sin dependencias externas, todo con librería estándar: `socket`,
  `sqlite3`, `threading`, `unicodedata`).

## Cómo correr

Se necesitan dos terminales.

**Terminal 1 — servidor:**

```
python server.py
```

Escucha en `localhost:5000`. Al iniciar crea (si no existe) `chat.db` en la
misma carpeta.

**Terminal 2 — cliente:**

```
python client.py
```

Escribí mensajes y presioná Enter; el servidor responde
`Mensaje recibido: <mensaje> (id=<N>, <timestamp>)` para cada uno. Escribí
`éxito` (con o sin tilde, mayúsculas o minúsculas) para cerrar la sesión.

El servidor atiende múltiples clientes en simultáneo (un hilo por conexión),
así que se pueden abrir varias terminales con `client.py` a la vez.

## Base de datos

Tabla `mensajes` en `chat.db`:

| Campo         | Tipo    | Descripción                          |
|---------------|---------|---------------------------------------|
| `id`          | INTEGER | Clave primaria autoincremental        |
| `contenido`   | TEXT    | Texto del mensaje recibido            |
| `fecha_envio` | TEXT    | Timestamp de recepción en el servidor |
| `ip_cliente`  | TEXT    | IP del cliente que envió el mensaje   |

Para inspeccionarla:

```
python -c "import sqlite3; [print(r) for r in sqlite3.connect('chat.db').execute('SELECT * FROM mensajes')]"
```

O con cualquier visor de SQLite (DB Browser for SQLite, extensión "SQLite
Viewer" de VSCode, etc.), abriendo directamente el archivo `chat.db`.

## Manejo de errores

- **Servidor**: si el puerto 5000 está ocupado o la base de datos no es
  accesible, informa el error por consola y corta la ejecución en vez de
  quedar en un estado inconsistente.
- **Cliente**: si el servidor no está disponible o se corta la conexión en
  medio de un envío, se informa por consola sin crashear.
