"""fsck against git: standard output and the 'error in'/'warning in' lines as sets, and the exit code. usage: test.py [--quick]"""
import glob, os, random, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); W = H + "/work/fsck/t"; Q = "--quick" in sys.argv
if "BGIT" not in os.environ and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H).returncode: sys.exit(1)
E = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_COUNT": "0", **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@b"), ("DATE", "1700000000 +0100"))}}
shutil.rmtree(W, ignore_errors=True); os.makedirs(W); R = random.Random(5); n = bad = 0
def run(*c, d, inp=None): return subprocess.run(c, cwd=d, env={**E, **({"GIT_CEILING_DIRECTORIES": W} if c[0] == "git" else {})}, input=inp, capture_output=True)
def git(d, *a, inp=None):  # E has a ceiling, so that a missing fixture never means the project itself
    r = run("git", *a, d=d, inp=inp)
    if r.returncode: sys.exit(f"setup: {a}: {r.stderr.decode()}")
    return r.stdout.decode().strip()
def blocks(b): return sorted(b.decode(errors="replace").replace("\n              to", " => to").splitlines())
def said(b): return sorted(l for l in b.decode(errors="replace").splitlines() if l.startswith(("error in", "warning in", "notice", "error: HEAD", "bad sha1", "commit-graph", "error: refs")))
def both(name, d, *a, code=True):
    global n, bad
    n += 1; g, b = run("git", "fsck", *a, d=d), run(B, "fsck", *a, d=d)
    ok = blocks(g.stdout) == blocks(b.stdout) and said(g.stderr) == said(b.stderr) and (g.returncode == b.returncode or not code) and b.returncode != 101
    if not ok:
        bad += 1; x, y = set(blocks(g.stdout) + said(g.stderr)), set(blocks(b.stdout) + said(b.stderr))
        if bad < 25: print("FAIL", name, a, "exit", g.returncode, b.returncode, "\n  git only:", sorted(x - y)[:5], "\n  ours only:", sorted(y - x)[:5], b.stderr[-200:] if b.returncode in (101, 128) else "", flush=True)
    return ok
def forms(name, d, **k):
    for a in ([], ["--unreachable"], ["--no-dangling", "--root", "--tags"], ["--strict"], ["--connectivity-only"], ["--no-reflogs", "--unreachable"]): both(name, d, *a, **k)
def literal(d, kind, data): return git(d, "hash-object", "-w", "--literally", "-t", kind, "--stdin", inp=data)
def base(name):
    d = f"{W}/{name}"; git(W, "init", "-q", d)
    for i in range(4):
        os.makedirs(f"{d}/d{i}", exist_ok=True); open(f"{d}/d{i}/f", "w").write(f"{i}\n" * 9); open(d + "/a", "w").write(f"v{i}\n"); git(d, "add", "."); git(d, "commit", "-qm", f"c{i}")
    git(d, "tag", "-a", "-m", "t", "t1"); return d
d = base("plain"); forms("plain", d); git(d, "reset", "-q", "--hard", "HEAD~2"); forms("after reset", d); git(d, "repack", "-adfkq"); forms("packed", d); git(d, "commit-graph", "write"); forms("graph", d); git(d, "rev-parse", "HEAD~1"); both("given", d, "HEAD~1", "--unreachable"); both("given bad", d, "nothing")
open(d + "/new", "w").write("staged\n"); git(d, "add", "new"); forms("staged", d)
e = W + "/empty"; git(W, "init", "-q", e); forms("empty", e); literal(e, "blob", b"x"); forms("one blob", e)
T = "a <a@b> 1700000000 +0100"; blob = git(d, "hash-object", "-w", "a"); tree = git(d, "rev-parse", "HEAD^{tree}"); com = git(d, "rev-parse", "HEAD")
print("== commits and tags", flush=True)
people = [T, "<a@b> 1 +0000", "a> <a@b> 1 +0000", "a a@b 1 +0000", "a<a@b> 1 +0000", "a <a@b 1 +0000", "a <a@<b> 1 +0000", "a <a@b>1 +0000", "a <a@b> x +0000", "a <a@b> 01 +0000", "a <a@b> 0 +0000", "a <a@b> 99999999999999999999 +0000",
          "a <a@b> 9223372036854775807 +0000", "a <a@b> 9223372036854775808 +0000", "a <a@b> 1", "a <a@b> 1 0100", "a <a@b> 1 +010", "a <a@b> 1 +01000", "a <a@b>   1 +0000", "a <a@b> 1\t+0000", "", "a <a@b> ", " <a@b> 1 +0000", "a <> 1 -0000"]
