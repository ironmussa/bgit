"""Twins: the same commands with git and with bgit in two equal repositories; compares output, exit code, files, index, refs, reflogs, HEAD and
configuration. Run: python3 -I worktree/test.py [--quick] [--no-build] [--only SECTION]. BGIT names another program."""
import os, random, re, shutil, signal, subprocess, sys, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = H + "/work/worktree/t"; B = os.environ.get("BGIT", H + "/work/worktree/bgit")
QUICK = "--quick" in sys.argv; ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
if "--no-build" not in sys.argv:
    p = subprocess.run(["blood", "build", "bgit.cli.main", "--db", H + "/work/worktree/db", "-o", B], cwd=H, capture_output=True)
    if p.returncode: sys.exit("build failed: " + (p.stdout + p.stderr).decode()[-3000:])
shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
for k in [k for k in os.environ if k.startswith("GIT_")]: del os.environ[k]
ENV = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C", "HOME": T, "XDG_CONFIG_HOME": T + "/xdg", "TMPDIR": T + "/tmp", "GIT_CONFIG_COUNT": "0",
       **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@example.com"))}}
os.makedirs(T + "/tmp"); clock = 1700000000; fails = checks = 0; group = {}; where = ""
def sh(prog, a, cwd, inp=None, timeout=60):
    e = {**ENV, "GIT_AUTHOR_DATE": f"{clock} +0000", "GIT_COMMITTER_DATE": f"{clock} +0000"}
    if prog == "git": e["GIT_CEILING_DIRECTORIES"] = H + "/work"  # never the repository of the project
    try: return subprocess.run([prog, *a], cwd=cwd, input=inp, capture_output=True, env=e, timeout=timeout)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a, 999, b"", b"timeout")
def check(good, *m):
    global fails, checks
    checks += 1; group[where] = group.get(where, 0) + 1
    if not good:
        fails += 1
        if fails < 60: print("FAIL", where + ":", *[str(x)[:700] for x in m], flush=True)
    return good
def walk(d):
    out = {}
    for r, ds, fs in os.walk(os.fsencode(d)):
        if r == os.fsencode(d) and b".git" in ds: ds.remove(b".git")
        for n in ds + fs:
            p = os.path.join(r, n); k = os.path.relpath(p, os.fsencode(d)); s = os.lstat(p)
            if n == b".git" and not os.path.isdir(p): continue
            out[k] = ("l", os.readlink(p)) if os.path.islink(p) else ("d",) if os.path.isdir(p) else ("f", bool(s.st_mode & 0o100), open(p, "rb").read())
    return out
def tree_files(d, skip=()):
    out = {}
    for r, ds, fs in os.walk(d):
        for n in fs: p = os.path.join(r, n); out[os.path.relpath(p, d)] = open(p, "rb").read()
    return out
class Twin:
    n = 0
    def __init__(self, bare=False):
        Twin.n += 1; self.base = f"{T}/{Twin.n}"; self.g = self.base + "/g/r"; self.b = self.base + "/b/r"; self.gwd = "."
        for d in (self.g, self.b): os.makedirs(d); assert sh("git", ["init", "-q", "-b", "main"], d).returncode == 0
        self.both("config", "gc.auto", "0")
    def both(self, *a, inp=None, cwd=".", ok=True):
        """Setup with git on both sides."""
        global clock
        clock += 7
        for d in (self.g, self.b):
            r = sh("git", a, os.path.join(d, cwd), inp)
            if ok and r.returncode: sys.exit(f"setup failed: {a}: {r.stderr.decode()}")
        return r.stdout.decode().strip()
    def do(self, f):
        """Setup of files: f(folder) on both sides."""
        st = random.getstate()
        for d in (self.g, self.b): random.setstate(st); f(d)
    def write(self, path, text, mode=0o644):
        def w(d):
            p = f"{d}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
            if os.path.islink(p): os.unlink(p)
            open(p, "w").write(text); os.chmod(p, mode)
        self.do(w)
    def commit(self, m, **files):
        for k, v in files.items(): self.write(k.replace("__", "/"), v)
        self.both("add", "-A"); self.both("commit", "-q", "--allow-empty", "-m", m)
    def norm(self, d, x): return x.replace(os.fsencode(self.base + ("/g" if d == self.g else "/b")), b"<BASE>")
    def state(self, d):
        r = lambda *a: self.norm(d, sh("git", a, d).stdout)
        gd = d + "/.git"
        s = {"refs": r("for-each-ref", "--format=%(objectname) %(refname) %(symref)"), "index": r("ls-files", "-s", "-z"), "files": walk(d), "config": self.norm(d, open(gd + "/config", "rb").read()),
             "status": r("status", "--porcelain=v2", "-uall", "--ignored"), "undo": r("ls-files", "--resolve-undo")}
        for n in ("HEAD", "ORIG_HEAD", "MERGE_HEAD", "MERGE_MSG", "MERGE_MODE", "CHERRY_PICK_HEAD", "REVERT_HEAD"): s[n] = open(f"{gd}/{n}", "rb").read() if os.path.exists(f"{gd}/{n}") else None
        s["logs"] = {k: self.norm(d, v) for k, v in tree_files(gd + "/logs").items()}
        s["worktrees"] = {k: self.norm(d, v) for k, v in tree_files(gd + "/worktrees").items() if not k.endswith("/index") and not k.endswith("FETCH_HEAD")}
        s["locks"] = [k for k in tree_files(gd) if k.endswith(".lock")]
        return s
    def same(self, name):
        x, y = self.state(self.g), self.state(self.b); good = True
        for k in x:
            if x[k] == y[k]: check(True); continue
            good = False
            if isinstance(x[k], dict): u, v = [{a: z[k].get(a) for a in x[k].keys() | y[k].keys() if x[k].get(a) != y[k].get(a)} for z in (x, y)]
            else: u, v = x[k], y[k]
            if k == "logs": u, v = [{a: [l for l in (w[a] or b"-").split(b"\n") if l not in (o[a] or b"").split(b"\n")] if w[a] and o[a] else (w[a] or b"none")[-200:] for a in w} for w, o in ((u, v), (v, u))]
            elif k == "index": u, v = [sorted(set(w.split(b"\0")) - set(o.split(b"\0"))) for w, o in ((u, v), (v, u))]
            check(False, name, k, "git:", u, "ours:", v)
        if not good and not os.path.isdir(self.g + "/.git/worktrees"): shutil.rmtree(self.b); shutil.copytree(self.g, self.b, symlinks=True); sh("git", ["status"], self.b)
        return good
    def __call__(self, *a, cwd=".", inp=None, err=False, out=True, state=True, tag=""):
        global clock
        clock += 7; name = f"{tag}{' '.join(a)}"
        x = sh("git", a, os.path.join(self.g, cwd), inp); y = sh(B, a, os.path.join(self.b, cwd), inp)
        if b"unsupported:" in y.stderr: self.unsupported = True; print("   unsupported:", name, y.stderr.decode().strip()[:150]) if not tag else None
        good = check(x.returncode == y.returncode, name, "exit", x.returncode, x.stderr, x.stdout, "ours:", y.returncode, y.stderr, y.stdout)
        if out: good &= check(self.norm(self.g, x.stdout) == self.norm(self.b, y.stdout), name, "output", x.stdout, "ours:", y.stdout, y.stderr)
        if err: good &= check(self.norm(self.g, x.stderr) == self.norm(self.b, y.stderr), name, "stderr", x.stderr, "ours:", y.stderr)
        if state: good &= self.same(name)
        self.last = x, y; self.good = good
        return good
