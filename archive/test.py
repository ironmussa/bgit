"""archive against git: tar files byte for byte; zip and tgz by content. usage: test.py [--quick]"""
import gzip, io, os, random, shutil, subprocess, sys, zipfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); W = H + "/work/archive/t"; Q = "--quick" in sys.argv
if "BGIT" not in os.environ and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H).returncode: sys.exit(1)
E = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_COUNT": "0", "TZ": "America/Mexico_City", **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@b"), ("DATE", "1700000001 +0100"))}}
shutil.rmtree(W, ignore_errors=True); os.makedirs(W); R = random.Random(9); n = bad = 0
def run(*c, d, inp=None): return subprocess.run(c, cwd=d, env={**E, **({"GIT_CEILING_DIRECTORIES": W} if c[0] == "git" else {})}, input=inp, capture_output=True)
def git(d, *a, inp=None):  # E has a ceiling, so that a missing fixture never means the project itself
    r = run("git", *a, d=d, inp=inp)
    if r.returncode: sys.exit(f"setup: {a}: {r.stderr.decode()}")
    return r.stdout.decode().strip()
def ok(name, x, *i):
    global n, bad
    n += 1
    if not x: bad += 1; print("FAIL", name, *i, flush=True)
def z(b): f = zipfile.ZipFile(io.BytesIO(b)); return f.comment, [(i.filename, i.date_time, i.external_attr, i.internal_attr, i.create_system, i.file_size, i.CRC, i.extra, i.flag_bits, f.read(i)) for i in f.infolist()]
def same(name, d, *a):
    g, b = run("git", "archive", *a, d=d), run(B, "archive", *a, d=d)
    ok(f"{name} {a}", g.returncode == b.returncode and g.stdout == b.stdout, g.returncode, b.returncode, len(g.stdout), len(b.stdout), b.stderr[-150:])
def zips(name, d, *a):
    g, b = run("git", "archive", "--format=zip", *a, d=d), run(B, "archive", "--format=zip", *a, d=d)
    if g.returncode or b.returncode: return ok(name + " zip", False, g.stderr, b.stderr)
    x, y = z(g.stdout), z(b.stdout); ok(name + " zip", x == y and zipfile.ZipFile(io.BytesIO(b.stdout)).testzip() is None, next(((p[:-1], q[:-1]) for p, q in zip(x[1], y[1]) if p != q), len(x[1])))
def all_(name, d, t="HEAD"):
    same(name, d, t); same(name, d, "--prefix=p-1/", t); zips(name, d, t); zips(name, d, "--prefix=q/", t); g, b = run("git", "archive", "--format=tgz", t, d=d), run(B, "archive", "--format=tar.gz", t, d=d); ok(name + " tgz", gzip.decompress(g.stdout) == gzip.decompress(b.stdout))
def put(d, p, data, mode=0o644): p = os.path.join(d.encode(), p if isinstance(p, bytes) else p.encode()); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(data); os.chmod(p, mode)
d = W + "/a"; git(W, "init", "-q", d)
put(d, "a", b"hello\n"); put(d, "run.sh", b"#!/bin/sh\n", 0o755); put(d, "empty", b""); put(d, "sub/deep/x", b"x" * 511); put(d, "sub/y", b"y" * 512); put(d, "bin", bytes(range(256)) * 20); put(d, "ñandú/é", b"1"); put(d, b"raw\xff", b"2")
for k in (90, 98, 99, 100, 101, 120, 155, 156, 200): put(d, "l" * k, b"%d" % k); put(d, "m" * (k // 2) + "/" + "n" * (k // 2), b"%d" % k); put(d, "o" * (k - 5) + "/pppp/" + "q" * 60, b"%d" % k) if k < 200 else None
put(d, "/".join(["dir%02d" % i for i in range(40)]) + "/" + "z" * 99, b"far"); os.symlink("a", d + "/link"); os.symlink("t" * 100, d + "/l100"); os.symlink("t" * 101, d + "/l101"); os.symlink("s/" * 80, d + "/" + "k" * 120)
git(d, "add", "."); git(d, "update-index", "--add", "--cacheinfo", "160000," + "1" * 40 + ",module"); git(d, "commit", "-qm", "x"); git(d, "tag", "-a", "-m", "t", "v1"); all_("names", d); same("tag", d, "v1"); same("prefix without slash", d, "--prefix=abc", "HEAD"); same("prefix slashes", d, "--prefix=x//", "HEAD"); same("mtime", d, "--mtime=@1234567 +0000", "HEAD^{tree}"); same("list", d, "--list")
git(d, "config", "tar.umask", "027"); same("umask", d, "HEAD"); git(d, "config", "--unset", "tar.umask"); same("nothing", d, "nope"); r = run(B, "archive", "-o", W + "/o.zip", "HEAD", d=d); ok("by name", zipfile.is_zipfile(W + "/o.zip")); r = run(B, "archive", "-o", W + "/o.tgz", "HEAD", d=d); ok("by name", gzip.open(W + "/o.tgz").read() == run("git", "archive", "HEAD", d=d).stdout)
print("== attributes", flush=True)
pats = ["a", "*.t", "sub", "sub/", "/sub/x.t", "sub/*", "deep/", "*", "**/deep", "x.t", "/a", "module", "module/", "!a", "sub/deep/"]; sets = ["export-ignore", "-export-ignore", "!export-ignore", "eol=crlf", "text", "text=auto", "ident", "-text", "export-ignore=x", "binary"]
for i in range(60 if Q else 500):
    d = f"{W}/r{i}"; git(W, "init", "-q", d)
    for p in ("a", "b", "x.t", "sub/a", "sub/x.t", "sub/deep/y.t", "sub/deep/a", "deep/x.t", "only/x.t"): put(d, p, R.choice([b"one\ntwo\n", b"one\r\ntwo\n", b"$Id$\n", b"\0\n", b""]))
    for p in (".gitattributes", "sub/.gitattributes") if R.random() < .5 else (".gitattributes",): put(d, p, "".join(f"{R.choice(pats)} {' '.join(R.sample(sets, R.randint(1, 2)))}\n" for _ in range(R.randint(1, 4))).encode())
    git(d, "add", "."); git(d, "update-index", "--add", "--cacheinfo", "160000," + "1" * 40 + ",module"); git(d, "commit", "-qm", "x")
    before = bad; same(f"random {i}", d, "HEAD"); 
    if bad > before and bad < 9:
        x, y = [[l.split(None, 5) for l in subprocess.run(["tar", "tv"], input=run(p, "archive", "HEAD", d=d).stdout, capture_output=True).stdout.decode(errors='replace').splitlines()] for p in ("git", B)]
        print(open(d + "/.gitattributes").read().splitlines(), os.path.exists(d + "/sub/.gitattributes") and open(d + "/sub/.gitattributes").read().splitlines(), "git", [(l[2], l[5]) for l in x if l not in y], "ours", [(l[2], l[5]) for l in y if l not in x])
    shutil.rmtree(d)
if not Q:
    for t in ("v2.43.0", "v1.0.0", "HEAD", "v2.20.0"): all_("git.git " + t, os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git", t)
print(f"{n} checks, {bad} failed"); sys.exit(bad > 0)
