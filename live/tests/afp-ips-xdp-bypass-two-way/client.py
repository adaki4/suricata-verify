#!/usr/bin/env python3
"""Client for the live two-way XDP bypass test.

Opens one TCP connection, triggers the bypass with "BYPASS", then keeps
exchanging small messages with the echo server for longer than half of the
bypassed flow timeout (set to 6 seconds in test.yaml). Every message is echoed
back, so both directions carry traffic for the whole run.

If XDP forwards only the client to server direction, the server to client
packets keep reaching Suricata, and more than half a bypassed timeout after the
bypass they downgrade the flow to local bypass.

Exits non-zero if any message does not come back intact.
"""

import socket
import sys
import time

HOST = "10.200.0.1"
PORT = 7000

# Wait for the bypass to be in place before the exchange.
BYPASS_SETTLE = 1.0
# Longer than half of the bypassed timeout (6 s), also past a full timeout so
# that the flow manager polls the bypassed flow once while it is active.
EXCHANGE_DURATION = 8.0
INTERVAL = 0.05
MESSAGE = b"M" * 64


def recv_exact(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError(f"connection closed after {len(buf)}/{n} bytes")
        buf.extend(chunk)
    return bytes(buf)


def send_and_verify_echo(sock, payload, what):
    sock.sendall(payload)
    echo = recv_exact(sock, len(payload))
    if echo != payload:
        raise AssertionError(f"{what}: echo mismatch ({len(echo)}/{len(payload)} bytes)")


def main():
    try:
        with socket.create_connection((HOST, PORT), timeout=10) as s:
            s.settimeout(10)
            send_and_verify_echo(s, b"BYPASS", "bypass trigger")
            time.sleep(BYPASS_SETTLE)

            count = 0
            end = time.monotonic() + EXCHANGE_DURATION
            while time.monotonic() < end:
                send_and_verify_echo(s, MESSAGE, f"message {count}")
                count += 1
                time.sleep(INTERVAL)
            print(f"{count} messages echoed back OK", flush=True)
    except Exception as err:  # noqa: BLE001 - surface any failure to the runner
        print(f"ERROR: {err}", file=sys.stderr, flush=True)
        return 1
    print("client OK", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
