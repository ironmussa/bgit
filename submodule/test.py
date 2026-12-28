"""Submodules: the same commands with git and with bgit. Run: python3 -I submodule/test.py [--quick] [--no-build] [--only SECTION]. Uses the twins of worktree/test.py.
Remotes are folders below work/submodule."""
import difflib, os, re, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(H + "/worktree/test.py").read(); exec(compile(src[:src.index("# ---- sections")].replace("/work/worktree/t\"", "/work/submodule/t\""), "twins", "exec"))
ALLOW = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always"}; ENV.update(ALLOW)
def repos(d):
    """Every checked out submodule below d, and every git dir in modules/."""
    out = []
    for r, ds, fs in os.walk(d):
        if ".git" in ds or ".git" in fs:
            if r != d: out.append(r)
        ds[:] = [x for x in ds if x != ".git"]
    return out
def module_dirs(g):
    out = []
    for r, ds, fs in os.walk(g + "/modules"):
        if "HEAD" in fs and "objects" in ds: out.append(r); ds[:] = ["modules"] if "modules" in ds else []
    return out
class Subs(Twin):
    def norm(self, d, x): return re.sub(rb"/[^ \n]*?/submodule/t/\d+/[gb]\b", b"<BASE>", x)
    def deep(self, d):
        s = {}; run = lambda p, *a: self.norm(d, sh("git", a, p).stdout)
        for p in repos(d):
            k = os.path.relpath(p, d); g = p + "/.git"
            s[k] = [open(g, "rb").read() if os.path.isfile(g) else "folder", run(p, "rev-parse", "HEAD"), run(p, "symbolic-ref", "-q", "HEAD"), run(p, "status", "--porcelain", "-uall"), run(p, "ls-files", "-s"), run(p, "for-each-ref"), sorted(run(p, "config", "--local", "-l").split(b"\n")), re.sub(rb"(?m)^\w+ \w+ (.*?) \d+ ", rb"\1 ", b"\n".join(l for l in run(p, "reflog", "--format=%H %gs").split(b"\n")))]
        s["modules"] = [os.path.relpath(x, d) for x in sorted(module_dirs(d + "/.git"))]
        return s
    def state(self, d):
        s = super().state(d); s["files"] = {k: v for k, v in s["files"].items() if b"/.git" not in b"/" + k}; s["config"] = sorted(self.norm(d, sh("git", ["config", "--local", "-l"], d).stdout).split(b"\n")); s["logs"] = {}; s["deep"] = self.deep(d); return s
def make(t, name, *subs, commits=2):
    """A repository beside the twins, on both sides, with submodules."""
    for d in (t.g, t.b):
        p = os.path.join(d, "..", name); os.makedirs(p); sh("git", ["init", "-q", "-b", "main"], p)
        for i in range(commits):
            open(p + "/f", "w").write(f"{name} {i}\n"); sh("git", ["add", "."], p); sh("git", ["commit", "-q", "-m", f"{name} {i}"], p)
            if i == 0: sh("git", ["tag", "-m", "x", "v1"], p)
        for s in subs: r = sh("git", ["submodule", "add", "../" + s, "in/" + s], p); assert r.returncode == 0, r.stderr; sh("git", ["commit", "-q", "-m", "with " + s], p)
def grow(t, name, n=1, tag=None):
    for d in (t.g, t.b):
        p = os.path.join(d, "..", name)
        for i in range(n): open(p + "/g", "a").write("more\n"); sh("git", ["add", "."], p); sh("git", ["commit", "-q", "-m", "more"], p)
        if tag: sh("git", ["tag", "-m", "x", tag], p)
def inside(t, path, *a):
    global clock
    clock += 7
    for d in (t.g, t.b): sh("git", a, d + "/" + path)
def world():
    t = Subs(); make(t, "leaf"); make(t, "lib", "leaf"); make(t, "other"); t.write("top", "1\n"); t.commit("start"); return t