FILTER = r"""import sys
mode, log = sys.argv[1:3]; i, o = sys.stdin.buffer, sys.stdout.buffer; n = 0
def take():
    k = int(i.read(4) or sys.exit(0), 16); return i.read(k - 4) if k else None
def many():
    v = []
    while (x := take()) is not None: v.append(x)
    return v
def send(*v):
    for x in v: o.write(b"%04x" % (len(x) + 4) + x)
    o.write(b"0000"); o.flush()
many(); send(b"git-filter-server\n", b"version=2\n"); many(); send(b"capability=clean\n", b"capability=smudge\n")
while True:
    head = [x.decode().strip() for x in many()]; d = b"".join(many()); smudge = "command=smudge" in head
    open(log, "a").write(" ".join(sorted(head)) + f" {len(d)}\n"); n += 1
    if smudge and mode == "die": sys.exit(1)
    if smudge and mode in ("error", "abort"): send(b"status=%s\n" % mode.encode()); continue
    d = d.swapcase(); send(b"status=success\n"); send(*[d[k:k + 65516] for k in range(0, len(d), 65516)])
    send(b"status=error\n") if smudge and mode == "late" else send()
"""
def section(n):
    global where
    where = n; return ONLY in (None, n)

def standard():
    t = Twin(); t.commit("one", a="1\n2\n3\n", b="b\n", d__x="x\n", d__y="y\n", e__f__g="deep\n"); t.do(lambda d: os.symlink("a", d + "/link")); t.write("run.sh", "#!/bin/sh\n", 0o755); t.commit("two")
    t.both("tag", "v1"); t.both("tag", "-am", "ann", "v2"); t.both("branch", "side"); t.commit("three", a="1\n2\n3\n4\n", new="n\n"); t.both("checkout", "-q", "side"); t.write("d/x", "side\n"); t.both("rm", "-q", "-r", "e"); t.commit("four", e="file now\n", s__only="s\n"); t.both("checkout", "-q", "main")
    return t
def finish():
    check(os.listdir(T + "/tmp") == [], "temporary files left", os.listdir(T + "/tmp"))
    print(" ".join(f"{k}: {v}," for k, v in group.items())); print(f"{checks} checks, {fails} failed"); sys.exit(1 if fails else 0)
# ---- sections
if section("checkout"):
    t = standard(); e = dict(err=True)
    t("checkout", "side", **e); t("checkout", "main", **e); t("checkout", "main", **e); t("checkout", "-", **e); t("checkout", "@{-1}", **e); t("checkout"); t("checkout", "-q", "side"); t("checkout", "v1"); t("checkout", "v2"); t("checkout", "HEAD~1"); t("checkout", "main"); t("checkout", "--detach"); t("checkout", "-d", "side")
    t("checkout", "-b", "n1", **e); t("checkout", "-b", "n2", "v1", **e); t("checkout", "-b", "n2", **e); t("checkout", "-B", "n2", "main", **e); t("checkout", "-B", "n2", **e); t("checkout", "-B", "n3", "side"); t("checkout", "-b", "bad..name"); t("checkout", "-b", "-x"); t("checkout", "nope", **e); t("checkout", "main"); t("checkout", "-b", "x", "nope")
    # Local changes: carried along, or refused.
    t.write("b", "changed\n"); t("checkout", "side"); t("checkout", "main"); t.write("a", "local\n"); t("checkout", "side", **e); t.both("add", "a"); t("checkout", "side", **e); t.write("new", "z\n"); t("checkout", "side", **e); t("checkout", "-f", "side", **e); t("checkout", "-f"); t("checkout", "main")
    t.do(lambda d: os.unlink(d + "/a")); t("checkout", "side"); t("checkout", "main"); t("checkout", "-f", "main"); t.write("untracked", "u\n"); t("checkout", "side"); t.write("new", "in the way\n"); t("checkout", "main", **e); t.write("e", "changed\n"); t("checkout", "main", **e); t("checkout", "-f", "main")
    t.write("e/f/extra", "u\n"); t.write("s/only", "x\n"); t("checkout", "side", **e); t.write(".gitignore", "extra\nonly\n"); t("checkout", "side", **e); t("checkout", "main"); t.do(lambda d: os.path.exists(d + "/.gitignore") and os.unlink(d + "/.gitignore"))
    t = standard(); t.do(lambda d: (shutil.rmtree(d + "/d"), os.symlink("e", d + "/d"))); t("checkout", "side", **e); t("checkout", "-f", "side"); t.both("rm", "-q", "--cached", "a"); t("checkout", "main", **e); t("checkout", "-f", "main"); t.write("staged", "s\n"); t.both("add", "staged"); t("checkout", "side"); t("checkout", "main"); t.both("rm", "-q", "b"); t("checkout", "side"); t("checkout", "main"); t.do(lambda d: os.chmod(d + "/run.sh", 0o644)); t("checkout", "side"); t.both("add", "-N", "untracked") if False else None
    t("checkout", "main"); t("checkout", "--orphan", "fresh", **e); t("checkout", "-f", "main"); t("checkout", "--orphan", "f2", "side"); t("checkout", "side")
    t = Twin(); t("checkout", "-b", "first"); t("checkout", "main"); t("checkout", "nope"); t.write("a", "1"); t.both("add", "a"); t("checkout", "-b", "again"); t.commit("c"); t("checkout", "-b", "more")
    t = standard(); t("checkout", "side", cwd="d"); t("checkout", "main", cwd="d"); t("checkout", "side", cwd="e/f"); t.write("sub/f", "1\n"); t.do(lambda d: os.makedirs(d + "/s2/k")); t("checkout", "main", cwd="s2"); t("checkout", "side", cwd="s2/k")
