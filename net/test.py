import glob, os, random, re, shutil, subprocess, sys, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L = H + "/net/testlib"; T = H + "/work/net/t"; N = H + "/bin/net"
QUICK = "--quick" in sys.argv; BIG = os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git"
shutil.rmtree(T, ignore_errors=True); os.makedirs(T); random.seed(5)
for k in [k for k in os.environ if k.startswith("GIT_")]: del os.environ[k]
ENV = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CEILING_DIRECTORIES": H, "LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0", "no_proxy": "*", "HOME": T, "XDG_CONFIG_HOME": T + "/xdg",
       **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@example.com"))}}
clock = 1700000000
def run(*c, inp=None, env={}, cwd=T, ok=False, timeout=600):
    global clock
    clock += 7
    try: p = subprocess.run(c, input=inp, capture_output=True, cwd=cwd, env={**ENV, "GIT_AUTHOR_DATE": f"{clock} +0000", "GIT_COMMITTER_DATE": f"{clock} +0000", **env}, timeout=timeout)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(c, 999, b"", b"timeout")
    if ok and p.returncode: sys.exit(f"setup failed: {c}: {p.stderr.decode()}")
    return p
def git(d, *a, **k): return run("git", "-C", d, *a, ok=True, **k).stdout.decode("utf-8", "surrogateescape").strip()
fails = 0; checks = 0; group = {}; where = ""
def section(n): global where; where = n
def check(good, *m):
    global fails, checks
    checks += 1; group[where] = group.get(where, 0) + 1
    if not good: fails += 1; print("FAIL", where + ":", *[str(x)[:600] for x in m], flush=True)
    return good
if "--no-build" not in sys.argv:
    p = subprocess.run(os.environ.get("NET_BUILD", f"blood build bgit.net.main -o {N}").split(), cwd=H, capture_output=True)
    if p.returncode: sys.exit("build failed: " + (p.stdout + p.stderr).decode()[-3000:])

def files(d):
    """Everything below d: kind, permissions and content."""
    out = {}
    for r, ds, fs in os.walk(os.fsencode(d)):
        for n in ds + fs:
            p = os.path.join(r, n); s = os.lstat(p); k = os.path.relpath(p, os.fsencode(d))
            if os.path.islink(p): out[k] = ("link", os.readlink(p))
            elif os.path.isdir(p): out[k] = ("dir",)
            else: out[k] = ("file", s.st_mode & 0o777, open(p, "rb").read())
    return out
def state(d, bare):
    s = {}
    s["refs"] = git(d, "for-each-ref", "--format=%(objectname) %(refname) %(*objectname) %(symref)")
    gd = d if bare else d + "/.git"
    s["HEAD"] = open(gd + "/HEAD", "rb").read()
    s["config"] = open(gd + "/config", "rb").read()
    s["index"] = run("git", "-C", d, "ls-files", "-s", "-z").stdout if not bare else b""
    s["fsck"] = run("git", "-C", d, "fsck", "--strict", "--no-dangling").returncode
    if not bare:
        s["tree"] = {k: v for k, v in files(d).items() if not (k + b"/").startswith(b".git/")}
        p = run("git", "-C", d, "diff-files", "--raw"); s["stat"] = (p.returncode, p.stdout)
        p = run("git", "-C", d, "status", "--porcelain"); s["status"] = (p.returncode, p.stdout)
    return s
def logs(d):
    """Every reflog, without the times."""
    gd = d if os.path.exists(d + "/HEAD") else d + "/.git"; out = {}
    for r, _, fs in os.walk(os.fsencode(gd + "/logs")):
        for n in fs: p = os.path.join(r, n); out[os.path.relpath(p, os.fsencode(gd))] = re.sub(rb"> \d+ ", b"> T ", open(p, "rb").read())
    return out
def litter(d):
    d = d + "/.git" if os.path.isdir(d + "/.git") else d  # the worktree may have such names of its own
    return [k for k in files(d) if b"tmp" in k.lower() or k.endswith((b".lock", b".keep"))] if os.path.isdir(d) else []
def same(name, a, b, bare=False):
    x, y = state(a, bare), state(b, bare)
    for k in x: check(x[k] == y[k], name, k, "ours:", x[k], "git:", y[k])
    check(logs(a) == logs(b), name, "reflogs", logs(a), logs(b))
    check(not litter(a), name, "litter", litter(a))
seq = 0
def fresh(p="r"):
    global seq
    seq += 1; return f"{T}/{p}{seq}"
def clone(name, url, *o, env={}, ours=(), bare=False, want=True):
    a, b = fresh("ours"), fresh("git")
    y = run("git", *(["-c", "protocol.version=0"] if "--v0" in ours else []), "clone", "-q", "--no-local", *o, url, b, env=env); x = run(N, *ours, "clone", *o, url, a, env=env)
    if check((x.returncode == 0) == (y.returncode == 0) == want, name, "verdict", x.returncode, x.stderr, y.returncode, y.stderr) and want: same(name, a, b, bare)
    if x.returncode: check(not os.path.exists(a) and x.stderr.startswith(b"error: "), name, "left something", x.stderr)
    return a, b

# ---- sources ----
def make(d, *o): run("git", "init", "-q", "-b", "main", *o, d, ok=True); git(d, "config", "gc.auto", "0"); return d
def commit(d, n, extra=()):
    for i in range(n):
        p = f"{d}/f{random.randrange(20)}"; open(p, "a").write(f"{random.random()}\n" * random.randrange(1, 40))
        git(d, "add", "-A"); git(d, "commit", "-q", "-m", f"c{clock}", *extra)
