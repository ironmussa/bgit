"""`git http-backend` behind a small server on localhost, with ways to misbehave: /MODE/repo...  Usage: httpd.py ROOT PORTFILE"""
import http.server, os, subprocess, sys, threading
ROOT, PORTFILE = sys.argv[1:3]
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def simple(self, code, body=b"", **h):
        self.send_response(code)
        for k, v in h.items(): self.send_header(k.replace("_", "-"), v)
        self.send_header("Content-Length", str(len(body))); self.send_header("Connection", "close"); self.end_headers(); self.wfile.write(body); self.close_connection = True
    def handle_all(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        path, _, query = self.path.partition("?")
        _, mode, rest = path.split("/", 2)
        if mode == "redir" and self.command == "GET": return self.simple(302, Location=f"/plain/{rest}?{query}")
        if mode == "redirabs" and self.command == "GET": return self.simple(301, Location=f"http://127.0.0.1:{self.server.server_port}/redir/{rest}?{query}")
        if mode == "redirpost": 
            if self.command == "POST": return self.simple(307, Location=f"/plain/{rest}")
        if mode == "redirhttps": return self.simple(302, Location=f"https://127.0.0.1:1/{rest}?{query}")
        if mode == "redirloop": return self.simple(302, Location=self.path)
        if mode == "redirodd": return self.simple(302, Location="/somewhere/else")
        if mode == "auth": return self.simple(401, WWW_Authenticate='Basic realm="x"')
        if mode == "notfound": return self.simple(404)
        if mode == "dumb": return self.simple(200, b"abc\trefs/heads/main\n", Content_Type="text/plain")
        if mode == "badtype" and self.command == "POST": return self.simple(200, b"0000", Content_Type="text/html")
        env = {**os.environ, "GIT_PROJECT_ROOT": ROOT, "GIT_HTTP_EXPORT_ALL": "1", "PATH_INFO": "/" + rest, "QUERY_STRING": query, "REQUEST_METHOD": self.command,
               "CONTENT_TYPE": self.headers.get("Content-Type", ""), "CONTENT_LENGTH": str(len(body)), "REMOTE_ADDR": "127.0.0.1", "REMOTE_USER": "u"}
        if mode != "old" and self.headers.get("Git-Protocol"): env["GIT_PROTOCOL"] = self.headers["Git-Protocol"]
        if self.headers.get("Content-Encoding"): env["HTTP_CONTENT_ENCODING"] = self.headers["Content-Encoding"]
        p = subprocess.run(["git", "http-backend"], input=body, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
        head, _, out = p.stdout.partition(b"\r\n\r\n")
        code = 200; hs = []
        for l in head.decode().split("\r\n"):
            k, _, v = l.partition(": ")
            if k == "Status": code = int(v.split()[0])
            elif k: hs.append((k, v))
        self.send_response(code)
        for k, v in hs: self.send_header(k, v)
        if mode.startswith("cut"):
            n = int(mode[3:]); which = "GET" if n < 0 else "POST"
            self.send_header("Content-Length", str(len(out))); self.end_headers()
            self.wfile.write(out[:abs(n)] if self.command == which else out); self.wfile.flush(); self.close_connection = True; return
        if mode == "sized": self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out); return
        self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
        for i in range(0, len(out), 7001):
            c = out[i:i + 7001]; self.wfile.write(b"%x\r\n" % len(c) + c + b"\r\n")
        self.wfile.write(b"0\r\n\r\n")
    do_GET = do_POST = handle_all
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); s.daemon_threads = True
open(PORTFILE + ".tmp", "w").write(str(s.server_port)); os.rename(PORTFILE + ".tmp", PORTFILE)
s.serve_forever()
