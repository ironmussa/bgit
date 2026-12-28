#!/usr/bin/env python3
"""upload-pack and receive-pack: talked to packet by packet, and with git and bgit on both sides, over local processes and `git http-backend`. BGIT names the program.
usage: serve_test.py [--quick] [--no-build] [--seed=N] [wire|push|hidden|hostile|bitmaps|pairs|http|proxy ...]"""
import os, random, re, shutil, socket, struct, subprocess, sys, threading, time, zlib, hashlib
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.abspath(os.environ.get("BGIT", H + "/bin/bgit")); T = os.environ.get("SERVE_WORK", H + "/work/net/s"); Q = "--quick" in sys.argv; ONLY = [a for a in sys.argv[1:] if a[0] != "-"]
if "BGIT" not in os.environ and "--no-build" not in sys.argv and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H).returncode: sys.exit(1)
E = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "BGIT")) and not k.lower().endswith("_proxy") and k != "SSH_ASKPASS"}
E.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "HOME": T, "XDG_CONFIG_HOME": T + "/none", "TZ": "UTC", "LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0", **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@x"), ("DATE", "1700000000 +0000"))}})
subprocess.run(["chmod", "-R", "u+w", T], capture_output=True); shutil.rmtree(T, ignore_errors=True); os.makedirs(T + "/x"); n = bad = seq = 0; Z = "0" * 40; ONE = "1" * 40
def run(*c, d=T, inp=None, env={}, t=240):
    assert os.path.realpath(d).startswith(os.path.realpath(T)), d
    try: return subprocess.run(c, cwd=d, env={**E, **({"GIT_CEILING_DIRECTORIES": T} if c[0] == "git" else {}), **env}, input=inp, stdin=None if inp is not None else subprocess.DEVNULL, capture_output=True, timeout=t)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(c, 999, b"", b"timeout")
def git(d, *c, **k):
    r = run("git", *c, d=d, **k)
    if r.returncode: raise SystemExit(f"git {c} in {d}: {r.stderr.decode()}")
    return r.stdout.decode("utf-8", "surrogateescape").strip()
def ok(name, x, *info):
    global n, bad
    n += 1
    if not x: bad += 1; print("FAIL", name, *[str(i)[:900] for i in info], sep="\n   ", flush=True)
    return x
def part(p): return not ONLY or p in ONLY
def gd(d): return d + "/.git" if os.path.isdir(d + "/.git") else d
def fresh(p):
    global seq
    seq += 1; return f"{T}/x/{p}{seq}"
def put(p, s, mode=0o644): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(s); os.chmod(p, mode)
def files(d):
    r = {}
    for a, _, fs in os.walk(gd(d)):
        for f in fs: r[os.path.relpath(os.path.join(a, f), gd(d))] = open(os.path.join(a, f), "rb").read()
    return r
# ---- packets
def pk(x):
    if x in (0, 1, 2): return b"%04x" % x
    if isinstance(x, str): x = x.encode()
    return b"%04x" % (len(x) + 4) + x
def split(d):
    r = []; i = 0
    while i < len(d):
        try: k = int(d[i:i + 4], 16)
        except ValueError: r.append(b"RAW" + d[i:]); break
        if k < 4: r.append(k); i += 4
        else: r.append(d[i + 4:i + k]); i += k
    return r
def objects(pack, repo):
    """The ids in a pack that may be thin."""
    d = fresh("ids"); shutil.copytree(repo, d); r = run("git", "index-pack", "--stdin", "--fix-thin", d=d, inp=pack)
    if r.returncode: return "bad pack " + r.stderr.decode()
    idx = f"{d}/{'' if d == gd(d) else '.git/'}objects/pack/pack-{r.stdout.split()[-1].decode()}.idx"
    v = sorted(l.split()[1].decode() for l in subprocess.run(["git", "show-index"], stdin=open(idx, "rb"), capture_output=True, env=E, cwd=T).stdout.splitlines() if int(l.split()[0]) < len(pack) - 20); shutil.rmtree(d); return v
def norm(out, repo, nested=False):
    """The answer without what may differ: the server's name, progress, and how the pack is cut. The bytes of side band 2 come back joined."""
    r = []; band = {1: b"", 2: b""}
    def end():
        for k in (2, 1):
            v = band[k]; band[k] = b""
            if k == 1 and v[:4] == b"PACK": r.append(("pack", objects(v, repo) if repo else len(v) > 0))
            elif k == 1 and v: r.append(("report", split(v)))
            elif v: r.append(("said", b"".join(l for l in re.findall(rb"[^\r\n]*[\r\n]|[^\r\n]+", v) if not re.match(rb"(Enumerating|Counting|Compressing|Total|Unpacking|Resolving)[ :]", l))))
    banded = False
    for x in split(out):
        if isinstance(x, bytes) and x[:1] in (b"\1", b"\2", b"\3"):
            banded = True
            if x[0] == 3: r.append(x)
            else: band[x[0]] += x[1:]
            continue
        if banded: end(); banded = False
        if isinstance(x, bytes):
            if x[:7] == b"RAWPACK": x = ("pack", objects(x[3:], repo) if repo else True)
            else: x = re.sub(rb"agent=\S+", b"agent=", x)
        if x == b"object-info\n": continue
        r.append(x)
    end(); return [x for x in r if x != ("said", b"")]
def gap(x, y):
    """Where two answers part."""
    for a, b in zip([*x, None], [*y, None]):
        if a == b: continue
        if isinstance(a, tuple) and isinstance(b, tuple) and a[0] == b[0] == "pack" and isinstance(a[1], list) and isinstance(b[1], list): return f"pack: git also has {[i for i in a[1] if i not in b[1]]}, bgit also has {[i for i in b[1] if i not in a[1]]}"
        return f"git {str(a)[:300]}, bgit {str(b)[:300]}"
def fewer(x, y, repo):
    """`y` with the pack of `x` if it only lacks trees and files, which the client has already: bgit looks at more of them than git."""
    p = [i[1] for i in (*x, *y) if isinstance(i, tuple) and i[0] == "pack" and isinstance(i[1], list)]
    if len(p) != 2 or not set(p[1]) <= set(p[0]) or any(git(repo, "cat-file", "-t", i) == "commit" for i in set(p[0]) - set(p[1])): return y
    return [("pack", p[0]) if isinstance(i, tuple) and i[0] == "pack" else i for i in y]
def serve(prog, svc, repo, pkts, raw=b"", v=None, opts=(), cfg=(), t=30):
    c = [prog]
    for k in cfg: c += ["-c", k]
    return run(*c, svc, *opts, repo, inp=(pkts if isinstance(pkts, bytes) else b"".join(pk(x) for x in pkts)) + raw, env={"GIT_PROTOCOL": f"version={v}"} if v else {}, t=t)
def words(b): return re.sub(rb"(?m)^(error|fatal): git upload-pack: not our ref", b"X: not our ref", re.sub(rb"(?m)^(Enumerating|Counting|Compressing|Total) .*\n?|[^\n]*\r", b"", b)).replace(b"line length character: ", b"line length ").replace(b"line length 0003", b"line length 3").replace(b"\n\n", b"\n")

def base():
    r = T + "/base"; run("git", "init", "-q", "-b", "main", r)
    for i in range(1, 6): put(f"{r}/f", "".join(f"line {j} of {i if j == i else 0}\n" for j in range(60))); put(f"{r}/d{i % 2}/g", f"{i}\n"); git(r, "add", "-A"); git(r, "commit", "-qm", f"c{i}", env={"GIT_COMMITTER_DATE": f"{1600000000 + i * 1000} +0000"})
    git(r, "checkout", "-q", "-b", "side", "main~2"); put(r + "/s", "s\n"); git(r, "add", "-A"); git(r, "commit", "-qm", "s", env={"GIT_COMMITTER_DATE": "1600009000 +0000"}); git(r, "checkout", "-q", "main"); git(r, "merge", "-q", "-m", "merge", "side", env={"GIT_COMMITTER_DATE": "1600010000 +0000"})
    git(r, "tag", "-am", "t", "t", "main~1"); git(r, "tag", "-am", "tt", "tt", "t"); git(r, "tag", "l", "main~2"); git(r, "symbolic-ref", "refs/heads/sym", "refs/heads/main"); git(r, "branch", "old", "main~3"); return r