S = make(T + "/src"); commit(S, 5)
os.makedirs(S + "/dir/sub"); open(S + "/dir/sub/x.sh", "w").write("#!/bin/sh\n"); os.chmod(S + "/dir/sub/x.sh", 0o755)
os.symlink("dir/sub/x.sh", S + "/link"); os.symlink("../nowhere", S + "/dir/dangling"); open(S + "/empty", "w").close()
open(os.fsencode(S) + b"/na\xc3\xafve file", "w").write("x"); open(os.fsencode(S) + b"/bad\xff\xfename", "w").write("y"); open(S + "/dir.c", "w").write("sorts between"); open(S + "/dir-", "w").write("z")
git(S, "add", "-A"); git(S, "commit", "-qm", "tree")
git(S, "tag", "light"); git(S, "tag", "-am", "t", "v1"); git(S, "tag", "-am", "tt", "v1-again", "v1"); git(S, "tag", "blob-tag", "HEAD:empty"); git(S, "tag", "-am", "b", "tree-tag", "HEAD^{tree}")
git(S, "checkout", "-qb", "feature/one"); commit(S, 3); git(S, "checkout", "-qb", "w\u00e9ird,name=\u00fc%25", "main"); commit(S, 2); git(S, "checkout", "-q", "main"); git(S, "merge", "-q", "-m", "m", "feature/one")
git(S, "update-ref", "refs/notes/x", "HEAD~1"); git(S, "update-ref", "refs/custom/y", "HEAD~2"); git(S, "config", "uploadpack.allowAnySHA1InWant", "true")

section("clone")
for o in ([], ["--bare"], ["--mirror"], ["--no-checkout"], ["--no-tags"], ["--branch", "feature/one"], ["--branch", "v1"], ["--branch", "light"], ["--origin", "up/stream"], ["--bare", "--no-tags"]):
    if "--no-checkout" in o:
        a, b = fresh("ours"), fresh("git"); run("git", "clone", "-q", "--no-local", *o, S, b, ok=True); run(N, "clone", *o, S, a, ok=True)
        x, y = state(a, False), state(b, False); [check(x[k] == y[k], o, k, x[k], y[k]) for k in ("refs", "HEAD", "config", "index", "tree", "fsck")]
    else: clone(" ".join(o) or "plain", S, *o, bare=bool({"--bare", "--mirror"} & set(o)))
clone("no such branch", S, "--branch", "nope", want=False)
clone("v0", S, ours=["--v0"]); clone("v1", S, env={"GIT_PROTOCOL": "version=1"}, ours=["--v0"])
E = make(T + "/empty.git", "--bare"); clone("empty bare source", E); clone("empty to bare", E, "--bare", bare=True); clone("empty v0", E, ours=["--v0"])
git(E, "symbolic-ref", "HEAD", "refs/heads/unborn/name"); clone("unborn", E); clone("unborn to bare", E, "--bare", bare=True)
U = T + "/unborn.git"; run("git", "clone", "-q", "--bare", S, U, ok=True); git(U, "symbolic-ref", "HEAD", "refs/heads/none"); clone("unborn HEAD beside branches", U); clone("same, bare", U, "--bare", bare=True); clone("same, v0", U, ours=["--v0"])
D = T + "/detached"; run("git", "clone", "-q", S, D, ok=True); git(D, "checkout", "-q", "--detach", "HEAD~1"); clone("detached", D); clone("detached bare", D, "--bare", bare=True); clone("detached v0", D, ours=["--v0"])
commit(D, 2); clone("detached off every branch", D); git(D, "checkout", "-q", "--detach", "origin/main"); clone("detached at a branch", D); git(D, "checkout", "-q", "main"); git(D, "checkout", "-q", "--detach"); clone("detached at main", D)
run("git", "clone", "-q", "--bare", S, T + "/oddhead.git", ok=True); git(T + "/oddhead.git", "update-ref", "refs/custom/y", "HEAD~1"); open(T + "/oddhead.git/HEAD", "w").write("ref: refs/custom/y\n")
clone("HEAD is not a branch", T + "/oddhead.git"); clone("HEAD is not a branch, bare", T + "/oddhead.git", "--bare", bare=True)
O = make(T + "/odd"); commit(O, 2)
for n in ("a/b/c.d", "x@y", "-dash", "a+b", "@/x", "q'uote", 'd"q', "$HOME", "sp;ace", "HEAD", "x" * 200, "%2e", "#hash", "{b}"): git(O, "update-ref", "refs/heads/" + n, "HEAD")
git(O, "checkout", "-qb", 'cur"rent;#x', "main"); a, b = clone("odd names", O); clone("odd names, mirror", O, "--mirror", bare=True)
M = make(T + "/many"); commit(M, 3); ids = git(M, "rev-list", "HEAD").split()
run("git", "-C", M, "update-ref", "--stdin", inp="".join(f"create refs/heads/n{i % 50}/b{i} {ids[i % 3]}\n" for i in range(5000)).encode(), ok=True); clone("5000 refs", M)
sub = make(T + "/super"); commit(sub, 1); git(sub, "update-index", "--add", "--cacheinfo", f"160000,{ids[0]},mod/ule"); open(sub + "/.gitmodules", "w").write('[submodule "m"]\n\tpath=mod/ule\n\turl=x\n'); git(sub, "add", ".gitmodules"); git(sub, "commit", "-qm", "s"); clone("submodule", sub)
os.makedirs(T + "/existing"); check(run(N, "clone", S, T + "/existing").returncode == 0, "into an empty folder"); check(run(N, "clone", S, T + "/existing").returncode == 128 and os.path.exists(T + "/existing/link"), "into a full folder")
os.mkdir(T + "/-dash"); shutil.copytree(S, T + "/-dash/r", symlinks=True); check(run(N, "--", "ls-remote", "-dash/r").stdout == run("git", "ls-remote", "./-dash/r").stdout, "a path like an option"); os.makedirs(T + "/existing2"); check(run(N, "clone", T + "/nope", T + "/existing2").returncode and os.listdir(T + "/existing2") == [], "failure keeps the empty folder")
check(run(N, "clone", S, T + "/p/q/r").returncode == 0, "folders above are made"); check(run(N, "clone", T + "/nope", T + "/p2/q/r").returncode and not os.path.exists(T + "/p2"), "folders above are removed")
bad = os.fsdecode(b"/by\xfftes 'q' $x"); shutil.copytree(S, T + bad, symlinks=True); clone("source path that is not UTF-8", T + bad)