if section("paths"):
    t = standard(); t.both("checkout", "-q", "main"); e = dict(err=True)
    t.write("a", "x\n"); t.write("b", "x\n"); t("checkout", "--", "a", **e); t("checkout", "b", **e); t("checkout", "--", "nope", **e); t("checkout", "nope", **e); t.write("d/x", "q\n"); t.do(lambda d: os.unlink(d + "/d/y")); t("checkout", "--", "d", **e); t("checkout", "side", "--", "d/x", **e); t("checkout", "HEAD", "--", "d/x"); t("checkout", "v1", "a"); t("checkout", "HEAD", "."); t("checkout", "side", "--", "."); t("checkout", "HEAD", "--", "s"); t("reset", "-q", "--hard")
    t("checkout", "side", "--", "e"); t("reset", "-q", "--hard"); t.write("d/x", "1\n"); t("checkout", "--", "x", cwd="d"); t.write("a", "1\n"); t("checkout", "--", "../a", cwd="d"); t("checkout", "--", "../../a", cwd="d"); t.do(lambda d: (os.unlink(d + "/a"), os.makedirs(d + "/a/q"), open(d + "/a/q/u", "w").close())); t("checkout", "--", "a")
    t("restore", "a"); t.write("a", "2\n"); t("restore", "a", **e); t.write("a", "2\n"); t.both("add", "a"); t("restore", "a"); t("restore", "--staged", "a"); t("restore", "a"); t.write("a", "3\n"); t.both("add", "a"); t("restore", "-S", "-W", "a"); t("restore", "-s", "side", "d"); t("restore", "."); t("restore", "-s", "side", "-S", "."); t("restore", "-S", "."); t("restore", "."); t("restore", "-s", "side", "-S", "-W", "."); t("restore", "-SW", "."); t("restore", "nope", **e); t("restore"); t("restore", "-s", "nope", "a")
    t("restore", "-s", "v1", "--overlay", "."); t("restore", "."); t.write("brandnew", "1\n"); t.both("add", "brandnew"); t("restore", "--staged", "brandnew"); t.both("add", "brandnew"); t("restore", "-SW", "brandnew"); t.both("rm", "-q", "a"); t("restore", "a"); t("restore", "-S", "a"); t("restore", "a")
    t = standard(); t.both("checkout", "-q", "side"); t.write("s/only", "mine\n"); t.write("d/x", "mine\n"); t("checkout", "main", "--", "."); t.write("s/only", "mine\n"); t("restore", "-s", "main", "--overlay", "s", "d"); t("checkout", "main", "--", "s", "d"); t("restore", "-s", "main", "s", "d")
    # A file where a folder was.
    t = standard(); t.do(lambda d: (shutil.rmtree(d + "/d"), open(d + "/d", "w").close())); t("reset"); t("checkout", "v1"); t("checkout", "side", err=True); t("diff"); t("diff-files"); t("checkout", "-f", "side")
    # Conflicts.
    t = Twin(); t.commit("base", f="0\n", g="0\n"); t.both("branch", "o"); t.commit("mine", f="1\n", h="m\n"); t.both("checkout", "-q", "o"); t.commit("their", f="2\n", h="t\n"); t.both("rm", "-q", "g"); t.commit("x"); t.both("checkout", "-q", "main"); t.write("g", "changed\n"); t.commit("y"); t.both("merge", "o", ok=False)
    t("checkout", "f", **e); t("checkout", "--ours", "f", **e); t("checkout", "--theirs", "f", **e); t("checkout", "--theirs", "g", **e); t("checkout", "--ours", "g"); t("checkout", "-f", "f"); t("restore", "f", **e); t("restore", "--ours", "f"); t("restore", "--theirs", "h"); t("checkout", "o", **e); t("switch", "o"); t("checkout", "HEAD", "--", "f"); t("reset", "--soft", "HEAD"); t("reset", "--keep", "HEAD"); t("reset"); t("reset", "--merge")
    t.both("merge", "o", ok=False); t("reset", "--hard"); t.both("merge", "o", ok=False); t("reset", "--merge"); t.both("merge", "o", ok=False); t("checkout", "-f", "o"); t("checkout", "main"); t.both("merge", "o", ok=False); t("reset", "f"); t("reset", "-q", "--", "h")
if section("switch"):
    t = standard(); e = dict(err=True)
    t("switch", "side", **e); t("switch", "-", **e); t("switch", "v1"); t("switch", "HEAD~1"); t("switch", "-d", "v1"); t("switch", "-d"); t("switch", "main"); t("switch", "-c", "k", **e); t("switch", "-c", "k"); t("switch", "-C", "k", "side", **e); t("switch"); t("switch", "a", "b"); t("switch", "nope"); t.write("d/x", "1\n"); t("switch", "main", **e); t("switch", "-f", "main"); t("switch", "--orphan", "empty", **e); t("switch", "main"); t.write("a", "l\n"); t("switch", "--orphan", "e2", **e); t("switch", "--discard-changes", "side")
    t = standard(); t.write("a", "dirty\n")
    for a in (["switch", "-c", "p1"], ["switch", "-C", "p1"], ["switch", "-C", "p2"], ["switch", "-d"], ["switch", "main"], ["switch", "-c", "p3", "main"], ["switch", "-f", "-c", "p4"], ["checkout", "-b", "p5"], ["checkout", "-B", "p5"], ["checkout", "-b", "p6", "main"], ["checkout", "-d"], ["checkout", "HEAD"], ["checkout", "--ignore-other-worktrees", "-b", "p7"], ["checkout", "-f", "-b", "p8"]): t(*a, err=True)
if section("remotes"):
    t = Twin()
    for d in (t.g, t.b):
        o = os.path.dirname(d) + "/origin"; os.makedirs(o)
        for a in (["init", "-q", "-b", "main"], ["commit", "-q", "--allow-empty", "-m", "r1"], ["branch", "dev"], ["branch", "dir/deep"], ["commit", "-q", "--allow-empty", "-m", "r2"]): sh("git", a, o)
        sh("git", ["remote", "add", "origin", "../origin"], d); sh("git", ["fetch", "-q"], d)
    t("checkout", "dev"); t("checkout", "-b", "t1", "origin/main"); t("checkout", "-b", "t2", "--no-track", "origin/main"); t("checkout", "-t", "origin/dir/deep"); t("switch", "main"); t("checkout", "-q", "t1"); t.both("commit", "-q", "--allow-empty", "-m", "l"); t("checkout", "t1"); t("switch", "dev"); t("checkout", "t1"); t("branch", "-v"); t("branch", "-vv"); t("branch", "-a"); t("branch", "-r"); t("branch", "-av"); t("branch", "-u", "origin/dev"); t("checkout", "t1"); t("branch", "-vv"); t("branch", "--unset-upstream"); t("branch", "--unset-upstream"); t("branch", "-u", "main", "t1"); t("branch", "-u", "nope"); t("branch", "-u", "t2", "nope"); t("checkout", "t1")
    t("branch", "t5", "origin/dev"); t("branch", "--no-track", "t6", "origin/dev"); t("branch", "-t", "t7", "dev"); t("branch", "-d", "t5"); t("branch", "-d", "-r", "origin/dev"); t("branch", "-vv"); t("checkout", "dev"); t("branch", "-m", "dev", "dev2"); t("branch", "-c", "dev2", "dev3"); t("switch", "-c", "t8", "-t", "origin/main"); t("switch", "--no-guess", "dir/deep2"); t.both("remote", "add", "two", "../origin"); t.both("fetch", "-q", "two"); t.both("branch", "-D", "dir/deep"); t.both("fetch", "-q", "origin"); t("checkout", "dir/deep"); t.both("config", "checkout.defaultRemote", "two"); t("checkout", "dir/deep")