CAPS = "multi_ack_detailed side-band-64k thin-pack ofs-delta no-progress"
def wire(r):
    c = {k: git(r, "rev-parse", v) for k, v in dict(m="main", a="main~1", b="main~2", c="main~3", s="side", t="t", tt="tt", tree="main:", blob="main:f", oldtree="main~4:").items()}
    clone = lambda i, caps=CAPS: [f"want {i} {caps}\n", 0, "done\n"]; many = ["uploadpack.allowReachableSHA1InWant=1"]; allw = ["uploadpack.allowAnySHA1InWant=1"]; hid = ["uploadpack.hideRefs=refs/heads/old", "transfer.hideRefs=refs/tags"]
    S = [("adv", [0], {}), ("clone", clone(c["m"]), {}), ("two wants", [f"want {c['m']} {CAPS}\n", f"want {c['s']}\n", 0, "done\n"], {}), ("twice", [f"want {c['m']} {CAPS}\n", f"want {c['m']}\n", 0, "done\n"], {}), ("old side band", clone(c["m"], "side-band"), {}), ("no side band", clone(c["m"], "ofs-delta"), {}), ("tag", clone(c["tt"]), {}), ("with tags", clone(c["m"], CAPS + " include-tag"), {}), ("tags of old", clone(c["c"], CAPS + " include-tag"), {}),
         ("not a tip", clone(c["a"]), {}), ("missing", clone(ONE), {}), ("missing, any", clone(ONE), dict(cfg=allw)), ("not a tip, reachable", clone(c["a"]), dict(cfg=many)), ("tree, reachable", clone(c["tree"]), dict(cfg=many)), ("old tree, reachable", clone(c["oldtree"]), dict(cfg=many)), ("blob, any", clone(c["blob"]), dict(cfg=allw)), ("any off again", clone(c["a"]), dict(cfg=many + ["uploadpack.allowAnySHA1InWant=0"])),
         ("hidden", clone(c["tt"]), dict(cfg=hid)), ("hidden, tip", clone(c["tt"]), dict(cfg=hid + ["uploadpack.allowTipSHA1InWant=1"])), ("adv, tip", [0], dict(cfg=hid + ["uploadpack.allowTipSHA1InWant=1"])), ("adv, shown again", [0], dict(cfg=["transfer.hideRefs=refs/heads/", "transfer.hideRefs=!refs/heads/main", "transfer.hideRefs=^refs/tags/t"]))]
    for a in ("want xx\n", "hello\n", "filter blob:none\n", "deepen 0\n", "deepen -1\n", "deepen x\n", "deepen\n", "deepen-since x\n", "deepen-not nope\n", "deepen-not main\n", "shallow xx\n", f"shallow {c['tree']}\n", f"shallow {ONE}\n"): S.append(("line " + a.strip()[:20], [f"want {c['m']} {CAPS}\n", a, 0, "done\n"], {}))
    S += [("first " + a.strip()[:20], [a, 0], {}) for a in ("want xx\n", "hello\n", "have " + c["m"] + "\n")]
    S += [("junk instead of have", [f"want {c['m']} {CAPS}\n", 0, "hello\n", "done\n"], {}), ("bad have", [f"want {c['m']} {CAPS}\n", 0, "have xx\n", "done\n"], {}), ("ends early", [f"want {c['m']} {CAPS}\n", 0], {}), ("ends in wants", [f"want {c['m']} {CAPS}\n"], {}), ("cut", b"0032want", {}), ("bad length", b"zzzz", {}), ("length 3", b"0003", {}), ("nothing", b"", {}), ("delim", [1], {})]
    for mode in ("", "multi_ack", "multi_ack_detailed", "multi_ack_detailed no-done"):
        w = [f"want {c['m']} {mode} side-band-64k ofs-delta no-progress\n", 0]; h = lambda *v: [f"have {x}\n" for x in v]
        for name, v in [("a", h(ONE) + [0] + h(c["c"], c["b"]) + [0] + h("2" * 40, c["c"]) + [0, "done\n"]), ("b", h(ONE) + ["done\n"]), ("c", h(c["b"], ONE, c["s"]) + [0, "done\n"]), ("d", h(c["c"], c["c"]) + [0] + h(ONE) + [0, "done\n"]), ("e", h(c["t"]) + [0, "done\n"])]: S.append((f"haves {name} {mode}", w + v, {}))
        S += [(f"stateless {mode}", w + h(ONE, c["b"], c["a"]) + [0], dict(opts=["--stateless-rpc"])), (f"stateless none {mode}", w + h(ONE) + [0], dict(opts=["--stateless-rpc"])), (f"stateless all {mode}", w + h(c["b"], c["a"]) + [0], dict(opts=["--stateless-rpc"])), (f"stateless done {mode}", w + h(c["b"], c["a"]) + ["done\n"], dict(opts=["--stateless-rpc"]))]
    deep = [["deepen 1"], ["deepen 2"], ["deepen 3"], ["deepen 7"], ["deepen 2147483647"], ["deepen-since 1600003500"], ["deepen-since 5"], ["deepen-not l"], ["deepen-not side"], ["deepen-not t", "deepen-since 1600000500"], ["deepen-since 1600004500", "deepen-not old"]]
    old = [[], [c["m"]], [c["a"], c["s"]], [c["b"]], [c["c"]]]
    for x in deep:
        for o in old if not Q else old[:3]: S.append((f"{' '.join(x)} from {len(o)}", [f"want {c['m']} {CAPS}\n", *[f"shallow {i}\n" for i in o], *[l + "\n" for l in x], 0, *([f"have {c['m']}\n"] if o and o != [c["b"]] else []), "done\n"], {}))
    for k in (1, 2, 5):
        for o in old: S.append((f"deeper by {k} from {len(o)}", [f"want {c['m']} {CAPS} deepen-relative\n", *[f"shallow {i}\n" for i in o], f"deepen {k}\n", 0, *([f"have {c['m']}\n"] if o else []), "done\n"], {}))
    for o in old[1:]: S.append((f"shallow client {len(o)}", [f"want {c['m']} {CAPS}\n", *[f"shallow {i}\n" for i in o], 0, *[f"have {i}\n" for i in o], "done\n"], {}))
    S.append(("deepen twice", [f"want {c['m']} {CAPS}\n", "deepen 1\n", "deepen-not l\n", 0, "done\n"], {}))
    # Version 2.
    def two(name, cmd, args, **k): S.append(("v2 " + name, ["command=" + cmd + "\n", "agent=x\n", "object-format=sha1\n", 1, *[a + "\n" for a in args], 0], dict(v=2, **k)))
    S += [("v1 adv", [0], dict(v=1)), ("v2 adv", [0], dict(v=2)), ("v9", [0], dict(v=9)), ("v2 no command", ["agent=x\n", 0], dict(v=2)), ("v2 bad capability", ["command=ls-refs\n", "foo\n", 0], dict(v=2)), ("v2 two commands", ["command=ls-refs\n", "command=fetch\n", 0], dict(v=2)), ("v2 sha256", ["command=ls-refs\n", "object-format=sha256\n", 0], dict(v=2)), ("v2 no delim", ["command=ls-refs\n", 0], dict(v=2)), ("v2 cut", ["command=ls-refs\n", 1, "peel\n"], dict(v=2)), ("v2 nothing", b"", dict(v=2)), ("v2 bad length", b"zzzz", dict(v=2)), ("v2 twice", ["command=ls-refs\n", 1, "ref-prefix HEAD\n", 0] * 2 + [0], dict(v=2)), ("v2 stateless", ["command=ls-refs\n", 1, "ref-prefix HEAD\n", 0] * 2, dict(v=2, opts=["--stateless-rpc"]))]
    two("ls", "ls-refs", []); two("ls all", "ls-refs", ["peel", "symrefs", "unborn"]); two("ls some", "ls-refs", ["peel", "symrefs", "ref-prefix HEAD", "ref-prefix refs/tags/t"]); two("ls bad", "ls-refs", ["foo"]); two("bad command", "foo", []); two("ls hidden", "ls-refs", ["peel"], cfg=hid)
    F = "fetch"; m = f"want {c['m']}"; np = "no-progress"
    for name, a, k in [("clone", [m, "done"], {}), ("nothing", [], {}), ("only done", ["done"], {}), ("no want", [f"have {c['m']}"], {}), ("no have", [m], {}), ("have", [m, f"have {c['b']}"], {}), ("have none", [m, f"have {ONE}"], {}), ("have some", [m, f"have {ONE}", f"have {c['b']}", f"have {c['a']}", f"have {c['s']}"], {}), ("have other", [m, f"want {c['s']}", f"have {c['a']}"], {}), ("have done", [m, f"have {c['a']}", "done"], {}), ("thin", [m, "thin-pack", "ofs-delta", f"have {c['c']}", "done"], {}), ("wait", [m, f"have {c['a']}", "wait-for-done"], {}),
                       ("missing", [f"want {ONE}", "done"], {}), ("bad want", ["want x", "done"], {}), ("bad line", ["foo", "done"], {}), ("bad have", [m, "have x"], {}), ("deepen", [m, "deepen 1", "done"], {}), ("deepen, haves", [m, f"shallow {c['b']}", "deepen 9", f"have {c['b']}"], {}), ("shallow", [m, f"shallow {c['b']}", f"have {c['b']}", "done"], {}), ("no change", [m, f"shallow {c['m']}", "deepen 1", f"have {c['m']}", "done"], {}), ("deepen 0", [m, "deepen 0", "done"], {}), ("relative", [m, f"shallow {c['m']}", "deepen-relative", "deepen 1", "done"], {}), ("since", [m, "deepen-since 1600003500", "done"], {}), ("not", [m, "deepen-not l", "done"], {}),
                       ("tags", [m, "include-tag", "done"], {}), ("filter", [m, "filter blob:none", "done"], {}), ("by name", ["want-ref refs/heads/main", "done"], {}), ("by name, on", ["want-ref refs/heads/main", "want-ref refs/heads/side", "done"], dict(cfg=["uploadpack.allowRefInWant=1"])), ("by name, missing", ["want-ref refs/heads/nope", "done"], dict(cfg=["uploadpack.allowRefInWant=1"])), ("reachable", [f"want {c['a']}", "done"], dict(cfg=many)), ("any", [f"want {c['blob']}", "done"], dict(cfg=allw))]: two(name, F, [*a[:1], np, *a[1:]] if a and a != ["done"] else a, **k)
    e = T + "/empty"; run("git", "init", "-q", "--bare", "-b", "trunk", e); sh = T + "/shallow"; git(T, "clone", "-q", "--bare", "--depth=2", "file://" + r, sh); det = T + "/detached"; git(T, "clone", "-q", r, det); git(det, "checkout", "-q", "--detach", "main~1")
    more = [(e, "empty adv", [0], {}), (e, "empty ls", ["command=ls-refs\n", 1, "symrefs\n", "unborn\n", 0], dict(v=2)), (e, "empty ls, no HEAD", ["command=ls-refs\n", 1, "unborn\n", "ref-prefix refs/\n", 0], dict(v=2)), (det, "detached", [0], {}), (sh, "shallow server", [0], {}), (sh, "shallow server, clone", ["command=fetch\n", 1, m + "\n", np + "\n", "done\n", 0], dict(v=2)), (sh, "shallow server, deeper", ["command=fetch\n", 1, m + "\n", np + "\n", "deepen 9\n", "done\n", 0], dict(v=2)), (sh, "shallow server, deeper", [f"want {c['m']} {CAPS}\n", "deepen 9\n", 0, "done\n"], {}),
            (r, "only refs", b"", dict(opts=["--http-backend-info-refs"])), (r, "only refs v2", b"", dict(v=2, opts=["--advertise-refs"])), (T + "/nope", "no repository", b"", {}), (r, "strict", b"", dict(opts=["--strict"])), (r + "/.git", "strict on .git", [0], dict(opts=["--strict"])), (r + "/.git/refs", "inside", [0], {}), (r + "/d1", "folder", [0], {})]
    for repo, name, p, k in [(r, *x) for x in S] + more:
        g = serve("git", "upload-pack", repo, p, **k); b = serve(B, "upload-pack", repo, p, **k); x = norm(g.stdout, repo if os.path.isdir(repo) else None); y = norm(b.stdout, repo if os.path.isdir(repo) else None)
        # What is refused when some is sent already: git has begun the answer.
        if "deepe" in name and "from" in name or name == "v2 relative": y = fewer(x, y, repo)
        if g.returncode == 128: x = [i for i in x if i != b"shallow-info\n"]
        ok("wire " + name, (g.returncode, x) == (b.returncode, y), g.returncode, b.returncode, gap(x, y), "asked: " + str(p)[:700], words(g.stderr)[-200:], b.stderr); ok("wire, words " + name, words(g.stderr) == words(b.stderr), g.stderr, b.stderr)
    # Here bgit is stricter: version 2 of git gives any object to anyone.
    for v in (0, 2):
        for w, cfg, good in [(c["a"], [], 0), (c["tree"], [], 0), (c["tt"], hid, 0), (c["tt"], hid + ["uploadpack.allowTipSHA1InWant=1"], 1), (c["a"], ["uploadpack.allowTipSHA1InWant=1"], 0), (c["a"], many, 1), (c["tt"], hid + many, 0), (c["tt"], allw + hid, 1)]:
            p = serve(B, "upload-pack", r, ["command=fetch\n", 1, f"want {w}\n", "done\n", 0] if v else clone(w), v=v, cfg=cfg); ok(f"allowed v{v} {w[:5]} {cfg}", (p.returncode == 0) == bool(good) and (b"PACK" in p.stdout) == bool(good), p.returncode, p.stdout[-200:], p.stderr)
    # git serves these all the same.
    for name, x in [("sha256", clone(c["m"], "object-format=sha256")), ("letters behind an id", [f"want {c['m']}x\n", 0, "done\n"])]: p = serve(B, "upload-pack", r, x); ok("refused, " + name, p.returncode == 128 and b"PACK" not in p.stdout, p.stderr)
    p = subprocess.Popen([B, "upload-pack", "--timeout=1", r], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=E); a = time.time()
    try: code = p.wait(10)
    except subprocess.TimeoutExpired: code = None; p.kill()
    ok("timeout", code == 128 and 0.9 < time.time() - a < 5, code, p.stderr.read()); p.stdin.close()
    if os.geteuid() == 0:
        o = T + "/other"; git(T, "clone", "-q", "--bare", r, o); subprocess.run(["chown", "-R", "1234", o], check=True)
        for cfg in ([], ["safe.directory=" + o], ["safe.directory=*"], ["safe.directory=*", "safe.directory="]):
            for svc in ("upload-pack", "receive-pack"): g = serve("git", svc, o, [0], cfg=cfg); b = serve(B, svc, o, [0], cfg=cfg); ok(f"owner {svc} {cfg}", (g.returncode, g.stderr) == (b.returncode, b.stderr), g.stderr, b.stderr)

