"""mv, rm and add with sparse checkouts and submodules: the same commands with git and with bgit. Run: python3 -I cli/mv_test.py [--quick] [--no-build] [--only SECTION].
Uses the twins of worktree/test.py. Remotes are folders below work/mv."""
import os, random, re, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(H + "/submodule/test.py").read(); exec(compile(src[:src.index('S = "submodule"')].replace("/work/submodule/t\\\"", "/work/mv/t\\\"").replace("/submodule/t/", "/mv/t/"), "twins", "exec"))
class Thin(Subs):
    def state(self, d):
        s = super().state(d); s["tags"] = self.norm(d, sh("git", ["ls-files", "-t"], d).stdout); s["dirty"] = sh("git", ["diff-files", "--name-status"], d).stdout; return s
def plain(*prep, kind=Thin):
    t = kind(); t.commit("one", a="a\n", b="b\n", d__x="x\n", d__s__y="y\n", e__e="e\n", in__i="i\n", in__j="j\n"); t.do(lambda d: os.symlink("a", d + "/l")); t.commit("two")
    for x in prep: t.do(x) if callable(x) else t.write(x[1], x[2]) if x[0] == "write" else t.both(*x, ok=x[0] != "merge")
    return t
rm = lambda p: lambda d: shutil.rmtree(d + "/" + p) if os.path.isdir(d + "/" + p) else os.unlink(d + "/" + p)
mkdir = lambda p: lambda d: os.makedirs(d + "/" + p)
# Where git tells more on the way or leaves half of the work, only the exit code counts.
if section("files"):
    CASES = ["a c", "-v a c", "-n a c", "-nv a e", "a b", "-f a b", "-v -f a b", "a b e", "a nope/", "a nope/x", "-v a nope/x", "d f", "d e", "-v d e", "-n d e", "d d/s", "d d", "a a", "a b c", "nope c", "-k nope a e", "-kv nope a e", "a d/x", "-f a d/x", "a d/x/z", "d a", "-f d a", ". e", "a .", "a ''", "'' b", "/tmp b", "a ../z",
             "l l2", "a a e", "e/e d/x e", "d/ f/", "a c/", "a", "", "d/s .", "d/x b .", "-k a a e", "-k d a", "-v -k a b", "-k a nope/x", "--force --no-force a b", "--verbose --dry-run d/x e d/s b in", "in d/s/in", "-- a c", "--bad a b", "-kn nope d a e in", "d/s/y d/x e/e ."]
    for x in CASES:
        t = plain(); t("mv", *[w.strip("'") for w in x.split()])
    for prep, xs in (([("write", "u", "u\n")], ["u v", "-k u v", "a u", "-f a u", "u a", "-k u a in"]), ([rm("a")], ["a c", "b a", "-k a b in"]), ([mkdir("em")], ["em q", "a em"]), ([("write", "d/u", "u\n"), mkdir("d/em")], ["d f", "d e"]),
                     ([lambda d: os.symlink("e", d + "/le")], ["a le", "le/e x", "-f a le"]), ([("write", "a", "zz\n")], ["a c", "a e", "-f a b", "-f b a"]), ([("write", "a", "zz\n"), ("add", "a"), ("write", "a", "qq\n")], ["a c"]), ([("mv", "a", "c")], ["b a", "c a"]), ([("rm", "-q", "a")], ["b a", "a c"]),
                     ([("rm", "-q", "--cached", "e/e")], ["e f", "a e", "e/e q"]), ([rm("d")], ["d f", "a d", "a d/", "e d"]), ([("write", "d/x", "new\n"), ("write", "d/new", "n\n"), ("add", "d/new")], ["d q", "d e", "d/new n2"]), ([("write", "ita", "1\n"), ("add", "-N", "ita")], ["ita itb", "ita e"]),
                     ([("update-index", "--assume-unchanged", "a")], ["a c"]), ([rm("d"), ("write", "d", "file\n")], ["a d", "d q", "-f a d"]), ([("write", "sp ace", "1\n"), ("write", "\u00e4", "2\n"), ("add", ".")], ["-v \u00e4 o", "-n \u00e4 e"])):
        for x in xs: t = plain(*prep); t("mv", *x.split())
    for x in ("-f a ff", "ff z", "a ff"): t = plain(lambda d: os.mkfifo(d + "/ff")); t("mv", *x.split(), state=False)
    split = [("checkout", "-q", "-b", "o"), ("write", "a", "1\n"), ("write", "d/x", "1\n"), ("commit", "-qam", "1"), ("checkout", "-q", "main"), ("write", "a", "2\n"), ("write", "d/x", "2\n"), ("commit", "-qam", "2"), ("merge", "-q", "o")]
    for x in ("a c", "-k a c", "-f b a", "b a", "d q", "-k a b in", "d/s q"): t = plain(*split); t("mv", *x.split())
    for x in ("x y", "-v x ../a2", "-v x ..", "-n ../a .", "-v s ../", "x ../b", ". ../q", "../d ../q", "s/y ''", "s ../in", "../in s", "y z"): t = plain(); t("mv", *[w.strip("'") for w in x.split()], cwd="d")
    # Several in one repository, so that the index with its trees and flags goes through many hands.
    t = plain(); t.both("write-tree")
    for x in ("a q1", "d/s d2", "d2 in", "-f b q1", "in e/in", "e z", "z/in/d2/y y", "l e2", "y e2"): t("mv", *x.split())
    t.both("commit", "-q", "-m", "moved"); t("status", "--porcelain")
