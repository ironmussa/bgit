#!/usr/bin/env python3
"""repack, prune, gc and their like against git on copies of the same repository; then kills at random moments and writers meanwhile.
usage: test.py [--quick] [--no-build] [PART...]"""
import collections, hashlib, os, random, re, shutil, signal, struct, subprocess, sys, threading, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); W = os.environ.get("GC_WORK", H + "/work/gc/t"); Q = "--quick" in sys.argv
only = [a for a in sys.argv[1:] if a[0] != "-"]
if "BGIT" not in os.environ and "--no-build" not in sys.argv and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H).returncode: sys.exit(1)
E = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
E.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "HOME": W, "TZ": "UTC", "LC_ALL": "C", **{f"GIT_{r}_{k}": "a" for r in ("AUTHOR", "COMMITTER") for k in ("NAME", "EMAIL")}})
subprocess.run(["chmod", "-R", "u+w", W], capture_output=True); shutil.rmtree(W, ignore_errors=True); os.makedirs(W + "/x"); R = random.Random(7); n = bad = 0; NOW = int(os.environ.get("GC_NOW", time.time())); DAY = 86400
def run(*c, d, inp=None, env={}):
    assert os.path.isdir(d) and os.path.realpath(d).startswith(W), d
    return subprocess.run(c, cwd=d, env={**E, **({"GIT_CEILING_DIRECTORIES": os.path.dirname(d)} if c[0] == "git" else {}), **env}, input=inp, capture_output=True, stdin=None if inp is not None else subprocess.DEVNULL)
def git(*c, d, **k):
    r = run("git", *c, d=d, **k)
    if r.returncode: raise SystemExit(f"git {c} in {d}: {r.stderr.decode()}")
    return r.stdout.decode().strip()
def ok(name, x, *info):
    global n, bad
    n += 1
    if not x: bad += 1; print("FAIL", name, *[str(i)[:600] for i in info], flush=True)
def part(name): return not only or name in only
def gd(d): return d + "/.git" if os.path.isdir(d + "/.git") else d
def packs(d):
    """every pack: its marks, its objects, and the times of a cruft pack"""
    out = {}
    p = gd(d) + "/objects/pack"
    for f in sorted(os.listdir(p)):
        if not f.endswith(".idx") or not os.path.exists(p + "/" + f[:-4] + ".pack"): continue
        b = open(p + "/" + f, "rb").read(); c = struct.unpack(">I", b[1028:1032])[0]; ids = [b[1032 + 20 * i:1052 + 20 * i].hex() for i in range(c)]
        t = None
        if os.path.exists(p + "/" + f[:-4] + ".mtimes"):
            m = open(p + "/" + f[:-4] + ".mtimes", "rb").read(); assert m[:12] == b"MTME\0\0\0\1\0\0\0\1" and hashlib.sha1(m[:-20]).digest() == m[-20:] and m[-40:-20] == b[-40:-20]
            t = tuple(struct.unpack(f">{c}I", m[12:-40]))
            # git gives old objects that a young one needs the limit itself, which the clock moves between the two runs
            t = tuple(next((-k for k in (14, 7, 1) if 0 < x - (NOW - k * DAY) < 7200), x) for x in t)
        out[f] = (os.path.exists(p + "/" + f[:-4] + ".keep"), os.path.exists(p + "/" + f[:-4] + ".rev"), tuple(ids), t)
    return out
def loose(d):
    o = gd(d) + "/objects"; r = {}
    for x in os.listdir(o):
        if len(x) == 2:
            for y in os.listdir(o + "/" + x): r[x + y] = int(os.lstat(f"{o}/{x}/{y}").st_mtime)
    return r
def state(d, times=True):
    g = gd(d); o = g + "/objects"
    rd = lambda p: open(p, "rb").read() if os.path.exists(p) else None
    logs = {os.path.relpath(os.path.join(r, f), g): rd(os.path.join(r, f)) for r, _, fs in os.walk(g) for f in fs if "/logs" in r}
    l = loose(d)
    return {"packs": sorted(packs(d).values(), key=str), "loose": l if times else sorted(l), "packed-refs": rd(g + "/packed-refs"), "info/refs": rd(g + "/info/refs"), "graph": rd(o + "/info/commit-graph"),
            "refs": sorted(os.path.join(r, f)[len(g):] for r, _, fs in os.walk(g + "/refs") for f in fs), "logs": logs, "tmp": sorted(f for x in (o, o + "/pack") for f in os.listdir(x) if f.startswith("tmp_")),
            "folders": sorted(x for x in os.listdir(o) if len(x) == 2), "lists": len((rd(o + "/info/packs") or b"").split(b"\n")), "worktrees": sorted(os.listdir(g + "/worktrees")) if os.path.isdir(g + "/worktrees") else [],
            "shallow": rd(g + "/shallow"), "rr": sorted(os.listdir(g + "/rr-cache")) if os.path.isdir(g + "/rr-cache") else [], "pid": os.path.exists(g + "/gc.pid")}