S = "submodule"
if section("add"):
    t = world()
    for a in ([S, "add", "../lib", "lib"], [S, "add", "../lib", "lib"], [S, "add", "../other"], [S, "add", "-b", "main", "--name", "a/b", "../other", "d/o2"], [S, "add", "other"], [S, "add", "../nothere", "x"], [S, "add", "../lib", "top"], [S, "add", "--name", "../../e", "../lib", "e"], [S, "add", "--name", "a", "../lib", "e2"], [S, "add", "-b", "nobranch", "../lib", "e3"], [S, "add", "../lib", "../e4"], [S], [S, "status"], [S, "status", "--recursive"], [S, "status", "lib"], [S, "status", "nope"], [S, "status", "."], [S, "--cached", "status"]): t(*a)
    t.both("commit", "-q", "-m", "subs"); t.write(".gitignore", "ig\n"); t(S, "add", "../lib", "ig"); t(S, "add", "-f", "../lib", "ig"); t(S, "add", "../lib", "s1", cwd="d"); t(S, "add", "./", "s1", cwd="d")
    # A repository that is there already, and one whose git dir is left.
    for d in (t.g, t.b): sh("git", ["clone", "-q", "../lib", "here"], d)
    t(S, "add", "../lib", "here"); t(S, "absorbgitdirs"); t(S, "status"); t.both("rm", "-q", "--cached", "other"); t.do(lambda d: shutil.rmtree(d + "/other")); t.both("config", "-f", ".gitmodules", "--remove-section", "submodule.other"); t.both("add", ".gitmodules"); t(S, "add", "../other"); t(S, "add", "-f", "../other")
if section("update"):
    t = world()
    for n in ("lib", "other"): t.both(S, "add", "../" + n)
    t.both("commit", "-q", "-m", "subs")
    # A clone of the twin, which has nothing yet.
    old = t; t = Subs()
    for d, o in ((t.g, old.g), (t.b, old.b)): shutil.rmtree(d); sh("git", ["clone", "-q", o, d], os.path.dirname(d))
    for a in ([S], [S, "update"], [S, "update", "lib"], [S, "init", "lib"], [S, "init", "lib"], [S, "status"], [S, "update"], [S, "status"], [S, "update", "--init"], [S, "status", "--recursive"], [S, "update", "--init", "--recursive"], [S, "status", "--recursive"], [S, "update"], [S, "deinit", "lib"], [S], [S, "update", "--init", "--recursive"], [S, "deinit"], [S, "deinit", "--all"], [S, "deinit", "lib"], [S, "update", "--init", "-q"], [S, "foreach", "echo $name $sm_path $displaypath $sha1; pwd | sed 's,.*/[gb]/,,'"], [S, "foreach", "--recursive", "echo", "a b", "c"], [S, "-q", "foreach", "echo $path"], [S, "foreach", "exit 3"], [S, "foreach"]): t(*a, out=a[1:2] != ["x"])
    # The commit moves on.
    grow(old, "lib", 2, "v2"); grow(old, "other"); inside(t, "lib", "checkout", "-q", "v1"); t(S, "status"); t(S, "status", "--cached"); t(S, "update"); t(S, "update", "--remote"); t(S, "status"); t(S, "update", "--remote", "-N", "other"); t.both("add", "lib"); t.both("commit", "-q", "-m", "newer"); inside(t, "lib", "checkout", "-q", "v1"); t(S, "update", cwd=".git/..") if False else t(S, "update")
    t.write("lib/f", "changed\n"); t(S, "status"); t(S, "deinit", "lib"); t(S, "update", "lib"); inside(t, "lib", "checkout", "-q", "-f", "v1"); t.write("lib/f", "changed\n"); t(S, "update"); t(S, "update", "-f"); t.write("lib/untracked", "x"); t(S, "deinit", "lib"); t(S, "deinit", "-f", "lib"); t(S, "update", "--init", "lib")
    # Modes.
    inside(t, "lib", "checkout", "-q", "-b", "work", "v1"); inside(t, "lib", "commit", "-q", "--allow-empty", "-m", "mine"); t(S, "update", "--merge", "lib"); inside(t, "lib", "checkout", "-q", "-B", "work", "v1"); inside(t, "lib", "commit", "-q", "--allow-empty", "-m", "mine"); t(S, "update", "--rebase", "lib")
    for m in ("none", "merge", "!echo run", "!exit 4", "bad", "checkout"): t.both("config", "submodule.lib.update", m); inside(t, "lib", "checkout", "-q", "-B", "work", "v1"); t(S, "update", "lib")
    t.both("config", "--unset", "submodule.lib.update")
    # Seen from a folder below.
    t.do(lambda d: os.makedirs(d + "/x/y", exist_ok=True)); t(S, "status", cwd="x/y"); t(S, "status", "--recursive", cwd="x/y"); t(S, "status", "../../lib", cwd="x/y"); t(S, "foreach", "--recursive", "echo $displaypath", cwd="x/y"); t(S, "sync", "--recursive", cwd="x/y"); t(S, "update", "--recursive", "-f", cwd="x/y")
    # URLs that change.
    t(S, "set-url", "lib", "../r/lib"); t(S, "sync"); t.both("checkout", "-q", "--", ".gitmodules"); t(S, "sync", "--recursive"); t(S, "set-branch", "-b", "dev", "lib"); t(S, "set-branch", "-d", "lib"); t(S, "set-branch", "lib")
    for d, o in ((t.g, old.g), (t.b, old.b)): shutil.rmtree(d + "/../../" + "x", ignore_errors=True)
    # Active or not.
    t.both("config", "submodule.lib.active", "false"); t(S, "status"); t(S, "update"); t(S, "sync"); t(S, "init"); t.both("config", "--unset", "submodule.lib.active"); t.both("config", "submodule.active", "o*"); t(S, "status"); t(S, "init"); t(S, "update"); t.both("config", "--add", "submodule.active", ":(exclude)other"); t(S, "status")