if section("refused"):
    # What git breaks half-way through is refused here, and nothing has changed.
    for x, prep in (("d d/x e", []), ("d/x d e", []), ("a .git/x", []), ("a le/", [lambda d: os.symlink("e", d + "/le")]), ("d le/", [lambda d: os.symlink("e", d + "/le")])):
        t = plain(*prep); before = t.state(t.b); r = sh(B, ["mv", *x.split()], t.b); check(r.returncode == 128, x, r); check(t.state(t.b) == before, x, "changed something")
if section("case"):
    for x in ("a A", "-v d D", "a B", "a b", "-f a b", "d E", "d e"): t = plain(("config", "core.ignorecase", "true")); t("mv", *x.split())
if section("hooks"):
    def hook(d): p = d + "/.git/hooks/post-index-change"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write("#!/bin/sh\necho hook $* >>log\n"); os.chmod(p, 0o755)
    for x in ("a c", "d e", "a b", "d/x e/e q"): t = plain(hook); t("mv", *x.split())
if section("many"):
    for seed in range(4 if QUICK else 60):
        random.seed(seed); t = plain()
        for i in range(12): t.write(random.choice(["", "d/", "d/s/", "e/", "in/", "q/r/"]) + random.choice("mnop") + random.choice(["", ".c", "-x"]), f"{i}\n")
        t.both("add", "."); t.both("commit", "-q", "-m", "more")
        for i in range(10):
            files = sorted(x.decode() for x in walk(t.g)); names = random.sample(files, random.choice([1, 1, 1, 2]))
            to = random.choice(["new%d" % i, "d", "e", "d/s", "in", random.choice(files), "in/new%d" % i])
            if any(a != b and (b + "/").startswith(a + "/") for a in names for b in names): continue
            if random.random() < .2: t.write(random.choice([n for n in files if os.path.isfile(t.g + "/" + n) and not os.path.islink(t.g + "/" + n)]), "changed %d\n" % i)
            if any(not os.path.isdir(t.g + "/" + n) for n in names) or True: t("mv", *random.choice([[], ["-f"], ["-k"], ["-v"], ["-n"]]), *names, to, tag=f"seed {seed}: ")