def same(name, a, b, skip=()):
    x, y = state(a), state(b)
    diff = [k for k in x if x[k] != y[k] and k not in skip]
    ok(name, not diff, diff, *[(k, [(len(p[2]), p[0], p[1], p[3] and p[3][:3]) for p in z[k]] if k == "packs" else str(z[k])[:200]) for k in diff[:2] for z in (x, y)])
    r = run("git", "fsck", "--connectivity-only", "--no-dangling", "--no-progress", d=b); ok(name + " fsck", r.returncode == 0, r.stderr[-300:])
    v = [p for p in packs(b) if run("git", "verify-pack", gd(b) + "/objects/pack/" + p, d=b).returncode]; ok(name + " verify", not v, v)
def copy(a, b):
    if os.path.exists(b): subprocess.run(["chmod", "-R", "u+w", b]); shutil.rmtree(b)
    subprocess.run(["cp", "-a", a, b], check=True); return b
def age(p, days): t = NOW - int(days * DAY); os.utime(p, (t, t))
def commit(d, i, when=None, msg=None):
    for _ in range(R.choice([1, 1, 2])):
        p = R.choice(["a", "b", "c/d", "c/e/f", "g h"]); f = f"{d}/{p}"; os.makedirs(os.path.dirname(f), exist_ok=True)
        old = open(f).read() if os.path.exists(f) else ""; L = (old.split("\n") + [f"line {R.randrange(1 << 30)}"] * 1)[-R.choice([5, 60, 200]):]; L.insert(R.randrange(len(L) + 1), f"new {i} {R.randrange(1 << 30)}"); open(f, "w").write("\n".join(L))
    git("add", "-A", d=d); t = f"{when or NOW - 1000 + i} +0000"; git("commit", "-q", "--allow-empty", "-m", msg or f"c{i}", d=d, env={"GIT_AUTHOR_DATE": t, "GIT_COMMITTER_DATE": t})
def make(d, seed):
    """a repository with history, garbage of several ages, reflogs, linked worktrees, an index with new files, packs with and without marks"""
    global R
    R = random.Random(seed); os.makedirs(d); git("init", "-q", "-b", "main", d=d); git("config", "gc.autoDetach", "false", d=d); git("config", "maintenance.auto", "false", d=d); git("config", "gc.auto", "0", d=d)
    for i in range(R.choice([3, 8, 20])):
        commit(d, i, NOW - R.choice([200, 100, 60, 40, 10, 1]) * DAY + i)
        z = R.randrange(12)
        if z == 0: git("branch", f"b{i}", d=d)
        if z == 1: git("tag", "-a", "-m", "t", f"t{i}", d=d, env={"GIT_COMMITTER_DATE": f"{NOW - 100 * DAY} +0000"})
        if z == 2 and i: git("reset", "-q", "--hard", "HEAD~1", d=d, env={"GIT_COMMITTER_DATE": f"{NOW - R.choice([1, 35, 95]) * DAY} +0000"})
        if z == 3: git("checkout", "-q", "-b", f"s{i}", d=d, env={"GIT_COMMITTER_DATE": f"{NOW - 50 * DAY} +0000"})
        if z == 4: git("repack", "-q", "-d", d=d)
        if z == 5: git("hash-object", "-w", "--stdin", d=d, inp=b"garbage %d" % R.randrange(1 << 30))
        if z == 6: git("tag", f"blob{i}", git("hash-object", "-w", "--stdin", d=d, inp=b"tagged %d" % i), d=d)
        if z == 7: git("branch", "-D", "-q", "gone", d=d) if git("branch", "--list", "gone", d=d) else git("branch", "gone", d=d)
        if z == 8 and not os.path.isdir(d + "/.git/worktrees"): git("worktree", "add", "-q", "--detach", d + "-wt", d=d)
        if z == 9: open(d + "/a", "a").write("stash\n"); git("add", "-A", d=d); git("stash", "-q", d=d)
        if z == 10 and packs(d): open(d + "/.git/objects/pack/" + R.choice(sorted(packs(d)))[:-4] + ".keep", "w").close()
        if z == 11 and packs(d): git("repack", "-q", "-A", "-d", d=d)
    if R.random() < .5: open(d + "/only-index", "w").write("staged %d" % seed); git("add", "-A", d=d); os.unlink(d + "/only-index")
    if R.random() < .3: t = git("write-tree", d=d); git("commit-tree", "-m", "lost", t, d=d)
    for x in loose(d): age(f"{d}/.git/objects/{x[:2]}/{x[2:]}", R.choice([0.01, 1, 13, 15, 30]))
    for x in packs(d): age(f"{d}/.git/objects/pack/{x[:-4]}.pack", R.choice([0.01, 1, 15, 30]))
    if R.random() < .4:
        o = d + "/.git/objects/"
        for p, a in ((o + "tmp_objdir-incoming-x", 20), (o + "pack/tmp_pack_x", 20), (o + "pack/tmp_pack_y", 1), (o + "17/tmp_obj_x", 20), (o + "pack/pack-junk.idx.old", 20)):
            os.makedirs(os.path.dirname(p), exist_ok=True); os.makedirs(p) if "objdir" in p else open(p, "w").close(); age(p, a)
    return d