if section("reset"):
    t = standard()
    t("reset", "--soft", "HEAD~1"); t("reset", "--hard", "ORIG_HEAD"); t("reset", "HEAD~1"); t("reset", "--hard"); t("reset", "--mixed", "main~0"); t("reset", "-q", "side"); t("reset", "--hard", "side"); t("reset", "--hard", "v2"); t.write("a", "l\n"); t("reset"); t("reset", "--keep", "HEAD~1"); t("reset", "--merge", "side"); t("reset", "--hard", "main"); t.write("b", "l\n"); t("reset", "--keep", "HEAD~1"); t("reset", "--merge", "side"); t.both("add", "b"); t("reset", "--merge", "main"); t.write("d/x", "l\n"); t("reset", "--keep", "side"); t("reset", "--merge", "side"); t("reset", "--hard", "nope"); t("reset", "nope")
    t("reset", "--hard"); t.write("a", "1\n"); t.write("n", "1\n"); t.both("add", "-A"); t("reset", "a"); t("reset", "--", "n"); t("reset", "side", "--", "d"); t("reset", "."); t("reset", "--hard", "a"); t("reset", "--hard", "--", "a"); t.do(lambda d: os.unlink(d + "/b")); t("reset"); t("reset", "-q"); t("reset", "HEAD", "x", cwd="d"); t("reset", "--hard", cwd="d"); t("checkout", "-d"); t("reset", "--hard", "HEAD~1")
    t = Twin(); t.write("a", "1\n"); t.both("add", "a"); t("reset", "a"); t.both("add", "a"); t("reset"); t.both("add", "a"); t("reset", "--hard")
if section("branch"):
    t = standard()
    for a in (["branch"], ["branch", "x"], ["branch", "x"], ["branch", "-f", "x", "side"], ["branch", "y", "v1"], ["branch", "z/z", "HEAD~1"], ["branch", "z"], ["branch", "bad..n"], ["branch", "q", "nope"], ["branch", "-v"], ["branch", "-vv"], ["branch", "-l", "z*"], ["branch", "--list", "s*", "x"], ["branch", "--contains"], ["branch", "--contains=v1"], ["branch", "--no-contains=side"], ["branch", "--merged"], ["branch", "--merged=side"], ["branch", "--no-merged"], ["branch", "--points-at", "side"], ["branch", "--show-current"], ["branch", "-f", "main", "side"],
              ["branch", "-d", "x"], ["branch", "-d", "y", "nope", "side"], ["branch", "-D", "x"], ["branch", "-d", "main"], ["branch", "-D"], ["branch", "-m", "side", "left"], ["branch", "-m", "left", "main"], ["branch", "-M", "left", "main"], ["branch", "-m", "trunk"], ["branch", "-m", "trunk", "trunk/sub"], ["branch", "-m", "trunk/sub", "trunk"], ["branch", "-c", "left", "copy"], ["branch", "-c", "left", "copy"], ["branch", "-C", "trunk", "copy"], ["branch", "-m", "nope", "n"], ["branch", "-M", "left", "copy"], ["branch", "-a"], ["checkout", "v1"], ["branch"], ["branch", "-v"], ["checkout", "HEAD~0"], ["branch"], ["checkout", "copy~1"], ["branch"], ["branch", "--show-current"], ["branch", "fromdetached"], ["branch", "-m", "w"]): t(*a)
    t.both("commit", "-q", "--allow-empty", "-m", "off"); t("branch"); t = Twin(); t("branch"); t("branch", "x"); t("branch", "-m", "other"); t("branch", "--show-current")
if section("worktree"):
    t = standard(); L = ["worktree", "list"]
    for a in (L, ["worktree", "add", "../w1"], L, ["worktree", "list", "--porcelain"], ["worktree", "add", "../w2", "side"], ["worktree", "add", "../w3", "side"], ["worktree", "add", "-d", "../w4", "v1"], ["worktree", "add", "-b", "nb", "../w5", "v1"], ["worktree", "add", "-b", "nb", "../w6"], ["worktree", "add", "-B", "nb2", "../w6", "side"], ["worktree", "add", "../w1"], ["worktree", "add", "../x/y/w1", "v2"], L, ["worktree", "list", "-v"], ["branch"], ["branch", "-vv"], ["checkout", "side"], ["branch", "-d", "side"], ["branch", "-m", "side", "side2"], ["worktree", "lock", "../w1"], ["worktree", "lock", "../w1"], ["worktree", "lock", "--reason", "why not", "w2"], L, ["worktree", "list", "-v"], ["worktree", "list", "--porcelain"], ["worktree", "list", "--porcelain", "-z"], ["worktree", "remove", "../w1"], ["worktree", "move", "../w1", "../m1"], ["worktree", "unlock", "../w1"], ["worktree", "unlock", "../w1"],
              ["worktree", "move", "../w1", "../m1"], L, ["worktree", "remove", "../m1"], ["worktree", "remove", "../nope"], ["worktree", "remove", "."], ["worktree", "add", "--lock", "--reason", "r", "../w7", "HEAD~1"], ["worktree", "add", "--no-checkout", "-d", "../w8"], ["worktree", "add", "../w9", "nope"], ["worktree", "add", "-f", "../w10", "main"], L): t(*a)
    for w in ("w2", "w5"): t("worktree", "list", cwd=f"../{w}", state=False)
    t.do(lambda d: open(os.path.dirname(d) + "/w5/dirty", "w").close()); t("worktree", "remove", "../w5"); t("worktree", "remove", "-f", "../w5"); t.do(lambda d: shutil.rmtree(os.path.dirname(d) + "/w4")); t(*L); t("worktree", "list", "--porcelain"); t("worktree", "prune", "-n"); t("worktree", "prune", "-v"); t("worktree", "add", "-f", "../w4", "-d")
    for d in (t.g, t.b): pass
    w = dict(cwd="../w2"); t("checkout", "-b", "inw", **w); t("reset", "--hard", "HEAD~1", **w); t.write("../w2/a", "zz\n"); t("diff", **w); t("restore", "a", **w)
    for n in ("w2", "w6", "w7", "w10"): check(walk(os.path.dirname(t.g) + "/" + n) == walk(os.path.dirname(t.b) + "/" + n), n, "files")
