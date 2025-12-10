# Datei: network/server.py
import socket
import threading

clients = []

def handle_client(conn, addr):
    print(f"[NEU VERBUNDEN] {addr}")
    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break
            # Debug-Ausgabe, später Verarbeitung einbauen
            print(f"[{addr}] {data.decode()}")
            # An alle anderen weiterleiten
            for client in clients:
                if client != conn:
                    client.sendall(data)
        except:
            break
    print(f"[GETRENNT] {addr}")
    clients.remove(conn)
    conn.close()

def start_server(host="0.0.0.0", port=5001):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen()
    print(f"[SERVER GESTARTET] Warte auf Verbindungen ({host}:{port})...")

    while True:
        conn, addr = server.accept()
        clients.append(conn)
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()