texts = [f"tree {tree}\nauthor {p}\ncommitter {q}\n\nm\n" for p, q in [(p, T) for p in people] + [(T, p) for p in people]]
texts += [f"tree {tree}\nparent {com}\nauthor {T}\ncommitter {T}\n", f"tree {tree}\nauthor {T}\nauthor {T}\ncommitter {T}\n\nx", f"tree {tree}\ncommitter {T}\n\n", f"tree {tree}\nauthor {T}\n\n", f"tree {tree}\nauthor {T}\ncommitter {T}", f"tree {tree}\nauthor {T}\ncommitter {T}\n\na\0b", f"tree {tree}\nauthor {T}\ncommitter {T}\nx\0b\n\n"]
for i, x in enumerate(texts): c = f"{W}/c{i}"; shutil.copytree(d, c); literal(c, "commit", x.encode()); both(f"commit {x[45:]!r}", c); shutil.rmtree(c)
tags = [f"object {com}\ntype commit\ntag v\ntagger {T}\n\nm\n", f"object {com}\ntype commit\ntag v\n\nm\n", f"object {com}\ntype commit\ntag a..b\ntagger {T}\n\nm\n", f"object {com}\ntype commit\ntag v\ntagger {T}\nextra x\n\nm\n", f"object {tree}\ntype tree\ntag v\ntagger {T}\n\nm\n", f"object {blob}\ntype blob\ntag v\ntagger a <a@b> 1\n\nm\n", f"object {'1'*40}\ntype commit\ntag v\ntagger {T}\n\nm\n"]
for i, x in enumerate(tags): c = f"{W}/g{i}"; shutil.copytree(d, c); t = literal(c, "tag", x.encode()); both(f"tag {x[41:]!r}", c, "--tags"); git(c, "update-ref", "refs/tags/z", t); forms(f"tag ref {x[41:]!r}", c); shutil.rmtree(c)
print("== trees", flush=True)
b1, t1, z = bytes.fromhex(blob), bytes.fromhex(tree), bytes(20)
en = lambda m, name, i: m + b" " + name + b"\0" + i
names = [b".git", b".GIT", b"git~1", b".git ", b".git.", b".git::$INDEX", b".g\xe2\x80\x8cit", b"\xef\xbb\xbf.git", b"a\\.git", b".gitmodules", b".GITMODULES", b"gitmod~1", b"gitmod~5", b"gi7eba~1", b"gi7eb~12", b".gitmodules .", b".g\xe2\x81\xafitmodules", b".gitattributes", b"gi7d29~1", b".gitignore", b"gi250a~3", b".mailmap", b"maba30~1", b".", b"..", b"a/b", b"x" * 5000, b".gitx", b"git~2", b"~1000000", b"g~1", b"gi7eba~0", b"a\\.gitmodules", b"\\.git"]
trees = [en(b"100644", x, b1) for x in names] + [en(b"120000", x, b1) for x in names] + [en(b"40000", x, t1) for x in names[:9]]
trees += [b"", b"x", en(b"100644", b"", b1), en(b"0100644", b"a", b1), en(b"040000", b"a", t1), en(b"100664", b"a", b1), en(b"100600", b"a", b1), en(b"100644", b"a", z), en(b"160000", b"m", b"\1" * 20), en(b"100644", b"a", b1)[:-3], en(b"100644", b"a", b1) + b"100644 b",
          en(b"100644", b"b", b1) + en(b"100644", b"a", b1), en(b"100644", b"a", b1) * 2, en(b"100644", b"a", b1) + en(b"40000", b"a", t1), en(b"100644", b"a", b1) + en(b"100644", b"a.b", b1) + en(b"40000", b"a", t1), en(b"100644", b"a", b1) + en(b"100644", b"a.b", b1) + en(b"100644", b"a.b.c", b1) + en(b"40000", b"a.b", t1) + en(b"40000", b"a", t1), en(b"40000", b"a", t1) + en(b"100644", b"a.b", b1), en(b"100644", b"a", b"\2" * 20)]