RC = "report-status side-band-64k object-format=sha1 agent=x"
def packed(r, *revs, thin=False, ids=None):
    p = run("git", "pack-objects", "--stdout", "-q", *(["--revs"] if ids is None else []), *(["--thin"] if thin else []), d=r, inp=("\n".join(revs if ids is None else ids) + "\n").encode())
    if p.returncode: raise SystemExit(p.stderr)
    return p.stdout
def push(r):
    c = {k: git(r, "rev-parse", v) for k, v in dict(m="main", a="main~1", b="main~2", c="main~3", s="side", t="t", tree="main:", oldt="old").items()}; m = c["m"]; N = "refs/heads/n"
    # Objects that break rules, in a repository of their own.
    w = T + "/bad"; git(T, "clone", "-q", r, w)
    def obj(kind, data): return git(w, "hash-object", "-t", kind, "-w", "--stdin", "--literally", inp=data)
    def com(tree, author="a <a@x> 1 +0000"): return obj("commit", f"tree {tree}\nparent {m}\nauthor {author}\ncommitter a <a@x> 1 +0000\n\nm\n".encode())
    x = obj("blob", b"x"); gm = obj("blob", b'[submodule "a"]\n\tpath = a\n\turl = -evil\n'); en = lambda mode, name, i: mode + b" " + name + b"\0" + bytes.fromhex(i)
    B_ = {"dot git": com(obj("tree", en(b"100644", b".git", x))), "author": com(c["tree"], "a <a@x 1 +0000"), "modules": com(obj("tree", en(b"100644", b".gitmodules", gm))), "zero": com(obj("tree", en(b"0100644", b"q", x))), "tag name": obj("tag", f"object {m}\ntype commit\ntag b ad\ntagger a <a@x> 1 +0000\n\nx\n".encode())}
    new = com(obj("tree", en(b"100644", b"new", x))); newer = obj("commit", f"tree {c['tree']}\nparent {new}\nauthor a <a@x> 1 +0000\ncommitter a <a@x> 1 +0000\n\nnewer\n".encode()); empty = packed(w, "HEAD", "^HEAD"); some = packed(w, newer, "^" + m, thin=True); allp = packed(w, newer)
    big = []; last = m
    for i in range(130): last = git(w, "commit-tree", "-p", last, "-m", f"big {i}", c["tree"]); 
    big = packed(w, last, "^" + m)
    hook = lambda name, body: lambda d: put(f"{gd(d)}/hooks/{name}", "#!/bin/sh\n" + body, 0o755); show = "env | grep -E '^GIT_(DIR|QUAR|OBJ|ALT|PUSH|PREFIX)' | sed 's/incoming-[^ ]*/X/;s/bgit-[^ ]*/X/;s,/[^ ]*x/[a-z]*[0-9]*,R,;s,/\\./,/,g' | sort; pwd | sed 's,.*x/[a-z]*[0-9]*,R,'; "
    both = lambda *h: lambda d: [i(d) for i in h]; conf = lambda **k: [f"receive.{a}={b}" for a, b in k.items()]
    n1 = f"{Z} {m} {N}"; dsym = f"{m} {Z} refs/heads/sym"
    S = [("create", [n1], {}), ("create v2", [n1], dict(caps="report-status-v2 side-band-64k")), ("no side band", [n1], dict(caps="report-status")), ("no report", [n1], dict(caps="x")), ("no report, side band", [n1], dict(caps="side-band-64k")), ("forward", [f"{m} {newer} refs/heads/main"], dict(raw=some)), ("whole pack", [f"{m} {newer} refs/heads/main"], dict(raw=allp)), ("large", [f"{m} {last} refs/heads/main"], dict(raw=big)), ("keep", [f"{m} {newer} refs/heads/main"], dict(raw=some, cfg=conf(unpackLimit=1))), ("keep all", [f"{m} {newer} refs/heads/main"], dict(raw=allp, cfg=["transfer.unpackLimit=1"])),
         ("wrong old", [f"{c['a']} {c['b']} refs/heads/main"], {}), ("rewind", [f"{m} {c['b']} refs/heads/main"], {}), ("exists", [f"{Z} {c['b']} refs/heads/main"], {}), ("same", [f"{m} {m} refs/heads/main"], {}), ("update missing", [f"{m} {c['a']} refs/heads/nope"], {}), ("delete", [f"{c['oldt']} {Z} refs/heads/old"], dict(raw=b"")), ("delete symref", [dsym], dict(raw=b"")), ("delete tag", [f"{c['t']} {Z} refs/tags/t"], dict(raw=b"")), ("delete current", [f"{m} {Z} refs/heads/main"], dict(raw=b"")), ("delete, wrong old", [f"{c['a']} {Z} refs/heads/old"], dict(raw=b"")), ("delete missing", [f"{m} {Z} refs/heads/zip"], dict(raw=b"")), ("delete nothing", [f"{Z} {Z} refs/heads/zip"], dict(raw=b"")), ("delete from nothing", [f"{Z} {Z} refs/heads/old"], dict(raw=b"")), ("delete from unknown", [f"{ONE} {Z} refs/heads/old"], dict(raw=b"")),
         ("missing object", [f"{Z} {ONE} {N}"], {}), ("tree to a branch", [f"{Z} {c['tree']} {N}"], {}), ("tree to a tag", [f"{Z} {c['tree']} refs/tags/tree"], {}), ("missing parts", [f"{Z} {newer} {N}"], dict(raw=packed(w, ids=[newer]))), ("commit without tree", [f"{Z} {new} {N}"], dict(raw=packed(w, ids=[new]))), ("two, one missing", [n1, f"{Z} {ONE} refs/heads/o"], {}), ("twice", [n1, f"{Z} {c['a']} {N}"], {})]
    for name in ["refs/heads/../x", "HEAD", "refs/heads/a..b", "refs/heads/.a", "foo", "refs/x", "refs/heads/", "../../x", "refs/heads/a b", "refs/heads/x.lock", "refs/heads/main/x", "refs/heads", "refs/tags/HEAD", "refs/heads/HEAD", "refs/heads/a\tb", "refs/heads/\u00e9", "/etc/passwd", "refs/../HEAD", "refs/heads//x", "refs/heads/a\x01", "refs/heads/@{u}"]: S.append(("name " + repr(name), [f"{Z} {m} {name}"], {}))
    at = RC + " atomic"; mv = f"{m} {c['b']} refs/heads/main"
    S += [("atomic", [n1, dsym], dict(caps=at)), ("atomic, wrong old", [n1, f"{c['a']} {c['b']} refs/heads/main"], dict(caps=at)), ("atomic, denied", [n1, mv], dict(caps=at, cfg=conf(denyNonFastForwards="true"))), ("atomic, conflict", [f"{Z} {m} refs/heads/z", f"{Z} {m} refs/heads/z/y"], dict(caps=at)), ("conflict", [f"{Z} {m} refs/heads/z", f"{Z} {m} refs/heads/z/y"], {}), ("atomic is off", [n1, f"{c['a']} {c['b']} refs/heads/main"], dict(caps=at, cfg=conf(advertiseAtomic="false"))),
          ("no rewinds", [mv], dict(cfg=conf(denyNonFastForwards="true"))), ("no rewinds, forward", [f"{c['oldt']} {m} refs/heads/old"], dict(cfg=conf(denyNonFastForwards="true"))), ("no rewinds, tag", [f"{c['t']} {c['b']} refs/tags/t"], dict(cfg=conf(denyNonFastForwards="true"))), ("no deletes", [f"{c['oldt']} {Z} refs/heads/old"], dict(raw=b"", cfg=conf(denyDeletes="true"))), ("no deletes, tag", [f"{c['t']} {Z} refs/tags/t"], dict(raw=b"", cfg=conf(denyDeletes="true")))]
    S += [(f"delete current, {v}", [f"{m} {Z} refs/heads/main"], dict(raw=b"", bare=b, cfg=conf(denyDeleteCurrent=v))) for v in ("ignore", "warn", "refuse", "true", "false") for b in (True, False)]
    S += [(f"current, {v}", [mv], dict(bare=False, cfg=conf(denyCurrentBranch=v) if v else [])) for v in ("", "true", "refuse", "false", "ignore", "warn", "updateInstead")] + [("symref to current", [f"{m} {c['a']} refs/heads/sym"], dict(bare=False, pre=lambda d: git(d, "symbolic-ref", "refs/heads/sym", "refs/heads/main")))]
    dirt = lambda s, *a: lambda d: (put(d + "/" + s, "dirt"), a and git(d, *a)); up = conf(denyCurrentBranch="updateInstead")
    S += [("follow, " + name, [f"{m} {new} refs/heads/main"], dict(raw=packed(w, new, "^" + m), bare=False, cfg=up, pre=p)) for name, p in [("clean", None), ("dirty", dirt("f")), ("staged", dirt("f", "add", "f")), ("new file staged", dirt("z", "add", "z")), ("untracked", dirt("u")), ("in the way", dirt("new")), ("touched", lambda d: os.utime(d + "/f", (5, 5))), ("hook", hook("push-to-checkout", "echo $# $1; git read-tree -u -m HEAD $1")), ("hook, no", hook("push-to-checkout", "exit 1"))]]
    un = lambda d: (git(d, "symbolic-ref", "HEAD", "refs/heads/new"), git(d, "rm", "-rfq", "--cached", "."), [shutil.rmtree(p) if os.path.isdir(p) else os.remove(p) for p in (f"{d}/{x}" for x in os.listdir(d) if x != ".git")]); tree = lambda d: (git(d, "branch", "wt"), git(d, "worktree", "add", "-q", d + "-wt", "wt"))
    S += [("follow, unborn", [f"{Z} {m} refs/heads/new"], dict(bare=False, cfg=up, pre=un)), ("follow, not empty", [f"{Z} {m} refs/heads/new"], dict(bare=False, cfg=up, pre=lambda d: git(d, "symbolic-ref", "HEAD", "refs/heads/new"))), ("unborn", [f"{Z} {m} refs/heads/new"], dict(bare=False, pre=un)), ("follow, wrong old", [f"{c['a']} {c['b']} refs/heads/main"], dict(bare=False, cfg=up))]
    S += [(f"worktree, {k}", [x], dict(raw=b"" if Z + " refs" in x else empty, bare=b, pre=tree, cfg=v)) for k, x, v, b in [("current", f"{m} {c['b']} refs/heads/wt", [], False), ("bare", f"{m} {c['b']} refs/heads/wt", [], True), ("delete", f"{m} {Z} refs/heads/wt", [], False), ("follow", f"{m} {c['b']} refs/heads/wt", up, False), ("follow, bare", f"{m} {c['b']} refs/heads/wt", up, True)]]
    three = [n1, f"{c['a']} {c['b']} refs/heads/main", f"{c['oldt']} {Z} refs/heads/old"]
    S += [("pre-receive", three, dict(pre=hook("pre-receive", show + "cat"))), ("pre-receive sees objects", [f"{m} {newer} refs/heads/main"], dict(raw=some, pre=hook("pre-receive", f"git cat-file -t {newer}; git log --oneline -3 {newer}"))), ("pre-receive, no", three, dict(pre=hook("pre-receive", "echo nope; echo err >&2; exit 1"))), ("pre-receive, no, new", [f"{m} {newer} refs/heads/main"], dict(raw=allp, pre=hook("pre-receive", "exit 1"))), ("pre-receive dies", [n1], dict(pre=hook("pre-receive", "kill -9 $$"))), ("pre-receive reads nothing", [n1], dict(pre=hook("pre-receive", "exec 0<&-; exit 0"))),
          ("update", three, dict(pre=hook("update", show + 'echo "$@"'))), ("update, no", [n1, f"{Z} {m} refs/heads/o"], dict(pre=hook("update", "echo $1; [ $1 = refs/heads/o ]"))), ("update, no, atomic", [n1, f"{Z} {m} refs/heads/o"], dict(caps=at, pre=hook("update", "echo $1; [ $1 = refs/heads/o ]"))), ("post", three, dict(pre=both(hook("post-receive", show + "cat; exit 3"), hook("post-update", show + 'echo "$@"; exit 4')))), ("post, nothing done", three[1:2], dict(pre=both(hook("post-receive", "echo a"), hook("post-update", "echo b")))), ("post, no side band", three, dict(caps="report-status", pre=both(hook("post-receive", "echo a; cat"), hook("post-update", "echo b")))),
          ("transaction", [n1, f"{Z} {m} refs/heads/o"], dict(pre=hook("reference-transaction", 'echo "$@"; cat'))), ("transaction, atomic", [n1, f"{Z} {m} refs/heads/o"], dict(caps=at, pre=hook("reference-transaction", 'echo "$@"; cat'))), ("transaction, no", [n1, f"{Z} {m} refs/heads/o"], dict(pre=hook("reference-transaction", 'echo "$@"; exit 1'))), ("hook that can't run", [n1], dict(pre=lambda d: put(gd(d) + "/hooks/update", "x"))), ("hooksPath", [n1], dict(pre=lambda d: put(d + "/h/update", "#!/bin/sh\necho here", 0o755), cfg=["core.hooksPath=h"])),
          ("options", [n1], dict(caps=RC + " push-options", cfg=conf(advertisePushOptions="true"), after=["one", "two words\n", "", 0], pre=hook("pre-receive", show))), ("no options", [n1], dict(cfg=conf(advertisePushOptions="true"), pre=hook("post-receive", show))), ("options, off", [n1], dict(caps=RC + " push-options", after=["one", 0])),
          ("hidden", [f"{Z} {m} refs/x/a", f"{c['oldt']} {Z} refs/heads/old", n1], dict(cfg=["receive.hideRefs=refs/x", "transfer.hideRefs=refs/heads/old"], pre=hook("pre-receive", "cat"))), ("alias", [f"{m} {c['a']} refs/heads/main", f"{m} {c['a']} refs/heads/sym"], {}), ("alias, two values", [f"{m} {c['a']} refs/heads/main", f"{m} {c['b']} refs/heads/sym"], {}), ("reflog", [mv], dict(cfg=["core.logAllRefUpdates=true"])), ("server info", [n1], dict(cfg=conf(updateServerInfo="true")))]
    S += [("no pack", [n1], dict(raw=b"")), ("garbage", [n1], dict(raw=b"garbagegarbagegarbage")), ("version 9", [n1], dict(raw=b"PACK\0\0\0\x09\0\0\0\0" + b"x" * 20)), ("too large", [f"{m} {newer} refs/heads/main"], dict(raw=allp, cfg=conf(maxInputSize=300))), ("not too large", [f"{m} {newer} refs/heads/main"], dict(raw=some, cfg=conf(maxInputSize=3000)))]
    S += [("order " + repr(x)[:30], [x], {}) for x in ("hello", f"{Z} zz {N}", f"{Z} {m}", f"{Z}  {m} {N}", "")] + [("nothing", [], {}), ("no flush", None, dict(raw=pk(n1 + "\0" + RC))), ("bad shallow", ["shallow xx", n1], {}), ("sha256", [n1], dict(caps="report-status object-format=sha256")), ("useless shallow", [f"shallow {m}", n1], {})]
    for lim in (100, 1): S += [(f"fsck {k} {lim}", [f"{Z} {v} {'refs/tags/x' if k == 'tag name' else N}"], dict(raw=packed(w, v, "^" + m), cfg=conf(fsckObjects="true", unpackLimit=lim))) for k, v in B_.items()]
    S += [("fsck, good", [f"{m} {newer} refs/heads/main"], dict(raw=some, cfg=["transfer.fsckObjects=true"])), ("fsck off", [f"{Z} {B_['zero']} {N}"], dict(raw=packed(w, B_["zero"], "^" + m), cfg=["transfer.fsckObjects=true", "receive.fsckObjects=false"]))] + [(f"fsck, {v}", [f"{Z} {B_['zero']} {N}"], dict(raw=packed(w, B_["zero"], "^" + m), cfg=conf(fsckObjects="true") + ["receive.fsck.zeroPaddedFilemode=" + v])) for v in ("warn", "ignore", "error")]
    for name, orders, k in S:
        res = []
        for prog in ("git", B):
            d = fresh("p"); git(T, "clone", "-q", *(["--bare"] if k.get("bare", True) else []), "--no-local", r, d)
            if not k.get("bare", True): git(d, "fetch", "-q", "origin", "refs/heads/*:refs/heads/*", "--update-head-ok"); git(d, "tag", "x0")
            git(d, "symbolic-ref", "refs/heads/sym", "refs/heads/main") if name.startswith("alias") else None
            if k.get("pre"): k["pre"](d)
            p = []; first = True
            for o in orders or []:
                if first and not o.startswith("shallow "): o += "\0" + k.get("caps", RC); first = False
                p.append(o)
            before = files(d); q = serve(prog, "receive-pack", d, [*p, 0, *k.get("after", [])] if orders is not None else [], raw=k.get("raw", empty), cfg=k.get("cfg", ()))
            after = files(d); refs = git(d, "for-each-ref", "--format=%(refname) %(objectname) %(symref)"); fs = run("git", "fsck", "--no-dangling", d=d); g = gd(d); wt = d + "-wt"
            st = dict(code=q.returncode, out=norm(q.stdout[q.stdout.index(b"0000") + 4:] if b"0000" in q.stdout else q.stdout, None), refs=refs, fsck=(fs.returncode, fs.stdout), err=re.sub(rb"(?m)^(fatal: bad object .*|git: .*)\n", b"", q.stderr.replace(d.encode(), b"R")), info=after.get("info/refs"), shallow=after.get("shallow"), logs={a: re.sub(rb"> \d+ ", b"> T ", v) for a, v in after.items() if a.startswith("logs/refs/heads/")}, objects=run("git", "rev-list", "--objects", "--all", d=d).stdout,
                      status=git(d, "status", "--short") if g != d else "", tree={f: open(d + "/" + f).read() for f in os.listdir(d) if os.path.isfile(d + "/" + f)} if g != d else "", wt=(git(wt, "status", "--short"), git(wt, "ls-files", "-s"), sorted(os.listdir(wt))) if os.path.isdir(wt) else "", litter=[f for f in after if "tmp_" in f or f.endswith((".lock", ".keep"))], packs=len([f for f in after if f.endswith(".pack")]))
            # A push that changes no ref leaves everything as it was, unless a hook of its turn or a lock said no.
            changed = [f for f in sorted(set(before) | set(after)) if before.get(f) != after.get(f) and "hooks" not in f]
            res.append((st, changed, q)); shutil.rmtree(d); shutil.rmtree(wt, ignore_errors=True)
        (x, _, g), (y, changed, b) = res; skip = set()
        if name == "transaction" or name.startswith("transaction,"): x["err"], y["err"] = [b"\n".join(l for l in v.split(b"\n")) for v in (x["err"], y["err"])]
        if name in ("too large", "garbage") or name.startswith(("fsck modules", "missing", "commit without")): # the words for what is wrong inside a pack
            for v in (x, y): v["out"] = [(a[0], re.sub(rb"fsck error in pack(ed)? objects?", b"fsck error", a[1])) if isinstance(a, tuple) and a[0] == "said" else a for a in v["out"]]
        if name.startswith("name"): x["out"] = [(a[0], re.sub(rb"[\0-\x08\x0e-\x1f]", b"?", a[1].replace(b"\t", b" "))) if isinstance(a, tuple) and a[0] == "said" else a for a in x["out"]] # no control characters for the terminal
        if name == "missing parts" or name == "commit without tree": x["out"], y["out"] = [[a for a in v["out"] if not (isinstance(a, tuple) and a[0] == "said")] for v in (x, y)]; skip.add("err")
        if name == "follow, in the way": skip.add("err")
        if name == "follow, wrong old": skip |= {"status", "tree"}; ok("a push in vain leaves the files", y["status"] == "", y["status"]) # git changes them
        diff = [i for i in x if x[i] != y[i] and i not in skip]
        ok("push " + name, not diff, *[f"{i}\n      git:  {str(x[i])[:420]}\n      bgit: {str(y[i])[:420]}" for i in diff])
        if x["refs"] == y["refs"] and not [l for l in y["refs"].split("\n") if l] == [] and b"ng refs" in b.stdout and b"ok refs" not in b.stdout and not name.startswith(("update", "transaction", "follow", "hooksPath")): ok("push, nothing changed: " + name, not changed or b"failed to" in b.stdout, changed)
    # Stricter than git: atomic means all.
    for name, o, cfg in [("missing object", f"{Z} {ONE} refs/heads/o", []), ("hidden", f"{Z} {m} refs/x/a", ["receive.hideRefs=refs/x"])]:
        d = fresh("p"); git(T, "clone", "-q", "--bare", "--no-local", r, d); a = files(d); q = serve(B, "receive-pack", d, [n1 + "\0" + at, o, 0], raw=empty, cfg=cfg); ok("atomic, " + name, a == files(d) and b"ng refs/heads/n atomic push failure" in q.stdout, q.stdout[-300:])
    # Objects end up where git would put them.
    for lim, loose in ((100, True), (2, False)):
        d = fresh("p"); git(T, "clone", "-q", "--bare", "--no-local", r, d); q = serve(B, "receive-pack", d, [f"{m} {newer} refs/heads/main\0{RC}", 0], raw=some, cfg=conf(unpackLimit=lim)); ok(f"limit {lim}", b"unpack ok" in q.stdout and (len([f for f in files(d) if f.endswith(".pack")]) == 1) == loose, q.stdout[-200:], q.stderr)