section("checkout safety")
def tree(entries, d=T + "/evil"):
    """A commit whose tree has these (mode, name, content) entries, written as they are."""
    if not os.path.exists(d): make(d)
    raw = b""
    for m, n, c in entries:
        i = tree_id(c, d) if isinstance(c, list) else run("git", "-C", d, "hash-object", "-w", "--stdin", inp=c, ok=True).stdout.decode().strip()
        raw += m + b" " + n + b"\0" + bytes.fromhex(i)
    return run("git", "-C", d, "hash-object", "-w", "--literally", "-t", "tree", "--stdin", inp=raw, ok=True).stdout.decode().strip()
tree_id = tree
F, X, K, DR = b"100644", b"100755", b"120000", b"40000"
cases = {".git file": [(F, b".git", b"x")], ".GIT dir": [(DR, b".GIT", [(F, b"config", b"x")])], "git~1": [(F, b"git~1", b"x")], ".git space": [(DR, b".git .", [(F, b"x", b"x")])], ".git::$DATA": [(F, b".git::$INDEX_ALLOCATION", b"x")],
    "dotdot": [(DR, b"..", [(F, b"x", b"x")])], "dot": [(DR, b".", [(F, b"x", b"x")])], "deep .git": [(DR, b"a", [(DR, b".Git", [(F, b"x", b"x")])])], "slash": [(F, b"a/b", b"x")], "slash out": [(F, b"../x", b"x")], "absolute": [(F, b"/tmp/x", b"x")],
    "backslash": [(F, b"a\\.git\\x", b"x")], "backslash fine": [(F, b"a\\b", b"x")], ".gitmodules link": [(K, b".gitmodules", b"x")], "gitmod~1 link": [(K, b"GITMOD~1", b"x")], ".gitattributes link": [(K, b".gitattributes", b"x")], "link then dir": [(K, b"a", b"/tmp"), (DR, b"a", [(F, b"x", b"x")])],
    "file then dir": [(F, b"a", b"1"), (DR, b"a", [(F, b"x", b"x")])], "same twice": [(F, b"a", b"1"), (F, b"a", b"2")], "unsorted": [(F, b"b", b"1"), (F, b"a", b"2")], ".git~": [(F, b".gitx", b"x"), (F, b"git~2", b"x")], "odd modes": [(b"100600", b"a", b"1"), (b"100775", b"b", b"2")],
    "case pair": [(F, b"A", b"1"), (F, b"a", b"2")], "link to parent": [(K, b"a", b".."), (F, b"b", b"x")], "newline": [(F, b"a\nb", b"x")], "bad utf8 link": [(K, b"a", b"\xff")]}
LAX = {"slash", "slash out", "absolute", "file then dir", "same twice", "unsorted", "link then dir", "bad utf8 link"}  # ours refuses more
for n, es in cases.items():
    d = T + "/evil"; shutil.rmtree(d, ignore_errors=True); t = tree(es); c = git(d, "commit-tree", "-m", "e", t); git(d, "update-ref", "refs/heads/main", c)
    a, b = fresh("ours"), fresh("git"); y = run("git", "clone", "-q", "--no-local", d, b); x = run(N, "clone", d, a)
    if n in LAX: check(x.returncode == 128 and not os.path.exists(a), n, "must be refused", x.stderr)
    elif check((x.returncode == 0) == (y.returncode == 0), n, "verdict", x.returncode, x.stderr, y.returncode, y.stderr) and x.returncode == 0:
        p, q = state(a, False), state(b, False); [check(p[k] == q[k], n, k, p[k], q[k]) for k in ("tree", "index", "stat")]
    else: check(not os.path.exists(a), n, "left something")

section("attributes")
def attr(name, spec, want, env={}):
    d = T + "/attr"; shutil.rmtree(d, ignore_errors=True); make(d)
    for f, c in spec.items(): os.makedirs(os.path.dirname(f"{d}/{f}"), exist_ok=True); open(f"{d}/{f}", "wb").write(c)
    git(d, "add", "-A"); git(d, "commit", "-qm", "a")
    a, b = fresh("ours"), fresh("git"); run("git", "clone", "-q", "--no-local", d, b, ok=True, env=env); x = run(N, "clone", d, a, env=env)
    changed = any(open(f"{b}/{f}", "rb").read() != run("git", "-C", b, "cat-file", "blob", ":" + f).stdout for f in spec)
    check(want or changed, name, "the case itself is wrong", changed)
    if want: check(x.returncode == 0, name, x.stderr) and same(name, a, b)
    else: check(x.returncode == 128 and x.stderr.startswith(b"error: unsupported:") and not os.path.exists(a), name, x.stderr)