if section("diff"):
    t = standard(); long = "".join(f"line {i}\n" for i in range(60)); t.commit("long", long=long, moved=long.replace("line", "row"), bin="x\0y"); forms = [["-p"], ["--raw"], ["--name-status"], ["--name-only"], ["--stat"], ["--numstat"], ["--shortstat"]]
    def every(tag, bases=([], ["--cached"], ["HEAD"], ["HEAD~1"], ["--cached", "HEAD~1"], ["side"], ["--cached", "side"])):
        for b in bases:
            for f in forms: t("diff", *f, *b, state=False, tag=tag)
            t("diff", "--exit-code", "--quiet", *b, state=False, tag=tag); t("diff", "-z", "--raw", *b, state=False, tag=tag); t("diff", "--name-status", "--no-renames", *b, state=False, tag=tag); t("diff", *b, "--", "d", "a", state=False, tag=tag); t("diff", "-U0", "--full-index", *b, state=False, tag=tag)
        for f in (["--raw"], ["-p"], ["--name-status"], ["--numstat"], ["-r", "-M", "--raw"]): t("diff-files", *f, state=False, tag=tag); t("diff-index", *f, "HEAD", state=False, tag=tag); t("diff-index", "--cached", *f, "HEAD", state=False, tag=tag); t("diff-index", "--cached", *f, "side", "--", "d", state=False, tag=tag)
    every("clean: "); t.write("a", "1\n2\nchanged\n4\n"); t.write("long", long.replace("line 30\n", "line thirty\nmore\n")); t.do(lambda d: os.unlink(d + "/b")); t.do(lambda d: os.chmod(d + "/run.sh", 0o644)); t.write("bin", "z\0y"); every("changed: ")
    t.both("add", "a", "long"); t.write("a", "again\n"); every("half staged: "); t.do(lambda d: os.rename(d + "/moved", d + "/elsewhere")); t.both("add", "-A"); every("renamed: "); t.write("elsewhere", long.replace("line 3", "x")); every("renamed and changed: "); t.do(lambda d: (os.unlink(d + "/a"), os.symlink("b", d + "/a"))); t.do(lambda d: (os.unlink(d + "/link"), open(d + "/link", "w").write("now a file\n"))); every("types: ")
    t.do(lambda d: (os.unlink(d + "/long"), os.makedirs(d + "/long"), open(d + "/long/f", "w").close())); every("folder: "); t.write("with space", "1"); t.write("t\tab\"q", "2\n"); t.both("add", "-A"); every("names: "); t.write("later", "l\n"); t.both("add", "-N", "later"); every("intent to add: ", ([], ["HEAD"], ["--cached"])); t("reset", "-q", "--hard"); t.do(lambda d: os.utime(d + "/a", (5, 5))); every("touched: ", ([], ["HEAD"]))
    t("diff", "a", cwd="d", state=False); t.write("d/x", "in d\n"); t("diff", "x", cwd="d", state=False); t("diff", cwd="d", state=False); t("diff", "nope", state=False); t("diff", "--", "nope", state=False); t("diff", "side", "main", state=False); t("diff", "side..main", "--stat", state=False); t("diff", "main", "d", state=False)
    t = Twin(); t.write("a", "1\n"); t.both("add", "a"); t("diff", "--cached"); t.write("a", "2\n"); t("diff"); t("diff", "HEAD")
    t = Twin(); t.commit("b", f="0\n"); t.both("branch", "o"); t.commit("m", f="1\n"); t.both("checkout", "-q", "o"); t.commit("t", f="2\n"); t.both("merge", "main", ok=False)
    for f in (["--name-status"], ["--name-only"], ["--raw"]):
        for b in ([], ["--cached"], ["HEAD"]): t("diff", *f, *b, state=False)
    for f in ([], ["-p", "--raw"], ["--stat"], ["--numstat", "--summary"], ["-U0"], ["--exit-code"], ["--quiet"]):
        for b in ([], ["--cached"], ["HEAD"]): t("diff", *f, *b, state=False)
        t("diff-files", *f, state=False)
    t("checkout", "-b", "during"); t("checkout", "-b", "during2", "HEAD~1")
if section("safer"):
    t = Twin(); t.commit("m", g__h="yy\n"); t.both("rm", "-q", "g/h"); t.both("checkout", "-q", "-b", "f"); t.commit("f", g="file\n"); t.both("rm", "-q", "g"); t.write("g/h", "mine\n"); t.both("add", "g/h"); r = sh(B, ["checkout", "main"], t.b); check(r.returncode == 1 and b"\tg/h\n" in r.stderr and open(t.b + "/g/h").read() == "mine\n", "a staged file under a former file stays", r)
    t = Twin(); t.both("commit", "-q", "--allow-empty", "-m", "e")
    for a in (["checkout", "--", "."], ["checkout", "."], ["checkout", "HEAD", "--", "."], ["restore", "."], ["restore", "-S", "."], ["restore", "-S", "-W", "."], ["restore", "-s", "HEAD", "--overlay", "."]): t(*a, err=True)
    t = Twin(); t.commit("m", d__4="4\n", top="1\n"); t.both("branch", "o"); t.both("checkout", "-q", "o"); t.both("rm", "-q", "d/4"); t.commit("o"); t.both("sparse-checkout", "set", "--no-cone", "/*"); t.write("d/4", "mine\n"); r = sh(B, ["checkout", "main"], t.b); check(r.returncode == 1 and open(t.b + "/d/4").read() == "mine\n", "an untracked file stays in a sparse checkout", r)
