"""Push, fetch and clone over http and https with logins, compression and settings. Only servers on this machine. Usage: http_test.py [--no-build]"""
import atexit, json, os, re, shutil, subprocess, sys, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); N = os.environ.get("NET_BIN", H + "/bin/net"); T = H + "/work/net/h"; L = H + "/net/testlib/server.py"
for k in [k for k in os.environ if k.startswith("GIT_") or k.lower().endswith("_proxy") or k == "SSH_ASKPASS"]: del os.environ[k]
ENV = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": T + "/gitconfig", "GIT_CEILING_DIRECTORIES": T, "LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0", "HOME": T, "XDG_CONFIG_HOME": T + "/xdg", "HELPLOG": T + "/helplog",
       **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@example.com"), ("DATE", "1700000000 +0000"))}}
SECRET = "s3:cr et"; passed = failed = 0
def check(ok, *m):
    global passed, failed
    if ok: passed += 1
    else: failed += 1; print("FAIL", *[str(x)[:700] for x in m], sep="\n   ", flush=True)
    return ok
def run(*c, cwd=T, inp=None, env={}, ok=False):
    p = subprocess.run(c, cwd=cwd, input=inp, capture_output=True, env={k: v for k, v in {**ENV, **env}.items() if c[0] != N or k != "GIT_CEILING_DIRECTORIES"}, timeout=120)
    if ok and p.returncode: sys.exit(f"setup {c}: {p.stderr}")
    if c[0] == N: check(all(s not in p.stdout + p.stderr for s in (SECRET.encode(), b"s3%3Acr", b"czM6Y3Ig", b"Ym9iOnM")), "a secret was printed", c, p.stderr)
    return p
def git(d, *a, **k): return run("git", "-C", d, *a, ok=True, **k).stdout.decode().strip()
def serve(name, *a):
    f = f"{T}/{name}"; p = subprocess.Popen([sys.executable, "-I", L, T + "/srv", f, f + ".log", *a], env={**ENV, "GIT_CONFIG_GLOBAL": "/dev/null"}); atexit.register(p.kill)
    while not os.path.exists(f): time.sleep(0.02)
    return open(f).read()
def log(name):
    f = f"{T}/{name}.log"; r = [json.loads(l) for l in open(f)] if os.path.exists(f) else []; open(f, "w").close(); return r