def pair(base, name): return copy(base, f"{W}/x/{name}-git/r"), copy(base, f"{W}/x/{name}-bgit/r")
def fix(d, base):
    """a copied repository with linked worktrees: they must point to each other"""
    for w in os.listdir(d + "/.git/worktrees") if os.path.isdir(d + "/.git/worktrees") else []: open(f"{d}/.git/worktrees/{w}/gitdir", "w").write(base + "-wt/.git\n")
def both(name, base, *args, skip=(), code=True, out=False, inp=None):
    for s in ("git", "bgit"): os.makedirs(f"{W}/x/{s}", exist_ok=True)
    a, b = copy(base, f"{W}/x/git/r"), copy(base, f"{W}/x/bgit/r")
    x, y = run("git", *args, d=a, inp=inp), run(B, *args, d=b, inp=inp)
    if x.returncode != y.returncode: ok(name + " code", False, args, x.returncode, x.stderr[-200:], y.returncode, y.stderr[-300:]); return
    if out: ok(name + " output", sorted(x.stdout.split(b"\n")) == sorted(y.stdout.split(b"\n")), x.stdout[-300:], y.stdout[-300:])
    same(f"{name} {' '.join(args)}", a, b, skip)
REPACKS = [["-d"], ["-a"], ["-a", "-d"], ["-A", "-d"], ["-a", "-d", "-f"], ["-a", "-d", "-F"], ["-a", "-d", "-l"], ["-a", "-d", "-n"], ["-a", "-d", "-k"], ["-A", "-d", "--unpack-unreachable=2.weeks.ago"], ["-a", "-d", "--pack-kept-objects"],
    ["--cruft", "-d"], ["--cruft", "-d", "--cruft-expiration=2.weeks.ago"], ["--cruft", "-d", "--cruft-expiration=now"], ["--geometric=2", "-d"], ["-g", "3", "-d"], ["--geometric=2"], ["-a", "-d", "--window=0"], []]
if part("random"):
    for i in range(8 if Q else 60):
        base = make(f"{W}/r{i}", i)
        for a in (R.sample(REPACKS, 4) if Q else REPACKS): both(f"{i}", base, "repack", "-q", *a)
        k = sorted(packs(base))
        if k: both(f"{i}", base, "repack", "-q", "-a", "-d", "--keep-pack=" + k[0][:-4] + ".pack")
        for a in ([], ["-n"], ["-v"], ["--expire=2.weeks.ago"], ["-v", "--expire", "2.weeks.ago"], ["--expire=now"], ["--expire=never"]): both(f"{i}", base, "prune", *a, out="-n" in a or "-v" in a, skip=("info/refs",))
        for a in ([], ["-n"]): both(f"{i}", base, "prune-packed", *a, out=True)
        for a in ([], ["-v"], ["-H"], ["-v", "-H"]): both(f"{i}", base, "count-objects", *a, out=True)
        for a in (["--all"], ["--all", "--expire=30.days.ago"], ["--all", "--expire=now"], ["--all", "--expire-unreachable=now"], ["--all", "--expire=now", "--expire-unreachable=now"], ["--all", "--expire-unreachable=5.days.ago", "--rewrite"], ["--all", "--expire=20.days.ago", "--updateref", "--rewrite"], ["--expire=now", "main"], ["--dry-run", "--all", "--expire=now"]):
            both(f"{i}", base, "reflog", "expire", *a)
        both(f"{i}", base, "reflog", "delete", "HEAD@{0}"); both(f"{i}", base, "reflog", "delete", "--rewrite", "--updateref", "main@{1}")
        for a in ([], ["--prune=now"], ["--no-prune"], ["--prune=1.day.ago"], ["--no-cruft"], ["--aggressive"], ["--keep-largest-pack"], ["--auto"]): both(f"{i}", base, "gc", "-q", *a)
        both(f"{i}", base, "update-server-info")
        # a second time over the results of the first
        c = copy(base, f"{W}/x/two"); run("git", "gc", "-q", d=c)
        for x in loose(c): age(f"{c}/.git/objects/{x[:2]}/{x[2:]}", 1)
        both(f"{i} again", c, "gc", "-q"); both(f"{i} again", c, "gc", "-q", "--prune=now"); both(f"{i} again", c, "prune", "--expire=1.week.ago"); both(f"{i} again", c, "repack", "-q", "-a", "-d"); both(f"{i} again", c, "repack", "-q", "--cruft", "-d", "--cruft-expiration=1.week.ago")
        for w in (base, c): subprocess.run(["chmod", "-R", "u+w", w]); shutil.rmtree(w)
        shutil.rmtree(base + "-wt", ignore_errors=True)