for _ in range(20 if Q else 300):
    k = [en(R.choice([b"100644", b"40000"]), R.choice([b"a", b"a.b", b"a.b.c", b"a-", b"a0", b"b", b"a.b."]), b1) for _ in range(R.randint(2, 6))]
    if R.random() < .6: k.sort(key=lambda e: e.split(b" ", 1)[1].split(b"\0")[0] + (b"/" if e[0] == 52 else b""))
    trees.append(b"".join(x[:-20] + (t1 if x[0] == 52 else b1) for x in k))
for i, x in enumerate(trees): c = f"{W}/t{i}"; shutil.copytree(d, c); t = literal(c, "tree", x); both(f"tree {x[:60]!r}", c); both(f"tree {x[:60]!r}", c, "--strict"); shutil.rmtree(c)
print("== special files", flush=True)
mods = ['[submodule "a"]\npath=x\nurl=%s\n' % u for u in ["https://x.y/z", "-u", "./x", "../x", "..//x", "../:x", "./..//x", "http://", "http:///x", "https::http://x/y", "https::/x", "git://a%0ab", "http://a/%0ab", "x\\ny", "ftp://h", "http://u:p@h/x", "http://@/x", "ssh://x", "/abs", "..\\\\x", "../%0Ax"]] + \
    ['[submodule "%s"]\npath=x\n' % s for s in ["..", "a/..", "../b", "a..b", "a/b", "..\\\\x", ""]] + ['[submodule "a"]\npath=-x\n', '[submodule "a"]\nupdate=!cmd\n', '[submodule "a"]\nupdate=rebase\n', '[submodule "a"\n', '[submodule]\nurl=-x\n', "\0", ""]
for i, x in enumerate(mods): c = f"{W}/m{i}"; shutil.copytree(d, c); h = literal(c, "blob", x.encode()); literal(c, "tree", en(b"100644", b".gitmodules", bytes.fromhex(h))); both(f"modules {x!r}", c); shutil.rmtree(c)
for i, x in enumerate([b"a " + b"x" * 2045 + b"\n", b"a " + b"x" * 2046 + b"\n", b"a b\n" * 3]): c = f"{W}/a{i}"; shutil.copytree(d, c); h = literal(c, "blob", x); literal(c, "tree", en(b"100644", b".gitattributes", bytes.fromhex(h))); both(f"attributes {len(x)}", c); shutil.rmtree(c)
print("== damage", flush=True)
for i in range(30 if Q else 400):
    c = f"{W}/d{i}"; shutil.copytree(d if i % 3 else W + "/plain", c, symlinks=True)
    if i % 2: git(c, "unpack-objects", "-q", inp=open(glob.glob(d + "/.git/objects/pack/*.pack")[0], "rb").read()) if not glob.glob(c + "/.git/objects/pack/*.pack") else ([os.rename(x, c + "/" + os.path.basename(x)) for x in glob.glob(c + "/.git/objects/pack/*")], git(c, "unpack-objects", "-q", inp=open(glob.glob(c + "/*.pack")[0], "rb").read()))
    lo = [x for x in glob.glob(c + "/.git/objects/??/*")]; what = "none"
    if lo:
        p = R.choice(lo); os.chmod(p, 0o644); k = R.randrange(4); what = ["deleted", "empty", "flipped", "swapped"][k]
        if k == 0: os.unlink(p)
        elif k == 1: open(p, "wb").close()
        elif k == 2: b = bytearray(open(p, "rb").read()); b[R.randrange(len(b))] ^= 1 << R.randrange(8); open(p, "wb").write(b)
        elif len(lo) > 1: shutil.copy(R.choice([x for x in lo if x != p]), p)
    if os.path.exists(c + "/.git/objects/info/commit-graph"): os.unlink(c + "/.git/objects/info/commit-graph")
    g = run("git", "fsck", d=c)
    if g.returncode < 64: both(f"damage {i} {what}", c, code=False)
    else: n += 1; r = run(B, "fsck", d=c); bad += r.returncode in (0, 101); r.returncode in (0, 101) and print("FAIL damage", i, what, g.returncode, r.returncode, r.stderr[-200:])
    shutil.rmtree(c)
