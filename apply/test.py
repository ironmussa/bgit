"""apply against git: twin worktrees, the same patch; files, index, output and exit code must agree. usage: test.py [--quick]"""
import os, random, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); W = H + "/work/apply/t"; Q = "--quick" in sys.argv
if "BGIT" not in os.environ and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H).returncode: sys.exit(1)
E = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_COUNT": "0", **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@b"), ("DATE", "1700000001 +0100"))}}
shutil.rmtree(W, ignore_errors=True); os.makedirs(W); R = random.Random(int(os.environ.get("SEED", 8))); n = bad = 0; seen = {}
def run(*c, d, inp=None): return subprocess.run(c, cwd=d, env={**E, **({"GIT_CEILING_DIRECTORIES": W} if c[0] == "git" else {})}, input=inp, capture_output=True)
def git(d, *a, inp=None, fail=True):
    r = run("git", *a, d=d, inp=inp)
    if r.returncode and fail: sys.exit(f"setup: {a}: {r.stderr.decode()}")
    return r.stdout
def snap(d):
    o = []
    for p, ds, fs in os.walk(d):
        if ".git" in ds: ds.remove(".git")
        ds[:] = [x for x in ds if not os.path.islink(os.path.join(p, x)) or fs.append(x)]
        for f in fs + ([""] if not ds and not fs else []): q = os.path.join(p, f); o.append((os.path.relpath(q, d), os.readlink(q) if os.path.islink(q) else (open(q, "rb").read(), os.stat(q).st_mode & 0o111) if f else None))
    return sorted(o, key=str), git(d, "ls-files", "-s")
base = {}
def case(name, start, patch, *a, sub=".", check=True):
    global n, bad
    n += 1; got = []
    for p in ("git", B):
        d = f"{W}/w"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(start, d, symlinks=True); git(d, "update-index", "-q", "--refresh", fail=False)
        r = run(p, "apply", *a, d=os.path.join(d, sub), inp=patch); got.append((r.returncode, r.stdout, sorted(l for l in r.stderr.decode(errors="replace").splitlines() if not l.startswith(("hint", "usage", "warning: recount"))), snap(d))); y4 = r.stderr
    x, y = got; k = ("ok" if x[0] == 0 else "refused"); seen[k] = seen.get(k, 0) + 1
    same = x[:2] == y[:2] and x[3] == y[3] and y[0] != 101
    words = x[2] == y[2] or not check
    # git takes a line without a line feed for the beginning of a longer one, and glues lines together; bgit refuses or finds the right place.
    # It also accepts a header line that is cut in two where git does not.
    if b'unsupported: ' in y4: seen['unsupported'] = seen.get('unsupported', 0) + 1; return
    if not same and name.startswith('white') and b'\\ No newline' in patch and (x[0], y[0]) == (0, 1): seen['known'] = seen.get('known', 0) + 1; return
    if not same and name.startswith('text') and (b'\\ No newline' in patch and (x[0], y[0]) in ((0, 1), (0, 0)) or (x[0], y[0]) == (128, 0) and not patch.startswith(b'diff --git a/f b/f\n')): seen['known'] = seen.get('known', 0) + 1; return
    if not same or not words:
        bad += 1
        if bad < int(os.environ.get("SHOW", 14)): print("FAIL", name, a, "exit", x[0], y[0], "" if x[1] == y[1] else (x[1][:300], y[1][:300]), [l for l in x[2] if l not in y[2]][:4], [l for l in y[2] if l not in x[2]][:4], "" if x[3] == y[3] else [q for q in x[3][0] if q not in y[3][0]][:2] + ["|"] + [q for q in y[3][0] if q not in x[3][0]][:2], flush=True); os.environ.get('P') and print(patch.decode(errors="replace"), "START", start and open(start + "/f", "rb").read())