if section("sparse"):
    def sparse(mode, *pat): return lambda d: sh("git", ["sparse-checkout", "set", mode, *pat], d)
    CONE = [sparse("--cone", "in")]; LOOSE = [sparse("--no-cone", "/*", "!/b", "!/e/")]
    for x in ["in/i e/i", "--sparse in/i e/i", "--sparse in/i e", "in/i d/", "--sparse in/i d/", "e/e in", "--sparse e/e in", "--sparse -v e/e in/z", "--sparse e in", "e in", "--sparse in e", "--sparse in q", "in q", "--sparse in/i q/z", "in/i q", "in/i in/k", "-k in/i e/e a in", "--sparse -n d in", "--sparse d in", "--sparse d/x in/i",
              "--sparse -f d/x in/i", "--sparse in/i d/x", "--sparse -f in/i d/x", "--sparse d/x d/z", "d/x d/z", "--sparse e/e nope", "a in", "in/i in/j .", "--sparse d/x e/e in", "a b"]: t = plain(*CONE); t("mv", *x.split())
    # A folder that is only in the index, to a place that is not there: git 2.43 decides by memory that it never set (valgrind: "uninitialised value"), so that the same command
    # on equal repositories fails as below or, about one time in ten, goes on. It is asked again until it fails, and then everything has to be the same.
    for x in ["--sparse d in/d2", "e d"]:
        for _ in range(30):
            t = plain(*CONE); g = sh("git", ["mv", *x.split()], t.g)
            if g.returncode == 128: break
        y = sh(B, ["mv", *x.split()], t.b); check((g.returncode, g.stdout, g.stderr) == (y.returncode, y.stdout, y.stderr) and g.returncode == 128, x, g, "ours:", y); t.same(x)
    for x in ["a b", "a c", "b c", "in e", "--sparse b e", "d q", "--sparse d q", "a e"]: t = plain(*LOOSE); t("mv", *x.split())
    # With patterns that are no cone git loses files or leaves them behind here; what counts is that index and files agree.
    for x in ["--sparse b c", "--sparse -f a b", "--sparse in e", "--sparse in/i e", "--sparse e/e in"]:
        t = plain(*LOOSE); r = sh(B, ["mv", *x.split()], t.b); check(r.returncode == 0 and not sh("git", ["diff-files"], t.b).stdout and not sh("git", ["ls-files", "-o"], t.b).stdout, x, r, sh("git", ["ls-files", "-t"], t.b))
    t = plain(*LOOSE); check(sh(B, ["mv", "--sparse", "a", "b"], t.b).returncode == 128, "overwrites an entry without a file")
    for x in ["b c", "--sparse b c", "a b", "--sparse a b"]: t = plain(*LOOSE, ("write", "b", "mine\n")); t("mv", *x.split())
    for x in ["--sparse in/i e", "--sparse in/i e/k", "--sparse in e", "--sparse in/i q"]:
        t = plain(*CONE, ("write", "in/i", "dirt\n")); t("mv", *x.split()); t = plain(*CONE, ("write", "in/i", "dirt\n"), ("add", "in/i")); t("mv", *x.split())
if section("submodules"):
    def subs(*prep):
        t = Thin(); make(t, "leaf"); make(t, "lib", "leaf"); t.write("a", "a\n"); t.write("e/e", "e\n"); t.write("d/x", "x\n"); t.commit("start"); t.both("submodule", "-q", "add", "../lib", "sub"); t.both("submodule", "-q", "add", "../lib", "d/sub2"); t.both("submodule", "-q", "update", "--init", "--recursive"); t.both("commit", "-q", "-m", "subs")
        for x in prep: t.do(x) if callable(x) else t.write(x[1], x[2]) if x[0] == "write" else t.both(*x, ok=False)
        return t
    url = ("config", "-f", ".gitmodules", "submodule.sub.url", "zz")
    for prep, xs in (([], ["sub s2", "-v sub e", "d dd", "d e", "-n sub e", "sub a", "-k sub a e", "a sub/x", "sub sub"]), ([url], ["sub s2", "a c", "-k sub s2", "d q"]), ([url, ("add", ".gitmodules")], ["sub s2"]), ([("write", "sub/f", "q\n"), rm(".gitmodules")], ["sub s2"]),
                     ([("rm", "-q", "--cached", ".gitmodules")], ["sub s2"]), ([("config", "-f", ".gitmodules", "submodule.sub.path", "other"), ("add", ".gitmodules")], ["sub s2"]), ([("submodule", "deinit", "-f", "sub")], ["sub s2", "sub e"]), ([rm("sub"), lambda d: sh("git", ["clone", "-q", "../lib", "sub"], d)], ["sub s2"]), ([("write", "sub/f", "dirt\n")], ["sub e"])):
        for x in xs:
            t = subs(*prep)
            if x == "a sub/x": before = t.state(t.b); r = sh(B, ["mv", *x.split()], t.b); check(r.returncode == 128 and t.state(t.b) == before, x, r); continue
            t("mv", *x.split()); t("submodule", "status", "--recursive", state=False)
    for prep, xs in (([], ["sub", "-r d", "d/sub2", "--cached sub", "-n sub", "-r .", "sub a", "-q sub", "-r --cached ."]), ([("write", "sub/f", "q\n")], ["sub", "-f sub", "--cached sub", "-n -f sub"]), ([("write", "sub/new", "q\n")], ["sub", "-f sub"]), ([("write", "sub/in/leaf/f", "q\n")], ["sub", "-f sub"]),
                     ([("write", "sub/ig", "q\n"), ("write", ".git/modules/sub/info/exclude", "ig\n")], ["sub"]), ([url], ["sub", "a", "--cached sub", "-f sub"]), ([rm(".gitmodules")], ["sub"]), ([("submodule", "deinit", "-f", "sub")], ["sub"]), ([rm("sub")], ["sub"]), ([lambda d: sh("git", ["-C", "sub", "commit", "-q", "--allow-empty", "-m", "n"], d)], ["sub", "-f sub"]),
                     ([lambda d: sh("git", ["-C", "sub", "commit", "-q", "--allow-empty", "-m", "n"], d), ("add", "sub")], ["sub", "--cached sub", "-f sub"]), ([rm("sub"), rm(".git/modules/sub"), lambda d: sh("git", ["clone", "-q", "../lib", "sub"], d)], ["sub"]), ([("config", "-f", ".gitmodules", "submodule.sub.path", "other"), ("add", ".gitmodules")], ["sub"])):
        for x in xs: t = subs(*prep); t("rm", *x.split())