if section("clone"):
    t = world(); t.both(S, "add", "../lib"); t.both(S, "add", "../other"); t.both("commit", "-q", "-m", "subs")
    for a in (["--recurse-submodules"], ["--recurse-submodules=lib"], ["--recurse-submodules", "-n"], []):
        for d, p in ((t.g, "git"), (t.b, B)): r = sh(p, ["clone", *a, "r", "c"], d + "/.."); check(r.returncode == 0, a, r.stderr)
        k = Subs(); shutil.rmtree(k.g); shutil.rmtree(k.b); os.rename(t.g + "/../c", k.g); os.rename(t.b + "/../c", k.b)
        x, y = [eval(repr((k.state(d)["files"], k.state(d)["config"], k.deep(d))).replace(f"/{t.n}", "/N")) if False else repr((k.state(d)["files"], k.state(d)["config"], sorted(k.deep(d).items(), key=str))).replace(e + "/r", "<ORIGIN>").replace(e, "<SIDE>") for d, e in ((k.g, t.base + "/g"), (k.b, t.base + "/b"))]
        x, y = x.split(", "), y.split(", "); check(x == y, "clone", a, *[l for l in difflib.ndiff(x, y) if l[0] in "-+"][:9])
if section("recurse"):
    R = "--recurse-submodules"
    for style in ("plain", "force", "reset", "config"):
        t = world(); t.both("branch", "zero"); t.both(S, "add", "../lib"); t.both(S, "update", "-q", "--init", "--recursive"); t.both("commit", "-q", "-m", "one"); t.both("branch", "one"); inside(t, "lib", "checkout", "-q", "v1"); t.both(S, "add", "../other", "deep/er/other"); t.both("commit", "-q", "-a", "-m", "two"); t.both("branch", "two"); inside(t, "lib", "checkout", "-q", "main"); t.write("top", "2\n"); t.both("commit", "-q", "-a", "-m", "three"); t.both("branch", "three"); t.both(S, "update", "-q", "--init", "--recursive")
        go = {"plain": lambda b: ["checkout", R, b], "force": lambda b: ["checkout", "-f", R, b], "reset": lambda b: ["reset", "--hard", R, b], "config": lambda b: ["switch", b]}[style]
        if style == "config": t.both("config", "submodule.recurse", "true")
        for b in ("one", "two", "three", "zero", "three", "one", "zero", "two"): t(*go(b))
        t.write("lib/f", "changed\n"); t(*go("three")); t(*go("one")); t(*go("zero")); t(*go("three")); t.write("lib/in/leaf/f", "changed\n") if style != "plain" else None; t(*go("one")); t(*go("three"))
        inside(t, "lib", "checkout", "-q", "-B", "mine", "v1"); t(*go("one")); t(*go("two")); t.write("lib/loose", "u\n"); t(*go("three")); t(*go("zero")); t("checkout", "--no-recurse-submodules", "one") if style == "config" else None
    t = world(); t.both(S, "add", "../lib"); t.both("commit", "-q", "-m", "one"); inside(t, "lib", "checkout", "-q", "v1"); t.both("commit", "-q", "-a", "-m", "two")
    for a in (["reset", R, "--keep", "HEAD~1"], ["reset", R, "--merge", "ORIG_HEAD"], ["reset", R, "--soft", "HEAD~1"], ["reset", R, "--hard"], ["checkout", R, "--detach"], ["checkout", R, "-b", "x", "HEAD~1"], ["checkout", R, "-"], ["reset", "--hard", R]): t(*a)