print("== settings and heads", flush=True)
c = W + "/set"; shutil.copytree(d, c); h = literal(c, "tree", en(b"0100644", b"a", b1)); literal(c, "commit", texts[4].encode())
for kv in (("fsck.zeroPaddedFilemode", "error"), ("fsck.zeropaddedfilemode", "ignore"), ("fsck.missingSpaceBeforeEmail", "warn"), ("fsck.missingSpaceBeforeEmail", "ignore"), ("fsck.nonsense", "warn"), ("fsck.badDate", "maybe"), ("fsck.nulInHeader", "warn")): git(c, "config", *kv); both(f"config {kv}", c); both(f"config {kv}", c, "--strict"); git(c, "config", "--unset", kv[0])
open(c + "/skip", "w").write(f"# list\n{h}\n"); git(c, "config", "fsck.skipList", c + "/skip"); both("skip list", c); git(c, "config", "--unset", "fsck.skipList")
open(c + "/.git/refs/heads/bad", "w").write("1" * 40 + "\n"); forms("ref to nothing", c); os.unlink(c + "/.git/refs/heads/bad"); git(c, "update-ref", "refs/other/t", tree); open(c + "/.git/refs/heads/tree", "w").write(tree + "\n"); forms("branch at a tree", c); os.unlink(c + "/.git/refs/heads/tree")
open(c + "/.git/HEAD", "w").write("ref: refs/heads/none\n"); forms("unborn", c); open(c + "/.git/HEAD", "w").write("ref: refs/tags/t1\n"); forms("strange HEAD", c)
c = W + "/wt"; shutil.copytree(W + "/plain", c); git(c, "worktree", "add", "-q", "--detach", c + "-2", "HEAD"); open(c + "-2/zz", "w").write("only here\n"); git(c + "-2", "add", "zz"); forms("worktrees", c); forms("in a worktree", c + "-2")
c = W + "/lost"; shutil.copytree(d, c); literal(c, "blob", b"lost\n"); literal(c, "commit", texts[0].encode()); c2 = c + "2"; shutil.copytree(c, c2); g, b = run("git", "fsck", "--lost-found", d=c), run(B, "fsck", "--lost-found", d=c2); n += 1
if subprocess.run(["diff", "-r", c + "/.git/lost-found", c2 + "/.git/lost-found"]).returncode: bad += 1; print("FAIL lost-found")
if not Q:
    c = W + "/git.git"; git(W, "clone", "-q", "--bare", "--shared", os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git", c); both("git.git", c); both("git.git", c, "--strict"); both("git.git", c, "--connectivity-only")
print(f"{n} checks, {bad} failed"); shutil.rmtree(W, ignore_errors=True) if not bad else None; sys.exit(bad > 0)
