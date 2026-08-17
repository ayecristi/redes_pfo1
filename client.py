"""
Cliente de Chat Básico - Sockets TCP/IP

Se conecta al servidor, permite enviar múltiples mensajes por consola
y muestra la respuesta del servidor para cada uno. Escribir "éxito"
finaliza la sesión y cierra la conexión.
"""

import socket
import sys
import unicodedata

# Fuerza UTF-8 en la consola (en Windows la codificación por defecto
# puede no ser UTF-8 y rompe tildes como en "éxito")
sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")

# Configuración del socket TCP/IP (debe coincidir con la del servidor)
HOST = "localhost"
PORT = 5000
PALABRA_SALIDA = "éxito"


def normalizar(texto):
    """Pasa a minúsculas y quita tildes, para no depender de que la
    consola tipee bien los acentos (ej: 'Exito' == 'éxito')."""
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return sin_tildes.lower()


def conectar_servidor():
    """Crea el socket del cliente y establece la conexión con el servidor."""
    cliente_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        cliente_socket.connect((HOST, PORT))
        print(f"[CLIENTE] Conectado al servidor {HOST}:{PORT}")
        return cliente_socket
    except ConnectionRefusedError:
        print(f"[CLIENTE] No se pudo conectar: el servidor no está disponible en {HOST}:{PORT}")
        raise SystemExit(1)
    except OSError as error:
        print(f"[CLIENTE] Error al conectar: {error}")
        raise SystemExit(1)


def enviar_mensajes(cliente_socket):
    """
    Loop principal del cliente: pide mensajes por teclado y los envía
    hasta que el usuario escriba la palabra de salida.
    """
    print(f"Escribí '{PALABRA_SALIDA}' para terminar la sesión.\n")
    while True:
        mensaje = input("Mensaje: ").strip()

        if normalizar(mensaje) == normalizar(PALABRA_SALIDA):
            print("[CLIENTE] Finalizando sesión...")
            break

        if not mensaje:
            continue

        try:
            cliente_socket.sendall(mensaje.encode("utf-8"))
            respuesta = cliente_socket.recv(1024)
            if not respuesta:
                print("[CLIENTE] El servidor cerró la conexión.")
                break
            print(f"[SERVIDOR] {respuesta.decode('utf-8')}\n")
        except OSError as error:
            print(f"[CLIENTE] Error de comunicación con el servidor: {error}")
            break


def main():
    cliente_socket = conectar_servidor()
    try:
        enviar_mensajes(cliente_socket)
    finally:
        cliente_socket.close()
        print("[CLIENTE] Conexión cerrada.")


if __name__ == "__main__":
    main()