if section("diff"):
    t = world(); t.both(S, "add", "../lib"); t.both(S, "add", "../other", "z"); t.both(S, "update", "-q", "--init", "--recursive"); t.both("commit", "-q", "-m", "one"); t.both("branch", "zero", "HEAD~1")
    def look(tag):
        for a in (["diff"], ["diff", "--raw"], ["diff", "--stat"], ["diff", "--numstat"], ["diff", "--name-status"], ["diff", "--exit-code", "--quiet"], ["diff", "HEAD"], ["diff", "--cached"], ["diff", "zero"], ["diff", "lib"], ["diff", "top"], ["diff-files"], ["diff-files", "-p"], ["diff-index", "HEAD"], ["diff-index", "-p", "zero"], ["diff-index", "--cached", "zero"], ["checkout", "main"]): t(*a, state=False, tag=tag)
    look("clean: "); t.write("lib/loose", "u\n"); look("untracked: "); t.write("lib/f", "changed\n"); look("changed: "); inside(t, "lib", "checkout", "-q", "-f", "v1"); look("moved: "); t.write("lib/f", "changed\n"); look("moved and changed: "); t.both("add", "lib"); look("added: "); t.write("lib/in/leaf/f", "x\n") if False else None; inside(t, "lib", "checkout", "-q", "-f", "main"); inside(t, "lib", "submodule", "update", "-q"); t.both("reset", "-q", "--hard"); t.write("lib/in/leaf/f", "deep\n"); look("nested: ")
    for v in ("none", "untracked", "dirty", "all"): t.both("config", "submodule.lib.ignore", v); look(v + ": "); inside(t, "lib", "checkout", "-q", "-f", "v1"); look(v + " moved: "); inside(t, "lib", "checkout", "-q", "-f", "main")
