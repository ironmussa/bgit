"""A proxy on localhost that notes what it is asked. Usage: proxy.py PORTFILE LOG [MODE...]
MODE: auth (user al, password p:w), no (CONNECT is refused), early (bytes behind the answer), silent, endless, junk, to=PORT (every server is 127.0.0.1:PORT)."""
import base64, os, socket, sys, threading
PORTFILE, LOG, *MODE = sys.argv[1:]; WANT = "Basic " + base64.b64encode(b"al:p:w").decode(); TO = next((int(m[3:]) for m in MODE if m[:3] == "to="), 0)
def pump(a, b):
    try:
        while d := a.recv(65536): b.sendall(d)
    except OSError: pass
    try: b.shutdown(socket.SHUT_WR)
    except OSError: pass
def serve(c):
    b = b""
    while b"\r\n\r\n" not in b:
        d = c.recv(65536)
        if not d: return c.close()
        b += d
    head, _, rest = b.partition(b"\r\n\r\n"); lines = head.decode("latin-1").split("\r\n"); method, target, _ = lines[0].split(" "); hs = [l.partition(": ")[::2] for l in lines[1:]]
    with open(LOG, "a") as f: f.write(repr((method, target, hs)) + "\n")
    if "silent" in MODE: return
    if "endless" in MODE:
        try:
            c.sendall(b"HTTP/1.1 200 OK\r\n")
            while True: c.sendall(b"X-A: " + b"b" * 1000 + b"\r\n")
        except OSError: return
    if "junk" in MODE: c.sendall(b"\x15\x03\x01 what?\r\n\r\n"); return c.close()
    if "auth" in MODE and dict((k.lower(), v) for k, v in hs).get("proxy-authorization") != WANT: c.sendall(b"HTTP/1.1 407 Proxy Authentication Required\r\nProxy-Authenticate: Basic realm=\"p\"\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"); return c.close()
    if method == "CONNECT":
        if "no" in MODE: c.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n"); return c.close()
        host, _, port = target.rpartition(":"); s = socket.create_connection(("127.0.0.1", TO or int(port))); c.sendall(b"HTTP/1.1 200 Connection established\r\nVia: me\r\n\r\n" + (b"x" if "early" in MODE else b"")); first = rest
    else:
        if not target.startswith("http://"): c.sendall(b"HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\n\r\n"); return c.close()
        host, slash, path = target[7:].partition("/"); h, _, port = host.partition(":"); s = socket.create_connection(("127.0.0.1", TO or int(port or 80)))
        first = "\r\n".join([f"{method} /{path} HTTP/1.1"] + [f"{k}: {v}" for k, v in hs if not k.lower().startswith("proxy-") and k.lower() != "connection"] + ["Connection: close"]).encode("latin-1") + b"\r\n\r\n" + rest
    s.sendall(first); threading.Thread(target=pump, args=(c, s), daemon=True).start()
    if method != "CONNECT": # One request for each connection: the client has to know that it ends.
        b = b""
        while b"\r\n\r\n" not in b and (d := s.recv(65536)): b += d
        head, _, rest = b.partition(b"\r\n\r\n"); c.sendall(head + b"\r\nConnection: close\r\n\r\n" + rest)
    pump(s, c); s.close(); c.close()
l = socket.create_server(("127.0.0.1", 0)); open(PORTFILE + ".tmp", "w").write(str(l.getsockname()[1])); os.rename(PORTFILE + ".tmp", PORTFILE)
while True: threading.Thread(target=serve, args=(l.accept()[0],), daemon=True).start()