A = ".gitattributes"
attr("harmless", {A: b"* text=auto\n*.c diff=cpp whitespace=tab eol=lf\n*.bin binary\n", "a.c": b"x\r\ny\n", "b.bin": b"\0\r\n", "t": b"q\n"}, True)
attr("eol=crlf", {A: b"*.bat eol=crlf\n", "a.bat": b"x\ny\n"}, True); attr("eol=crlf unused", {A: b"*.bat eol=crlf\n*.sh eol=lf\n", "a.sh": b"x\n", "b.bat": b"no newline"}, True)
attr("overridden", {A: b"*.bat eol=crlf\n", "d/" + A: b"*.bat eol=lf\n", "d/a.bat": b"x\n"}, True); attr("-text wins", {A: b"* text eol=crlf\n*.x -text\n.gitattributes -text\n", "a.x": b"x\n"}, True)
attr("auto binary", {A: b"*.b text=auto eol=crlf\n", "a.b": b"\0x\n"}, True); attr("auto text", {A: b"*.b text=auto eol=crlf\n", "a.b": b"x\n"}, True); attr("macro", {A: b"[attr]win text eol=crlf\n*.w win\n", "a.w": b"x\n"}, True)
attr("ident", {A: b"* ident\n", "a": b"$Id$\n"}, True); attr("ident unused", {A: b"* ident\n", "a": b"Id\n"}, True); attr("encoding", {A: b"u working-tree-encoding=UTF-16\n", "u": "x\n".encode("utf-16")}, True); attr("filter without a command", {A: b"*.l filter=lfs\n", "a.l": b"x"}, True); attr("filter", {A: b"*.l filter=up\n", "a.l": b"x"}, True, {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "filter.up.smudge", "GIT_CONFIG_VALUE_0": "tr a-z A-Z"}); attr("deep", {"p/q/" + A: b"/x/*.t eol=crlf\n", "p/q/x/a.t": b"1\n"}, True)

section("line ends")
sets = ["", "text", "-text", "!text", "text=auto", "text=input", "text=foo", "crlf", "-crlf", "crlf=input", "eol=lf", "eol=crlf", "eol=foo", "-eol", "binary", "text eol=lf", "text eol=crlf", "text=auto eol=lf", "text=auto eol=crlf", "text=input eol=crlf", "-text eol=crlf", "crlf eol=lf", "-crlf eol=crlf", "crlf=input eol=crlf", "text=auto crlf", "text=foo crlf=input", "text -crlf", "win", "win -text", "eol=crlf !eol"]
blobs = [b"", b"a", b"\n", b"a\nb\n", b"a\r\nb\r\n", b"a\r\nb\n", b"a\rb\n", b"\0a\n", b"\r\n\n", b"\n\r\n", b"a\n\x1a", b"\x01\x02\n", b"x" * 200 + b"\x01\n", "\u00fc\n".encode() * 9, b"a\r", b"line\n" * 40000]
LN = make(T + "/lines"); ids = [run("git", "-C", LN, "hash-object", "-w", "--no-filters", "--stdin", inp=x, ok=True).stdout.decode().strip() for x in blobs]
att = "[attr]win text eol=crlf\n" + "".join(f"k{i}.* {x}\n" for i, x in enumerate(sets) if x); ids.append(run("git", "-C", LN, "hash-object", "-w", "--stdin", inp=att.encode(), ok=True).stdout.decode().strip())
run("git", "-C", LN, "update-index", "--index-info", inp=(f"100644 {ids[-1]}\t.gitattributes\n" + "".join(f"100644 {ids[j]}\tk{i}.b{j}\n" for i in range(len(sets)) for j in range(len(blobs)))).encode(), ok=True); git(LN, "commit", "-qm", "l")
for ac in (None, "true", "false", "input", "TRUE"):
    for ce in (None, "lf", "crlf", "native"):
        open(T + "/gc", "w").write("[core]\n" + (f"autocrlf = {ac}\n" if ac else "") + (f"eol = {ce}\n" if ce else "")); ENV["GIT_CONFIG_GLOBAL"] = T + "/gc"
        n = f"autocrlf {ac}, eol {ce}"; a, b = fresh("ours"), fresh("git"); y = run("git", "clone", "-q", "--no-local", LN, b); x = run(N, "clone", LN, a)
        if check(x.returncode == y.returncode == 0, n, x.stderr, y.stderr):
            p, q = files(a), files(b); d = [(k, p.get(k, ())[2:], q.get(k, ())[2:]) for k in p.keys() | q.keys() if not (k + b"/").startswith(b".git/") and p.get(k) != q.get(k)]; check(not d, n, "files", d[:3])
            # Files whose blob has no CR are clean at once; the others may count as changed, in git too, once git looks inside.
            s = run("git", "-C", a, "status", "--porcelain").stdout.decode().split("\n"); check(all(b"\r" in blobs[int(l.split(".b")[1])] for l in s if l), n, "not clean", s[:5])
            for z in (a, b):
                for f in os.listdir(z):
                    if f != ".git": os.utime(f"{z}/{f}", (1, 1))
            s = [run("git", "-C", z, "status", "--porcelain").stdout for z in (a, b)]; check(s[0] == s[1], n, "status", *s)
        shutil.rmtree(a, ignore_errors=True); shutil.rmtree(b, ignore_errors=True)
