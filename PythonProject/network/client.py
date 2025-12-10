# Datei: network/client.py
import socket
import threading

messages = []

def receive_thread(conn):
    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break
            messages.append(data.decode())
        except:
            break

def start_client(host="127.0.0.1", port=5001):
    conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        conn.connect((host, port))
        print(f"[VERBUNDEN] mit {host}:{port}")
        threading.Thread(target=receive_thread, args=(conn,), daemon=True).start()
        return conn
    except Exception as e:
        print(f"[FEHLER] Verbindung fehlgeschlagen: {e}")
        return None
