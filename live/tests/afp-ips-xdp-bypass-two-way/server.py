#!/usr/bin/env python3
"""TCP echo server for the live two-way XDP bypass test.

Echoes back every byte it receives, so that every client message produces
traffic in the server to client direction as well.
"""

import socket
import threading

HOST = "0.0.0.0"
PORT = 7000


def handle(sock):
    try:
        while True:
            data = sock.recv(65536)
            if not data:
                break
            sock.sendall(data)
    finally:
        sock.close()


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, PORT))
    srv.listen(16)
    print(f"listening on {HOST}:{PORT}", flush=True)
    while True:
        client, _ = srv.accept()
        threading.Thread(target=handle, args=(client,), daemon=True).start()


if __name__ == "__main__":
    main()