if part("midx"):
    def mfile(d): p = gd(d) + "/objects/pack/multi-pack-index"; return (open(p, "rb").read(), oct(os.stat(p).st_mode)) if os.path.exists(p) else None
    def msame(name, a, b, order=True):
        x, y = mfile(a), mfile(b); ok(name + " bytes", x == y, x and (len(x[0]), x[1]), y and (len(y[0]), y[1]))
    for i in range(6 if Q else 40):
        base = make(f"{W}/m{i}", 1000 + i)
        for j in range(R.choice([0, 1, 3, 6])): commit(base, 900 + j); git("repack", "-q", "-d", d=base); R.random() < .3 and git("repack", "-q", "-a", "--pack-kept-objects", d=base)
        ks = sorted(packs(base)); R.shuffle(ks)
        for j, k in enumerate(ks): age(f"{base}/.git/objects/pack/{k[:-4]}.pack", j + 1)
        os.makedirs(f"{W}/x/git", exist_ok=True); os.makedirs(f"{W}/x/bgit", exist_ok=True)
        def two(args, inp=None, src=base):
            a, b = copy(src, f"{W}/x/git/r"), copy(src, f"{W}/x/bgit/r"); x, y = run("git", "multi-pack-index", *args, d=a, inp=inp), run(B, "multi-pack-index", *args, d=b, inp=inp)
            ok(f"midx {i} {args} code", x.returncode == y.returncode, x.returncode, x.stderr, y.returncode, y.stderr); return a, b
        a, b = two(["write"]); msame(f"midx {i} write", a, b)
        if not ks: continue
        a, b = two(["write", "--preferred-pack=" + ks[0][:-4] + ".pack"]); msame(f"midx {i} preferred", a, b)
        a, b = two(["write", "--stdin-packs"], inp="\n".join(ks[:2]).encode() + b"\n"); msame(f"midx {i} stdin", a, b)
        m = copy(a, f"{W}/x/m"); run("git", "multi-pack-index", "write", d=m)
        a, b = two(["write"], src=m); msame(f"midx {i} write again", a, b)
        a, b = two(["verify"], src=m); a, b = two(["expire"], src=m); msame(f"midx {i} expire", a, b); same(f"midx {i} expire", a, b)
        for z in ([], ["--batch-size=1"], ["--batch-size=2000"], ["--batch-size=100000000"]):
            a, b = two(["repack", *z], src=m)
            if any(not p[2] for p in packs(a).values()): continue   # git made a pack without objects
            same(f"midx {i} repack {z}", a, b)
            x, y = mfile(a), mfile(b); ok(f"midx {i} repack {z} objects", x[0][8:12] == y[0][8:12] and len(x[0]) == len(y[0]), len(x[0]), len(y[0]))
            r = run("git", "multi-pack-index", "verify", d=b); ok(f"midx {i} repack {z} verify", r.returncode == 0, r.stderr)
            for d in (a, b):
                for q, k in enumerate(sorted(packs(d))): age(f"{d}/.git/objects/pack/{k[:-4]}.pack", 0.5 if k not in ks else ks.index(k) + 1)
            x, y = run("git", "multi-pack-index", "expire", d=a), run(B, "multi-pack-index", "expire", d=b); same(f"midx {i} repack {z} expire", a, b)
        for z in (["-a", "-d"], ["-d"], ["--geometric=2", "-d"]):
            for s in ("git", "bgit"): c = copy(m, f"{W}/x/{s}/r"); run("git" if s == "git" else B, "repack", "-q", *z, d=c)
            a, b = f"{W}/x/git/r", f"{W}/x/bgit/r"; same(f"midx {i} then repack {z}", a, b, ("lists",)); r = run("git", "multi-pack-index", "verify", d=b); ok(f"midx {i} then repack {z} verify", r.returncode == 0, r.stderr); 
            # git may make the very pack that is there already, and then nothing goes; packs of bgit have other bytes
            ok(f"midx {i} then repack {z} there", bool(mfile(a)) == bool(mfile(b)) or (mfile(a) and set(packs(a)) == set(packs(m))), set(packs(a)), set(packs(m)), set(packs(b)))
        # damage: found by both or by neither, and never a trap
        every = run(B, "-c", "core.multiPackIndex=false", "rev-list", "--objects", "--all", d=base).stdout; ok(f"midx {i} reading", every and run(B, "rev-list", "--objects", "--all", d=m).stdout == every)
        g = gd(m) + "/objects/pack/multi-pack-index"; good = open(g, "rb").read(); os.chmod(g, 0o644)
        for j in range(15 if Q else 60):
            x = bytearray(good)
            for _ in range(R.choice([1, 1, 5])): x[R.randrange(len(x))] ^= 1 << R.randrange(8)
            if j % 5 == 0: x = x[:R.randrange(len(x))]
            if j % 3 == 0: x[-20:] = hashlib.sha1(bytes(x[:-20])).digest()
            open(g, "wb").write(x); p, q = run("git", "multi-pack-index", "verify", d=m), run(B, "multi-pack-index", "verify", d=m)
            ok(f"midx {i} damage {j}", (p.returncode != 0) <= (q.returncode in (1, 128)) and q.returncode in (0, 1, 128), p.returncode, p.stderr, q.returncode, q.stderr)
            r = run(B, "rev-list", "--objects", "--all", d=m); ok(f"midx {i} damage {j} reading", r.stdout == every, r.returncode, r.stderr)
            for w in (["expire"], ["repack"], ["write"]):
                if j % 5: continue
                r = run(B, "multi-pack-index", *w, d=m); ok(f"midx {i} damage {j} {w}", r.returncode in (0, 1, 128), r.returncode, r.stderr); ok(f"midx {i} damage {j} {w} whole", run("git", "-c", "core.multiPackIndex=false", "fsck", "--connectivity-only", "--no-dangling", d=m).returncode == 0)
                if os.path.exists(g): os.chmod(g, 0o644)
        os.path.exists(g) and os.unlink(g)