def hidden(r):
    d = T + "/secret"; git(T, "clone", "-q", "--bare", r, d); w = T + "/secretw"; git(T, "clone", "-q", r, w); put(w + "/k", "a secret\n"); git(w, "add", "k"); git(w, "commit", "-qm", "hush"); git(w, "tag", "-am", "x", "hushtag"); git(w, "push", "-q", d, "HEAD:refs/heads/hush", "hushtag:refs/heads-up/hushtag"); git(d, "symbolic-ref", "refs/heads/alias", "refs/heads/hush"); m = git(r, "rev-parse", "main")
    for x in ("refs/heads/hush", "refs/heads-up"): git(d, "config", "--add", "transfer.hideRefs", x)
    ids = [git(w, "rev-parse", x) for x in ("HEAD", "hushtag", "HEAD:", "HEAD:k")]; bads = [b"hush", b"secret\n", b"alias"] + [i.encode() for i in ids]
    def quiet(name, p, more=()): ok("hidden " + name, not [b for b in bads if b in p.stdout + p.stderr.replace(d.encode(), b"")], p.stdout[-300:], p.stderr[-300:])
    for v in (0, 1, 2):
        for svc in ("upload-pack", "receive-pack"): quiet(f"adv {svc} v{v}", serve(B, svc, d, [0], v=v)); quiet(f"info {svc} v{v}", serve(B, svc, d, b"", v=v, opts=["--http-backend-info-refs"]))
    quiet("ls", serve(B, "upload-pack", d, ["command=ls-refs\n", 1, "peel\n", "symrefs\n", "unborn\n", 0], v=2)); quiet("ls by name", serve(B, "upload-pack", d, ["command=ls-refs\n", 1, "peel\n", "symrefs\n", "ref-prefix refs/heads/hu\n", "ref-prefix refs/heads/a\n", "ref-prefix refs/heads-up\n", 0], v=2))
    for name, i in zip(("commit", "tag", "tree", "blob"), ids):
        for v in (0, 2):
            p = serve(B, "upload-pack", d, ["command=fetch\n", 1, f"want {i}\n", "done\n", 0] if v else [f"want {i} {CAPS}\n", 0, "done\n"], v=v); q = serve(B, "upload-pack", d, ["command=fetch\n", 1, f"want {ONE}\n", "done\n", 0] if v else [f"want {ONE} {CAPS}\n", 0, "done\n"], v=v)
            ok(f"hidden {name} v{v}: as if it were not there", (p.returncode, p.stdout.replace(i.encode(), b"I"), p.stderr.replace(i.encode(), b"I")) == (q.returncode, q.stdout.replace(ONE.encode(), b"I"), q.stderr.replace(ONE.encode(), b"I")) and p.returncode == 128, p.stdout[-200:], p.stderr, q.stderr)
    for a in ("deepen-not hush", "deepen-not refs/heads/hush", "deepen-not refs/heads/alias"): p = serve(B, "upload-pack", d, [f"want {m} {CAPS}\n", a + "\n", 0, "done\n"]); g = serve(B, "upload-pack", d, [f"want {m} {CAPS}\n", "deepen-not nope\n", 0, "done\n"]); ok("hidden " + a, (p.returncode, p.stdout) == (g.returncode, g.stdout), p.stderr)
    # Who names a secret commit as his last one does not get what is below it, and learns nothing.
    for v in (0, 2):
        for a in ("deepen 2147483647", "deepen 1", "deepen-since 5", "deepen-relative"):
            x = [f"shallow {ids[0]}\n", a + "\n"] if a != "deepen-relative" else [f"shallow {ids[0]}\n", *([a + "\n"] if v else []), "deepen 2147483647\n"]; p = serve(B, "upload-pack", d, ["command=fetch\n", 1, f"want {git(r, 'rev-parse', 'old')}\n", *x, "done\n", 0] if v else [f"want {git(r, 'rev-parse', 'old')} {CAPS}{' ' + a if a == 'deepen-relative' else ''}\n", *x, 0, "done\n"], v=v)
            packs = [i[1] for i in norm(p.stdout, d) if isinstance(i, tuple) and i[0] == "pack"]; allowed = set(git(d, "rev-list", "--objects", "--no-object-names", "old").split()); ok(f"hidden, shallow {a} v{v}", p.returncode == 0 and packs and set(packs[0]) <= allowed and b"unshallow" not in p.stdout, p.stdout[-300:], p.stderr)
    empty = packed(r, "main", "^main"); git(d, "update-ref", "refs/heads/top/hush", "main"); git(d, "config", "--add", "receive.hideRefs", "refs/heads/top/hush"); before = files(d)
    for name in ("refs/heads/hush", "refs/heads/hush/x", "refs/heads/alias", "refs/heads/top", "refs/heads-up/hushtag", "refs/heads-up/y"):
        for old, new in ((ONE, m), (Z, m), (m, Z), (ONE, Z)): p = serve(B, "receive-pack", d, [f"{old} {new} {name}\0{RC}", 0], raw=empty if new != Z else b""); said = p.stdout.replace(name.encode(), b"NAME"); ok(f"hidden, push {name} {old[:2]} {new[:2]}", (b"ng NAME" in said or (name, old, new) == ("refs/heads/top", ONE, Z)) and b"unpack ok" in said and files(d) == before and not [i for i in ids if i.encode() in said] and b"hush" not in said, said[-300:], p.stderr)
    git(d, "update-ref", "-d", "refs/heads/top/hush")
    for prog in ("git", B):
        c = fresh("mirror"); os.makedirs(c); p = run(prog, "clone", "-q", "--mirror", "--upload-pack", B + " upload-pack", "file://" + d, c); have = run("git", "cat-file", "--batch-all-objects", "--batch-check", d=c).stdout; ok("hidden, mirror", p.returncode == 0 and not [i for i in ids if i.encode() in have] and b"hush" not in run("git", "for-each-ref", d=c).stdout, p.stderr, have[-300:])