def auths(r): return [next((v for k, v in x[2] if k.lower() == "authorization"), None) for x in r]
def helped(): f = T + "/helplog"; r = open(f).read() if os.path.exists(f) else ""; open(f, "w").close(); return r
def config(text): open(T + "/gitconfig", "w").write(text)
def main():
    shutil.rmtree(T, ignore_errors=True); os.makedirs(T + "/srv"); config("")
    if "--no-build" not in sys.argv and subprocess.run(["blood", "build", "bgit.net.main", "-o", N], cwd=H, stdout=subprocess.DEVNULL).returncode: sys.exit("build failed")
    c = T + "/cli"; run("git", "init", "-q", "-b", "main", c, ok=True)
    for i in range(30): open(f"{c}/f{i % 4}", "a").write(f"{i} line\n" * 40); git(c, "add", "-A"); git(c, "commit", "-qm", f"c{i}")
    for r in ("r.git", "s.git"): run("git", "init", "-q", "--bare", "-b", "main", f"{T}/srv/{r}", ok=True)
    git(c, "push", "-q", T + "/srv/r.git", "main~3:refs/heads/main"); port = serve("one"); port2 = serve("two"); U = f"http://127.0.0.1:{port}"
    good = lambda repo="r.git": run("git", "-C", f"{T}/srv/{repo}", "fsck", "--strict").returncode == 0
    ref = lambda n, repo="r.git": run("git", "-C", f"{T}/srv/{repo}", "rev-parse", "-q", "--verify", n).stdout.decode().strip()
    seq = [0]
    def clone(url, env={}):
        seq[0] += 1; d = f"{T}/c{seq[0]}"; p = run(N, "clone", url, d, env=env); return p, d
    # Push over http.
    p = run(N, "push", U + "/plain/r.git", "main~2:main", cwd=c); check(p.returncode == 0 and ref("main") == git(c, "rev-parse", "main~2") and good(), "push", p.stderr)
    g = run("git", "push", U + "/plain/r.git", "main~2:refs/heads/x", cwd=c); p = run(N, "push", U + "/plain/r.git", "main~2:refs/heads/y", cwd=c); check(p.stderr.replace(b"y", b"x") == g.stderr.replace(b"y", b"x") and p.returncode == g.returncode, "push says the same", p.stderr, g.stderr)
    p = run(N, "push", U + "/plain/r.git", "+main~5:main", ":x", cwd=c); check(p.returncode == 0 and ref("main") == git(c, "rev-parse", "main~5") and ref("x") == "", "force and delete", p.stderr)
    p = run(N, "push", U + "/plain/none.git", "main", cwd=c); check(p.returncode == 128 and b"not found" in p.stderr, "no repository", p.stderr); p = run(N, "push", U + "/err500/r.git", "main", cwd=c); check(p.returncode == 128 and b"error: 500" in p.stderr, "500", p.stderr)
    p = run(N, "push", U + "/moved+plain/r.git", "main~1:main", cwd=c); check(p.returncode == 0 and ref("main") == git(c, "rev-parse", "main~1"), "push after a redirect", p.stderr)
    # Compression.
    log("one"); p, d = clone(U + "/gz/r.git"); r = log("one"); check(p.returncode == 0 and git(d, "rev-parse", "HEAD") == ref("main") and git(d, "fsck") == "", "gzip answers", p.stderr); check(all(["Accept-Encoding", "gzip"] in x[2] for x in r), "gzip is asked for", r)
    for f in ("gzbad", "gzcut"): p, d = clone(U + f"/{f}/r.git"); check(p.returncode == 128 and not os.path.exists(d) and p.stderr, f, p.stderr)
    p, d = clone(U + "/plain/r.git"); git(d, "remote", "set-url", "origin", U + "/gz/s.git"); [git(c, "tag", "-am", f"t{i}", f"t{i}") for i in range(40)]; git(c, "push", "-q", T + "/srv/s.git", "main", "--tags"); [git(d, "commit", "-q", "--allow-empty", "-m", f"own {i}") for i in range(40)]; log("one"); p = run(N, "fetch", "--tags", cwd=d); r = log("one"); check(p.returncode == 0 and git(d, "rev-parse", "origin/main") == git(c, "rev-parse", "main"), "fetch", p.stderr); check(any(["Content-Encoding", "gzip"] in x[2] for x in r), "long requests are compressed", [(x[0], x[4]) for x in r])
    # Logins.
    def fails(p, word, *m): return check(p.returncode == 128 and word in p.stderr, *m, p.returncode, p.stderr)
    A = U + "/auth/r.git"; UA = f"http://bob:s3%3Acr%20et@127.0.0.1:{port}/auth/r.git"
    log("one"); p = run(N, "ls-remote", A); fails(p, b"could not read Username", "no login"); check(auths(log("one")) == [None], "nothing was sent")
    p = run(N, "ls-remote", UA); check(p.returncode == 0 and b"refs/heads/main" in p.stdout, "login in the URL", p.stderr); check(auths(log("one"))[0] is None, "a login waits for the question")
    p = run(N, "ls-remote", UA.replace("s3", "s4")); fails(p, f"Authentication failed for '{A}/'".encode(), "wrong login in the URL"); check(len(log("one")) == 2, "two tries at most")
    p, d = clone(UA); check(p.returncode == 0, "clone with a login", p.stderr); p = run(N, "fetch", cwd=d); check(p.returncode == 0 and b"127.0.0.1" in open(d + "/.git/FETCH_HEAD", "rb").read() and b"bob" not in open(d + "/.git/FETCH_HEAD", "rb").read(), "FETCH_HEAD has no login", p.stderr)
    run(N, "fetch", UA, "main:refs/heads/again", cwd=d); kept = b"".join(open(os.path.join(r, f), "rb").read() for r, _, fs in os.walk(d + "/.git") for f in fs if f != "config" and "/objects" not in r); check(b"s3%3A" not in kept and b"bob" not in kept and b"clone: from http://127.0.0.1" in kept, "no login in reflogs"); check(UA.encode() in open(d + "/.git/config", "rb").read(), "the configuration keeps the URL as git does")
    p = run(N, "push", UA, "main:refs/heads/z", cwd=c); check(p.returncode == 0 and ref("z") == ref("main", "s.git") and b"bob" not in p.stderr, "push with a login", p.stderr)
    ask = T + "/ask 'me'"; open(ask, "w").write("#!/bin/sh\necho \"ask $1\" >> $HELPLOG\ncase $1 in User*) echo bob;; *) echo 's3:cr et';; esac\n"); os.chmod(ask, 0o755)
    helped(); p = run(N, "ls-remote", A, env={"GIT_ASKPASS": ask}); mine = helped(); g = run("git", "ls-remote", A, env={"GIT_ASKPASS": ask}); check(p.returncode == 0 and p.stdout == g.stdout and mine == helped() != "", "askpass", p.stderr, mine)
    p = run(N, "ls-remote", A.replace("//", "//b%20b@"), env={"GIT_ASKPASS": ask}); mine = helped(); g = run("git", "ls-remote", A.replace("//", "//b%20b@"), env={"GIT_ASKPASS": ask}); fails(p, b"Authentication failed", "askpass with a wrong name"); check(mine == helped() and "Password for" in mine and "Username" not in mine, "askpass prompt", mine)
    p = run(N, "ls-remote", A, env={"GIT_ASKPASS": "/bin/false"}); fails(p, b"could not read Username", "askpass fails")
    # Helpers: what they are asked is what git asks.
    hp = T + "/helper"; open(hp, "w").write("#!/bin/sh\necho \"[$NAME $*]\" >> $HELPLOG\ncat >> $HELPLOG\n[ \"$1\" = get ] && [ -n \"$ANSWER\" ] && printf \"$ANSWER\"\nexit 0\n"); os.chmod(hp, 0o755)
    yes = {"ANSWER": "username=bob\\npassword=s3:cr et\\n"}; no = {"ANSWER": "username=bob\\npassword=wrong\\n"}
    for name, text, env, url in [("path", f"[credential]\nhelper = {hp}\n", yes, A), ("shell", f"[credential]\nhelper = \"!f() {{ {hp} \\\"$1\\\"; }}; f\"\n", yes, A), ("wrong", f"[credential]\nhelper = {hp}\n", no, A), ("useHttpPath", f"[credential]\nhelper = {hp}\nuseHttpPath = true\n", yes, A), ("name in the URL", f"[credential]\nhelper = {hp}\n", yes, A.replace("//", "//al@")),
            ("username", f"[credential]\nhelper = {hp}\nusername = carl\n", yes, A), ("for this host", f"[credential \"{U}\"]\nhelper = {hp}\n", yes, A), ("for another host", f"[credential \"http://127.0.0.2:{port}\"]\nhelper = {hp}\n", yes, A), ("for another port", f"[credential \"http://127.0.0.1\"]\nhelper = {hp}\n", yes, A), ("for https", f"[credential \"https://127.0.0.1:{port}\"]\nhelper = {hp}\n", yes, A),
            ("for a path", f"[credential \"{U}/auth\"]\nhelper = {hp}\n", yes, A), ("for a wrong path", f"[credential \"{U}/aut\"]\nhelper = {hp}\n", yes, A), ("for a wild host", f"[credential \"http://127.*.0.1:{port}\"]\nhelper = {hp}\n", yes, A), ("host only", f"[credential \"127.0.0.1:{port}\"]\nhelper = {hp}\n", yes, A), ("another host only", f"[credential \"127.0.0.1\"]\nhelper = {hp}\n", yes, A), ("two", f"[credential]\nhelper = \"!NAME=one ANSWER= {hp}\"\nhelper = \"!NAME=two {hp}\"\n", yes, A), ("cleared", f"[credential]\nhelper = \"!NAME=one {hp}\"\nhelper =\nhelper = \"!NAME=two {hp}\"\n", yes, A),
            ("name first", f"[credential]\nhelper = \"!NAME=one ANSWER='username=bob\\\\n' {hp}\"\nhelper = \"!NAME=two ANSWER='password=s3:cr et\\\\n' {hp}\"\n", {}, A), ("quits", f"[credential]\nhelper = {hp}\n", {"ANSWER": "quit=1\\n"}, A), ("old password", f"[credential]\nhelper = {hp}\n", {"ANSWER": "username=bob\\npassword=s3:cr et\\npassword_expiry_utc=5\\n"}, A), ("no answer", f"[credential]\nhelper = {hp}\n", {}, A), ("missing", "[credential]\nhelper = nothing-of-this-name\n", {}, A), ("not needed", f"[credential]\nhelper = {hp}\n", yes, U + "/plain/r.git")]:
        config(text); helped(); p = run(N, "ls-remote", url, env=env); mine = helped(); g = run("git", "ls-remote", url, env=env); theirs = helped()
        check((p.returncode == 0) == (g.returncode == 0) and p.stdout == g.stdout and mine == theirs, "helper " + name, p.returncode, p.stderr, g.returncode, g.stderr, repr(mine), repr(theirs))
    config(f"[credential]\nhelper = store --file {T}/store\n"); open(T + "/store", "w").write(f"http://bob:s3%3acr%20et@127.0.0.1%3a{port}\n"); p, d = clone(A); check(p.returncode == 0, "git's store", p.stderr); check("s3%3acr%20et" in open(T + "/store").read(), "stays stored")
    open(T + "/store", "w").write(f"http://bob:bad@127.0.0.1%3a{port}\n"); p = run(N, "ls-remote", A); fails(p, b"Authentication failed", "stale store"); check("bad" not in open(T + "/store").read(), "a wrong login is taken out"); p = run(N, "ls-remote", UA); check("s3%3acr%20et" in open(T + "/store").read(), "a good one is stored"); config("")
    fails(run(N, "ls-remote", U + "/digest/r.git", env={"GIT_ASKPASS": ask}), b"unsupported:", "digest"); fails(run(N, "ls-remote", f"http://a%0ab:x@127.0.0.1:{port}/auth/r.git"), b"newline", "newline in a name")
    # Another server gets neither the login nor headers.
    X = f"/other={port2}+auth/r.git"; log("one"); log("two"); config("[http]\nextraHeader = X-Token: tok\n"); p = run(N, "ls-remote", f"http://bob:s3%3Acr%20et@127.0.0.1:{port}{X}"); r = log("two"); fails(p, b"could not read Username", "login after a redirect"); check(len(r) == 1 and auths(r) == [None] and "tok" not in json.dumps(r), "a redirect to another server gets no secrets", r); check("tok" in json.dumps(log("one")), "the named server gets the header")
    helped(); p = run(N, "push", U + X, "main:refs/heads/other", cwd=c, env={"GIT_ASKPASS": ask}); r = log("two"); check(p.returncode == 0 and "tok" not in json.dumps(r) and f"http://localhost:{port2}" in helped(), "askpass names the new server", p.stderr); fails(run(N, "ls-remote", U + "/userredir/r.git"), b"redirect", "a login in a redirect"); config("")
    # Settings.
    for text, ok, word in [("[http]\nextraHeader = Authorization: Basic Ym9iOnMzOmNyIGV0\n", True, ""), (f"[http \"{U}\"]\nextraheader = Authorization: Basic Ym9iOnMzOmNyIGV0\n", True, ""), (f"[http \"http://127.0.0.9\"]\nextraheader = Authorization: Basic Ym9iOnMzOmNyIGV0\n", False, "could not read"), ("[http]\nextraHeader = Authorization: Basic Ym9iOnMzOmNyIGV0\nextraHeader =\n", False, "could not read"),
            ("[http]\nproxy = http://127.0.0.1:1\n", False, "Failed to connect to the proxy"), (f"[http \"{U}\"]\nsslCert = x\n", False, "unsupported:"), ("[http \"http://elsewhere\"]\nsslCert = x\n", False, "could not read"), ("[http]\nsslVerify = false\n", False, "could not read")]:
        config(text); p = run(N, "ls-remote", A); check((p.returncode == 0) == ok and word.encode() in p.stderr, "setting", text, p.stderr)
        if ok or word == "could not read": g = run("git", "ls-remote", A); check((g.returncode == 0) == ok, "git agrees", text, g.stderr)
    config("[http]\nuserAgent = me/1\nfollowRedirects = false\n"); log("one"); run(N, "ls-remote", U + "/plain/r.git"); check(["User-Agent", "me/1"] in log("one")[0][2], "user agent"); check(run(N, "ls-remote", U + "/moved+plain/r.git").returncode == 128, "no redirects"); config("")
    for env, ok in (({"http_proxy": "http://127.0.0.1:1"}, False), ({"HTTP_PROXY": "http://127.0.0.1:1"}, True), ({"all_proxy": "x"}, False), ({"http_proxy": "x", "no_proxy": "a.b, 127.0.0.1"}, True), ({"http_proxy": "x", "no_proxy": "7.0.0.1"}, False), ({"http_proxy": "x", "no_proxy": "*"}, True), ({"https_proxy": "x"}, True)):
        p = run(N, "ls-remote", U + "/plain/r.git", env=env); check((p.returncode == 0) == ok and (ok or b"unable to access" in p.stderr or b"proxy" in p.stderr), "proxy", env, p.stderr)
    # https, with authorities made here.
    def ossl(*a): run("openssl", *a, cwd=T + "/ca", ok=True)
    os.makedirs(T + "/ca"); certs = {}
    for ca in ("ca", "badca"): ossl("req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-keyout", ca + ".key", "-out", ca + ".pem", "-subj", "/CN=" + ca, "-days", "30", "-addext", "basicConstraints=critical,CA:TRUE", "-addext", "keyUsage=critical,keyCertSign,cRLSign")
    def cert(name, san, ca="ca", days=("-days", "20"), key=("ec", "-pkeyopt", "ec_paramgen_curve:P-256"), eku="serverAuth"):
        ossl("req", "-newkey", *key, "-nodes", "-keyout", name + ".key", "-out", name + ".csr", "-subj", "/CN=" + name); open(f"{T}/ca/{name}.ext", "w").write(f"subjectAltName={san}\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage={eku}\n")
        if days[0] == "-days": ossl("x509", "-req", "-in", name + ".csr", "-CA", ca + ".pem", "-CAkey", ca + ".key", "-CAcreateserial", "-out", name + ".pem", "-extfile", name + ".ext", *days)
        else:
            open(T + "/ca/index.txt", "w").close(); open(T + "/ca/serial", "w").write("77\n"); open(T + "/ca/c.cnf", "w").write("[ca]\ndefault_ca=d\n[d]\ndatabase=index.txt\nserial=serial\nnew_certs_dir=.\ndefault_md=sha256\npolicy=p\n[p]\ncommonName=supplied\n")
            ossl("ca", "-batch", "-config", "c.cnf", "-in", name + ".csr", "-cert", ca + ".pem", "-keyfile", ca + ".key", "-out", name + ".pem", "-extfile", name + ".ext", *days)
        return serve("tls-" + name, f"{T}/ca/{name}.pem", f"{T}/ca/{name}.key")
    san = "DNS:localhost,IP:127.0.0.1"; P = {"good": cert("good", san), "rsa": cert("rsa", san, key=("rsa:2048",)), "expired": cert("expired", san, days=("-startdate", "20200101000000Z", "-enddate", "20200201000000Z")), "future": cert("future", san, days=("-startdate", "20480101000000Z", "-enddate", "20490101000000Z")), "wronghost": cert("wronghost", "DNS:example.com"), "wild": cert("wild", "DNS:*.example.com,DNS:*"), "unknown": cert("unknown", san, ca="badca"), "client": cert("client", san, eku="clientAuth")}
    ossl("req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-keyout", "self.key", "-out", "self.pem", "-subj", "/CN=localhost", "-days", "5", "-addext", "subjectAltName=" + san); P["self"] = serve("tls-self", T + "/ca/self.pem", T + "/ca/self.key"); P["old"] = serve("tls-old", T + "/ca/good.pem", T + "/ca/good.key", "tls12")
    ca = {"GIT_SSL_CAINFO": T + "/ca/ca.pem"}; on = {**ca, "BGIT_UNAUDITED_TLS": "1"}; S = f"https://localhost:{P['good']}"
    for env, text in ((ca, ""), ({**ca, "BGIT_UNAUDITED_TLS": "0"}, "[bgit]\nunauditedTls = true\n"), (ca, "[bgit]\nunauditedTls = false\n")): config(text); p = run(N, "ls-remote", S + "/plain/r.git", env=env); fails(p, b"unsupported: https", "off by default"); check(b"unauditedTls" in p.stderr and b"BGIT_UNAUDITED_TLS" in p.stderr, "says how", p.stderr)
    check(log("tls-good") == [], "nothing went there before that"); config("[bgit]\nunauditedTls = true\n"); p = run(N, "ls-remote", S + "/plain/r.git", env=ca); g = run("git", "ls-remote", S + "/plain/r.git", env=ca); check(p.returncode == 0 and p.stdout == g.stdout != b"", "by setting", p.stderr, g.stderr); config("")
    for n in ("good", "rsa"):
        s = f"https://localhost:{P[n]}"; p, d = clone(s + "/gz/r.git", env=on); check(p.returncode == 0 and git(d, "fsck") == "" and git(d, "rev-parse", "HEAD") == ref("main"), "clone by https " + n, p.stderr); p = run(N, "push", f"https://bob:s3%3Acr%20et@localhost:{P[n]}/auth/r.git", f"main:refs/heads/tls-{n}", cwd=c, env=on); check(p.returncode == 0 and ref("tls-" + n) != "" and good(), "push by https " + n, p.stderr)
    config(f"[http]\nsslCAInfo = {T}/ca/ca.pem\n[bgit]\nunauditedTls = true\n"); p = run(N, "ls-remote", S + "/plain/r.git"); check(p.returncode == 0, "http.sslCAInfo", p.stderr); config("")
    for n, why in (("expired", "Expired"), ("future", "NotYetValid"), ("wronghost", "hostname mismatch"), ("wild", "hostname mismatch"), ("unknown", "unknown CA"), ("self", "bad certificate"), ("client", "ExtendedKeyUsage"), ("old", "handshake")):
        s = f"https://bob:s3%3Acr%20et@localhost:{P[n]}/auth/r.git"; log("tls-" + n); p = run(N, "ls-remote", s, env=on); r = log("tls-" + n); check(p.returncode == 128 and r == [] and b"unable to access" in p.stderr and why.encode() in p.stderr, "refuses " + n, p.stderr, r)
        if n != "old": g = run("git", "ls-remote", s, env=ca); check(g.returncode == 128, "git refuses " + n)
    p = run(N, "ls-remote", S + "/plain/r.git", env={"BGIT_UNAUDITED_TLS": "1"}); check(p.returncode == 128, "the system's authorities do not know ours", p.stderr); p = run(N, "ls-remote", S + "/plain/r.git", env={"BGIT_UNAUDITED_TLS": "1", "GIT_SSL_CAINFO": T + "/nofile"}); check(p.returncode == 128, "no file", p.stderr)
    for env, text in (({**on, "GIT_SSL_NO_VERIFY": "1"}, ""), (on, "[http]\nsslVerify = false\n"), (on, f"[http \"{S}\"]\nsslVerify = 0\n"), ({**on, "GIT_SSL_CAPATH": "/x"}, "")): config(text); p = run(N, "ls-remote", f"https://localhost:{P['unknown'] if not text.startswith('[http ') else P['good']}/plain/r.git", env=env); fails(p, b"unsupported:", "checks can't be turned off", text)
    config(""); p = run(N, "ls-remote", S + f"/other={port}+plain/r.git", env=on); check(p.returncode == 128 and b"https to http" in p.stderr, "no way back to http", p.stderr)
    print("passed", passed, "failed", failed); sys.exit(failed > 0)
main()