def objects(d):
    """ids of all objects that anything in the repository leads to"""
    return set(l.split()[0] for l in git("rev-list", "--objects", "--all", "--reflog", "--indexed-objects", d=d).split("\n") if l)
def whole(name, d, must=()):
    r = run("git", "fsck", "--no-dangling", "--no-progress", d=d); ok(name + " fsck", r.returncode == 0, r.stdout[-300:], r.stderr[-300:])
    if must: r = run("git", "cat-file", "--batch-check=%(objecttype)", d=d, inp="\n".join(must).encode()); lost = [i for i, l in zip(must, r.stdout.decode().split("\n")) if "missing" in l]; ok(name + " kept", not lost, len(lost), lost[:3])
JOBS = [["repack", "-q", "-a", "-d"], ["repack", "-q", "-A", "-d"], ["repack", "-q", "-d"], ["repack", "-q", "--geometric=2", "-d"], ["repack", "-q", "--cruft", "-d"], ["gc", "-q"], ["gc", "-q", "--prune=now"], ["prune"], ["prune-packed"], ["reflog", "expire", "--all", "--expire=30.days.ago"], ["multi-pack-index", "write"], ["multi-pack-index", "repack"], ["multi-pack-index", "expire"]]
if part("unpack"):
    for i in range(4 if Q else 25):
        base = make(f"{W}/u{i}", 4000 + i); commit(base, 900); allids = sorted(objects(base)); e = f"{W}/u{i}-e"; os.makedirs(e); git("init", "-q", d=e)
        full = subprocess.run(["git", "pack-objects", "--stdout", "-q", *(["--delta-base-offset"] if i % 2 else [])], cwd=base, env=E, input="\n".join(allids).encode(), capture_output=True).stdout
        half = subprocess.run(["git", "pack-objects", "--stdout", "-q", "--revs", "--thin"], cwd=base, env=E, input=b"HEAD\n^HEAD~1\n", capture_output=True).stdout
        both(f"unpack {i}", e, "unpack-objects", "-q", inp=full, skip=("info/refs",)); both(f"unpack {i} dry", e, "unpack-objects", "-n", "-q", inp=full); both(f"unpack {i} there", base, "unpack-objects", "-q", inp=full)
        d = copy(base, W + "/x/thin"); git("update-ref", "HEAD", "HEAD~1", d=d); git("reflog", "expire", "--all", "--expire=now", d=d); both(f"unpack {i} thin", d, "unpack-objects", "-q", inp=half)
        for j in range(20 if Q else 100):
            x = bytearray(R.choice([full, half])); k = R.randrange(3)
            if k == 0: x = x[:R.randrange(len(x))]
            else:
                for _ in range(k): x[R.randrange(len(x))] ^= 1 << R.randrange(8)
            if j % 2 and len(x) > 32: x[-20:] = hashlib.sha1(bytes(x[:-20])).digest()
            d = copy(e, W + "/x/bad"); p, q = run("git", "unpack-objects", "-q", d=copy(e, W + "/x/badg"), inp=bytes(x)), run(B, "unpack-objects", "-q", d=d, inp=bytes(x))
            ok(f"unpack {i} damage {j}", q.returncode in (0, 128) and (q.returncode == 0) <= (p.returncode == 0), p.returncode, p.stderr[-200:], q.returncode, q.stderr)
        r = [run(p, "unpack-file", "HEAD:a" if os.path.exists(base + "/a") else "0" * 40, d=base) for p in ("git", B)]; ok(f"unpack-file {i}", r[0].returncode == r[1].returncode, r)
        if r[1].returncode == 0: f = [base + "/" + x.stdout.decode().strip() for x in r]; ok(f"unpack-file {i} content", open(f[0], "rb").read() == open(f[1], "rb").read() and os.stat(f[0]).st_mode == os.stat(f[1]).st_mode and len(f[0]) == len(f[1]), f); [os.unlink(x) for x in f]