ENV["GIT_CONFIG_GLOBAL"] = "/dev/null"

# ---- transports ----
section("ssh")
SSH = T + "/fakessh"; open(SSH, "w").write('#!/bin/sh\nprintf "%s\\n" "$#" "$@" >> "$SSHLOG"\nfor last; do :; done\ncase " $* " in *" -G "*) exit ${GRC:-1};; esac\nexec sh -c "$last"\n'); os.chmod(SSH, 0o755)
os.makedirs(T + "/named"); shutil.copy(SSH, T + "/named/ssh"); Q = T + "/it's a !repo $x"; shutil.copytree(S, Q, symlinks=True)
def ssh(name, url, cmd=SSH, want=True, **e):
    logs = []; r = []
    for prog in ("git", N):
        log = fresh("log"); logs.append(log); open(log, "w").close(); r.append(run(prog, "ls-remote", url, env={"GIT_SSH_COMMAND": cmd, "SSHLOG": log, **e}))
    check((r[0].returncode == 0) == (r[1].returncode == 0) == want, name, "verdict", r[1].stderr, r[0].stderr)
    if want: check(r[0].stdout == r[1].stdout, name, "refs", r[1].stdout, r[0].stdout)
    x, y = open(logs[1]).read(), open(logs[0]).read(); check(x == y, name, "arguments", x, y)
for n in (SSH, T + "/named/ssh", f"{SSH} -o Foo=1 "):
    ssh("scp", f"me@host:{S}", n); ssh("url", f"ssh://me@host{S}", n); ssh("quoting", f"host:{Q}", n)
ssh("port", f"ssh://host:2222{S}", T + "/named/ssh"); ssh("port, simple", f"ssh://host:2222{S}", want=False); ssh("-G works", f"ssh://host:2222{S}", GRC="0"); ssh("ipv6", f"ssh://[::1]:22{S}", T + "/named/ssh"); ssh("plink", f"ssh://h:22{S}", GIT_SSH_VARIANT="plink"); ssh("tortoise", f"ssh://h:22{S}", GIT_SSH_VARIANT="tortoiseplink")
ssh("percent", "ssh://host" + S.replace("src", "%73rc")); ssh("option-like host", f"ssh://-oProxyCommand=x{S}", want=False); ssh("option-like host, scp", f"-oProxyCommand=x:{S}", want=False); ssh("option-like path", "host:-x", want=False); ssh("no such command", f"h:{S}", "/nonexistent/ssh", want=False)
clone("ssh clone", f"host:{S}", env={"GIT_SSH_COMMAND": SSH, "SSHLOG": "/dev/null"})

section("url")
urls = ["ssh://h/p", "ssh://h:22/p", "ssh://u@h:22/p", "ssh://h/~u/p", "ssh://h//~u/p", "h:p", "h:/p", "h:~u/p", "h:/~u/p", "u@h:p", "u@h:p/q:r", "[::1]:p", "u@[::1]:p", "[h:22]:p", "[u@h:22]:p", "ssh://[::1]/p", "ssh://[::1]:22/p", "ssh://u@[::1]:22/p", "ssh://h:/p", "ssh://h:abc/p", "ssh://h%20x/p%41", "ssh://h/%zz%4", "git+ssh://h/p", "ssh+git://h/p",
    "file:///p/q", "file://h/p", "./a:b", "/a:b", "a/b:c", "p", "../x", "ssh://h", "file://", "[::1]", "h:p?x#y", "ssh://u:pw@h/p", "a.b:c.d", "u@h.x.y:~/z"]
for u in urls:
    y = run("git", "fetch-pack", "--diag-url", u, cwd=S); x = run(N, "url", u)
    if y.returncode or b"protocol=" not in y.stdout: check(x.returncode == 128, u, "must fail", x.stdout, y.stderr); continue
    want = dict(l.split("=", 1) for l in y.stdout.decode().replace("Diag: ", "").split("\n") if "=" in l); got = x.stdout.decode().split("\n")
    if x.returncode: check(False, u, x.stderr, want); continue
    proto = {"Scheme.Local": "file", "Scheme.File": "file", "Scheme.Ssh": "ssh"}.get(got[0]); check(proto == want["protocol"] and got[3] == want["path"], u, got, want)
    if proto == "ssh": 
        w = want.get("userandhost", want.get("hostandport")); check(got[1] == w and (got[2] if got[2] != "0" else "NONE") == want.get("port", "NONE"), u, got, want)
for u, w in (("git://h/p", b"unsupported: git://"), ("https://127.0.0.1:1/x", b"unsupported: https"), ("ftp://h/p", b"unsupported:"), ("ext::sh -c x", b"unsupported:"), ("", b"empty")): r = run(N, "ls-remote", u); check(r.returncode == 128 and w in r.stderr, u, r.stderr)
section("folder names")
for u in ("/a/b.git", "/a/b/.git", "/a/b/", "/a/b.git/", "h:p", "h:p.git", "h:a/b", "ssh://h/x/y.git", "http://h/x//", "ssh://h:22/", "u@h:x", "ssh://u@h/r", "http://h.x/a.git/"):
    cwd = fresh("dn"); os.makedirs(cwd); y = run("git", "clone", u, cwd=cwd, env={"GIT_SSH_COMMAND": "false"}, timeout=30).stderr.decode(); x = run(N, "dirname", u).stdout.decode().strip()
    if "Cloning into '" in y: check(x == y.split("Cloning into '")[1].split("'")[0], u, x, y)