if section("add"):
    def world(*prep):
        t = plain(*prep); t.write(".gitignore", "*.o\n"); t.write("crlf", "x\r\ny\r\n"); t.commit("three")
        for n, x in (("n", "n\n"), ("d/m", "m\n"), ("b", "q\n"), ("k.o", "o\n"), ("crlf", "x\r\ny\r\n")): t.write(n, x)
        t.do(lambda d: (os.unlink(d + "/e/e"), os.rmdir(d + "/e"))); return t
    for x in ["-v .", "-n .", "-vn d b", "-u -v", "-N n", "-N .", "-N b n", "--chmod=+x n b", "--chmod=-x b", "--chmod=+x l", "--chmod=x n", "--chmod=+x .", "--refresh b", "--refresh nope", "--refresh", "-v a", "--no-all .", "--ignore-removal -v .", "-n --ignore-missing k.o zz n", "-n k.o zz", "--ignore-missing n", "--renormalize a b crlf", "--renormalize .", "k.o n", "-n --chmod=+x n",
              "-A -v e", "-v e/e", "-N", "-v e", "e/*", "-Av d/m n b e", "-f -v k.o", "-A -u", "--no-all e/e", "-A --no-all .", "-v l", "", "--dry-run --verbose --force ."]: t = world(); t("add", *x.split())
    for x in ("--renormalize .", "--renormalize crlf", "crlf"): t = plain(("config", "core.autocrlf", "false"), ("write", "crlf", "x\r\ny\r\n"), ("write", "cr2", "x\r\ny\r\n"), ("add", "."), ("commit", "-q", "-m", "x"), ("write", ".gitattributes", "* text=auto\n")); t("add", *x.split())
    for inp in (b"n\nd\n", b"\"n\"\r\nb\r\n", b"nope\n", b"", b"d/\n"): t = world(); t("add", "--pathspec-from-file=-", inp=inp); t = plain(); t("rm", "-r", "--pathspec-from-file=-", inp=inp)
    t = world(); t("add", "--pathspec-from-file=-", "--pathspec-file-nul", inp=b"n\0b"); t("add", "--pathspec-from-file=-", "x"); t("rm", "--pathspec-from-file=-", "x"); t("rm", "--pathspec-file-nul", "x")
    for x in ("-n b", "-n b a", "-n -r .", "-nq a", "-n a d/x", "-n nope", "a b", "-f a b", "-r d"): t = world(); t("rm", *x.split())
if section("thin add"):
    new = [("write", "e/n", "q\n"), ("write", "top", "z\n"), ("write", "in/n", "1\n")]; there = [("write", "e/e", "changed\n")]; cone = lambda d: sh("git", ["sparse-checkout", "set", "--cone", "in"], d)
    for prep, xs in ((new, ["e/n", ".", "e", "--sparse e/n", "--sparse .", "-A", "--sparse -A", "e/n top", "*n", "-u", "-f e/n", "e/n in/n", ". e/n", "-n .", "-v .", "-N ."]), (there, ["e/e", "-u", "--sparse e/e", "-A", "--sparse -u", "-n --sparse e", "--chmod=+x e/e"]), ([], ["e/e", "--sparse e/e", "-A", "--sparse e", "e", "nope", "-u e/e", "--sparse -A"]), ([rm("in/i")], ["-A", "in/i", "-u e in"])):
        for x in xs: t = plain(cone, *prep); t("add", *x.split())
    for prep, xs in ((there, ["e/e", "--sparse e/e", "--sparse -f e/e", "-r -f e"]), ([], ["e/e", "-r e", "--sparse e/e", "-r --sparse e", "-r .", "-r --sparse .", "e/e a", "--cached e/e", "--sparse --cached e/e", "--ignore-unmatch e/e", "--ignore-unmatch nope", "-q e/e nope", "-n --sparse e/e"])):
        for x in xs: t = plain(cone, *prep); t("rm", *x.split())
finish()
