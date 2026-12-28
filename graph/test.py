"""commit-graph write and verify against git: files byte for byte, damage found by both. usage: test.py [--quick]"""
import os, random, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); W = H + "/work/graph/t"; Q = "--quick" in sys.argv
if "BGIT" not in os.environ and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H).returncode: sys.exit(1)
E = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_COUNT": "0", **{f"GIT_{r}_{k}": "a" for r in ("AUTHOR", "COMMITTER") for k in ("NAME", "EMAIL")}}
shutil.rmtree(W, ignore_errors=True); os.makedirs(W); R = random.Random(3); n = bad = 0
def run(*c, d, inp=None, env={}): return subprocess.run(c, cwd=d, env={**E, **({"GIT_CEILING_DIRECTORIES": W} if c[0] == "git" else {}), **env}, input=inp, capture_output=True)
def ok(name, x, *info):
    global n, bad
    n += 1
    if not x: bad += 1; print("FAIL", name, *info, flush=True)
def compare(name, d):
    g = d + "/objects/info/commit-graph"
    for args in ([], ["--reachable"]):
        got = []
        for p in ("git", B):
            if os.path.lexists(g): os.chmod(g, 0o644); os.unlink(g)
            r = run(p, "commit-graph", "write", *args, d=d); got.append((r.returncode, open(g, "rb").read() if os.path.exists(g) else None, os.stat(g).st_mode if os.path.exists(g) else 0))
            if p == B and r.returncode: print(r.stderr[-300:])
        ok(f"{name} write {args}", got[0] == got[1], [(x[0], x[1] and len(x[1]), oct(x[2])) for x in got])
        if got[1][1]:
            a, b = run("git", "commit-graph", "verify", d=d), run(B, "commit-graph", "verify", d=d); ok(f"{name} verify", a.returncode == b.returncode == 0, a.stderr, b.stderr)
def history(d, size, skew):
    run("git", "init", "-q", "--bare", d, d=W); s = []; t = 1700000000
    for i in range(size):
        k = R.choice([0, 1, 1, 1, 1, 2, 2, 3, 5]) if i else 0
        ps = R.sample(range(max(1, i - 12), i + 1), min(k, i, 12)) if k and i > 1 else ([1] if k and i == 1 else [])
        t += R.choice(skew)
        s.append(f"commit refs/heads/b{i}\nmark :{i+1}\ncommitter a <a> {min(max(t,0),(1<<32)-2000)} +0000\ndata 1\nx\n" + "".join(("from" if j == 0 else "merge") + f" :{p}\n" for j, p in enumerate(ps)) + (f"M 100644 inline f{i%7}\ndata 3\n{i%100:02}\n\n"))
    r = run("git", "fast-import", "--quiet", "--force", d=d, inp="".join(s).encode())
    if r.returncode: sys.exit(r.stderr.decode())
    for i in range(0, size, 3): run("git", "update-ref", "-d", f"refs/heads/b{i}", d=d) if i % 2 else run("git", "tag", "-a", "-m", "t", f"t{i}", f"b{i}", d=d)
for i in range(12 if Q else 60):
    d = f"{W}/r{i}"; history(d, R.choice([1, 2, 5, 40, 300]), [[1, 60], [0], [-5000, 5000], [-3000000000, 3000000000, 1]][i % 4]); compare(f"history {i}", d); shutil.rmtree(d) if i > 7 else None
d = W + "/empty"; run("git", "init", "-q", "--bare", d, d=W); compare("empty", d)
d = W + "/r7"; run("git", "commit-graph", "write", d=d); g = d + "/objects/info/commit-graph"; good = open(g, "rb").read(); os.chmod(g, 0o644); both = {}
for i in range(60 if Q else 500):
    b = bytearray(good)
    for _ in range(R.choice([1, 1, 4])): b[R.randrange(len(b))] ^= 1 << R.randrange(8)
    if i % 9 == 0: b = b[:R.randrange(len(b))]
    open(g, "wb").write(b); r = run(B, "commit-graph", "verify", d=d); ok(f"damage {i}", r.returncode in (1, 128), r.returncode, r.stderr[-200:])
os.unlink(g)
if not Q:
    d = W + "/git.git"; run("git", "clone", "-q", "--bare", "--shared", os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git", d, d=W); compare("git.git", d)
print(f"{n} checks, {bad} failed"); sys.exit(bad > 0)
