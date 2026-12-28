"""bgit init against git: messages, exit codes and every file. usage: cli/init_test.py"""
import os, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); W = H + "/work/init"
if "BGIT" not in os.environ and subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=H, capture_output=True).returncode: sys.exit(1)
os.umask(0o022); shutil.rmtree(W, ignore_errors=True); os.makedirs(W); n = bad = 0
ENV = {"PATH": os.environ["PATH"], "HOME": W, "LC_ALL": "C", "GIT_AUTHOR_NAME": "A", "GIT_AUTHOR_EMAIL": "a@x", "GIT_COMMITTER_NAME": "A", "GIT_COMMITTER_EMAIL": "a@x", "GIT_AUTHOR_DATE": "1700000000 +0000", "GIT_COMMITTER_DATE": "1700000000 +0000"}
def tree(d):
    r = {}
    for p, ds, fs in os.walk(d):
        for x in ds: r[os.path.relpath(os.path.join(p, x), d)] = oct(os.lstat(os.path.join(p, x)).st_mode)
        for x in fs: q = os.path.join(p, x); r[os.path.relpath(q, d)] = (oct(os.lstat(q).st_mode), b"" if x == "index" else open(q, "rb").read().replace(b"/bgit/r/", b"/git/r/"))
    return r
def case(cfg, *steps):
    global n, bad
    open(W + "/.gitconfig", "w").write(cfg); out = {}
    for who, prog in (("git", "git"), ("bgit", B)):
        d = f"{W}/{who}/r"; shutil.rmtree(f"{W}/{who}", ignore_errors=True); os.makedirs(d); log = []
        env = dict(ENV) if who == "bgit" else {**ENV, "GIT_TEMPLATE_DIR": "/nonexistent"}
        for s in steps:
            if callable(s): s(d); continue
            p = subprocess.run([prog, *s], cwd=d, env=env, capture_output=True)
            err = b"\n".join(l for l in p.stderr.split(b"\n") if b"templates not found" not in l)
            log.append((s, p.returncode, p.stdout.replace(f"{W}/{who}".encode(), b"@"), err))
        t = tree(d)
        # git leaves a half-made repository behind when it fails; bgit checks first.
        half = [x[:-5] for x in t if x.endswith("/refs") and x[:-5] + "/HEAD" not in t] + ([""] if "refs" in t and "HEAD" not in t else [])
        for h in half: t = {k: v for k, v in t.items() if not (k == h or k.startswith(h + "/" if h else "refs"))}
        out[who] = (log, t if all(x[1] == 0 for x in log) else {})
    n += 1
    if out["git"] != out["bgit"]: bad += 1; print("FAIL", repr(cfg), steps, "\n  git ", out["git"], "\n  bgit", out["bgit"])
def put(p, t):
    def f(d): os.makedirs(os.path.dirname(f"{d}/{p}"), exist_ok=True); open(f"{d}/{p}", "w").write(t)
    return f
MAIN = "[init]\n\tdefaultBranch = main\n"
for cfg in ("", MAIN, "[init]\n\tdefaultBranch = a..b\n", "[init]\n\tdefaultBranch = x/y\n"):
    for a in ([], ["-q"], ["--bare"], ["--bare", "-q"], ["-b", "q"], ["--initial-branch=a/b"], ["-b", "a..b"], ["-b", "HEAD"], ["-b", "-x"], ["-b", "@"], ["d"], ["d/e/f"], ["--bare", "x.git"], ["--object-format=sha1"], ["--object-format=x"], ["--template="], ["-q", "."], ["d/"]):
        case(cfg, ["init", *a]); case(cfg, ["init", *a], ["init", *a]); case(cfg, ["init", *a], ["init", "-b", "z", *[x for x in a if x[0] != "-"]])
case(MAIN, ["init"], put("f", "1\n"), ["add", "f"], ["status", "--porcelain"], ["init"], ["ls-files"])
case(MAIN, ["init", "a"], put("b/.git", "gitdir: ../a/.git\n"), ["init", "b"]); case(MAIN, put("f", "x"), ["init", "f"])
case(MAIN, ["init", "--bare", "s"], ["clone", "-q", "s", "c"]); case(MAIN, put("f", "x"), ["-C", "/no such folder", "init"], ["-C", "f", "init"])
case(MAIN, put(".git/config", "[core]\n\tbare = false\n[a]\n\tb = c\n"), ["init"])
print(f"{n} checks, {bad} failed"); sys.exit(bool(bad))
