"""`git http-backend` on localhost with logins, gzip, odd redirects and TLS. Usage: server.py ROOT PORTFILE LOG [CERT KEY]
/FLAGS/repo... where FLAGS are joined by `+`: auth (user bob, password s3:cr et), gz, other=PORT (redirect to another port, on GET), digest, ntlm, plain, err500."""
import base64, gzip, http.server, json, os, ssl, subprocess, sys
ROOT, PORTFILE, LOG = sys.argv[1:4]
WANT = "Basic " + base64.b64encode(b"bob:s3:cr et").decode()
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def simple(self, code, *h):
        self.send_response(code)
        for k, v in h: self.send_header(k, v)
        self.send_header("Content-Length", "0"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True
    def handle_all(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0)) if self.headers.get("Transfer-Encoding") != "chunked" else self.chunks()
        with open(LOG, "a") as f: f.write(json.dumps([self.command, self.path, [list(x) for x in self.headers.items()], self.server.server_port, len(body)]) + "\n")
        path, _, query = self.path.partition("?"); _, flags, rest = path.split("/", 2); flags = flags.split("+")
        for x in flags:
            if x.startswith("other=") and self.command == "GET": return self.simple(302, ("Location", f"http://localhost:{x[6:]}/{'+'.join(y for y in flags if not y.startswith('other='))}/{rest}?{query}"))
            if x == "moved" and self.command == "GET": return self.simple(301, ("Location", f"/{'+'.join(y for y in flags if y != 'moved')}/{rest}?{query}"))
            if x == "userredir": return self.simple(302, ("Location", f"http://eve:x@127.0.0.1:{self.server.server_port}/plain/{rest}?{query}"))
        if "err500" in flags: return self.simple(500)
        if "digest" in flags: return self.simple(401, ("WWW-Authenticate", 'Digest realm="x", nonce="y"'))
        if "auth" in flags and self.headers.get("Authorization") != WANT: return self.simple(401, ("WWW-Authenticate", "Negotiate"), ("WWW-Authenticate", 'Basic realm="a b"'))
        env = {**os.environ, "GIT_PROJECT_ROOT": ROOT, "GIT_HTTP_EXPORT_ALL": "1", "PATH_INFO": "/" + rest, "QUERY_STRING": query, "REQUEST_METHOD": self.command, "CONTENT_TYPE": self.headers.get("Content-Type", ""), "CONTENT_LENGTH": str(len(body)), "REMOTE_ADDR": "127.0.0.1", "REMOTE_USER": "u"}
        if self.headers.get("Git-Protocol"): env["GIT_PROTOCOL"] = self.headers["Git-Protocol"]
        if self.headers.get("Content-Encoding"): env["HTTP_CONTENT_ENCODING"] = self.headers["Content-Encoding"]
        out = subprocess.run(["git", "-c", "http.receivepack=true", "http-backend"], input=body, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env).stdout
        head, _, out = out.partition(b"\r\n\r\n"); code = 200; hs = []
        for l in head.decode().split("\r\n"):
            k, _, v = l.partition(": ")
            if k == "Status": code = int(v.split()[0])
            elif k: hs.append((k, v))
        if "gz" in flags: out = gzip.compress(out); hs.append(("Content-Encoding", "gzip"))
        if "gzbad" in flags: out = gzip.compress(out); out = out[:len(out) // 2] + b"\0\0" + out[len(out) // 2 + 2:]; hs.append(("Content-Encoding", "gzip"))
        if "gzcut" in flags: out = gzip.compress(out)[:-9]; hs.append(("Content-Encoding", "gzip"))
        self.send_response(code)
        for k, v in hs: self.send_header(k, v)
        self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
    def chunks(self):
        b = b""
        while True:
            n = int(self.rfile.readline().split(b";")[0], 16); d = self.rfile.read(n); self.rfile.readline(); b += d
            if n == 0: return b
    do_GET = do_POST = handle_all
class S(http.server.ThreadingHTTPServer):
    def handle_error(self, *a): pass
s = S(("127.0.0.1", 0), H); s.daemon_threads = True
if len(sys.argv) > 4:
    c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(sys.argv[4], sys.argv[5])
    if len(sys.argv) > 6: c.maximum_version = ssl.TLSVersion.TLSv1_2
    s.socket = c.wrap_socket(s.socket, server_side=True, do_handshake_on_connect=False)
open(PORTFILE + ".tmp", "w").write(str(s.server_port)); os.rename(PORTFILE + ".tmp", PORTFILE)
s.serve_forever()
