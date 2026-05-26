"""Test F1 stimulation trigger pulse via RHX Command TCP.

Based on taskflow.md sections 8, 13, 14.
Connects to RHX, sends manual trigger pulse F1, logs result.
"""

import socket
import time
import sys
from datetime import datetime

HOST = "127.0.0.1"
PORT = 5000
TIMEOUT = 5.0

def send_command(sock, cmd):
    """Send a command and wait briefly for response."""
    sock.sendall(cmd.encode("utf-8") + b"\r\n")
    time.sleep(0.2)

def recv_response(sock):
    """Try to receive response, return decoded string or empty."""
    try:
        data = sock.recv(4096)
        return data.decode("utf-8", "replace").strip()
    except socket.timeout:
        return "<no response>"

def main():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Connecting to {HOST}:{PORT}...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT)
    sock.connect((HOST, PORT))
    print("  Connected to RHX Command TCP.\n")

    # --- Probe current state ---
    print("[1/4] get runmode")
    send_command(sock, "get runmode")
    print(f"  <- {recv_response(sock)}")

    # --- Upload stimulation parameters (if any channels configured) ---
    # In demo mode with no real hardware, we still test the trigger command

    # --- Send manual trigger ---
    print("[2/4] execute manualstimtriggerpulse F1")
    send_command(sock, "execute manualstimtriggerpulse F1")
    resp = recv_response(sock)
    print(f"  <- {resp}")

    # --- Check status after trigger ---
    print("[3/4] Verify state unchanged")
    send_command(sock, "get runmode")
    print(f"  <- {recv_response(sock)}")

    # --- Done ---
    print("\n[4/4] Test complete.")
    sock.close()
    return 0

if __name__ == "__main__":
    sys.exit(main())