if section("content"):
    t = Twin(); t.write(".gitattributes", "*.crlf text eol=crlf\n"); t.write("x.crlf", "1\n2\n"); t.commit("a"); t.both("branch", "o"); t.write(".gitattributes", ""); t.do(lambda d: open(d + "/x.crlf", "w").write("1\n2\n3\n")); t.commit("b"); t("checkout", "o"); t("checkout", "main"); t("checkout", "o"); t.do(lambda d: os.unlink(d + "/x.crlf")); t("checkout", "--", "x.crlf"); t("reset", "--hard", "main")
    t.write(".gitattributes", "*.i ident\n*.u working-tree-encoding=UTF-16LE\n*.t text=auto\n"); t.write("z.i", "$Id$\n"); t.do(lambda d: open(d + "/w.u", "wb").write("h\u00e9\n".encode("utf-16-le"))); t.write("m.t", "1\n"); t.commit("ident"); t("checkout", "o"); t("checkout", "main"); t("diff"); t.write("z.i", "$Id: mine $\n2\n"); t("diff"); t("checkout", "o"); t("checkout", "--", "z.i"); t("checkout", "o"); t("checkout", "-f", "main")
    up = "tr a-z A-Z"; t.both("config", "filter.up.smudge", up); t.both("config", "filter.up.clean", "tr A-Z a-z"); t.write(".gitattributes", "*.f filter=up\n*.g filter=none\n"); t.write("x.f", "A\n"); t.write("x.g", "a\n"); t.commit("filter")
    t("checkout", "o", err=True); t("checkout", "main", err=True); t("diff"); t.write("x.f", "a\n"); time.sleep(1.1); t("diff"); t("diff-files"); t("checkout", "o", err=True); t("reset", "--hard"); t.write("x.f", "Q\n"); t("diff"); t("diff", "HEAD~1"); t("checkout", "o", err=True); t("checkout", "-b", "n1", err=True); t("restore", "x.f", err=True); t("restore", "-s", "HEAD~1", "."); t("reset", "--hard", "o"); t("reset", "--hard", "main"); t("worktree", "add", "../wf")
    # Failing filters, required or not, and one that is not there.
    for req in ("false", "true"):
        for bad in ("exit 3", "nosuchprogram", "false", "cat; exit 1"):
            t = Twin(); t.write(".gitattributes", "*.f filter=bad\n"); t.write("x.f", "a\n"); t.commit("a"); t.both("rm", "-q", "x.f"); t.commit("b"); t.both("config", "filter.bad.smudge", bad); t.both("config", "filter.bad.required", req); t("checkout", "HEAD~1", state=req == "false")
            x, y = [re.sub(rb"(?m)^(sh: |/bin/sh: |.*nosuchprogram.*(not found|No such file)).*\n|^Note: [^$]*advice.detachedHead to false\n\n|cannot (fork to )?run.*\n", b"", z.stderr) for z in t.last]; check(x == y, "failing filter", req, bad, x, "ours:", y)
            if req == "false": t("checkout", "main")
    # The long-running kind, as git-lfs has it. It notes what it is asked.
    server = T + "/filter.py"; open(server, "w").write(FILTER)
    for mode in ("good", "error", "abort", "die", "late"):
        t = Twin(); t.do(lambda d: open(d + "/../log", "w").close()); t.write(".gitattributes", "*.f filter=lfs\n"); t.commit("a", x__f="0")
        for d in (t.g, t.b): sh("git", ["config", "filter.lfs.process", f"python3 -I {server} {mode} {d}/../log"], d)
        t.both("branch", "o"); t.write("x.f", "one\n"); t.write("d/y.f", "two " * 40000); t.both("add", "-A", ok=False); t.both("commit", "-q", "-m", "b", ok=False); asked = lambda d: "".join(l for l in open(d + "/../log") if "=smudge" in l); same = lambda n: check(asked(t.g) == asked(t.b), "filter log", mode, n, asked(t.g)[-600:], "ours:", asked(t.b)[-600:])
        for a in (["checkout", "o"], ["checkout", "main"], ["reset", "--hard", "HEAD~1"], ["reset", "--hard", "main@{1}"], ["checkout", "main", "--", "x.f"], ["checkout", "-f", "main"], ["checkout", "--", "d"], ["restore", "-s", "main", "x.f"]): t(*a, err=mode != "die" and (a[0] != "checkout" or a[1] != "o")); same(" ".join(a))
        t.do(lambda d: os.unlink(d + "/x.f") if os.path.exists(d + "/x.f") else None); t("checkout", "--", "x.f"); same("again")
    # A clone has no filters of its own; those of the user run.
    t = Twin(); t.write(".gitattributes", "*.f filter=up\n"); t.commit("a", x__f="0"); t.write("x.f", "abc\n"); t.write(".gitconfig", "[filter \"up\"]\n\tsmudge = echo no\n"); t.commit("b"); os.makedirs(T + "/xdg/git", exist_ok=True)
    for given in ("", f"[filter \"up\"]\n\tsmudge = {up}\n", f"[filter \"up\"]\n\tsmudge = {up}; exit 1\n", f"[filter \"up\"]\n\tsmudge = exit 1\n\trequired\n"):
        g = T + "/given"; open(g, "w").write(given); old = ENV["GIT_CONFIG_GLOBAL"]; ENV["GIT_CONFIG_GLOBAL"] = g; x, y = [sh(p, ["clone", "-q", t.b, f"{t.base}/c{i}"], t.base) for i, p in enumerate(("git", B))]; ENV["GIT_CONFIG_GLOBAL"] = old
        check(x.returncode == y.returncode and (x.returncode or walk(t.base + "/c0") == walk(t.base + "/c1")), "clone with", given, x, y)
        for i in "01": shutil.rmtree(t.base + "/c" + i, ignore_errors=True)
    s = Twin(); s.commit("m", f="1\n"); c = s.both("rev-parse", "HEAD"); t = Twin(); t.commit("a", f="1\n"); t.both("branch", "o"); t.both("update-index", "--add", "--cacheinfo", f"160000,{c},sub"); t.both("commit", "-q", "-m", "s"); t.do(lambda d: os.makedirs(d + "/sub", exist_ok=True)); t("checkout", "o"); t("checkout", "main"); t.write("sub/mine", "keep\n"); t("checkout", "o"); t("checkout", "-f", "main"); t("diff", "HEAD"); t("reset", "--hard")

def randomly(seed, steps):
    random.seed(seed); t = Twin(); names = ["a", "b", "c", "d/a", "d/b", "d/e/f", "g", "g/h", "i j", "k"]
    def edit(d):
        for _ in range(random.randrange(1, 4)):
            p = f"{d}/{random.choice(names)}"; k = random.randrange(8)
            try:
                if k == 0 and os.path.lexists(p): shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.unlink(p)
                elif k == 1 and os.path.isfile(p) and not os.path.islink(p): os.chmod(p, random.choice([0o755, 0o644]))
                elif k == 2:
                    if not os.path.lexists(p): os.makedirs(os.path.dirname(p), exist_ok=True); os.symlink(random.choice(names), p)
                else:
                    if os.path.islink(p): os.unlink(p)
                    if os.path.isdir(p):
                        if k == 3: shutil.rmtree(p)
                        else: continue
                    q = os.path.dirname(p)
                    if os.path.isfile(q) or os.path.islink(q): os.unlink(q)
                    os.makedirs(q, exist_ok=True); open(p, "w").write("".join(random.choice("xyz\n") for _ in range(random.randrange(12))))
            except OSError: pass
    t.do(edit); t.commit("start"); count = 1
    for i in range(steps):
        k = random.randrange(20); bs = t.both("for-each-ref", "--format=%(refname:short)", "refs/heads").split("\n"); b = random.choice([x for x in bs if x] or ["main"]); r = random.choice([b, b, "HEAD", f"{b}~1", "HEAD~1", "-"]); fl = random.choice(names + ["d", ".", "g"])
        if k < 5: t.do(edit); continue
        if k == 5: t.both("add", "-A", ok=False); continue
        if k == 6: t.both("add", "--", fl, ok=False); continue
        if k == 7: t.both("add", "-A"); t.both("commit", "-q", "--allow-empty", "-m", f"c{i}", ok=False); continue
        a = {8: ["checkout", r], 9: ["checkout", r], 10: ["checkout", "-b", f"n{i}", *([] if r == "-" else [r])], 11: ["checkout", "-f", r], 12: ["checkout", *([] if r == "-" else [r]), "--", fl], 13: ["restore", *random.choice([[], ["-S"], ["-S", "-W"], ["-s", b], ["-s", b, "-S", "-W"]]), "--", fl], 14: ["reset", random.choice(["--soft", "--mixed", "--hard", "--keep", "--merge"]), *([] if r == "-" else [r])],
             15: ["reset", "-q", *([] if r == "-" else [r]), "--", fl], 16: ["switch", random.choice([["-d"], [], ["-f"]])[0] if random.random() < .5 and False else "-q", b], 17: ["branch", random.choice(["-m", "-M", "-c"]), b, f"r{i % 3}"], 18: ["branch", random.choice(["-d", "-D"]), b], 19: ["diff", *random.choice([[], ["--cached"], ["HEAD"], [b, "--"]])]}[k]
        t.unsupported = False
        # git silently overwrites a staged file whose folder is a file in HEAD; bgit refuses (see "safer"). Not part of the comparison.
        old = set(t.both("ls-tree", "-r", "-z", "--name-only", "HEAD", ok=False).split("\0")); new = [x for x in t.both("ls-files", "-z").split("\0") if x]
        if a[0] in ("checkout", "switch", "reset") and any(x not in old and any(x[:j] in old for j in range(len(x)) if x[j] == "/") for x in new): t.both("commit", "-q", "-m", f"s{i}", ok=False)
        if not t(*a, tag=f"[{seed}.{i}] "): break
        count += 1
    return t