if section("depth"):
    t = world(); grow(t, "lib", 3); f = lambda n: "file://" + os.path.dirname(t.g) + "/" + n
    for d, p in ((t.g, "git"), (t.b, B)):
        base = os.path.dirname(d); sh("git", ["config", "uploadpack.allowAnySHA1InWant", "true"], base + "/lib")
    def far(*a):
        """The same command with the URLs of each side, and what came of it."""
        out = []
        for d, p in ((t.g, "git"), (t.b, B)):
            r = sh(p, [x.replace("BASE", "file://" + os.path.dirname(d)) for x in a], d); out.append((r.returncode, t.norm(d, r.stdout), [(k, t.norm(d, sh("git", ["log", "--format=%H"], d + "/" + k).stdout), sh("git", ["for-each-ref"], d + "/" + k).stdout, sorted(t.norm(d, sh("git", ["config", "--local", "-l"], d + "/" + k).stdout).split(b"\n"))) for k in ("one", "two", "three") if os.path.exists(d + "/" + k + "/.git")]))
        check(out[0] == out[1], a, out[0], out[1])
    far(S, "add", "--depth", "2", "BASE/lib", "one"); far(S, "add", "--depth", "1", "../lib", "two"); far(S, "add", "--depth", "0", "BASE/lib", "three"); far(S, "add", "--depth", "x", "BASE/lib", "three"); far(S, "add", "BASE/lib", "three"); t.both("commit", "-q", "-m", "subs")
    for a in (["--depth", "1"], ["--single-branch"], ["--no-single-branch", "--depth", "2"], []):
        t.both(S, "deinit", "-q", "-f", "--all"); t.do(lambda d: shutil.rmtree(d + "/.git/modules")); far(S, "update", "--init", *a)
    t.both("config", "-f", ".gitmodules", "submodule.three.shallow", "true")
    for a in ([], ["--no-recommend-shallow"], ["--recommend-shallow", "--depth", "3"]): t.both(S, "deinit", "-q", "-f", "--all"); t.do(lambda d: shutil.rmtree(d + "/.git/modules")); far(S, "update", "--init", *a)
if section("summary"):
    t = world(); t.both(S, "add", "../lib"); t.both(S, "add", "../other", "z"); t.both("commit", "-q", "-m", "one"); X = ([], ["--cached"], ["--files"], ["HEAD~1"], ["-n", "1"], ["--summary-limit", "0"], ["HEAD", "lib"], ["--", "z"], ["nope"], ["--cached", "--files"], ["--for-status"], ["-n", "1", "HEAD~1", "--", "lib"])
    def look(tag):
        for a in X: t(S, "summary", *a, state=False, tag=tag)
    look("clean: "); inside(t, "lib", "commit", "-q", "--allow-empty", "-m", "c1"); inside(t, "lib", "commit", "-q", "--allow-empty", "-m", "c2\n\nbody"); look("new: "); t.both("add", "lib"); look("added: "); t.both("commit", "-q", "-m", "bump"); inside(t, "lib", "checkout", "-q", "HEAD~1"); look("back: "); inside(t, "lib", "checkout", "-q", "HEAD~1"); inside(t, "lib", "commit", "-q", "--allow-empty", "-m", "side"); look("side: ")
    inside(t, "lib", "merge", "-q", "-m", "joined", "main"); look("merge: "); t.do(lambda d: os.makedirs(d + "/x")); t(S, "summary", cwd="x", state=False); t(S, "summary", "../lib", cwd="x", state=False); t.both("config", "submodule.lib.ignore", "all"); look("ignored: "); t.both("rm", "-q", "z"); look("removed: "); t.do(lambda d: shutil.rmtree(d + "/lib")); look("deleted: ")
    t.both(S, "update", "-q"); t.both("update-index", "--cacheinfo", "160000," + "12" * 20 + ",lib"); look("missing: "); t.both("commit", "-q", "-m", "bad"); look("missing in both: "); t.both("rm", "-q", "-f", "lib"); t.write("lib", "x\n"); t.both("add", "lib"); look("blob: "); t.both("commit", "-q", "-m", "blob"); t.both("rm", "-q", "lib"); t.both(S, "add", "-f", "../lib", "lib"); look("back again: ")