section("refspec")
specs = ["a", "a:b", "+a:b", "refs/heads/*:refs/x/*", "refs/heads/*", "a:refs/x/*", "a*b:c*d", "a**b:c", "*:*", "^a", "^a:b", "^refs/x/*", "^", "", ":", "+", ":b", "a:", "@", "@:x", "a..b", "a b", "a:b:c", "/a", "a/", "a//b", ".a", "a/.b", "a.lock", "a.lock/b", "a.", "a@{b", "a~1", "a^", "a?b", "a[b", "a\\b", "\x7fx", "-x", "x:-y", "1" * 40, "1" * 40 + ":x", "^" + "1" * 40, "refs/*/a:refs/*/b", "*a*:b*c", "a:b*", "ü:ä", "HEAD", "+HEAD:refs/heads/x"]
R = make(T + "/rs")
for s in specs:
    # A remote with a bad refspec makes git die before it connects.
    git(R, "config", "--replace-all", "remote.o.fetch", s); git(R, "config", "remote.o.url", "/nonexistent"); y = b"invalid refspec" not in run("git", "-C", R, "fetch", "o").stderr; x = run(N, "--", "refspec", s).returncode == 0; check(x == y, repr(s), x, y)

section("http")
PORT = T + "/port"; srv = subprocess.Popen([sys.executable, "-I", L + "/httpd.py", T, PORT], env=ENV)
while not os.path.exists(PORT):
    if srv.poll() is not None: sys.exit("the http server did not start")
    time.sleep(0.05)
