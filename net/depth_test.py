#!/usr/bin/env python3
"""Shallow clones, fetches and pushes, and bundles: git and bgit on copies of the same repositories. BGIT names the program.
usage: depth_test.py [--quick] [--no-build] [shallow|bundle|damage ...]"""
import os, random, re, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); T = os.environ.get("DEPTH_WORK", H + "/work/net/d"); Q = "--quick" in sys.argv; ONLY = [a for a in sys.argv[1:] if a[0] != "-"]
if "BGIT" not in os.environ and "--no-build" not in sys.argv and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H).returncode: sys.exit(1)
E = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
E.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "HOME": T, "XDG_CONFIG_HOME": T + "/none", "TZ": "UTC", "LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0", **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@example.com"), ("DATE", "1700000000 +0000"))}})
subprocess.run(["chmod", "-R", "u+w", T], capture_output=True); shutil.rmtree(T, ignore_errors=True); os.makedirs(T + "/x"); R = random.Random(11); n = bad = 0; seq = 0
def run(*c, d=T, inp=None, env={}):
    assert os.path.realpath(d).startswith(os.path.realpath(T)), d
    try: return subprocess.run(c, cwd=d, env={**E, **({"GIT_CEILING_DIRECTORIES": T} if c[0] == "git" else {}), **env}, input=inp, stdin=None if inp is not None else subprocess.DEVNULL, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(c, 999, b"", b"timeout")
def git(d, *c, **k):
    r = run("git", *c, d=d, **k)
    if r.returncode: raise SystemExit(f"git {c} in {d}: {r.stderr.decode()}")
    return r.stdout.decode("utf-8", "surrogateescape").strip()
def ok(name, x, *info):
    global n, bad
    n += 1
    if not x: bad += 1; print("FAIL", name, *[str(i)[:500] for i in info], sep="\n   ", flush=True)
    return x
def part(p): return not ONLY or p in ONLY
def gd(d): return d + "/.git" if os.path.isdir(d + "/.git") else d
def read(p): return open(p, "rb").read() if os.path.exists(p) else None
def fresh(p):
    global seq
    seq += 1; return f"{T}/x/{p}{seq}"
def copy(a, p): b = fresh(p); subprocess.run(["cp", "-a", a, b], check=True); return b
def state(d, config=True):
    g = gd(d); logs = {}
    for r, _, fs in os.walk(g + "/logs"):
        for f in fs: logs[os.path.relpath(os.path.join(r, f), g)] = re.sub(rb"> \d+ ", b"> T ", re.sub(rb"(fetch|clone|bgit|git)[^:\n]*:", b"W:", read(os.path.join(r, f))))
    s = {"refs": git(d, "for-each-ref", "--format=%(objectname) %(refname) %(symref)"), "HEAD": read(g + "/HEAD"), "shallow": sorted(set((read(g + "/shallow") or b"").split())), "logs": logs, "fsck": run("git", "fsck", "--no-dangling", "--no-progress", d=d).returncode,
         "history": sorted(git(d, "rev-list", "--all", "HEAD", "--", d=None) if False else run("git", "rev-list", "--all", d=d).stdout.split()), "count": len(run("git", "rev-list", "--objects", "--all", d=d).stdout.split(b"\n")), "litter": [f for r, ds, fs in os.walk(g) for f in ds + fs if "tmp_" in f or f.endswith((".lock", ".keep"))]}
    if config: s["config"] = read(g + "/config")
    if g != d: s["status"] = run("git", "status", "--porcelain", d=d).stdout
    f = read(g + "/FETCH_HEAD"); s["fetched"] = f and sorted(f.split(b"\n"))
    return s
def same(name, a, b, skip=(), had=None):
    x, y = state(a), state(b)
    # git takes a following tag though it ends at the border of a shallow server; bgit leaves it out like the branches
    more = set(x["refs"].split("\n")) - set(y["refs"].split("\n"))
    if "fetches from shallow []" in name and more and all(" refs/tags/" in l for l in more) and set(y["refs"].split("\n")) <= set(x["refs"].split("\n")): skip = (*skip, "refs", "history", "fetched", "count")
    d = [k for k in x if x[k] != y[k] and k not in skip]
    ok(name, not d, *[f"{k}\n      git:  {str(x[k])[:220]}\n      bgit: {str(y[k])[:220]}" for k in d], "before: " + str(had)); return not d
def commit(d, i, name="f"):
    p = f"{d}/{name}{R.randrange(5)}"; open(p, "a").write(f"{i} {R.random()}\n" * R.choice([1, 40])); git(d, "add", "-A"); t = f"{1600000000 + i * 1000} +0000"; git(d, "commit", "-qm", f"c{i}\n\nbody", env={"GIT_AUTHOR_DATE": t, "GIT_COMMITTER_DATE": t}); return git(d, "rev-parse", "HEAD")
def make(d, size, seed):
    """main with merges, side branches, tags of both kinds; dates one after the other"""
    global R
    R = random.Random(seed); os.makedirs(d); git(d, "init", "-q", "-b", "main"); git(d, "config", "gc.auto", "0"); git(d, "config", "uploadpack.allowAnySHA1InWant", "true"); heads = ["main"]
    for i in range(size):
        commit(d, i); z = R.randrange(9)
        t = {"GIT_COMMITTER_DATE": f"{1600000000 + i * 1000 + 500} +0000", "GIT_AUTHOR_DATE": f"{1600000000 + i * 1000 + 500} +0000"}
        if z == 0: git(d, "tag", f"l{i}")
        if z == 1: git(d, "tag", "-a", "-m", "tag", f"a{i}", env=t)
        if z == 2: git(d, "checkout", "-q", "-b", f"s{i}"); heads.append(f"s{i}")
        if z == 3: git(d, "checkout", "-q", R.choice(heads))
        if z == 4: run("git", "merge", "-q", "-X", "ours", "-m", f"m{i}", R.choice(heads), d=d, env=t); run("git", "merge", "--abort", d=d) if os.path.exists(d + "/.git/MERGE_HEAD") else 0
    git(d, "reset", "-q", "--hard"); git(d, "checkout", "-q", "main"); return d
def both(name, a, b, *args, code=True, skip=(), va=()):
    """the same command in a (by git) and in b (by bgit), which are copies"""
    had = (read(gd(b) + "/shallow") or b"").split(); x, y = run("git", *va, *args, d=a), run(B, *va, *args, d=b)
    if x.returncode: skip = (*skip, "fetched")   # git empties FETCH_HEAD first
    if ok(name + " code", x.returncode == y.returncode, args, x.returncode, x.stderr[-300:], y.returncode, y.stderr[-300:]): return x, y, same(name, a, b, skip, had)
    return x, y, False
def clone(name, *args, va=()):
    a, b = fresh("cg"), fresh("cb"); x, y = run("git", *va, "clone", "-q", *args, a), run(B, *va, "clone", "-q", *args, b)
    if ok(name + " code", x.returncode == y.returncode, args, x.returncode, x.stderr[-300:], y.returncode, y.stderr[-300:]) and x.returncode == 0 and same(name, a, b): return a, b
    if y.returncode: ok(name + " leaves nothing", not os.path.exists(b))
    return None
V0 = ("-c", "protocol.version=0")
if part("shallow"):
    for i in range(5 if Q else 10):
        src = make(f"{T}/s{i}", R.choice([3, 12, 30]), i); url = "file://" + src; nc = int(git(src, "rev-list", "--count", "HEAD")); tags = git(src, "tag").split(); mid = 1600000000 + R.randrange(30) * 1000
        cuts = [["--depth=1"], ["--depth=3"], ["--depth=2", "--no-single-branch"], ["--depth=1000"], [f"--shallow-since={mid} +0000"], ["--depth=1", "--no-tags"], ["--depth=1", "--bare"], ["--depth=2", "--mirror"], ["--single-branch"], ["--single-branch", "--bare"], ["--depth=1", "-n"]] + ([["--depth=1", "-b", tags[0]], ["--single-branch", "-b", tags[-1]], ["--shallow-exclude=" + R.choice(tags)]] if tags else [])
        got = []
        for c in cuts:
            for v in ((), V0):
                r = clone(f"{i} clone {c} {v}", *c, url, va=v)
                if r and "--bare" not in c and "--mirror" not in c: got.append((c, r))
        t = fresh("l"); r = run(B, "clone", "-q", "--depth=1", src, t); ok(f"{i} local", r.returncode == 0 and b"--depth is ignored in local clones" in r.stderr and not os.path.exists(t + "/.git/shallow"), r); clone(f"{i} bad depth", "--depth=0", url)
        # the server moves on, and the clones fetch
        base = {c: git(src, "rev-parse", c) for c in ["main"]}
        for j in range(R.choice([0, 1, 4])): commit(src, 100 + j)
        if R.random() < .3 and nc > 3: git(src, "reset", "-q", "--hard", "HEAD~2"); commit(src, 200)
        git(src, "tag", "-a", "-m", "x", "new", env={"GIT_COMMITTER_DATE": "1600200000 +0000"}); git(src, "branch", "fresh", "HEAD~1") if int(git(src, "rev-list", "--count", "HEAD")) > 1 else 0
        for c, (a, b) in (R.sample(got, min(4, len(got))) if Q else got):
            for z in ([], ["--depth=1"], ["--depth=2"], ["--deepen=1"], ["--deepen=3", "origin", "main"], ["--unshallow"], ["--unshallow", "--tags"], [f"--shallow-since={mid} +0000"], ["--depth=5", "origin", "+refs/heads/*:refs/remotes/origin/*"], ["--depth=2147483647"], ["--deepen=0"], ["-p", "--depth=4"]) + (([f"--shallow-exclude={tags[0]}"],) if tags else ()):
                if Q and R.random() < .5: continue
                v = R.choice([(), V0]); p, q = copy(a, "fg"), copy(b, "fb"); x, y, eq = both(f"{i} {c} fetch {z} {v}", p, q, "fetch", "-q", *z, va=v)
                if x.returncode == 0 and eq: z2 = R.choice([["--unshallow"], ["--deepen=2"], ["--depth=1"], []]); both(f"{i} {c} fetch {z} then {z2}", p, q, "fetch", "-q", *z2)
                [shutil.rmtree(o, ignore_errors=True) for o in (p, q)]
            # push from the shallow clone, to the server as it is and to an empty one
            t = copy(a, "pc"); git(t, "config", "remote.pushdefault", "origin"); commit(t, 300, "p"); git(t, "branch", "side", "HEAD"); other = fresh("e"); run("git", "init", "-q", "--bare", other)
            for name, to in (("server", src), ("empty", other)):
                for spec in (["HEAD:refs/heads/pushed"], ["HEAD:refs/heads/main"], ["-f", "HEAD:refs/heads/fresh"]):
                    if to == src and spec == ["HEAD:refs/heads/main"]: continue
                    for upd in ("false", "true"):
                        sa, sb = copy(to, "sg"), copy(to, "sb"); [git(s, "config", "receive.shallowUpdate", upd) for s in (sa, sb)]; ca, cb = copy(t, "g"), copy(t, "b")
                        x, y = run("git", "push", "-q", "file://" + sa, *spec, d=ca), run(B, "push", "-q", "file://" + sb, *spec, d=cb); ok(f"{i} {c} push {name} {spec} {upd} code", x.returncode == y.returncode, x.returncode, x.stderr[-400:], y.returncode, y.stderr[-400:]); same(f"{i} {c} push {name} {spec} {upd}", sa, sb)
                        [shutil.rmtree(o, ignore_errors=True) for o in (sa, sb, ca, cb)]
        # a server that is shallow itself
        s2 = fresh("sh"); git(T, "clone", "-q", "--bare", "--depth=2", "--no-single-branch", url, s2); full = copy(src, "full"); git(full, "checkout", "-q", "-b", "mine"); commit(full, 400)
        for v in ((), V0):
            clone(f"{i} from shallow {v}", "file://" + s2, va=v); clone(f"{i} from shallow, less {v}", "--depth=1", "file://" + s2, va=v); clone(f"{i} from shallow, more {v}", "--depth=9", "file://" + s2, va=v); clone(f"{i} reject {v}", "--reject-shallow", "file://" + s2, va=v)
            old = fresh("old"); git(T, "init", "-q", "-b", "main", old); commit(old, 1)
            for z in ([], ["--update-shallow"], ["--depth=1"]):
                for name, d in (("full", full), ("unrelated", old)):
                    p, q = copy(d, "fg"), copy(d, "fb"); both(f"{i} {name} fetches from shallow {z} {v}", p, q, "fetch", "-q", *z, "file://" + s2, "refs/heads/*:refs/remotes/sh/*", va=v, skip=("count",))
        # to a shallow server
        c1 = fresh("w"); git(T, "clone", "-q", "file://" + s2, c1); commit(c1, 500)
        sa, sb = copy(s2, "sg"), copy(s2, "sb"); x, y = run("git", "push", "-q", "file://" + sa, "HEAD:refs/heads/up", d=copy(c1, "g")), run(B, "push", "-q", "file://" + sb, "HEAD:refs/heads/up", d=copy(c1, "b")); ok(f"{i} push to shallow", x.returncode == y.returncode, x.stderr, y.stderr); same(f"{i} push to shallow", sa, sb)
        for x in os.listdir(T + "/x"): subprocess.run(["chmod", "-R", "u+w", f"{T}/x/{x}"], capture_output=True); shutil.rmtree(f"{T}/x/{x}", ignore_errors=True)
if part("bundle") or part("damage"):
    def norm(h): L = (h or b"").split(b"\n"); return sorted(l for l in L if l[:1] == b"-"), [l for l in L if l[:1] != b"-"]   # with several prerequisites git's order is not always bgit's
    def head(p): d = read(p); return d and d[:d.find(b"\n\n") + 2]
    for i in range(6 if Q else 20):
        src = make(f"{T}/b{i}", R.choice([1, 5, 12, 30]), 500 + i); nc = int(git(src, "rev-list", "--count", "HEAD")); tags = git(src, "tag").split(); heads = git(src, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
        argsets = [["--all"], ["main"], ["HEAD"], ["HEAD", "main"], ["--branches"], ["--branches", "--tags"], ["-1", "main"], ["--all", "-n", "3"], ["main", "^main"], ["nothing"], [], ["--since=1600005500 +0000", "--all"], ["refs/heads/main"], ["--version=3", "--all"]] + ([[f"main~{nc//3}..main"], ["main", f"^main~{nc//2}"], ["--all", "--not", f"main~{nc//2}"], [f"HEAD~1.."]] if nc > 3 and int(git(src, "rev-list", "--first-parent", "--count", "HEAD")) > nc//2 else []) + ([[tags[0]], [tags[-1], "^" + tags[0]]] if tags else []) + ([[heads[-1], "^main"], ["--branches", "^" + heads[-1]]] if len(heads) > 1 else [])
        for a in (argsets if part("bundle") else argsets[:1]):
            p, q = fresh("g") + ".bundle", fresh("b") + ".bundle"; v = [x for x in a if x.startswith("--version")]; w = [x for x in a if x not in v]
            x, y = run("git", "bundle", "create", "-q", *v, p, *w, d=src), run(B, "bundle", "create", "-q", *v, q, *w, d=src)
            if not ok(f"{i} create {a}", (x.returncode == 0) == (y.returncode == 0) and norm(head(p)) == norm(head(q)), x.returncode, x.stderr, head(p), y.returncode, y.stderr, head(q)) or x.returncode: continue
            r = [run("git", "bundle", "verify", f, d=src) for f in (p, q)]; ok(f"{i} git verifies {a}", r[0].returncode == r[1].returncode == 0 and sorted(r[0].stdout.split(b"\n")) == sorted(r[1].stdout.split(b"\n")), r)
            empty = fresh("e"); git(T, "init", "-q", "-b", "main", empty); half = fresh("h"); git(T, "clone", "-q", "--no-local", src, half)
            if nc > 2: run("git", "reset", "-q", "--hard", f"HEAD~{nc//4}", d=half); [run("git", "update-ref", "-d", x, d=half) for x in git(half, "for-each-ref", "--format=%(refname)").split() if x != "refs/heads/main"]; run("git", "reflog", "expire", "--expire=now", "--all", d=half); run("git", "gc", "-q", "--prune=now", d=half)
            for f in (p, q):
                for s in ([], ["main"], ["refs/heads/main", "HEAD"], ["none"]): x, y = run("git", "bundle", "list-heads", f, *s, d=src), run(B, "bundle", "list-heads", f, *s, d=src); ok(f"{i} list-heads {a} {s}", (x.returncode, x.stdout) == (y.returncode, y.stdout), x, y)
                for name, d in (("empty", empty), ("half", half), ("source", src)):
                    x, y = run("git", "bundle", "verify", f, d=d), run(B, "bundle", "verify", f, d=d); ok(f"{i} verify {a} {name}", (x.returncode, x.stdout) == (y.returncode, y.stdout), x, y)
                    da, db = copy(d, "ug"), copy(d, "ub"); x, y = run("git", "bundle", "unbundle", f, d=da), run(B, "bundle", "unbundle", f, d=db)
                    # git takes a tag without its commit, and the repository is broken then; bgit refuses it.
                    if x.returncode == 0 and y.returncode == 128 and run("git", "rev-list", "--objects", "--stdin", d=da, inp=b"\n".join(l.split()[0] for l in x.stdout.split(b"\n") if l)).returncode:
                        z = [run(b, "fetch", "-q", f, "refs/*:refs/x/*", d=copy(d, "ux")).returncode != 0 for b in ("git", B)]; ok(f"{i} incomplete {a} {name}", all(z), z); continue
                    ok(f"{i} unbundle {a} {name}", (x.returncode == 0, x.stdout) == (y.returncode == 0, y.stdout), x, y); m = run("git", "bundle", "list-heads", f, d=src).stdout.split(b"\n")
                    if x.returncode == 0: ids = b"\n".join(l.split()[0] for l in m if l); c = [run("git", "rev-list", "--objects", "--stdin", d=o, inp=ids) for o in (da, db)]; ok(f"{i} unbundled {a} {name}", c[0].returncode == c[1].returncode == 0 and sorted(c[0].stdout.split()) == sorted(c[1].stdout.split()), c[1].stderr)
                    da, db = copy(d, "ug"), copy(d, "ub"); both(f"{i} fetch from {a} {name}", da, db, "fetch", "-q", f, "refs/*:refs/x/*")
                x, y = run("git", "ls-remote", f), run(B, "ls-remote", f); ok(f"{i} ls-remote {a}", (x.returncode, x.stdout) == (y.returncode, y.stdout), x, y)
                clone(f"{i} clone from {a}", f); clone(f"{i} clone --bare from {a}", "--bare", f)
            if part("damage"):
                good = read(q); names = ("list-heads", "verify", "unbundle")
                for j in range(8 if Q else 40):
                    z = bytearray(good); k = R.randrange(4); h = len(head(q))
                    if k == 0: z = z[:R.randrange(len(z))]
                    elif k == 1: z[R.randrange(h)] ^= 1 << R.randrange(8)
                    else: z[R.randrange(h, len(z))] ^= 1 << R.randrange(8)
                    f = fresh("d"); open(f, "wb").write(z); da, db = copy(empty, "ug"), copy(empty, "ub"); g = [run("git", "bundle", c, f, d=da).returncode for c in names]; o = [run(B, "bundle", c, f, d=db) for c in names]
                    ok(f"{i} damage {j}", all(x.returncode in (0, 1, 128) for x in o) and (o[2].returncode == 0) <= (g[2] == 0), k, g, o); t = fresh("c"); x = run(B, "clone", "-q", f, t); ok(f"{i} damage {j} clone", x.returncode in (0, 1, 128) and (x.returncode == 0 or not os.path.exists(t)), x)
        for x in os.listdir(T + "/x"): subprocess.run(["chmod", "-R", "u+w", f"{T}/x/{x}"], capture_output=True); (shutil.rmtree if os.path.isdir(f"{T}/x/{x}") else os.unlink)(f"{T}/x/{x}")
print(f"{n} checks, {bad} failed"); sys.exit(bad > 0)
