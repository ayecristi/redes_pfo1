"""
Cliente de Chat Básico Cliente-Servidor
-----------------------------------------
Se conecta al servidor en localhost:5000 y permite enviar múltiples
mensajes por consola. Se detiene cuando el usuario escribe "exito".

Estructura modular:
    - conectar_a_servidor()  -> abre la conexión TCP con el servidor
    - enviar_mensajes()      -> loop de envío/recepción con el usuario
    - main()                 -> orquesta la conexión y el cierre prolijo
"""

import socket
import sys

HOST = "localhost"
PORT = 5000
BUFFER_SIZE = 1024
PALABRA_SALIDA = "exito"  # el usuario escribe esto para terminar el chat


def conectar_a_servidor():
    """
    Crea el socket TCP y se conecta al servidor.
    Si el servidor no está disponible, informa el error y corta la ejecución.
    """
    try:
        cliente_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        cliente_socket.connect((HOST, PORT))
        print(f"[OK] Conectado al servidor en {HOST}:{PORT}")
        return cliente_socket
    except ConnectionRefusedError:
        print(f"[ERROR] No se pudo conectar a {HOST}:{PORT}. ¿Está el servidor corriendo?")
        sys.exit(1)
    except OSError as e:
        print(f"[ERROR] Error de red al conectar: {e}")
        sys.exit(1)


def enviar_mensajes(cliente_socket):
    """
    Pide mensajes por consola y los envía al servidor uno por uno.
    Muestra la respuesta del servidor después de cada envío.
    Termina cuando el usuario escribe la palabra de salida.
    """
    print(f'Escribí tu mensaje y presioná Enter. Escribí "{PALABRA_SALIDA}" para terminar.\n')

    while True:
        mensaje = input("Vos: ").strip()

        if not mensaje:
            # Evitamos mandar mensajes vacíos al servidor
            continue

        try:
            cliente_socket.sendall(mensaje.encode("utf-8"))
        except (BrokenPipeError, ConnectionResetError) as e:
            print(f"[ERROR] Se perdió la conexión con el servidor: {e}")
            break

        if mensaje.lower() == PALABRA_SALIDA:
            print("[INFO] Palabra de salida detectada. Cerrando chat...")
            break

        try:
            data = cliente_socket.recv(BUFFER_SIZE)
            if not data:
                print("[INFO] El servidor cerró la conexión.")
                break
            print(f"Servidor: {data.decode('utf-8')}")
        except (ConnectionResetError, OSError) as e:
            print(f"[ERROR] No se pudo recibir respuesta del servidor: {e}")
            break


def main():
    cliente_socket = conectar_a_servidor()
    try:
        enviar_mensajes(cliente_socket)
    finally:
        cliente_socket.close()
        print("[INFO] Conexión cerrada.")


if __name__ == "__main__":
    main()