if section("safety"):
    def evil(modules, link="sub", extra=None):
        """A repository made by hand, whose .gitmodules means no good; cloned without submodules on both sides."""
        t = Subs(); make(t, "lib")
        for d in (t.g, t.b):
            lib = os.path.abspath(d + "/../lib"); c = sh("git", ["rev-parse", "HEAD"], lib).stdout.decode().strip(); open(d + "/.gitmodules", "w").write(modules.replace("LIB", lib)); sh("git", ["add", "."], d); sh("git", ["update-index", "--add", "--cacheinfo", f"160000,{c},{link}"], d)
            if extra: extra(d)
            sh("git", ["commit", "-q", "-m", "evil"], d)
        return t
    mod = lambda name="sub", path="sub", **k: f'[submodule "{name}"]\n\tpath = {path}\n\turl = {k.pop("url", "../lib")}\n' + "".join(f"\t{a} = {b}\n" for a, b in k.items())
    def nothing(t, *a, why=b""):
        before = set(os.listdir(t.b + "/..")); r = sh(B, a, t.b); inside_git = [x for x in os.listdir(t.b + "/.git") if x not in ("modules", "config", "index")]
        check(r.returncode != 0 and not os.path.exists("/tmp/bgit-owned") and set(os.listdir(t.b + "/..")) == before and why in r.stderr, *a, r)
    up = (S, "update", "--init", "--recursive")
    nothing(evil(mod(update="!touch /tmp/bgit-owned")), *up, why=b"invalid value for 'submodule.sub.update'"); t = evil(mod(update="!touch /tmp/bgit-owned")); t(*up)
    for name in ("../../x", "..", "a/../../b", "x\\\\..\\\\y"): t = evil(mod(name)); r = sh(B, up, t.b); check(r.returncode != 0 or b"suspicious" in r.stderr, name, r); check(not os.path.exists(t.b + "/.git/x") and not module_dirs(t.b + "/.git"), "no git dir outside", name)
    for url in ("--upload-pack=touch /tmp/bgit-owned", "-u./x", "ext::sh -c touch% /tmp/bgit-owned", "https://h/%0ahost:x", "http://"): t = evil(mod(url=url)); r = sh(B, up, t.b); check(r.returncode != 0 and not os.path.exists("/tmp/bgit-owned") and not module_dirs(t.b + "/.git"), url, r)
    # Without the permission a local repository is not cloned; a user may still do it himself.
    del ENV["GIT_CONFIG_COUNT"]; ENV["GIT_CONFIG_COUNT"] = "0"; t = evil(mod()); t(*up); nothing(t, *up, why=b"transport 'file' not allowed"); r = sh(B, ["clone", "-q", "--recurse-submodules", t.b, t.b + "/../c"], t.b); check(r.returncode == 1 and b"transport 'file' not allowed" in r.stderr, "clone", r); ENV.update(ALLOW)
    for v in ("never", "user", "always"): t = evil(mod()); t.both("config", "protocol.allow", v); ENV["GIT_CONFIG_COUNT"] = "0"; t(*up); ENV.update(ALLOW)
    # A link where the submodule or its folder should be (CVE-2024-32002): nothing is written through it.
    def link(to, at="sub"):
        def f(d): os.symlink(to, d + "/" + at)
        return f
    t = evil(mod(path="a/sub"), "a/sub"); t.do(link("../lib", "a")); nothing(t, *up, why=b"symbolic link"); check(sorted(os.listdir(t.b + "/../lib")) == [".git", "f"], "not through the link")
    t = evil(mod()); t.do(link(".git")); nothing(t, *up)
    t = evil(mod() + mod("sub/modules/x", "two"), extra=lambda d: sh("git", ["update-index", "--add", "--cacheinfo", "160000," + sh("git", ["rev-parse", "HEAD"], d + "/../lib").stdout.decode().strip() + ",two"], d)); r = sh(B, up, t.b); check(r.returncode != 0 and b"another submodule's git dir" in r.stderr, "git dir in a git dir", r)
    t = evil(mod()); t.do(lambda d: (os.unlink(d + "/.gitmodules"), os.symlink("/etc/passwd", d + "/.gitmodules"))); nothing(t, S, "status")
    # Hooks that a submodule brings along do not run.
    t = evil(mod());
    for d in (t.g, t.b): p = d + "/../lib/.git/hooks/post-checkout"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write("#!/bin/sh\ntouch /tmp/bgit-owned\n"); os.chmod(p, 0o755)
    r = sh(B, up, t.b); check(r.returncode == 0 and not os.path.exists("/tmp/bgit-owned"), "no hooks", r)
finish()
