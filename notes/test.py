"""notes: git and bgit take turns with the same commands on twins; ids, output and exit codes must agree. usage: test.py [--quick]"""
import os, random, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); W = H + "/work/notes/t"; Q = "--quick" in sys.argv
if "BGIT" not in os.environ and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H).returncode: sys.exit(1)
E = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_COUNT": "0", "GIT_EDITOR": "false", **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@b"), ("DATE", "1700000001 +0100"))}}
shutil.rmtree(W, ignore_errors=True); os.makedirs(W); R = random.Random(4); n = bad = 0
def run(*c, d, inp=None, env={}): return subprocess.run(c, cwd=d, env={**E, **({"GIT_CEILING_DIRECTORIES": W} if c[0] == "git" else {}), **env}, input=inp, capture_output=True)
def git(d, *a, inp=None):  # E has a ceiling, so that a missing fixture never means the project itself
    r = run("git", *a, d=d, inp=inp)
    if r.returncode: sys.exit(f"setup: {a}: {r.stderr.decode()}")
    return r.stdout.decode().strip()
def step(name, a, b, *c, inp=None, env={}):
    global n, bad
    n += 1; x, y = run("git", "notes", *c, d=a, inp=inp, env=env), run(B, "notes", *c, d=b, inp=inp, env=env)
    sx, sy = [git(q, "for-each-ref", "refs/notes") + "".join(sorted(run("git", "reflog", "show", "refs/notes/commits", d=q).stdout.decode())) for q in (a, b)]
    ok = x.returncode == y.returncode and x.stdout == y.stdout and sx == sy and (x.stderr == y.stderr or x.returncode == 129)
    if not ok: bad += 1; bad < 12 and print("FAIL", name, c, x.returncode, y.returncode, x.stdout[:200], y.stdout[:200], x.stderr[:200], y.stderr[:300], sx[:60], sy[:60], flush=True)
    return ok
def twins(name, k):
    a, b = f"{W}/{name}a", f"{W}/{name}b"; git(W, "init", "-q", a); inp = "".join(f"blob\nmark :{i+1}\ndata {len(str(i))}\n{i}\n" for i in range(k)) + f"commit refs/heads/master\nmark :9000\ncommitter a <a> 1 +0000\ndata 1\nx\nM 100644 :1 f\n\ncommit refs/heads/master\ncommitter a <a> 2 +0000\ndata 1\ny\nfrom :9000\n\n"
    git(a, "fast-import", "--quiet", inp=inp.encode()); git(a, "config", "core.logAllRefUpdates", "always"); shutil.copytree(a, b); return a, b, [git(a, "hash-object", "--stdin", inp=str(i).encode()) for i in range(k)]
a, b, ids = twins("s", 6); open(a + "/m", "w").write("from\n\n\nfile  \n"); shutil.copy(a + "/m", b + "/m")
for c in (["list"], ["show"], ["get-ref"], ["add", "-m", "one"], ["add", "-m", "two"], ["show"], ["show", "HEAD"], ["list"], ["list", "HEAD"], ["add", "-f", "-m", "two", "-m", "three\n\n"], ["show"], ["append", "-m", "more"], ["show"], ["append", "-F", "m", "HEAD~1"], ["append", "-m", "a", "-F", "m", "-m", "b", "HEAD~1"], ["show", "HEAD~1"], ["copy", "HEAD", "HEAD~1"], ["copy", "-f", "HEAD", "HEAD~1"], ["copy", ids[1], ids[2]], ["copy", "HEAD", ids[2]], ["list"],
          ["remove", ids[3]], ["remove", "--ignore-missing", ids[3]], ["remove", ids[2]], ["remove"], ["remove"], ["remove", "HEAD~1", ids[4]], ["add", "-C", ids[5], ids[4]], ["show", ids[4]], ["add", "-C", "HEAD", ids[3]], ["add", "-m", "# not a comment", ids[3]], ["show", ids[3]], ["add", "-m", "x", "nope"], ["prune", "-n"], ["prune"], ["--ref", "other", "add", "-m", "o"], ["--ref=refs/notes/other", "list"], ["--ref", "notes/x", "get-ref"], ["--ref", "refs/heads/x", "add", "-m", "o"], ["add", "a", "b"], ["frob"]):
    step("steps", a, b, *c)
step("env", a, b, "add", "-m", "e", env={"GIT_NOTES_REF": "refs/notes/env"}); git(a, "config", "core.notesRef", "refs/notes/cfg"); git(b, "config", "core.notesRef", "refs/notes/cfg"); step("config", a, b, "add", "-m", "c"); step("config", a, b, "list"); step("env over config", a, b, "list", env={"GIT_NOTES_REF": "refs/notes/env"})
print("== many", flush=True)
for name, k in (("m", 700),) if Q else (("m", 700), ("l", 6000)):
    a, b, ids = twins(name, k)
    # many at once through git, then single changes by both around the sizes where folders appear and go
    for size in ([20, 90, 300, 700] if k == 700 else [6000]):
        for q in (a, b): git(q, "update-ref", "-d", "refs/notes/commits"); git(q, "fast-import", "--quiet", "--force", inp=("commit refs/notes/commits\ncommitter a <a> 1 +0000\ndata 1\nx\n" + "".join(f"M 100644 {ids[0]} {i}\n" for i in ids[:size]) + "\n").encode()); git(q, "notes", "add", "-f", "-m", "first", ids[0])
        for i in range(25):
            if R.random() < .5: step(f"{size}", a, b, "add", "-f", "-m", "new", R.choice(ids))
            else: step(f"{size}", a, b, "remove", "--ignore-missing", *R.sample(ids, R.choice([1, 1, 3, 30])))
        step(f"{size}", a, b, "list")
a, b, ids = twins("o", 60)
for q in (a, b): t = git(q, "mktree", inp=f"100644 blob {ids[0]}\tREADME\n100644 blob {ids[1]}\t{'a'*39}\n040000 tree {git(q, 'rev-parse', 'HEAD^{tree}')}\tzz\n".encode()); git(q, "update-ref", "refs/notes/commits", git(q, "commit-tree", "-m", "x", t))
for i in ids: step("with other files", a, b, "add", "-m", "k", i)
step("list", a, b, "list"); git(a, "gc", "-q"), run("git", "gc", "-q", d=b)
print(f"{n} checks, {bad} failed"); shutil.rmtree(W); sys.exit(bad > 0)