def hostile(r):
    d = T + "/target"; git(T, "clone", "-q", "--bare", "--no-local", r, d); before = files(d); m = git(r, "rev-parse", "main"); a = git(r, "rev-parse", "main~1"); N = "refs/heads/n"; R = random.Random(5); empty = packed(r, "main", "^main"); full = packed(r, "main")
    def tame(name, svc, data, v=None, opts=(), cfg=(), t=30, mem=600, keep=True):
        w = f"import resource,subprocess,sys;p=subprocess.run(sys.argv[2:]);open(sys.argv[1],'w').write(str(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss))"; a = time.time(); f = T + "/rss"
        c = [B]
        for k in cfg: c += ["-c", k]
        p = run(sys.executable, "-I", "-c", w.replace("p=subprocess.run(sys.argv[2:])", "p=subprocess.run(sys.argv[2:]).returncode") + ";sys.exit(p if p>=0 else 200-p)", f, *c, svc, *opts, d, inp=data, env={"GIT_PROTOCOL": f"version={v}"} if v else {}, t=t); rss = int(open(f).read()) // 1024 if os.path.exists(f) else 0
        ok("tame " + name, p.returncode in (0, 128, 129) and rss < mem and b"trap" not in p.stderr, p.returncode, f"{time.time() - a:.1f} s, {rss} MB", p.stdout[-200:], p.stderr[-400:])
        if keep: ok("whole after " + name, files(d) == before, [f for f in set(files(d)) ^ set(before)][:5], p.stdout[-200:])
        else:
            q = run("git", "fsck", "--no-dangling", d=d); good = q.returncode == 0 and not [f for f in files(d) if "tmp_objdir" in f or f.endswith((".lock", ".keep"))]; ok("sound after " + name, good, q.stderr[-300:], q.stdout[-300:])
            if files(d) != before: shutil.rmtree(d); git(T, "clone", "-q", "--bare", "--no-local", r, d); before.clear(); before.update(files(d))
        return p
    cmd = pk(f"{Z} {m} {N}\0{RC}") + b"0000"; head = lambda k: b"PACK" + struct.pack(">II", 2, k); end = lambda p: p + hashlib.sha1(p).digest()
    def entry(kind, size, data):
        b = [(kind << 4) | (size & 15)]; size >>= 4
        while size: b[-1] |= 128; b.append(size & 127); size >>= 7
        return bytes(b) + data
    # Limits of lengths and counts.
    for v in (None, 2):
        for name, x in [("length", b"ffff" + b"x" * 65531), ("small length", b"0004"), ("sign", b"-001"), ("empty line", pk("") * 50), ("nul", pk("want " + m + "\0\0\0")), ("long line", pk(b"want " + b"a" * 60000)), ("many flushes", b"0000" * 1000), ("many delims", b"0001" * 1000), ("binary", bytes(range(256)) * 20), ("spaces", pk("want  " + m)), ("upper case", pk(f"want {m.upper()} {CAPS}") + b"0000" + pk("done"))]:
            for svc in ("upload-pack", "receive-pack"): tame(f"{name} {svc} {v}", svc, x, v=v)
    big = 40 if not Q else 8
    tame("wants without end", "upload-pack", pk(f"want {m} {CAPS}\n") + pk(f"want {m}\n") * (big << 14)); tame("haves without end", "upload-pack", pk(f"want {m} {CAPS}\n") + b"0000" + b"".join(pk(f"have {i:040x}\n") for i in range(big << 12))); tame("known haves without end", "upload-pack", pk(f"want {m} {CAPS}\n") + b"0000" + pk(f"have {a}\n") * (big << 12))
    tame("arguments without end", "upload-pack", pk("command=fetch\n") + b"0001" + b"".join(pk(f"shallow {i:040x}\n") for i in range(big << 12)), v=2); tame("prefixes without end", "upload-pack", pk("command=ls-refs\n") + b"0001" + b"".join(pk(f"ref-prefix refs/{i}/{'x' * 200}\n") for i in range(big << 12)) + b"0000", v=2); tame("capabilities without end", "upload-pack", pk("command=ls-refs\n") + pk("server-option=" + "x" * 1000) * (big << 10), v=2)
    tame("orders without end", "receive-pack", pk(f"{Z} {ONE} {N}\0{RC}") + b"".join(pk(f"{Z} {ONE} refs/heads/x{i}") for i in range(big << 10)) + b"0000" + empty); tame("shallow without end", "receive-pack", b"".join(pk(f"shallow {i:040x}") for i in range(big << 12)) + cmd.replace(m.encode(), ONE.encode()) + empty); tame("options without end", "receive-pack", pk(f"{Z} {ONE} {N}\0{RC} push-options") + b"0000" + pk("x" * 1000) * (big << 10) + b"0000" + empty, cfg=["receive.advertisePushOptions=true"])
    # Packs that lie.
    z = zlib.compress; bomb = lambda size: z(b"\0" * size, 9); blob = entry(3, 5, z(b"hello"))
    for name, x in [("count too high", end(head(9) + blob)), ("count too low", end(head(0) + blob)), ("count huge", end(head(0xffffffff) + blob)), ("count near", end(head(0xfffffffe) + blob)), ("size too small", end(head(1) + entry(3, 4, z(b"hello")))), ("size too large", end(head(1) + entry(3, 6, z(b"hello")))), ("size absurd", end(head(1) + entry(3, 1 << 50, z(b"hello")))), ("size 2 GiB", end(head(1) + entry(3, 1 << 31, z(b"hello")))), ("no zlib", end(head(1) + entry(3, 5, b"hello"))), ("kind 0", end(head(1) + entry(0, 5, z(b"hello")))), ("kind 5", end(head(1) + entry(5, 5, z(b"hello")))),
                    ("far base", end(head(1) + entry(6, 5, b"\xff\xff\xff\x7f" + z(b"hello")))), ("base is itself", end(head(1) + entry(6, 5, b"\0" + z(b"hello")))), ("base is unknown", end(head(1) + entry(7, 5, b"\x11" * 20 + z(b"hello")))), ("delta is junk", end(head(1) + entry(7, 5, bytes.fromhex(git(r, "rev-parse", "main:f")) + z(b"hello")))), ("delta grows", end(head(1) + entry(7, 9, bytes.fromhex(git(r, "rev-parse", "main:f")) + z(b"\x01\xff\xff\xff\xff\x7f\x90\x01\x01")))), ("varint", end(head(1) + b"\xb0" + b"\xff" * 30)), ("wrong sum", (head(1) + blob) + b"x" * 20), ("more behind", end(head(1) + blob) + b"0000" * 9), ("more behind, long", end(head(1) + blob) + b"x" * 70000), ("cut", full[:len(full) // 2]), ("cut in the sum", full[:-3]), ("only a head", head(5)), ("empty blocks", head(1) + entry(3, 5, b"\x78\x9c" + b"\0\0\0\xff\xff" * 500000)),
                    ("bad tree", end(head(1) + entry(2, 5, z(b"hello")))), ("bad commit", end(head(1) + entry(1, 5, z(b"hello"))))]: tame("pack, " + name, "receive-pack", cmd.replace(m.encode(), ONE.encode()) + x)
    tame("bomb", "receive-pack", cmd.replace(m.encode(), ONE.encode()) + end(head(1) + entry(3, 300 << 20, bomb(300 << 20))), mem=900, t=60); tame("many bombs", "receive-pack", cmd.replace(m.encode(), ONE.encode()) + end(head(40) + entry(3, 60 << 20, bomb(60 << 20)) * 40), mem=900, t=90); tame("bombs with bases", "receive-pack", cmd.replace(m.encode(), ONE.encode()) + end(head(40) + entry(7, 60 << 20, b"\x11" * 20 + bomb(60 << 20)) * 40), mem=900, t=90)
    # Commits and trees that make no sense, for the check of what is reachable and for the rules.
    cid = lambda kind, b: hashlib.sha1(f"{kind} {len(b)}\0".encode() + b).hexdigest(); num = {"commit": 1, "tree": 2, "blob": 3, "tag": 4}; mt = git(r, "rev-parse", "main:")
    odd = [("commit", b"hello"), ("commit", b""), ("commit", f"tree {mt}".encode()), ("commit", f"tree {mt}\nparent {'z' * 40}\n".encode()), ("commit", f"tree {m}\nauthor a <a@x> 1 +0000\ncommitter a <a@x> 1 +0000\n\n".encode()), ("commit", f"tree {mt}\nparent {mt}\nauthor a <a@x> 1 +0000\ncommitter a <a@x> 1 +0000\n\n".encode()), ("commit", f"tree {mt}\nauthor a <a@x> 1 +0000\ncommitter a <a@x> 99999999999999999999999 +0000\n\n".encode()), ("commit", f"tree {mt}\nauthor a\ncommitter\n\n".encode()), ("tree", b"100644 a"), ("tree", b"100644 a\0abc"), ("tree", b"\0" * 30), ("tree", b"999999999999999999999 a\0" + b"a" * 20), ("tree", b"40000 a\0" + bytes.fromhex(m)), ("tree", b"100644 ../../x\0" + bytes.fromhex(git(r, "rev-parse", "main:f"))), ("tag", b"object x"), ("tag", f"object {m}\ntype tree\ntag x\n\n".encode()), ("tag", f"object {ONE}\ntype commit\ntag x\n\n".encode()), ("tag", f"object {m}\ntype\n".encode())]
    for k, (kind, body) in enumerate(odd):
        i = cid(kind, body); pack = end(head(1) + entry(num[kind], len(body), z(body)))
        for ref in ("refs/heads/n", "refs/tags/n"):
            for cfg in ([], ["receive.fsckObjects=true"]): p = tame(f"odd {kind} {k} {ref[5:9]} {len(cfg)}", "receive-pack", pk(f"{Z} {i} {ref}\0{RC}") + b"0000" + pack, cfg=cfg, keep=False)
    # A client that never stops sending something that is no pack.
    for name, first in [("junk", cmd + head(1) + entry(3, 5, b"")), ("a long blob", cmd + head(1) + entry(3, 1000, zlib.compressobj(0).compress(b"") + b"\x78\x01"))]:
        p = subprocess.Popen([B, "receive-pack", d], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=E); sent = 0; threading.Thread(target=p.stdout.read, daemon=True).start(); at = time.time()
        try:
            p.stdin.write(first)
            while sent < 200 << 20 and time.time() - at < 30: p.stdin.write(b"\0\0\0\xff\xff" * 20000 if "blob" in name else R.randbytes(100000)); sent += 100000
        except OSError: pass
        try: p.stdin.close()
        except OSError: pass
        try: code = p.wait(20)
        except subprocess.TimeoutExpired: p.kill(); code = "still there"
        ok("endless " + name, code in (0, 128) and sent < 64 << 20 and files(d) == before, code, sent)
    # The answer to a damaged pack comes while the client still waits.
    for name, x in [("damaged", end(head(2) + entry(3, 5, b"hello") + blob)), ("good", full), ("junk behind", end(head(1) + blob) + b"zzz")]:
        p = subprocess.Popen([B, "receive-pack", d], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=E); p.stdin.write((cmd if name == "good" else cmd.replace(m.encode(), ONE.encode())) + x); p.stdin.flush()
        try: code = p.wait(10)
        except subprocess.TimeoutExpired: p.kill(); code = "waits"
        ok("an answer without the end: " + name, code == 0 and (b"unpack ok" in p.stdout.read()) == (name == "good"), code); p.stdin.close() if not p.stdin.closed else 0
    shutil.rmtree(d); git(T, "clone", "-q", "--bare", "--no-local", r, d); before.clear(); before.update(files(d))
    # Small changes to what is right.
    good = [("upload-pack", None, pk(f"want {m} {CAPS}\n") + pk(f"shallow {a}\n") + pk("deepen 2\n") + b"0000" + pk(f"have {a}\n") + b"0000" + pk("done\n")), ("upload-pack", 2, pk("command=ls-refs\n") + b"0001" + pk("peel\n") + pk("symrefs\n") + b"0000" + pk("command=fetch\n") + b"0001" + pk(f"want {m}\n") + pk(f"have {a}\n") + pk("deepen 2\n") + pk("done\n") + b"0000"), ("receive-pack", None, cmd + full), ("receive-pack", None, pk(f"shallow {a}") + pk(f"{m} {a} refs/heads/main\0{RC} atomic") + pk(f"{Z} {m} {N}") + b"0000" + full)]
    for k in range(400 if not Q else 60):
        svc, v, x = R.choice(good); x = bytearray(x)
        for _ in range(R.choice((1, 1, 1, 3, 20))):
            i = R.randrange(len(x)); z_ = R.randrange(5)
            if z_ == 0: x[i] ^= 1 << R.randrange(8)
            elif z_ == 1: x[i] = R.randrange(256)
            elif z_ == 2: del x[i:i + R.randrange(1, 9)]
            elif z_ == 3: x[i:i] = R.randbytes(R.randrange(1, 9))
            else: del x[i:]
            if len(x) < 2: x = bytearray(b"0000")
        tame(f"change {k}", svc, bytes(x), v=v, keep=svc == "upload-pack", cfg=R.choice(([], ["receive.fsckObjects=true"], ["receive.unpackLimit=1"])))

# ---- both programs on both sides
def make(d, size, seed):
    R = random.Random(seed); git(T, "init", "-q", "-b", "main", d); heads = ["main"]
    for i in range(size): grow(d, i, R, heads)
    return heads
def grow(d, i, R, heads):
    t = {"GIT_COMMITTER_DATE": f"{1600000000 + i * 1000} +0000", "GIT_AUTHOR_DATE": f"{1600000000 + i * 1000} +0000"}; p = f"{d}/f{R.randrange(6)}"; open(p, "a").write(f"{i} {R.random()}\n" * R.choice([1, 60])); git(d, "add", "-A"); git(d, "commit", "-qm", f"c{i}", env=t); z = R.randrange(8)
    if z == 0: git(d, "tag", f"l{i}")
    if z == 1: git(d, "tag", "-a", "-m", "tag", f"a{i}", env=t)
    if z == 2: git(d, "checkout", "-q", "-b", f"s{i}"); heads.append(f"s{i}")
    if z == 3: git(d, "checkout", "-q", R.choice(heads))
    if z == 4 and run("git", "merge", "-q", "-X", "ours", "-m", f"m{i}", R.choice(heads), d=d, env=t).returncode: run("git", "merge", "--abort", d=d)
def state(d, logs=True):
    g = gd(d); s = {"refs": git(d, "for-each-ref", "--format=%(objectname) %(refname) %(symref)"), "HEAD": open(g + "/HEAD").read(), "shallow": sorted(open(g + "/shallow").read().split()) if os.path.exists(g + "/shallow") else [], "fsck": (f := run("git", "fsck", "--no-dangling", "--no-progress", d=d)).returncode, "said": f.stdout, "objects": sorted(run("git", "rev-list", "--objects", "--all", d=d).stdout.split(b"\n")), "litter": [f for f in files(d) if "tmp_" in f or f.endswith((".lock", ".keep"))]}
    if g != d: s["status"] = git(d, "status", "--porcelain")
    return s
def differ(a, b): return [f"{k}\n      one:   {str(a[k])[:300]}\n      other: {str(b[k])[:300]}" for k in a if a[k] != b[k]]
VERSIONS = {"git": (0, 1, 2), B: (0, 2)}
def bitmaps(r):
    """Clones from packs with bitmaps, whole and in part, with more beside them, and damaged."""
    R = random.Random(5)
    def ask(prog, d, wants, caps="side-band-64k ofs-delta no-progress", have=()):
        return serve(prog, "upload-pack", d, [f"want {w}" + (" " + caps if i == 0 else "") + "\n" for i, w in enumerate(wants)] + [0] + [f"have {h}\n" for h in have] + ["done\n"])
    def body(p): return b"".join(x[1:] for x in split(p.stdout) if isinstance(x, bytes) and x[:1] == b"\1")
    for round in range(3 if Q else 20):
        d = fresh("bm"); make(d, 12, round); heads = [x.split()[1] for x in git(d, "for-each-ref", "--format=%(refname) %(objectname)").splitlines()]
        git(d, "-c", f"pack.writeBitmapHashCache={R.choice(['true', 'false'])}", "-c", f"pack.writeBitmapLookupTable={R.choice(['true', 'false'])}", "repack", "-adbq")
        packs = [x for x in os.listdir(gd(d) + "/objects/pack") if x.endswith(".pack")]; ok("one pack with a bitmap", len(packs) == 1 and os.path.exists(gd(d) + "/objects/pack/" + packs[0][:-4] + "bitmap"), packs)
        raw = open(gd(d) + "/objects/pack/" + packs[0], "rb").read()[12:-20]
        def same(name, wants, used=None, **k):
            g, b = (ask(x, d, wants, **k) for x in ("git", B)); x, y = norm(g.stdout, d), norm(b.stdout, d)
            ok(f"bitmaps {round}: {name}", g.returncode == b.returncode == 0 and x == y, x, y, b.stderr)
            if used is not None: ok(f"bitmaps {round}: {name}, taken whole: {used}", (raw in body(b)) == used)
        every = sorted(set(heads)); same("all", every, True); same("no distances", every, False, caps="side-band-64k no-progress"); same("one", [R.choice(every)]); same("some", R.sample(every, min(3, len(every)))); same("tags", every, True, caps="side-band-64k ofs-delta include-tag no-progress")
        same("have", every, None, have=[R.choice(every)])
        put(f"{d}/new/file", "new\n"); git(d, "add", "-A"); git(d, "commit", "-qm", "later"); git(d, "tag", "-am", "t", "later-tag"); tag = git(d, "rev-parse", "later-tag"); every = sorted({x for x in git(d, "for-each-ref", "--format=%(objectname)").splitlines() if x != tag})
        same("more, loose", every, True); same("a new tag goes along", every, True, caps="side-band-64k ofs-delta include-tag no-progress"); same("a new tag", every + [tag], True); git(d, "repack", "-dq"); same("more, packed", every + [tag], True)
        bm = gd(d) + "/objects/pack/" + packs[0][:-4] + "bitmap"; good = open(bm, "rb").read(); os.chmod(bm, 0o644)
        want = norm(ask("git", d, every).stdout, d)
        for k in range(6 if Q else 60):  # most with a new sum at the end, so that the damage gets to the reader; all the pack is wanted here, so no bits can mislead it
            v = bytearray(good); v[R.choice([4, 5, 7, 9, 10, 11, R.randrange(32, len(v) - 20), R.randrange(32, len(v) - 20)])] ^= 1 << R.randrange(8); v = v[:R.randrange(20, len(v))] if R.random() < .2 else v
            if R.random() < .7: v = v[:-20] + hashlib.sha1(v[:-20]).digest()
            open(bm, "wb").write(v); p = ask(B, d, every); ok("a damaged bitmap changes nothing", p.returncode == 0 and norm(p.stdout, d) == want, p.returncode, p.stderr)
        open(bm, "wb").write(good); f = gd(d) + "/objects/pack/" + packs[0]; os.chmod(f, 0o644); v = bytearray(open(f, "rb").read()); v[len(v) // 2] ^= 4; open(f, "wb").write(v); p = ask(B, d, every)
        ok("a damaged pack is not passed on as good", p.returncode == 128 and b"damaged" in p.stderr, p.returncode, p.stderr)

def client(prog, v, *c, d=T, env={}): return run(prog, "-c", f"protocol.version={v}", *c, d=d, env=env)
def told(p, *names):
    e = p.stderr
    for x in names: e = e.replace(x.encode(), b"R") if "/" in x else e
    return p.returncode, re.sub(rb"(?m)^remote: (Enumerating|Counting|Compressing|Total) .*\n|\x1b\[K", b"", e).replace(b" \n", b"\n")
def pairs(r):
    for seed in [int(a[7:]) for a in sys.argv if a[:7] == "--seed="] or range(2 if Q else 8):
        s = f"{T}/s{seed}"; heads = make(s, 22 if Q else 45, seed); R = random.Random(seed + 100); since = "--shallow-since=1600010500 +0000"; tag = next(iter(git(s, "tag").split()), None)
        kinds = [[], ["--mirror"], ["--depth=1"], ["--depth=4", "--no-single-branch"], [since, "--no-single-branch"], ["--bare", "--no-tags", "-b", heads[-1]]] + ([["--shallow-exclude=" + tag]] if tag else [])
        steps = [["fetch", "-q"], ["fetch", "-q", "--tags"], ["fetch", "-q", "--depth=2"], ["fetch", "-q", "--deepen=2"], ["fetch", "-q", "--unshallow"], ["fetch", "-q", since], ["fetch", "-q", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*"]]
        plans = [(k, R.sample(steps, 3)) for k in (kinds if not Q else R.sample(kinds, 3))]; live = []
        for kind, _ in plans:
            for c in ("git", B):
                for v in VERSIONS[c]:
                    for w in ("git", B):
                        d = fresh("c"); p = client(c, v, "clone", "-q", *kind, "--upload-pack", w + " upload-pack", "file://" + s, d); live.append([kind, c, v, w, d, p])
        def compare(what):
            first = {}
            for kind, c, v, w, d, p in live:
                now = what if what == "clone" else str([p for k, p in plans if k == kind][0][:int(what[5]) + 1])
                name = f"seed {seed} {now} {kind} client {os.path.basename(c)} v{v} server {os.path.basename(w)}"; st = state(d) if os.path.isdir(d) else {}; ok(name + ", sound", p.returncode in (0, 1, 128) and b"unsupported" not in p.stderr, p.stderr)
                one = first.setdefault(str(kind), (st, told(p, d, w))); ok(name, not (x := differ(one[0], st)), *x)
                if c == "git" and v != 0 or c == B: same = first.setdefault(str((kind, c)), told(p, d, w)); ok(name + ", words", same == told(p, d, w), same, told(p, d, w))
        compare("clone")
        for j in range(3):
            for i in range(R.randrange(2, 7)): grow(s, 100 + j * 20 + i, R, heads)
            for x in live: x[5] = client(x[1], x[2], *next(st for k, st in plans if k == x[0])[j][:1], "--upload-pack", x[3] + " upload-pack", *next(st for k, st in plans if k == x[0])[j][1:], d=x[4])
            compare(f"step {j}")
        for x in live: shutil.rmtree(x[4], ignore_errors=True)
        # Pushes.
        srv = f"{T}/p{seed}"; git(T, "clone", "-q", "--mirror", s, srv); git(srv, "remote", "remove", "origin"); git(srv, "config", "receive.advertisePushOptions", "true"); wk = f"{T}/w{seed}"; git(T, "clone", "-q", s, wk); hs = git(wk, "branch", "--show-current"); put(srv + "/hooks/pre-receive", "#!/bin/sh\necho pushed; cat; echo $GIT_PUSH_OPTION_COUNT $GIT_PUSH_OPTION_0\n", 0o755)
        for i in range(8): grow(wk, 300 + i, random.Random(i), [hs])
        h = git(wk, "branch", "--show-current"); todo = [[h + ":refs/heads/new"], [f"{h}:{hs}"], [f"+{h}~5:{hs}"], [f"{h}~5:{hs}"], [":" + heads[-1]], ["--tags"], ["--atomic", h + ":refs/heads/a1", f"{h}~5:{hs}"], ["--atomic", h + ":refs/heads/a1", f"+{h}~5:{hs}"], ["-o", "hello world", h + ":refs/heads/new"], ["--mirror"], [h + ":refs/heads/new", h + ":refs/heads/new/x"], [f"{h}^{{tree}}:refs/heads/new"], ["--follow-tags", h + ":refs/heads/new"], ["--no-thin", h + ":refs/heads/new"], ["--delete", "nope"]]
        for a in todo if not Q else R.sample(todo, 6):
            first = {}
            for c in ("git", B):
                for v in VERSIONS[c]:
                    for w in ("git", B):
                        d = fresh("to"); shutil.copytree(srv, d); e = fresh("from"); shutil.copytree(wk, e, symlinks=True); p = client(c, v, "push", "--receive-pack", w + " receive-pack", *a[:-1 if a == ["--mirror"] else 0], *([x for x in a if x[0] == "-" and x != "-o"] if a[0] != "-o" else a[:2]), "file://" + d, *([x for x in a if x[0] != "-"] if a[0] != "-o" else a[2:]), d=e)
                        name = f"seed {seed} push {a} client {os.path.basename(c)} v{v} server {os.path.basename(w)}"; one = first.setdefault("s", state(d)); ok(name, not (x := differ(one, state(d))), *x); t = (*told(p, d, e, w), p.stdout.replace(d.encode(), b"R")); same = first.setdefault(c, t); ok(name + ", words", same == t, same, t); shutil.rmtree(d); shutil.rmtree(e)

def http(r):
    shim = T + "/exec"; os.makedirs(shim); real = subprocess.run(["git", "--exec-path"], capture_output=True, text=True, env=E).stdout.strip(); os.symlink(real + "/git-http-backend", shim + "/git-http-backend"); os.makedirs(T + "/srv")
    put(shim + "/git", f"#!/bin/sh\ncase \"$1\" in upload-pack|receive-pack) exec {B} \"$@\";; esac\nexec {shutil.which('git')} \"$@\"\n", 0o755); ports = {}
    for w, more in (("git", {}), (B, {"GIT_EXEC_PATH": shim})):
        f = T + "/port" + os.path.basename(w); p = subprocess.Popen([sys.executable, "-I", H + "/net/testlib/server.py", T + "/srv", f, f + ".log"], env={**E, **more}); import atexit; atexit.register(p.kill)
        while not os.path.exists(f): time.sleep(0.02)
        ports[w] = open(f).read()
    U = lambda w, d: f"http://127.0.0.1:{ports[w]}/plain/{os.path.basename(d)}"; big = T + "/http"; heads = make(big, 30, 77); R = random.Random(4); first = {}
    for c in ("git", B):
        for v in VERSIONS[c]:
            for w in ("git", B):
                name = f"http client {os.path.basename(c)} v{v} server {os.path.basename(w)}"; s = f"{T}/srv/{c == 'git'}{v}{w == 'git'}"; git(T, "clone", "-q", "--mirror", "--no-local", big, s); d = fresh("h"); e = fresh("h"); steps = []
                def step(what, *a, d=T): p = client(c, v, *a, d=d); steps.append((what, told(p, U(w, s), s, d))); return p
                step("clone", "clone", "-q", U(w, s), d); step("shallow", "clone", "-q", "--depth=2", "--no-single-branch", U(w, s), e); a = [state(d), state(e)]
                for i in range(6): grow(d, 500 + i, random.Random(i), ["main"])
                b = git(d, "branch", "--show-current"); step("push", "push", "origin", b + ":refs/heads/up", d=d); step("no", "push", "origin", f"{b}~4:refs/heads/up", d=d); step("two", "push", "--atomic", "origin", f"+{b}~4:refs/heads/up", b + ":refs/heads/two", d=d); step("fetch", "fetch", "-q", d=e); step("deepen", "fetch", "-q", "--deepen=3", d=e); step("full", "fetch", "-q", "--unshallow", d=e); step("delete", "push", "origin", ":two", d=d); step("fetch", "fetch", "-q", "--prune", d=d)
                a += [state(d), state(e), state(s)]; one = first.setdefault("s", a); ok(name, not (x := [i for y, z in zip(one, a) for i in differ(y, z)]), *x); w1 = first.setdefault(c, steps); ok(name + ", words", w1 == steps, *[f"{x}\n      {y}" for x, y in zip(w1, steps) if x != y])

def proxy(r):
    """Through a proxy, as git goes, for http and for https."""
    import atexit
    w = T + "/px"; os.makedirs(w + "/srv"); git(T, "clone", "-q", "--bare", r, w + "/srv/r.git"); ca = w + "/ca"; os.makedirs(ca)
    def ossl(*a): p = run("openssl", *a, d=ca); assert p.returncode == 0, p.stderr
    ossl("req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-keyout", "ca.key", "-out", "ca.pem", "-subj", "/CN=ca", "-days", "30", "-addext", "basicConstraints=critical,CA:TRUE", "-addext", "keyUsage=critical,keyCertSign,cRLSign"); ossl("req", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-keyout", "s.key", "-out", "s.csr", "-subj", "/CN=git.example"); put(ca + "/ext", "subjectAltName=DNS:git.example,IP:127.0.0.1\nextendedKeyUsage=serverAuth\nkeyUsage=critical,digitalSignature\nbasicConstraints=critical,CA:FALSE\n"); ossl("x509", "-req", "-in", "s.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-CAcreateserial", "-out", "s.pem", "-days", "20", "-extfile", "ext")
    def start(name, *c, **env):
        f = f"{w}/{name}"; p = subprocess.Popen([sys.executable, "-I", *[x.replace("PORT_", f) for x in c]], env={**E, **env}); atexit.register(p.kill)
        while not os.path.exists(f): time.sleep(0.02)
        return open(f).read()
    lib = H + "/net/testlib/"; plain = start("plain", lib + "server.py", w + "/srv", "PORT_", "PORT_.log"); tls = start("tls", lib + "server.py", w + "/srv", "PORT_", "PORT_.log", ca + "/s.pem", ca + "/s.key")
    P = {m: start("p-" + re.sub(r"\W", "", m), lib + "proxy.py", "PORT_", w + "/log", *m.split()) for m in ("", "auth", "no", "early", "endless", "junk", "to=" + plain, "to=" + tls, "auth to=" + tls)}
    def logged():
        f = w + "/log"; v = [eval(l) for l in open(f)] if os.path.exists(f) else []; open(f, "w").close(); return v
    U = f"http://127.0.0.1:{plain}/plain/r.git"; S = f"https://127.0.0.1:{tls}/plain/r.git"; A = f"https://bob:s3%3Acr%20et@127.0.0.1:{tls}/auth/r.git"; N = "http://git.example/plain/r.git"; NS = "https://git.example/plain/r.git"; X = lambda m="": "http://127.0.0.1:" + P[m]; XA = "http://al:p%3Aw@127.0.0.1:"
    cases = [("http", U, dict(http_proxy=X()), []), ("https", S, dict(https_proxy=X()), []), ("HTTPS_PROXY", S, dict(HTTPS_PROXY=X()), []), ("HTTP_PROXY is not read", U, dict(HTTP_PROXY=X("no")), []), ("all", U, dict(all_proxy=X()), []), ("ALL, https", S, dict(ALL_PROXY=X()), []), ("without scheme", U, dict(http_proxy="127.0.0.1:" + P[""]), []), ("slash", U, dict(http_proxy=X() + "/"), []), ("other kind", U, dict(https_proxy=X("no")), []),
             ("setting", U, {}, ["http.proxy=" + X()]), ("setting, https", S, {}, ["http.proxy=" + X()]), ("setting wins", U, dict(http_proxy=X("no")), ["http.proxy=" + X()]), ("empty setting", U, dict(http_proxy=X("junk")), ["http.proxy="]), ("for this URL", U, {}, [f"http.http://127.0.0.1:{plain}.proxy=" + X()]), ("for another URL", U, {}, ["http.http://127.0.0.2.proxy=" + X("junk")]),
             ("no_proxy", U, dict(http_proxy=X("junk"), no_proxy="a.b,127.0.0.1"), []), ("NO_PROXY", U, dict(http_proxy=X("junk"), NO_PROXY="127.0.0.1"), []), ("no_proxy, star", S, dict(https_proxy=X("no"), no_proxy="*"), []), ("no_proxy, range", U, dict(http_proxy=X("junk"), no_proxy="10.0.0.0/8,127.0.0.0/8"), []), ("no_proxy, other range", U, dict(http_proxy=X(), no_proxy="126.0.0.0/8"), []), ("no_proxy, a part", U, dict(http_proxy=X(), no_proxy="7.0.0.1"), []), ("no_proxy, setting", U, dict(no_proxy="127.0.0.1"), ["http.proxy=" + X("junk")]), ("no_proxy, domain", N, dict(http_proxy=X("to=" + plain), no_proxy="ample,other.example"), []),
             ("login", U, dict(http_proxy=XA + P["auth"]), []), ("login, https", S, dict(https_proxy=XA + P["auth"]), []), ("login, setting", S, {}, ["http.proxy=" + XA + P["auth"]]), ("no login", U, dict(http_proxy=X("auth")), []), ("no login, https", S, dict(https_proxy=X("auth")), []), ("wrong login", S, dict(https_proxy=XA.replace("p%3Aw", "x") + P["auth"]), []), ("refused", S, dict(https_proxy=X("no")), []), ("nobody there", U, dict(http_proxy="http://127.0.0.1:1"), []), ("nobody there, https", S, dict(https_proxy="http://127.0.0.1:1"), []), ("junk", S, dict(https_proxy=X("junk")), []), ("junk, http", U, dict(http_proxy=X("junk")), []),
             ("a name only the proxy knows", N, dict(http_proxy=X("to=" + plain)), []), ("a name, https", NS, dict(https_proxy=X("to=" + tls)), []), ("a wrong name", NS.replace("git.", "got."), dict(https_proxy=X("to=" + tls)), []), ("a server with a login", A, dict(https_proxy=X()), []), ("both logins", A.replace(f"127.0.0.1:{tls}", "git.example"), dict(https_proxy=XA + P["auth to=" + tls]), [])]
    more = {"GIT_SSL_CAINFO": ca + "/ca.pem", "BGIT_UNAUDITED_TLS": "1"}; logged()
    for name, u, env, cfg in cases:
        res = []
        for prog in ("git", B): p = run(prog, *[x for c in cfg for x in ("-c", c)], "ls-remote", u, env={**more, **env}); l = logged(); res.append((p, [(m, t) for m, t, _ in l], l))
        (g, gl, _), (b, bl, raw) = res
        if u[:5] == "https" and "/auth/" in u: g = run("git", "ls-remote", w + "/srv/r.git") # curl gives up where the server hangs up after its 401
        ok("proxy, " + name, (g.returncode == 0, g.stdout) == (b.returncode == 0, b.stdout) and set(gl) == set(bl), g.returncode, g.stderr[-300:], gl, b.returncode, b.stderr[-300:], bl)
        ok("proxy, no secrets, " + name, b"p:w" not in b.stderr and b"p%3Aw" not in b.stderr and b"s3" not in b.stderr and not [1 for _, _, h in raw for k, v in h if k.lower() == "authorization" and u[:5] == "https"], b.stderr, raw)
        if b.returncode: ok("proxy, tells why, " + name, b"trap" not in b.stderr and b.stderr.startswith(b"fatal: ") and b.stderr.count(b"\n") == 1, b.stderr)
    seen = "".join(open(f"{w}/{x}.log").read() for x in ("plain", "tls") if os.path.exists(f"{w}/{x}.log")).lower(); ok("a server never sees the login of the proxy", seen and "proxy-auth" not in seen, seen[-300:])
    for m in ("early", "endless"): p = run(B, "ls-remote", S, env={**more, "https_proxy": X(m)}, t=20); ok("proxy, " + m, p.returncode == 128 and b"proxy" in p.stderr.lower(), p.returncode, p.stderr)
    logged(); p = run(B, "ls-remote", S, env={"https_proxy": X(), "GIT_SSL_CAINFO": ca + "/ca.pem"}); ok("https stays off", p.returncode == 128 and b"unauditedTls" in p.stderr and not logged(), p.stderr); p = run(B, "ls-remote", S, env={"https_proxy": X(), "BGIT_UNAUDITED_TLS": "1"}); ok("certificates are checked behind a proxy", p.returncode == 128, p.stderr); p = run(B, "ls-remote", U, env={"http_proxy": "socks5://127.0.0.1:1"}); ok("socks", p.returncode == 128 and b"unsupported:" in p.stderr, p.stderr)
    for u, e in ((U, dict(http_proxy=X())), (S, dict(https_proxy=XA + P["auth"]))): # a whole clone and a push
        c = fresh("px"); p = run(B, "clone", "-q", u, c, env={**more, **e}); ok("clone through a proxy", p.returncode == 0 and run("git", "fsck", d=c).returncode == 0, p.stderr); big = "".join(f"{i * i}\n" for i in range(200000)); put(c + "/big", big); git(c, "add", "-A"); git(c, "commit", "-qm", "big"); p = run(B, "push", u, f"HEAD:refs/heads/via{len(e)}{u[:5].strip(":")}", d=c, env={**more, **e}); ok("push through a proxy", p.returncode == 0 and git(w + "/srv/r.git", "rev-parse", f"refs/heads/via{len(e)}{u[:5].strip(":")}") == git(c, "rev-parse", "HEAD"), p.stderr)

def main():
    if not os.path.exists(B): sys.exit(B + " is not there")
    r = base(); a = time.time()
    for name, f in [("wire", wire), ("push", push), ("hidden", hidden), ("hostile", hostile), ("bitmaps", bitmaps), ("pairs", pairs), ("http", http), ("proxy", proxy)]:
        if part(name): x = n, bad; f(r); print(f"{name}: {n - x[0] - bad + x[1]} passed, {bad - x[1]} failed, {time.time() - a:.0f} s", flush=True)
    print(f"{n - bad} passed, {bad} failed{' (quick)' if Q else ''}"); sys.exit(bad > 0)
main()