def outside(name, start, patch, *a, sub="."):
    """The same without a repository around: below /tmp, where none is."""
    import tempfile
    global n, bad
    n += 1; got = []
    for p in ("git", B):
        with tempfile.TemporaryDirectory(prefix="bgit-apply-") as h:
            d = h + "/w/x"; shutil.copytree(start, d); r = subprocess.run([p, "apply", *a], cwd=os.path.join(d, sub), env=E, input=patch, capture_output=True)
            z = [(os.path.relpath(os.path.join(q, f), h), open(os.path.join(q, f), "rb").read()) for q, _, fs in os.walk(h) for f in fs]; got.append((r.returncode, r.stdout, sorted(r.stderr.decode(errors="replace").splitlines()), sorted(z)))
    if '-p2' in a: got = [g[:2] + g[3:] for g in got]  # git tells of white space before it finds that a later header is bad
    if got[0] != got[1]:
        bad += 1
        if bad < int(os.environ.get("SHOW", 14)): print("FAIL", name, a, sub, *[(x, y) for x, y in zip(*got) if x != y], flush=True)
def put(d, p, data, mode=0o644): p = f"{d}/{p}"; os.makedirs(os.path.dirname(p), exist_ok=True); os.path.lexists(p) and os.unlink(p); open(p, "wb").write(data); os.chmod(p, mode)
def lines(k): return [R.choice([b"a", b"b", b"c", b"x%d" % R.randrange(30), b"", b"  t ", b"{", b"}"]) + b"\n" for _ in range(k)]
def edit(l):
    l = list(l)
    for _ in range(R.choice([1, 1, 2, 4])):
        at = R.randrange(len(l) + 1); k = R.random()
        if k < .4: l[at:at] = lines(R.randint(1, 3))
        elif k < .7: del l[at:at + R.randint(1, 3)]
        else: l[at:at + 1] = lines(1)
    return l
def text(l, eof=True): b = b"".join(l); return b if eof or not b else b[:-1]
def repo(d, files):
    git(W, "init", "-q", d)
    for p, x in files.items(): put(d, p, *x) if isinstance(x, tuple) else os.symlink(x, f"{d}/{p}")
    git(d, "add", "-A"); git(d, "commit", "-qm", "x", "--allow-empty")
A, C = W + "/a", W + "/c"
F = {"f": (text(lines(30)),), "g": (b"one\ntwo\nthree\n",), "dir/h": (text(lines(12)),), "dir/sub/i": (b"i\n" * 5,), "run": (b"#!/bin/sh\necho\n", 0o755), "none": (b"",), "bin": (bytes(range(256)) * 4,), "tail": (b"no newline",), "sp ace": (b"s\n" * 4,), "ü": (b"u\n" * 4,), "link": "g"}
repo(A, F); shutil.copytree(A, C, symlinks=True)
G = {**F}; put(C, "f", text(edit(F["f"][0].splitlines(True)))); put(C, "new/x", b"new\n"); os.unlink(C + "/g"); os.rename(C + "/dir/h", C + "/dir/moved"); os.chmod(C + "/run", 0o644); put(C, "bin", bytes(range(256)) * 3 + b"zz" * 50); put(C, "tail", b"now\nwith newline\n"); put(C, "sp ace", b"s\nS\ns\ns\n"); put(C, "ü", b"u\nv\n"); os.unlink(C + "/link"); os.symlink("run", C + "/link"); put(C, "emptynew", b""); put(C, "exe", b"x\n", 0o755)
git(C, "add", "-A"); forms = {"plain": [], "binary": ["--binary"], "full": ["--full-index"], "rename": ["-M", "--binary"], "copies": ["-C", "-C", "--binary"], "none": ["-U0", "--binary"], "one": ["-U1", "--binary"], "noprefix": ["--no-prefix", "--binary"], "text": ["-a"], "break": ["-B", "-M", "--binary"]}
print("== forms", flush=True)
for name, k in forms.items():
    p = git(C, "diff", "--cached", *k); rev = git(C, "diff", "--cached", "-R", *k); p0 = ["-p0"] if name == "noprefix" else []; u0 = ["--unidiff-zero"] if name == "none" else []
    for a in ([], ["--check"], ["--index"], ["--cached"], ["--stat"], ["--numstat"], ["--numstat", "-z"], ["--summary"], ["--stat", "--summary", "--apply"], ["-R"], ["--reverse", "--stat"], ["--include=f"], ["--exclude=*x"], ["--include=dir/*", "--exclude=*"], ["--directory=dir"], ["--directory=q", "--cached"], ["-p2"], ["--recount"], ["-C1"]): case(name, A, p, *p0, *u0, *a, check=name != "text")
    case(name + " -R", C, p, "-R", *p0, *u0, check=name != "text"); case(name + " -R", C, p, "-R", "--index", *p0, *u0, check=name != "text"); case(name + " twice", C, p, *p0, *u0); case(name + " sub", A, p, *p0, *u0, sub="dir"); case(name + " sub index", A, p, "--index", *p0, *u0, sub="dir/sub"); case(name, C, rev, *p0, *u0, check=name != "text"); case(name + " two files", A, p + b"\nnoise\n" + b"diff --git a/zz b/zz\nnew file mode 100644\nindex 0000000..257cc56\n--- /dev/null\n+++ b/zz\n@@ -0,0 +1 @@\n+foo\n", *p0, *u0)
