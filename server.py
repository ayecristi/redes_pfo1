"""
Servidor de Chat Básico - Sockets TCP/IP + SQLite

Recibe mensajes de clientes via socket, los persiste en una base de datos
SQLite y responde con una confirmación que incluye el timestamp de recepción.
"""

import socket
import sqlite3
import datetime
import threading
import sys

# Fuerza UTF-8 en la salida de consola (evita mojibake con tildes en Windows)
sys.stdout.reconfigure(encoding="utf-8")

# Configuración del socket TCP/IP
HOST = "localhost"
PORT = 5000
BACKLOG = 5  # cantidad máxima de conexiones en espera

# Configuración de la base de datos
DB_NAME = "chat.db"


def inicializar_db():
    """Crea la base de datos y la tabla de mensajes si no existen."""
    try:
        conexion = sqlite3.connect(DB_NAME)
        cursor = conexion.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS mensajes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contenido TEXT NOT NULL,
                fecha_envio TEXT NOT NULL,
                ip_cliente TEXT NOT NULL
            )
            """
        )
        conexion.commit()
        conexion.close()
        print(f"[DB] Base de datos '{DB_NAME}' lista.")
    except sqlite3.Error as error:
        # Si la DB no es accesible (permisos, disco, archivo corrupto, etc.)
        # no tiene sentido levantar el servidor.
        print(f"[DB] Error crítico al inicializar la base de datos: {error}")
        raise SystemExit(1)


def guardar_mensaje(contenido, ip_cliente):
    """
    Guarda un mensaje recibido en la base de datos.
    Devuelve una tupla (id_mensaje, fecha_envio) para incluirlos en la
    confirmación al cliente. Si falla el guardado, id_mensaje es None
    pero igual se devuelve la fecha para no perder esa información.
    """
    fecha_envio = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    id_mensaje = None
    try:
        conexion = sqlite3.connect(DB_NAME)
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO mensajes (contenido, fecha_envio, ip_cliente) VALUES (?, ?, ?)",
            (contenido, fecha_envio, ip_cliente),
        )
        conexion.commit()
        id_mensaje = cursor.lastrowid
        conexion.close()
    except sqlite3.Error as error:
        # Si falla el guardado no se corta la conexión: se informa el error
        # y se sigue atendiendo al cliente.
        print(f"[DB] Error al guardar el mensaje: {error}")
    return id_mensaje, fecha_envio


def manejar_cliente(conexion_cliente, direccion_cliente):
    """
    Atiende a un cliente conectado: recibe mensajes en un loop,
    los guarda en la DB y responde con la confirmación.
    """
    ip_cliente = direccion_cliente[0]
    print(f"[CONEXIÓN] Cliente conectado desde {direccion_cliente}")

    try:
        while True:
            datos = conexion_cliente.recv(1024)
            if not datos:
                # El cliente cerró la conexión
                break

            mensaje = datos.decode("utf-8")
            print(f"[MENSAJE] {ip_cliente}: {mensaje}")

            id_mensaje, fecha_envio = guardar_mensaje(mensaje, ip_cliente)

            if id_mensaje is not None:
                respuesta = f"Mensaje recibido: {mensaje} (id={id_mensaje}, {fecha_envio})"
            else:
                # No se pudo guardar en la DB, pero igual confirmamos la recepción
                respuesta = f"Mensaje recibido: {mensaje} (aviso: no se pudo guardar en DB, {fecha_envio})"

            conexion_cliente.sendall(respuesta.encode("utf-8"))
    except ConnectionResetError:
        print(f"[CONEXIÓN] El cliente {direccion_cliente} cerró la conexión abruptamente.")
    except OSError as error:
        print(f"[ERROR] Problema de comunicación con {direccion_cliente}: {error}")
    finally:
        conexion_cliente.close()
        print(f"[CONEXIÓN] Cliente {direccion_cliente} desconectado.")


def inicializar_socket():
    """Crea, configura y pone a escuchar el socket del servidor."""
    servidor_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # Permite reutilizar el puerto inmediatamente tras reiniciar el server
        servidor_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor_socket.bind((HOST, PORT))
        servidor_socket.listen(BACKLOG)
        print(f"[SOCKET] Servidor escuchando en {HOST}:{PORT}")
        return servidor_socket
    except OSError as error:
        # Típicamente: puerto ocupado (errno 98/10048) o permisos insuficientes
        print(f"[SOCKET] No se pudo iniciar el servidor en {HOST}:{PORT} -> {error}")
        raise SystemExit(1)


def aceptar_conexiones(servidor_socket):
    """Loop principal: acepta conexiones entrantes y delega su atención."""
    print("[SERVIDOR] Esperando conexiones... (Ctrl+C para detener)")
    while True:
        try:
            conexion_cliente, direccion_cliente = servidor_socket.accept()
        except OSError as error:
            print(f"[SOCKET] Error al aceptar conexión: {error}")
            continue

        # Un hilo por cliente para poder atender múltiples clientes a la vez
        hilo_cliente = threading.Thread(
            target=manejar_cliente,
            args=(conexion_cliente, direccion_cliente),
            daemon=True,
        )
        hilo_cliente.start()


def main():
    inicializar_db()
    servidor_socket = inicializar_socket()
    try:
        aceptar_conexiones(servidor_socket)
    except KeyboardInterrupt:
        print("\n[SERVIDOR] Detenido por el usuario.")
    finally:
        servidor_socket.close()


if __name__ == "__main__":
    main()