if section("random"):
    for seed in [int(x) for x in os.environ["SEED"].split(",")] if "SEED" in os.environ else range(int(os.environ.get("SEEDS", 0)) or (12 if QUICK else 150)): randomly(seed, 40)
if section("sparse"):
    X = "sparse-checkout"
    def patterns(t):
        """What the command leaves beside the repository."""
        for n in ("info/sparse-checkout", "config.worktree", "config"):
            x, y = [open(d + "/.git/" + n).read() if os.path.exists(d + "/.git/" + n) else None for d in (t.g, t.b)]; check(x == y, n, x, "ours:", y)
        x, y = [sh("git", ["ls-files", "-t"], d).stdout for d in (t.g, t.b)]; check(x == y, "skip-worktree", x, "ours:", y)
    def big():
        t = Twin(); t.commit("one", top="1\n", a__1="1\n", a__b__2="2\n", a__b__c__3="3\n", a__z__9="9\n", d__4="4\n", d__e__5="5\n"); t.write("x y/6", "6\n"); t.write(".gitignore", "*.o\n"); t.commit("two"); t.both("branch", "o"); t.both("checkout", "-q", "o"); t.write("a/b/2", "other\n"); t.write("n/new", "n\n"); t.both("rm", "-q", "d/4"); t.write("top", "other\n"); t.commit("three"); t.both("checkout", "-q", "main"); return t
    t = big()
    def go(*a, **k): t(*a, err=k.pop("err", True), **k); patterns(t)
    for a in (["list"], ["reapply"], ["add", "a"], ["init"], ["list"], ["set", "a/b"], ["list"], ["add", "d"], ["list"], ["set", "a/b", "a/b/c", "a//b/", "d/e", "nothere"], ["list"], ["set", "/a"], ["set", "!a"], ["set", "a*"], ["set", "top"], ["set", "--skip-checks", "top", "w*"], ["list"], ["set"], ["add"], ["list"], ["set", "--no-cone", "a/*", "!a/b/", "/top"], ["list"], ["add", "/x y/", "*5"], ["list"], ["reapply"], ["set", "--no-cone"], ["set", "--no-cone", "top"], ["set", "--cone", "a"], ["init", "--no-cone"], ["init", "--cone"], ["disable"], ["disable"], ["list"], ["init"], ["disable"], ["set", "d"]): go(X, *a)
    go(X, "set", "--stdin", inp=b"a/b\n\"x y\"\n"); go(X, "add", "--stdin", inp=b"d\n"); go(X, "check-rules", inp=b"a/1\na/z/9\nd/x\nq\n"); go(X, "set", "e", cwd="d"); go(X, "add", "../a/b", cwd="d"); go(X, "set", "--no-cone", "e", cwd="d")
    # Moving about, with files that are in the way or changed.
    for style in (["set", "a/b"], ["set", "d"], ["set", "--no-cone", "/top", "/n/", "d/*"], ["init"]):
        t = big(); go(X, *style); e = dict(err=False)
        for a in (["checkout", "o"], ["checkout", "main"], ["checkout", "-f", "o"], ["reset", "--hard", "main"], ["reset", "o"], ["reset", "--hard"], ["reset", "--hard", "main"], ["checkout", "o", "--", "a"], ["reset", "--hard"], ["checkout", "--", "a"], ["restore", "."], ["restore", "-s", "o", "-SW", "."], ["reset", "--hard"], ["switch", "-c", "k", "o"], ["switch", "main"], ["branch", "-D", "k"], ["diff"], ["diff", "o", "--name-status"], ["reset", "--soft", "o"], ["reset", "--hard", "main"], ["reset", "--keep", "o"], ["reset", "--merge", "main"]): go(*a, **e)
        t.write("d/4", "mine\n"); t.write("a/b/c/3", "mine\n"); go("diff", "--name-only", **e); go(X, "reapply"); go("checkout", "o"); go("checkout", "-b", "l1", **e); t.both("reset", "-q", "--hard"); go(X, "reapply"); go("checkout", "main", **e); t.write("n/new", "in the way\n"); go("checkout", "o", **e); go("checkout", "-f", "o", **e); go(X, "add", "n") if "--no-cone" not in style else None; go(X, "disable"); go("checkout", "-f", "main", **e)
        t.write("a/loose", "u\n"); t.write("a/x.o", "o\n"); t.write("d/e/y.o", "o\n"); go(X, "set", "--cone", "x y"); go(X, "set", "--cone", "a"); go(X, "disable")
    # Conflicts, linked worktrees, settings that move.
    t = big(); t.both("config", "core.bare", "false"); t.both("checkout", "-q", "-b", "c1"); t.write("a/1", "x\n"); t.commit("c1"); t.both("checkout", "-q", "-b", "c2", "main"); t.write("a/1", "y\n"); t.commit("c2"); t.both("merge", "c1", ok=False); go(X, "set", "d"); t.both("reset", "-q", "--hard"); go(X, "reapply")
    t.both("worktree", "add", "-q", "../w1"); go(X, "set", "a", cwd="../w1", err=False); go(X, "list", cwd="../w1"); go(X, "list"); check(walk(t.g + "/../w1") == walk(t.b + "/../w1"), "linked", walk(t.g + "/../w1").keys(), walk(t.b + "/../w1").keys())
    for seed in range(8 if QUICK else 80):
        random.seed(seed); t = big(); names = ["top", "a/1", "a/b/2", "a/b/c/3", "a/z/9", "d/4", "d/e/5", "n/new", "a/loose", "q"]
        for i in range(25):
            k = random.randrange(10); b = random.choice(["main", "o"]); w = random.sample(["a", "a/b", "a/b/c", "d", "d/e", "x y", "n"], random.randrange(4))
            if k < 2: p = random.choice(names); t.write(p, f"{random.randrange(3)}\n"); continue
            if k == 2: p = random.choice(names); t.do(lambda d: os.path.exists(d + "/" + p) and os.unlink(d + "/" + p)); continue
            if k == 3: t.both("reset", "-q", "--hard"); continue
            a = {4: [X, "set", "--cone", *w], 5: [X, "set", "--no-cone", *(random.sample(["/*", "!/a/", "/a/b/", "*4", "!/d/*", "n", "top"], 3))], 6: [X, random.choice(["reapply", "reapply", "disable"])], 7: ["checkout", b], 8: ["checkout", b], 9: random.choice([["checkout", "-f", b], ["reset", "--hard", b]])}[k]
            # git says that it leaves an untracked file alone, and overwrites it (see "safer"); bgit refuses.
            if k > 6: there = set(t.both("ls-tree", "-r", "-z", "--name-only", b).split("\0")) & {x[3:] for x in t.both("status", "--porcelain", "-z", "-uall").split("\0") if x[:2] == "??"}; t.do(lambda d: [os.unlink(d + "/" + x) for x in there])
            if not t(*a, err=k < 7, tag=f"[{seed}.{i}] "): break
            patterns(t)