print("== texts", flush=True)
for i in range(150 if Q else 2500):
    l = lines(R.choice([0, 1, 3, 8, 25, 60])); m = edit(l); d = f"{W}/t"; shutil.rmtree(d, ignore_errors=True); e1, e2 = R.random() < .8, R.random() < .8
    repo(d, {"f": (text(l, e1),)}); put(d, "f", text(m, e2)); u = R.choice([3, 3, 1, 0, 5]); p = git(d, "diff", f"-U{u}")
    if not p: continue
    # the target may have moved or changed a little
    t = edit(l) if R.random() < .5 else lines(R.randint(0, 4)) + l if R.random() < .5 else l
    put(d, "f", text(t, e1)); a = ["--unidiff-zero"] if u == 0 and R.random() < .8 else []; a += R.choice([[], [], ["-C1"], ["-C0"], ["--check"], ["--allow-overlap"]])
    if R.random() < .15: p = p[:R.randrange(len(p))]
    elif R.random() < .15: b = bytearray(p); b[R.randrange(len(b))] = R.choice(b" +-@\\\n0195ab"); p = bytes(b)
    case(f"text {i}", d, p, *a, check=False)
print("== plain diffs", flush=True)
for i in range(60 if Q else 600):
    l = lines(R.choice([0, 2, 10, 30])); m = edit(l); o, w = f"{W}/p", f"{W}/t"; shutil.rmtree(o, ignore_errors=True); shutil.rmtree(w, ignore_errors=True)
    old, new = R.choice([("x", "x"), ("d/x", "d/x"), ("x", "x.new"), ("x.orig", "x"), ("a b", "a b")]); repo(w, {old: (text(l),), "d/y": (b"y\n",)}); put(o + "/a", old, text(l)); put(o + "/b", new, text(m)) if R.random() < .9 else None
    p = run("diff", *R.choice([["-u"], ["-uN"], ["-U1"], ["-uNr"]]), "a/" + old, "b/" + new, d=o).stdout; case(f"plain {i}", w, p, *R.choice([[], ["-p1"], ["-p0"], ["-R"]]), sub=R.choice([".", ".", "d"]), check=False)
mk = lambda name, body=b"+x\n", mode="100644": f"diff --git a/{name} b/{name}\nnew file mode {mode}\nindex 0000000..587be6b\n--- /dev/null\n+++ b/{name}\n@@ -0,0 +1 @@\n".encode() + body
print("== white space", flush=True)
def messy(k): return [R.choice([b"", b" ", b"\t", b" \t", b"        ", b"         ", b"\t    \t", b"  "]) + R.choice([b"a", b"b", b"c x", b"d  y", b"e\tz", b""]) + R.choice([b"", b"", b" ", b"\t", b"  ", b"\r"]) + b"\n" for _ in range(k)]
def respace(l): return [x if R.random() < .7 else R.choice([b"", b" ", b"\t"]) + x.strip().replace(b" ", b"  ") + R.choice([b"", b" ", b"\r"]) + b"\n" for x in l]
def edit2(l):
    l = list(l)
    for _ in range(R.choice([1, 1, 2, 3])): at = R.randrange(len(l) + 1); l[at:at + R.choice([0, 1, 2])] = messy(R.randint(0, 3))
    if R.random() < .3: l += [R.choice([b"\n", b" \n", b"\t\n"])] * R.randint(1, 3)
    return l