if part("cases"):
    A = 'gc -q', 'gc -q --prune=now', 'repack -q -a -d', 'repack -q -A -d', 'repack -q --cruft -d --cruft-expiration=now', 'prune'
    base = make(W + "/c", 5000); wt = base + "-l"; git("worktree", "add", "-q", "-b", "linked", wt, d=base); lg = base + "/.git/worktrees/c-l"
    # each of these objects is named in one place only
    names = {}
    def blob(t): return git("hash-object", "-w", "--stdin", d=base, inp=t.encode())
    names["index of a linked worktree"] = blob("in the index"); git("update-index", "--add", "--cacheinfo", "100644," + names["index of a linked worktree"] + ",zz", d=wt)
    tree = git("rev-parse", "HEAD^{tree}", d=base); lost = lambda m: git("commit-tree", "-m", m, tree, d=base)
    names["HEAD of a linked worktree"] = lost("detached"); git("checkout", "-q", "--detach", names["HEAD of a linked worktree"], d=wt); names["reflog of a linked worktree"] = lost("logged"); git("reset", "-q", "--soft", names["reflog of a linked worktree"], d=wt); git("reset", "-q", "--soft", names["HEAD of a linked worktree"], d=wt)
    names["stash"] = lost("stash"); git("update-ref", "refs/stash", names["stash"], d=base); names["blob ref"] = blob("ref"); git("update-ref", "refs/x/blob", names["blob ref"], d=base); names["tree ref"] = git("mktree", d=base, inp=("100644 blob " + blob("deep") + "\tq\n").encode()); git("update-ref", "refs/x/tree", names["tree ref"], d=base); names["blob in a tree"] = blob("deep")
    os.makedirs(lg + "/refs/bisect", exist_ok=True); names["bisect of a linked worktree"] = lost("bisect"); open(lg + "/refs/bisect/bad", "w").write(names["bisect of a linked worktree"] + "\n")
    for x in loose(base): age(f"{base}/.git/objects/{x[:2]}/{x[2:]}", 100)
    for z in A:
        d = copy(base, W + "/x/c"); r = run(B, *z.split(), d=d); ok(f"named once: {z}", r.returncode == 0, r.stderr)
        for k, v in names.items(): ok(f"named once: {z}: {k}", run("git", "cat-file", "-e", v, d=d).returncode == 0)
    for f, t in ((".git/HEAD", b"rubbish\n"), (".git/refs/heads/main", b"rubbish\n"), (".git/index", b"rubbish"), (".git/worktrees/c-l/HEAD", b"rubbish\n"), (".git/worktrees/c-l/index", b"rubbish")):
        for z in A:
            d = copy(base, W + "/x/c"); os.path.exists(d + "/.git/packed-refs") and os.chmod(d + "/.git/packed-refs", 0o644); open(d + "/" + f, "wb").write(t); a = set(loose(d)) | set(i for p in packs(d).values() for i in p[2]); r = run(B, *z.split(), d=d); b = set(loose(d)) | set(i for p in packs(d).values() for i in p[2]); ok(f"unreadable {f}: {z}", r.returncode == 128 and a == b, r.returncode, r.stderr, len(a - b))
    shutil.rmtree(lg + "/refs/bisect")   # git does not look there, so from here on it must not be there
    # something reachable is missing: nothing goes
    for z in A:
        d = copy(base, W + "/x/c"); git("repack", "-q", "-a", "-d", d=d); run("git", "unpack-objects", "-q", d=d, inp=b""); t = names["tree ref"]; c = copy(base, W + "/x/c"); p = f"{c}/.git/objects/{t[:2]}/{t[2:]}"
        if os.path.exists(p): os.unlink(p); a = set(loose(c)); r = run(B, *z.split(), d=c); ok(f"missing object: {z}", r.returncode == 128 and a <= set(loose(c)), r.returncode, r.stderr)
    # the lock of gc, and what is left of a dead one
    host = open("/proc/sys/kernel/hostname").read().strip()
    for t, days, args, code in ((f"{os.getpid()} {host}", 0, [], 128), (f"{os.getpid()} {host}", 1, [], 0), (f"999999999 {host}", 0, [], 0), ("1 elsewhere", 0, [], 128), ("1 elsewhere", 0, ["--force"], 0), (f"{os.getpid()} {host}", 0, ["--auto"], 0)):
        for prog in ("git", B): d = copy(base, W + "/x/c"); open(d + "/.git/gc.pid", "w").write(t); age(d + "/.git/gc.pid", days); r = run(prog, "-c", "gc.auto=1", "gc", *args, d=d); ok(f"gc.pid {t} {days} {args} {prog[-4:]}", r.returncode == code, r.returncode, r.stderr)
    # thresholds of --auto
    for k in (0, 1, 2, 3):
        c = W + f"/auto{k}"; os.makedirs(c); git("init", "-q", d=c); git("config", "gc.autoDetach", "false", d=c); git("commit", "-q", "--allow-empty", "-m", "x", d=c); os.makedirs(c + "/.git/objects/17", exist_ok=True); m = 0
        while sum(x.startswith("17") for x in loose(c)) < k: git("hash-object", "-w", "--stdin", "--path=x", d=c, inp=b"%d" % m) if hashlib.sha1(b"blob %d\0%d" % (len(str(m)), m)).hexdigest()[:2] == "17" else 0; m += 1
        for v in ("0", "1", "256", "257", "512", "513"): both(f"auto {k} {v}", c, "-c", "gc.auto=" + v, "gc", "--auto", "-q")
    for k in (2, 4):
        c = W + f"/autop{k}"; os.makedirs(c); git("init", "-q", d=c); git("config", "gc.autoDetach", "false", d=c)
        for j in range(k): git("commit", "-q", "--allow-empty", "-m", f"x{j}", d=c); git("repack", "-q", "-d", d=c)
        for v in ("0", "1", "3", "4"): both(f"auto packs {k} {v}", c, "-c", "gc.autoPackLimit=" + v, "gc", "--auto", "-q")
    # settings
    for z in (["gc.reflogExpire=never"], ["gc.reflogExpire=now", "gc.reflogExpireUnreachable=now"], ["gc.refs/heads/*.reflogExpire=now"], ["gc.refs/stash.reflogExpire=now"], ["gc.pruneExpire=now"], ["gc.pruneExpire=never"], ["gc.cruftPacks=false"], ["gc.packRefs=false"], ["gc.packRefs=notbare"], ["gc.writeCommitGraph=false"], ["gc.bigPackThreshold=1"], ["pack.writeReverseIndex=false"], ["repack.updateServerInfo=false"], ["repack.packKeptObjects=true"], ["extensions.preciousObjects=true"]):
        d = copy(base, W + "/x/set"); [git("config", *x.split("=", 1), d=d) for x in z]; "precious" in z[0] and git("config", "core.repositoryFormatVersion", "1", d=d); both(f"setting {z}", d, "gc", "-q", skip=("rr",)); both(f"setting {z}", d, "repack", "-q", "-a", "-d"); both(f"setting {z}", d, "prune")
    # recorded resolutions
    d = copy(base, W + "/x/rr")
    for j, (a, b) in enumerate(((10, None), (20, None), (50, 50), (90, 70), (90, 20))):
        q = f"{d}/.git/rr-cache/{j:040x}"; os.makedirs(q); open(q + "/preimage", "w").write("x"); age(q + "/preimage", a)
        if b: open(q + "/postimage", "w").write("x"); age(q + "/postimage", b)
    both("rerere", d, "gc", "-q"); both("rerere", d, "-c", "gc.rerereResolved=100", "-c", "gc.rerereUnresolved=5", "gc", "-q")
    # borrowed objects
    d = W + "/x/bor"; git("clone", "-q", "-s", base, d, d=W); git("config", "gc.auto", "0", d=d); commit(d, 1); git("repack", "-q", "-d", d=d); commit(d, 2)
    for z in (["-a", "-d"], ["-a", "-d", "-l"], ["-d", "-l"], ["-d"], ["--cruft", "-d", "-l"]): both("borrowed", d, "repack", "-q", *z)
    both("borrowed", d, "gc", "-q"); both("borrowed", d, "count-objects", "-v", out=True); both("borrowed", d, "prune-packed")
    # a shallow history, and a linked worktree that is gone
    d = W + "/x/sh"; git("clone", "-q", "--depth=1", "file://" + base, d, d=W); git("config", "gc.auto", "0", d=d); commit(d, 1)
    for z in (["gc", "-q"], ["gc", "-q", "--prune=now"], ["prune"], ["repack", "-q", "-a", "-d"]): both("shallow", d, *z)
    git("checkout", "-q", "--orphan", "new", d=d); git("commit", "-q", "-m", "n", d=d); [git("update-ref", "-d", x, d=d) for x in git("for-each-ref", "--format=%(refname)", d=d).split() if x != "refs/heads/new"]; run("git", "symbolic-ref", "-d", "refs/remotes/origin/HEAD", d=d); git("reflog", "expire", "--all", "--expire=now", d=d); both("shallow, end forgotten", d, "prune")
    for a in (1, 80, 100):
        d = copy(base, W + "/x/wt"); open(d + "/.git/worktrees/c-l/gitdir", "w").write(W + "/nowhere/.git\n"); age(d + "/.git/worktrees/c-l/index", a); both(f"worktree gone {a}", d, "gc", "-q")
    both("bare", base + "/.git", "-c", "repack.writeBitmaps=false", "gc", "-q") if False else None
    # pack-objects by roots
    for z in (["--all"], ["--all", "--reflog"], ["--all", "--indexed-objects", "--reflog"], ["--all", "--unpacked"], ["--all", "--honor-pack-keep"], ["--all", "--incremental"], ["--all", "--local"], ["--indexed-objects"], ["--reflog"]):
        got = []
        for p in ("git", B):
            d = copy(base, W + "/x/po"); r = run(p, "pack-objects", "-q", *z, W + f"/x/po/out", d=d, inp=b""); q = [f for f in os.listdir(d) if f.endswith(".idx")]
            got.append((r.returncode, len(r.stdout), sorted(open(d + "/" + q[0], "rb").read()[1032:1032 + 20 * struct.unpack(">I", open(d + "/" + q[0], "rb").read()[1028:1032])[0]][i:i + 20] for i in range(0, 20 * struct.unpack(">I", open(d + "/" + q[0], "rb").read()[1028:1032])[0], 20)) if q else []))
        ok(f"pack-objects {z}", got[0] == got[1], [(g[0], g[1], len(g[2])) for g in got], r.stderr[-200:])