if section("kill"):
    # Stopped at any moment: nothing that git knew or that the user had not committed is lost, and the command can be repeated.
    t = Twin(); t.do(lambda d: [open(f"{d}/f{i}", "w").write(f"{i}\n" * 50) for i in range(400)]); t.commit("a"); t.both("branch", "o"); t.do(lambda d: [open(f"{d}/f{i}", "w").write(f"{i} new\n" * 50) for i in range(400)]); t.commit("b"); t.write("keep/me", "untracked\n"); t.write("o1", "x")
    n = 15 if QUICK else 120; hit = 0
    for i in range(n):
        d = t.b; to = "o" if sh("git", ["symbolic-ref", "HEAD"], d).stdout.strip().endswith(b"main") else "main"; before = sh("git", ["for-each-ref"], d).stdout
        p = subprocess.Popen([B, "checkout", "-q", to], cwd=d, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(random.random() * 0.06); p.send_signal(signal.SIGKILL); p.wait()
        if p.returncode: hit += 1
        lock = d + "/.git/index.lock"
        for l in (lock, d + "/.git/HEAD.lock"):
            if os.path.exists(l): os.unlink(l)
        check(sh("git", ["for-each-ref"], d).stdout == before and open(d + "/keep/me").read() == "untracked\n" and sh("git", ["fsck"], d).returncode == 0, "after a kill"); r = sh("git", ["symbolic-ref", "HEAD"], d); check(r.stdout.strip() in (b"refs/heads/main", b"refs/heads/o"), "HEAD", r)
        r = sh(B, ["checkout", "-f", to], d); check(r.returncode == 0 and sh("git", ["status", "--porcelain"], d).stdout == b"?? keep/\n?? o1\n", "repeated", r.stderr, sh("git", ["status", "--porcelain"], d).stdout)
    print(f"   killed while running: {hit} of {n}")
if section("unwritable"):
    # A link without a target cannot be made; everything else goes on.
    t = standard(); e = dict(err=True); ids = []
    for d in (t.g, t.b):
        blob = lambda x: sh("git", ["hash-object", "-w", "--stdin"], d, x).stdout.decode().strip()
        T2 = sh("git", ["mktree"], d, f"120000 blob {blob(b'')}\tl\n100644 blob {blob(b'z')}\tz\n100644 blob {blob(b'a')}\ta\n".encode()).stdout.decode().strip(); C = sh("git", ["commit-tree", "-p", "HEAD", "-m", "b", T2], d).stdout.decode().strip(); sh("git", ["branch", "odd", C], d)
    t("checkout", "odd", **e); t("checkout", "main", **e); t("reset", "--hard", "odd", **e); t.both("reset", "-q", "--hard"); t("checkout", "odd", "--", ".", **e); t.both("reset", "-q", "--hard"); t("restore", "-s", "odd", "l", "z", **e); t.both("reset", "-q", "--hard"); t("switch", "--detach", "odd", **e); t("switch", "side", **e); t("checkout", "-f", "odd", **e); t("reset", "--hard", **e)
if section("sparse-abort"):
    # A conflict outside the patterns.
    for a in (["merge", "--abort"], ["reset", "--merge"], ["reset", "--hard"], ["reset"], ["checkout", "-f"]):
        t = standard(); t.commit("m", d__x="mine\n"); t.both("sparse-checkout", "set", "e"); t.both("merge", "side", ok=False); t(*a, err=True); t("status", "--short", state=False)
if section("undo"):
    # What the index remembers of a resolved conflict goes when HEAD moves to another tree, and stays when that is refused or nothing moves.
    def fresh():
        t = Twin(); t.commit("1", q="1\n"); t.both("checkout", "-q", "-b", "s"); t.commit("2", q="2\n"); t.both("checkout", "-q", "-b", "t"); t.commit("z", z="4\n"); t.both("checkout", "-q", "main"); t.commit("9", q="9\n")
        t.both("merge", "s", ok=False); t.write("q", "5\n"); t.both("add", "q"); t.both("commit", "-q", "-m", "m"); t.both("branch", "same")
        for d in (t.g, t.b):
            c = sh("git", ["commit-tree", "t^{tree}", "-p", "HEAD", "-m", "ff"], d).stdout.decode().strip(); sh("git", ["branch", "ff", c], d)
            check(sh("git", ["ls-files", "--resolve-undo"], d).stdout != b"", "undo", "no records to begin with")
        return t
    for a in (["checkout", "-q", "t"], ["checkout", "-q", "same"], ["checkout", "-b", "new"], ["checkout", "-q", "--detach"], ["checkout", "-q", "-f", "t"], ["merge", "-q", "--no-edit", "t"], ["merge", "-q", "--ff-only", "ff"], ["cherry-pick", "t"], ["reset", "-q", "--hard", "s"], ["reset", "-q", "--keep", "s"], ["reset", "-q", "--merge", "s"]):
        t = fresh(); t(*a); check(t.last[0].returncode == 0, "undo", a, "failed", t.last[0].stderr)
    t = fresh(); t.write("q", "local\n"); t("checkout", "s", err=True)
if section("autostash"):
    for x in ([], ["-f"]): t = standard(); t.both("merge", "--no-commit", "side"); t("checkout", *x, err=True); t = standard(); t.commit("m", d__x="mine\n"); t.both("merge", "side", ok=False); t("checkout", *x, err=True)
    for a in (["reset", "--hard"], ["reset"], ["checkout", "-f", "side"], ["reset", "--merge"], ["switch", "-f", "side"]):
        t = standard(); t.commit("m", d__x="mine\n"); t.write("b", "local\n"); t.both("merge", "--autostash", "side", ok=False); t(*a, err=True); t.both("stash", "list"); check(sh("git", ["stash", "list"], t.g).stdout == sh("git", ["stash", "list"], t.b).stdout, "stash", a)
finish()