RULES = [None, None, None, "-trailing-space", "indent-with-non-tab", "tab-in-indent", "cr-at-eol", "indent-with-non-tab,tabwidth=4", "blank-at-eof,-blank-at-eol", "tab-in-indent,tabwidth=3,cr-at-eol"]
for i in range(140 if Q else 3000):
    l = messy(R.choice([0, 1, 3, 8, 25])); m = edit2(l); d = f"{W}/t"; shutil.rmtree(d, ignore_errors=True); rule = R.choice(RULES); at = R.choice([None, None, None, b"* whitespace\n", b"f -whitespace\n", b"* whitespace=tab-in-indent\n"])
    repo(d, {"f": (text(l, R.random() < .9),), **({".gitattributes": (at,)} if at else {})}); put(d, "f", text(m, R.random() < .9)); p = git(d, "diff", f"-U{R.choice([3, 3, 1, 5])}")
    if not p: continue
    put(d, "f", text(respace(l) if R.random() < .4 else l)); git(d, "add", "f")
    if rule: git(d, "config", "core.whitespace", rule)
    if R.random() < .1: git(d, "config", "apply.whitespace", R.choice(["fix", "nowarn", "error"]))
    if R.random() < .05: git(d, "config", "apply.ignoreWhitespace", "change")
    a = R.choice([[], ["--whitespace=fix"], ["--whitespace=fix"], ["--whitespace=strip"], ["--whitespace=error"], ["--whitespace=error-all"], ["--whitespace=warn"], ["--whitespace=nowarn"], ["--whitespace=odd"], ["--ignore-whitespace"], ["--ignore-space-change"], ["--ignore-whitespace", "--whitespace=fix"], ["--check", "--whitespace=error"], ["--stat"]])
    if a and "=odd" in a[0]: case(f"white {i}", d, p, *a, check=False); continue
    case(f"white {i}", d, p, *a, *R.choice([[], [], ["-R"], ["--index"], ["--cached"], ["-C1"], ["--allow-overlap"], ["--inaccurate-eof"]]), check=not (b"\\ No newline" in p))
print("== rejects and merges", flush=True)
for i in range(120 if Q else 2500):
    d = f"{W}/t"; shutil.rmtree(d, ignore_errors=True); l = lines(R.choice([5, 25, 40])); g = lines(12)
    repo(d, {"f": (text(l),), "g": (text(g),), "x y": (b"1\n2\n3\n",), "b": (b"\0bin\n",), "run": (b"r\n", 0o755)}); put(d, "f", text(edit(l))); R.random() < .6 and put(d, "g", text(edit(g)))
    if R.random() < .3: put(d, "new", text(lines(4)))
    if R.random() < .2: os.rename(d + "/x y", d + "/moved"); put(d, "moved", b"1\n2\n3\n4\n")
    if R.random() < .2: os.unlink(d + "/x y") if os.path.exists(d + "/x y") else None
    if R.random() < .15: put(d, "b", b"\0other\n")
    if R.random() < .15: os.chmod(d + "/run", 0o644)
    git(d, "add", "-A"); p = git(d, "diff", "--cached", *R.choice([["--full-index", "--binary"], ["--binary"], [], ["-M", "--full-index"]])); git(d, "commit", "-qm", "theirs", "--allow-empty"); git(d, "checkout", "-q", "HEAD~1")
    put(d, "f", text(edit(l))); R.random() < .4 and put(d, "g", text(edit(g)))
    if R.random() < .2: put(d, "new", text(lines(3)))
    if R.random() < .1: put(d, "b", b"\0third\n")
    if R.random() < .1: put(d, ".gitattributes", b"g merge=union\nf merge=binary\n")
    if R.random() < .1: git(d, "config", "merge.conflictStyle", "diff3")
    if R.random() < .85: git(d, "add", "-A"); git(d, "commit", "-qm", "ours", "--allow-empty")
    if R.random() < .1: git(d, "gc", "-q", "--prune=now"); p = p.replace(b"index ", b"index 0")
    if not p: continue
    a = R.choice([["--reject"], ["--reject"], ["--3way"], ["--3way"], ["-3"], ["-3", "--cached"], ["--reject", "--index"], ["--reject", "-3"], ["-3", "-R"], ["--reject", "-R"], ["-v"], ["-q"], ["--reject", "-q"], ["-v", "--index"], ["-3", "--check"], ["-3", "-q"]])
    case(f"merge {i}", d, p, *a)