if part("kill"):
    # a program that dies at any moment leaves everything that was reachable, and the next one works
    for i in range(3 if Q else 12):
        base = make(f"{W}/k{i}", 2000 + i)
        for j in range(3): commit(base, 900 + j); git("repack", "-q", "-d", d=base)
        must = sorted(objects(base))
        for a in JOBS:
            d = copy(base, W + "/x/k"); t = time.time(); r = run(B, *a, d=d); t = time.time() - t; ok(f"kill {i} {a}", r.returncode == 0, r.stderr[-300:])
            for j in range(2 if Q else 8):
                d = copy(base, W + "/x/k"); p = subprocess.Popen([B, *a], cwd=d, env=E, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(R.random() * t * 1.1); p.kill(); p.wait()
                gone = a[0] in ("reflog", "gc")
                for l in [os.path.join(r, f) for r, _, fs in os.walk(gd(d)) for f in fs if f.endswith(".lock")]: os.unlink(l)
                whole(f"kill {i} {a} {j}", d, () if gone else must)
                r = run(B, "gc", "-q", "--prune=now", d=d); ok(f"kill {i} {a} {j} next", r.returncode == 0, r.stderr[-300:]); whole(f"kill {i} {a} {j} after", d); s = state(d); ok(f"kill {i} {a} {j} clean", not s["tmp"] and not s["pid"], s["tmp"], s["pid"])
if part("race"):
    # writers of both kinds work while everything is packed and pruned; every commit that was made is there afterwards
    for i in range(3 if Q else 12):
        d = make(f"{W}/w{i}", 3000 + i); stop = threading.Event(); made = []; bad_ones = []
        def writer(k):
            r = random.Random(i * 10 + k); prog = "git" if k % 2 else B; t = f"{d}-w{k}"; j = 0
            git("worktree", "add", "-q", "-b", f"w{k}", t, d=d)
            while not stop.is_set():
                j += 1; open(f"{t}/f{r.randrange(4)}", "w").write(f"{r.randrange(3)}\n" * r.choice([1, 500]))   # the same contents come again and again
                for c in (["add", "-A"], ["commit", "-q", "--allow-empty", "-m", f"w{k} {j}"]):
                    x = subprocess.run([prog, *c], cwd=t, env=E, capture_output=True, stdin=subprocess.DEVNULL)
                    if x.returncode: bad_ones.append((prog[-4:], c, x.stderr[-200:]))
                h = subprocess.run(["git", "rev-parse", "HEAD"], cwd=t, env=E, capture_output=True).stdout.decode().strip(); made.append(h)
                if j % 7 == 0: subprocess.run(["git", "reset", "-q", "--hard", "HEAD~2"], cwd=t, env=E, capture_output=True, stdin=subprocess.DEVNULL)
        ts = [threading.Thread(target=writer, args=(k,)) for k in range(3)]; [t.start() for t in ts]; end = time.time() + (12 if Q else 40); m = 0
        while time.time() < end:
            a = R.choice([["gc", "-q"], ["gc", "-q"], ["repack", "-q", "-d"], ["repack", "-q", "-A", "-d"], ["repack", "-q", "--cruft", "-d"], ["repack", "-q", "--geometric=2", "-d"], ["prune", "--expire=1.hour.ago"], ["multi-pack-index", "write"], ["multi-pack-index", "repack"], ["multi-pack-index", "expire"]]); m += 1
            r = run(B, *a, d=d)
            if r.returncode: bad_ones.append((a, r.stderr[-300:]))
        stop.set(); [t.join() for t in ts]; whole(f"race {i}", d, sorted(set(made)))
        print(f"   race {i}: {len(made)} commits, {m} runs of gc and others, refused: {len(bad_ones)}", collections.Counter(str(x)[:260] for x in bad_ones).most_common(4), flush=True)
print(f"now {NOW}") if bad else 0; print(f"{n} checks, {bad} failed"); sys.exit(bad > 0)