B = f"http://127.0.0.1:{open(PORT).read()}"
try:
    for n, u, o, ours in (("plain", "/plain/src", [], []), ("slash at the end", "/plain/src/", [], []), ("content length", "/sized/src", [], []), ("no version 2", "/old/src", [], []), ("asked for v0", "/plain/src", [], ["--v0"]), ("mirror", "/plain/src/.git", ["--mirror"], []), ("empty", "/plain/empty.git", [], []), ("5000 refs", "/plain/many", [], []), ("redirect", "/redir/src", [], []), ("two redirects", "/redirabs/src", [], [])):
        clone(n, B + u, *o, ours=ours, bare=bool(o))
    x = run(N, "ls-remote", "--symref", B + "/plain/src"); y = run("git", "ls-remote", "--symref", B + "/plain/src"); check(x.stdout == y.stdout and x.stdout, "ls-remote", x.stdout, y.stdout)
    for n, w in (("redirpost", b""), ("redirhttps", b"unsupported: https"), ("redirloop", b"redirects"), ("redirodd", b"redirect"), ("auth", b"could not read Username"), ("notfound", b"not found"), ("dumb", b"unsupported:"), ("badtype", b"content type"), ("cut-10", b""), ("cut-60", b""), ("cut5", b""), ("cut300", b""), ("cut900", b""), ("cut0", b"")):
        a = fresh("ours"); r = run(N, "clone", f"{B}/{n}/src", a, timeout=60); check(r.returncode == 128 and w in r.stderr and not os.path.exists(a), n, r.returncode, r.stderr)

    # ---- fetch ----
    section("fetch")
    def fetch(name, a, b, *o, ours=(), env={}):
        head = lambda d: open((d if os.path.exists(d + "/HEAD") else d + "/.git") + "/FETCH_HEAD", "rb").read()
        y = run("git", *(["-c", "protocol.version=0"] if "--v0" in ours else []), "-C", b, "fetch", *o, env=env); x = run(N, *ours, "-C", a, "fetch", *o, env=env)
        if not check(x.returncode == y.returncode, name, o, "exit", x.returncode, x.stderr, x.stdout, y.returncode, y.stderr): return
        if x.returncode < 2: check(head(a) == head(b), name, o, "FETCH_HEAD", head(a), head(b))
        r = lambda d: git(d, "for-each-ref", "--format=%(objectname) %(refname) %(*objectname) %(symref)")
        check(r(a) == r(b), name, o, "refs", r(a), r(b)); check(logs(a) == logs(b), name, o, "reflogs", *[(k, logs(a).get(k), logs(b).get(k)) for k in logs(a).keys() | logs(b).keys() if logs(a).get(k) != logs(b).get(k)][:2]); check(not litter(a), name, "litter", litter(a)); p, q = [run("git", "-C", d, "fsck", "--strict", "--no-dangling") for d in (a, b)]; check((p.returncode, p.stderr) == (q.returncode, q.stderr), name, "fsck", p.stderr, q.stderr)
    def pair(url, *o, **k):
        a, b = clone("pair", url, *o, **k)
        for d in (a, b): git(d, "config", "gc.auto", "0"); git(d, "config", "maintenance.auto", "false")
        return a, b
    W = T + "/moving"; shutil.copytree(S, W, symlinks=True)
    for tr, url, env, ours in (("path", W, {}, []), ("path v0", W, {}, ["--v0"]), ("ssh", f"host:{W}", {"GIT_SSH_COMMAND": SSH, "SSHLOG": "/dev/null"}, []), ("http", B + "/plain/moving", {}, []), ("http v0", B + "/old/moving", {}, [])):
        a, b = pair(url, env=env)
        f = lambda *o: fetch(tr, a, b, *o, ours=ours, env=env)
        f(); commit(W, 3); f(); f()
        git(W, "branch", "new/b", "HEAD~1"); git(W, "tag", "-fam", "x", "ann", "HEAD~1"); git(W, "tag", "-f", "lw", "HEAD~2"); f()
        git(W, "tag", "-fam", "nested", "nest", "ann"); f(); git(W, "branch", "-D", "new/b"); f(); f("--prune"); git(W, "branch", "new", "HEAD"); f("--prune")
        git(W, "reset", "-q", "--hard", "HEAD~2"); commit(W, 1); f(); f("origin", "main"); f("origin", "main:refs/heads/copy", "feature/one"); git(W, "commit", "-q", "--amend", "-m", "am"); f("origin", "main:refs/heads/copy"); f("origin", "+main:refs/heads/copy"); f("--force", "origin", "main:copy")
        git(W, "tag", "-fam", "moved", "ann"); f("--tags"); f("--tags", "--force"); f("--no-tags", "origin", "refs/tags/ann"); f("origin", "tags/ann:refs/tags/other"); f("origin", "refs/heads/*:refs/other/*", "^refs/heads/feature/*"); f("--prune", "origin", "refs/heads/*:refs/other/*")
        f("origin", "nope"); f("origin", "main:main"); f("origin", git(W, "rev-parse", "HEAD~1")); f("origin", git(W, "rev-parse", "HEAD~3") + ":refs/heads/byid"); f("origin", "HEAD"); f(url); f(url, "feature/one:refs/x/y"); f("origin", "refs/notes/*:refs/notes/*"); f("origin", "main:refs/heads/z", "feature/one:refs/heads/z"); f("origin", "main:refs/heads/z", "main:refs/heads/z")
        for d in (a, b): git(d, "commit", "-q", "--allow-empty", "-m", "local", env={"GIT_AUTHOR_DATE": "1800000000 +0000", "GIT_COMMITTER_DATE": "1800000000 +0000"}); git(d, "config", "branch.main.merge", "refs/heads/feature/one")
        commit(W, 1); f()
        for d in (a, b): git(d, "config", "--add", "remote.origin.fetch", "^refs/heads/feature/*"); git(d, "config", "remote.origin.prune", "true"); git(d, "config", "remote.origin.tagOpt", "--no-tags")
        commit(W, 1); f(); git(W, "branch", "-D", "new")
        for d in (a, b): git(d, "checkout", "-q", "--detach")
        f()
    a, b = pair(W, "--mirror", bare=True); commit(W, 2); git(W, "update-ref", "-d", "refs/custom/y"); fetch("mirror", a, b); fetch("mirror", a, b, "--prune"); git(W, "reset", "-q", "--hard", "HEAD~1"); fetch("mirror", a, b)
    a, b = pair(E); fetch("empty", a, b); W2 = T + "/late"; make(W2); a, b = pair(W2); commit(W2, 2); fetch("first commit", a, b); git(W2, "branch", "-m", "main", "trunk"); fetch("renamed", a, b, "--prune")
    shutil.copytree(M, T + "/many2", symlinks=True); a, b = pair(T + "/many2"); commit(T + "/many2", 1); run("git", "-C", T + "/many2", "update-ref", "--stdin", inp="".join(f"update refs/heads/n{i % 50}/b{i} HEAD\n" if i % 2 else f"delete refs/heads/n{i % 50}/b{i}\n" for i in range(5000)).encode(), ok=True); fetch("5000 refs", a, b, "--prune")
    a, b = pair(W)
    for d in (a, b): git(d, "worktree", "add", "-q", d + "-wt", "-b", "side")
    fetch("branch of another worktree", a, b, "origin", "main:side")
    for d in (a, b): shutil.rmtree(glob.glob(d + "/.git/objects/pack")[0]); os.makedirs(d + "/.git/objects/pack")
    r = run(N, "-C", a, "fetch"); check(r.returncode == 0 and run("git", "-C", a, "rev-list", "--objects", "--remotes").returncode == 0, "a repository that lost its objects gets them again", r.stderr)

    section("random fetches")
    for seed in range(4 if QUICK else 25):
        random.seed(seed); W3 = fresh("rnd"); make(W3); commit(W3, 4); url = random.choice([W3, B + "/plain/" + os.path.basename(W3)]); a, b = pair(url); ours = random.choice([[], [], ["--v0"]])
        for step in range(6):
            for _ in range(random.randrange(1, 6)):
                bs = git(W3, "for-each-ref", "--format=%(refname:short)", "refs/heads").split(); k = random.randrange(8); x = random.choice(bs)
                if k < 3: git(W3, "checkout", "-q", x); commit(W3, random.randrange(1, 30))
                elif k == 3: run("git", "-C", W3, "branch", f"b{random.randrange(9)}", x)
                elif k == 4 and len(bs) > 1: git(W3, "checkout", "-q", "--detach"); git(W3, "branch", "-D", x); git(W3, "checkout", "-q", [y for y in bs if y != x][0])
                elif k == 5: git(W3, "tag", "-f", *random.choice([[], ["-am", "t"]]), f"t{random.randrange(6)}", random.choice([x, x + "~1" if run("git", "-C", W3, "rev-parse", "-q", "--verify", x + "~1").returncode == 0 else x]))
                elif k == 6: git(W3, "checkout", "-q", x); run("git", "-C", W3, "reset", "-q", "--hard", "HEAD~1"); commit(W3, 1)
                else: git(W3, "checkout", "-q", x); run("git", "-C", W3, "merge", "-q", "-s", "ours", "-m", "m", random.choice(bs))
            if random.random() < .5:
                now = clock
                for d in (a, b): run("git", "-C", d, "commit", "-q", "--allow-empty", "-m", "l", env={"GIT_AUTHOR_DATE": f"{now} +0000", "GIT_COMMITTER_DATE": f"{now} +0000"})
            o = random.choice([[], [], ["--prune"], ["--tags"], ["--tags", "--force"], ["--no-tags"], ["origin", "+refs/heads/*:refs/k/*"], ["--prune", "origin", "+refs/heads/b*:refs/k/b*"]]); fetch(f"seed {seed}.{step}", a, b, *o, ours=ours)