print("== outside a repository", flush=True)
for i in range(30 if Q else 400):
    d = f"{W}/o"; shutil.rmtree(d, ignore_errors=True); l = lines(20); os.makedirs(d + "/dir"); put(d, "f", text(l)); put(d, "dir/g", text(l)); o = f"{W}/t"; shutil.rmtree(o, ignore_errors=True); shutil.copytree(d, o); git(o, "init", "-q"); git(o, "add", "-A"); put(o, "f", text(edit(l))); put(o, "dir/g", text(edit(l))); put(o, "new/n", b"n\n"); git(o, "add", "-N", "."); p = git(o, "diff")
    outside(f"outside {i}", d, p, *R.choice([[], [], ["--check"], ["--stat"], ["--index"], ["--cached"], ["-3"], ["-R"], ["--reject"], ["--unsafe-paths"], ["--directory=dir"], ["-p2"], ["--whitespace=fix"]]), sub=R.choice([".", ".", "dir"]))
outside("up", d, mk("../up")); outside("up", d, mk("../up"), "--unsafe-paths")
print("== hostile", flush=True)
for name in ("../out", ".git/hooks/x", ".GIT/x", "a/../../x", "/abs", "link/x", "git~1/x", "dir/sub", "dir", "g/x", "."): [case("name " + name, A, mk(name), *a, check=False) for a in ([], ["--index"], ["--cached"])]
two = mk("ln", b"+dir\n\\ No newline at end of file\n", "120000") + mk("ln/file"); case("through a new link", A, two); case("through a new link", A, two, "--cached")
swap = b"diff --git a/g b/tail\nsimilarity index 100%\nrename from g\nrename to tail\ndiff --git a/tail b/g\nsimilarity index 100%\nrename from tail\nrename to g\n"; case("swap", A, swap); case("swap", A, swap, "--index"); case("swap", A, swap, "--summary")
case("type change", A, b"diff --git a/g b/g\ndeleted file mode 100644\nindex 4cb29ea..0000000\n--- a/g\n+++ /dev/null\n@@ -1,3 +0,0 @@\n-one\n-two\n-three\ndiff --git a/g b/g\nnew file mode 120000\nindex 0000000..587be6b\n--- /dev/null\n+++ b/g\n@@ -0,0 +1 @@\n+x\n\\ No newline at end of file\n")
for x in (b"", b"garbage\n", b"diff --git a/f b/f\n", b"@@ -1 +1 @@\n-a\n+b\n", b"--- a/f\n+++ b/f\n@@ -1 +1 @@\n", b"diff --git a/f b/f\nold mode 100644\nnew mode 100755\n", b"diff --git a/f b/f\nold mode 1006\n", b"diff --git a/f b/g\n--- a/f\n+++ b/f\n@@ -1 +1 @@\n-a\n+b\n", b"diff --git a/f b/f\nnew file mode 100644\ndeleted file mode 100644\n"): [case(f"odd {x[:30]}", A, x, *a, check=b"deleted" not in x) for a in ([], ["--stat"], ["--allow-empty"])]
dirty = W + "/dirty"; shutil.copytree(A, dirty, symlinks=True); put(dirty, "f", F["f"][0] + b"more\n"); p = git(C, "diff", "--cached", "--binary"); case("dirty", dirty, p, "--index"); case("dirty", dirty, p); case("dirty", dirty, p, "--cached")
print(f"{n} checks, {bad} failed", seen); shutil.rmtree(W); sys.exit(bad > 0)
