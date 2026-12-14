"""Minimal Kodi EventServer client (localhost:9777).
Usage: python kodi_es.py builtin "TakeScreenshot(C:/path/shot.png)"
       python kodi_es.py action "Up"          (a Kodi action name, e.g. Up/Down/Select/Back)
"""
import socket, struct, sys, time

ADDR = ("127.0.0.1", 9777)
UID = int(time.time()) & 0xFFFFFFFF


def packet(ptype, payload):
    header = b"XBMC" + bytes([2, 0]) + struct.pack("!H", ptype) + struct.pack("!I", 1) + struct.pack("!I", 1) \
        + struct.pack("!H", len(payload)) + struct.pack("!I", UID) + b"\0" * 10
    return header + payload


def send(sock, ptype, payload):
    sock.sendto(packet(ptype, payload), ADDR)


s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# HELO: devicename\0, icontype(byte 0=none), port(ushort), reserved(uint), reserved(uint)
send(s, 0x01, b"claude-test\0" + bytes([0]) + struct.pack("!H", 0) + struct.pack("!I", 0) + struct.pack("!I", 0))
time.sleep(0.3)
kind, arg = sys.argv[1], sys.argv[2]
if kind == "builtin":
    send(s, 0x0A, bytes([0x01]) + arg.encode() + b"\0")   # PT_ACTION, ACTION_EXECBUILTIN
else:
    send(s, 0x0A, bytes([0x02]) + arg.encode() + b"\0")   # PT_ACTION, ACTION_BUTTON
time.sleep(0.3)
send(s, 0x02, b"")  # BYE
print("sent", kind, arg)