finally: srv.terminate(); srv.wait()

section("broken servers")
P = L + "/broken_pack.py"; small = make(T + "/small"); commit(small, 3); git(small, "tag", "-am", "t", "v1"); old = fresh("old"); run(N, "clone", small, old, ok=True); commit(small, 2); git(small, "branch", "other", "HEAD~1"); before = files(old)
HIT = T + "/hit"
def attack(name, spec, op):
    if os.path.exists(HIT): os.remove(HIT)
    if op == "clone":
        a = fresh("ours"); r = run(N, "--idle-ms", "3000", "--upload-pack", P, *V, "clone", small, a, env={"BREAK": spec, "BREAKHIT": HIT}, timeout=60); left = os.path.exists(a); dead = a
    else:
        a = fresh("ours"); shutil.copytree(old, a, symlinks=True); start = files(a); r = run(N, "--idle-ms", "3000", "--upload-pack", P, *V, "-C", a, "fetch", env={"BREAK": spec, "BREAKHIT": HIT}, timeout=60); left = files(a) != start
    good = r.returncode == 128 and r.stderr.startswith(b"error: ") and not left
    # Packs differ a little in size from run to run, so the last places may not be reached.
    if r.returncode == 0: good = not (name == "cut" and os.path.exists(HIT)) and not litter(a) and run("git", "-C", a, "fsck", "--strict", "--no-dangling").returncode == 0
    check(good, op, name, spec, r.returncode, r.stderr, "changed" if left else "")
    shutil.rmtree(a, ignore_errors=True)
    return r.returncode
tally = {0: 0, 128: 0}
for V in ([], ["--v0"]):
    for op in ("clone", "fetch"):
        a = fresh("ours"); log = T + "/wire"
        if op == "clone": run(N, "--idle-ms", "3000", "--upload-pack", P, *V, "clone", small, a, env={"BREAKLOG": log}, ok=True)
        else: shutil.copytree(old, a, symlinks=True); run(N, "--idle-ms", "3000", "--upload-pack", P, *V, "-C", a, "fetch", env={"BREAKLOG": log}, ok=True)
        w = open(log, "rb").read(); at = 0; marks = []
        while at < len(w): marks.append(at); n = int(w[at:at + 4], 16); at += max(n, 4)
        # Cut at every packet, inside its length and inside its payload; the last flush of a conversation is not missed by v0.
        for m in marks if not QUICK else random.sample(marks, min(6, len(marks))):
            for d in (0, 2, 5): 
                if m + d < len(w): r = attack("cut", f"cut:{m + d}", op); tally[r] = tally.get(r, 0) + 1
            for e in ("ERR no\n", ): r = attack("err", f"insert:{m}:{(b'%04x' % (len(e) + 4) + e.encode()).hex()}", op); tally[r] = tally.get(r, 0) + 1
            for h in (b"zzzz", b"0003", b"fff1", b"0002", b"0001", b"0000", b"0004", b"0005\x07", b"0006\x02x", b"0008\x03bad", b"000aACK 1\n"): r = attack("insert", f"insert:{m}:{h.hex()}", op); tally[r] = tally.get(r, 0) + 1
        for _ in range(10 if QUICK else 150): r = attack("flip", f"flip:{random.randrange(len(w))}:{1 << random.randrange(8)}", op); tally[r] = tally.get(r, 0) + 1
print("   broken servers: refused", tally.pop(128), "harmless", tally.pop(0), "other", tally)
check(files(old) == before, "the old clone changed")

if not QUICK and os.path.isdir(BIG):
    section("git.git")
    for o in (["--bare"], ["--no-checkout"]):
        a, b = fresh("ours"), fresh("git"); t = time.time(); r = run(N, "clone", *o, BIG, a); t1 = time.time() - t; t = time.time(); run("git", "clone", "-q", "--no-local", *o, BIG, b, ok=True); print(f"   git.git {o[0]}: ours {t1:.1f} s, git {time.time() - t:.1f} s")
        if check(r.returncode == 0, r.stderr): x, y = state(a, o[0] == "--bare"), state(b, o[0] == "--bare"); [check(x[k] == y[k], o, k) for k in ("refs", "HEAD", "config", "fsck")]; check(not litter(a), litter(a))
    clone("worktree of git.git", BIG)
print(" ".join(f"{k}: {v}," for k, v in group.items())); print(f"{checks} checks, {fails} failed"); sys.exit(1 if fails else 0)
