"""remote, fetch and pull: the same commands with git and with bgit. Run: python3 -I cli/remote_test.py [--quick] [--no-build] [--only SECTION]. Uses the twins of
worktree/test.py. Remotes are folders below work/remote."""
import os, re, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(H + "/worktree/test.py").read(); exec(compile(src[:src.index("# ---- sections")].replace("/work/worktree/t\"", "/work/remote/t\""), "twins", "exec"))
ENV.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always"})
class Far(Twin):
    def norm(self, d, x): return re.sub(rb"/[^ \n]*?/remote/t/\d+/[gb]\b", b"<BASE>", x).replace(b"fatal: the remote end hung up unexpectedly\n", b"")
    def state(self, d):
        s = super().state(d); g = d + "/.git/"
        for n in ("FETCH_HEAD", "SQUASH_MSG", "AUTO_MERGE"): s[n] = self.norm(d, open(g + n, "rb").read()) if os.path.exists(g + n) else None
        s["config"] = sorted(s["config"].split(b"\n")) if self.loose else s["config"]
        s["fsck"] = sh("git", ["fsck", "--connectivity-only", "--no-dangling"], d).stdout
        for p in self.subs:
            q = d + "/" + p
            if os.path.exists(q + "/.git"): s["sub " + p] = [self.norm(d, sh("git", a, q).stdout) for a in (("rev-parse", "HEAD"), ("for-each-ref",), ("status", "--porcelain"))]
        return s
    loose = False; subs = ()
def beside(t, name, bare=False):
    """A repository beside the twins, on both sides."""
    for d in (t.g, t.b): p = os.path.join(d, "..", name); os.makedirs(p); sh("git", ["init", "-q", "-b", "main"] + (["--bare"] if bare else []), p)
def there(t, name, *cmds):
    global clock
    for a in cmds:
        clock += 7
        for d in (t.g, t.b):
            p = os.path.join(d, "..", name)
            if a[0] == "write": os.makedirs(os.path.dirname(p + "/" + a[1]), exist_ok=True); open(p + "/" + a[1], "w").write(a[2]); continue
            if a[0] == "commit": sh("git", ["add", "-A"], p)
            r = sh("git", ["commit", "-q", "--allow-empty", "-m", a[1]] if a[0] == "commit" else a, p); assert r.returncode == 0, (a, r.stderr)
def world():
    t = Far(); beside(t, "up"); beside(t, "two")
    there(t, "up", ("write", "a", "1\n2\n3\n"), ("commit", "one"), ("tag", "light"), ("tag", "-am", "x", "v1"), ("branch", "side"), ("branch", "dir/deep"), ("write", "a", "1\n2\n3\n4\n"), ("commit", "two"))
    there(t, "two", ("write", "z", "z\n"), ("commit", "other"), ("branch", "topic")); return t
def more(t, n="more", b="main", f="a", repo="up"): there(t, repo, ("checkout", "-q", b), ("write", f, n + "\n"), ("commit", n), ("checkout", "-q", "main"))
E = dict(err=True); R = "remote"
if section("config"):
    t = world()
    for a in ([], ["-v"], ["add", "origin", "../up"], ["add", "origin", "../two"], ["add", "a..b", "x"], ["add", "", "x"], ["add", "one"], [], ["-v"], ["add", "-t", "main", "-t", "side", "-m", "main", "tr", "../up"], ["add", "--tags", "tg", "../up"], ["add", "--no-tags", "ntg", "../up"], ["add", "--mirror", "m1", "../up"], ["add", "--mirror=fetch", "m2", "../up"], ["add", "--mirror=push", "m3", "../up"], ["add", "--mirror=x", "m4", "../up"], ["add", "--mirror=push", "-t", "x", "m4", "../up"], ["add", "--mirror=fetch", "-m", "x", "m4", "../up"], ["add", "a/b", "../up"], ["-v"], ["show"], ["-v", "show"],
              ["get-url", "origin"], ["get-url", "nope"], ["get-url"], ["set-url", "origin", "new"], ["set-url", "--add", "origin", "second"], ["set-url", "--add", "origin", "third"], ["get-url", "origin"], ["get-url", "--all", "origin"], ["get-url", "--push", "--all", "origin"], ["-v"], ["set-url", "origin", "sec2", "seco.*"], ["set-url", "origin", "x", "nomatch"], ["set-url", "origin", "x", "(bad"], ["set-url", "--delete", "origin", "^third$"], ["set-url", "--delete", "origin", "."], ["set-url", "--push", "origin", "p1"], ["set-url", "--push", "--add", "origin", "p2"], ["get-url", "--push", "origin"], ["get-url", "--push", "--all", "origin"], ["-v"], ["set-url", "--push", "--delete", "origin", "p"], ["set-url", "--add", "--delete", "origin", "p"], ["set-url", "nope", "p"], ["set-url", "origin"], ["set-url", "origin", "one-for-many"], ["-v"],
              ["set-branches", "origin", "main"], ["set-branches", "--add", "origin", "side", "x"], ["set-branches", "nope", "x"], ["set-branches"], ["set-branches", "m2", "heads/x"], ["set-branches", "origin"], ["remove", "nope"], ["remove", "a/b"], ["rm", "m1"], ["rename", "nope", "x"], ["rename", "tr", "origin"], ["rename", "tr", "b..d"], ["rename", "tr", "tr2"], ["rename", "m2", "m22"], ["bogus"], ["rename", "x"], []): t(R, *a, err=a not in (["add", "one"], ["get-url"], ["set-url", "origin"], ["set-branches"], ["bogus"], ["rename", "x"]) and a[:2] != ["add", "--mirror=x"])
    t.both("config", "url.../up.insteadOf", "short:"); t.both("config", "url.push/.pushInsteadOf", "pp:"); t(R, "add", "s", "short:x"); t(R, "add", "p", "pp:y"); t(R, "-v"); t(R, "get-url", "--push", "p"); t(R, "get-url", "p"); t(R, "set-url", "s", "short:z", "up"); t.both("config", "remote.q.pushurl", "only"); t(R, "-v"); t.both("config", "remote.pf.url", "u"); t.both("config", "remote.pf.partialclonefilter", "blob:none"); t(R, "-v"); t(R, "add", "sub", "../up", cwd=".git"); t.do(lambda d: os.makedirs(d + "/d")); t(R, "-v", cwd="d")
if section("rename"):
    t = world(); t(R, "add", "-f", "origin", "../up", **E); t(R, "add", "-f", "-m", "main", "b", "../two", **E); t(R, "set-head", "origin", "main", **E); t(R, "set-head", "origin", "nope", **E); t(R, "set-head", "origin", "-a", **E); t(R, "set-head", "two"); t(R, "set-head", "-d", "origin", **E); t(R, "set-head", "-d", "origin", **E); t(R, "set-head", "origin", "--auto", **E)
    t.both("checkout", "-q", "-b", "w", "origin/side"); t.both("branch", "--track", "w2", "b/topic"); t.both("config", "branch.w2.pushRemote", "origin"); t.both("config", "remote.pushDefault", "origin"); more(t); t.both("fetch", "-q", "origin")
    t(R, "rename", "origin", "far", **E); t(R, "-v"); t(R, "rename", "far", "far/low", **E); t(R, "rename", "far/low", "far", **E); t.both("pack-refs", "--all"); t(R, "rename", "far", "origin", **E); t(R, "rename", "b", "b2", **E)
    t.both("config", "--add", "remote.origin.fetch", "refs/notes/*:refs/notes/*"); t(R, "rename", "origin", "o", **E); t.both("config", "--add", "remote.o.fetch", "refs/heads/side:refs/heads/mine"); t.both("fetch", "-q", "o"); t(R, "add", "same", "../up"); t.both("config", "remote.same.fetch", "+refs/heads/*:refs/remotes/o/*")
    t(R, "remove", "o", **E); t(R, "remove", "same", **E); t.both("config", "remote.pushDefault", "b2"); t(R, "remove", "b2", **E); t(R, "-v")
    t.write("g", "[remote]\n\tpushDefault = z\n[remote \"glob\"]\n\turl = ../up\n"); t.both("config", "include.path", "../g"); t(R, "add", "z", "../up"); t(R, "add", "glob", "../up"); t(R, "remove", "glob", **E)
if section("show"):
    t = world(); t.both(R, "add", "-f", "origin", "../up"); t.both(R, "add", "-f", "b", "../two"); t(R, "show", "origin", **E); t(R, "show", "-n", "origin", **E); t(R, "show", "origin", "b", **E); t(R, "show", "../up", **E); t(R, "show", "nope")
    t.both("checkout", "-q", "main") if False else t.both("checkout", "-q", "-b", "main", "origin/main"); t.both("checkout", "-q", "-b", "longer-name", "origin/side"); t(R, "show", "origin", **E)
    for v in ("true", "interactive", "merges", "false", "odd"): t.both("config", "branch.main.rebase", v); t(R, "show", "origin", **E); t(R, "show", "-n", "origin", **E)
    t.both("config", "--add", "branch.longer-name.merge", "refs/heads/main"); t(R, "show", "origin", **E); t.both("config", "branch.main.rebase", "true"); t(R, "show", "origin", **E); t.both("config", "branch.longer-name.rebase", "true"); t(R, "show", "origin", **E)
    t.commit("mine", q="q\n"); more(t); there(t, "up", ("branch", "fresh"), ("branch", "-D", "dir/deep"), ("branch", "longer-name")); t(R, "show", "origin", **E); t.both("fetch", "-q", "origin"); t(R, "show", "origin", **E)
    for v in ("refs/heads/*:refs/heads/*", "+refs/heads/main:refs/heads/elsewhere", ":refs/heads/side", "+:", "HEAD"): t.both("config", "--replace-all", "remote.origin.push", v); t(R, "show", "origin", **E); t(R, "show", "-n", "origin", **E)
    t.both("config", "--add", "remote.origin.fetch", "^refs/heads/side"); t(R, "show", "origin", **E); t(R, "show", "-n", "origin", **E); t.both(R, "add", "--mirror=push", "mir", "../two"); t(R, "show", "mir", **E); t(R, "show", "-n", "mir", **E); there(t, "two", ("checkout", "-q", "--detach")); t(R, "show", "b", **E); t(R, "set-head", "-a", "b", **E); beside(t, "none"); t(R, "add", "none", "../none"); t(R, "show", "none", **E); t(R, "set-head", "-a", "none", **E); t(R, "set-head", "-a", "nope")
    t(R, "prune", "-n", "origin", **E); t.both("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/dir/deep"); t(R, "prune", "--dry-run", "origin", **E); t(R, "prune", "origin", "b", **E); t(R, "prune", "origin", **E); t(R, "prune")
if section("fetch"):
    t = world(); t.both(R, "add", "origin", "../up"); F = "fetch"
    t(F, **E); t(F, **E); t(F, "-v", **E); more(t, "x1"); there(t, "up", ("tag", "-am", "y", "v2"), ("branch", "new/one")); t(F, "--dry-run"); t(F, **E); more(t, "x2", "side", "s"); t(F, "origin", "main", **E); t(F, "origin", "side", "main", **E); t(F, "origin", "v1", **E); t(F, "origin", "tag", "v2", **E); t(F, "../up", **E); t(F, "../up", "side:got", **E); t(F, "../two", "main:refs/remotes/z/main", "topic", **E); t(F, "nope", state=False); t(F, "origin", "nobranch", state=False)
    # Forced, refused, tags that move.
    there(t, "up", ("checkout", "-q", "side"), ("reset", "-q", "--hard", "HEAD~1"), ("write", "s", "else\n"), ("commit", "else"), ("checkout", "-q", "main"), ("tag", "-f", "light")); t(F, "-v", **E); t(F, "origin", "side:got", **E); t(F, "origin", "+side:got", **E); t(F, "--tags", **E); t(F, "-f", "--tags", **E); t(F, "--atomic", "origin", "main:x1", "main:x2", **E)
    there(t, "up", ("branch", "-D", "dir/deep"), ("branch", "dir")); t(F, "-p", **E); there(t, "up", ("branch", "-D", "new/one")); t(F, "--prune", "--dry-run", **E); t(F, "-p", "-q", **E); there(t, "up", ("tag", "-d", "v2")); t(F, "-p", "-P", **E); there(t, "up", ("tag", "-d", "light")); t.both("config", "fetch.pruneTags", "true"); t(F, **E); t(F, "-p", **E); t.both("config", "--unset", "fetch.pruneTags")
    more(t, "x3"); t(F, "--append", "origin", "side", **E); t(F, "-a", **E); t(F, "--no-write-fetch-head", "origin", "side", **E); t(F, "--porcelain", **E); more(t, "x4"); there(t, "up", ("branch", "p1")); t(F, "--porcelain", "-v", **E); there(t, "up", ("branch", "p2"), ("branch", "a-very-long-name-for-a-branch-that-is-wider-than-the-window")); t(F, **E); t.both("config", "fetch.output", "compact"); there(t, "up", ("branch", "p3"), ("tag", "tt")); t(F, **E); t(F, "origin", "main:main2", **E); t(F, "../up", "main:main3/x", **E); t.both("config", "--unset", "fetch.output")
    t.both("checkout", "-q", "-b", "main", "origin/main"); more(t, "x5"); t(F, "origin", "main:main", **E); t(F, "-u", "origin", "main:main"); t(F, **E); t(F, "../up", "main", **E); t(F, ".", "main:copy", **E); t(F, "--set-upstream", "origin", "side", **E); t(F, "--set-upstream", "origin", **E); t(F, "--set-upstream", "origin", "main", "side", **E); t.do(lambda d: os.makedirs(d + "/deep")); more(t, "x6"); t(F, "../up", "main", cwd="deep", **E); t(F, cwd="deep", **E)
if section("many"):
    t = world(); F = "fetch"; t(F, "--all", **E); t.both(R, "add", "origin", "../up"); t(F, "--all", **E); t.both(R, "add", "b", "../two"); t(F, "--all", **E); more(t); more(t, "q", "topic", "z", "two"); t(F, "--multiple", "b", "origin", **E); t(F, "--multiple", "b", "nope", **E); t(F, "--multiple", **E); t(F, "--all", "x", **E); t(F, "--all", "x", "y", **E); t.both("config", "remotes.grp", "origin b"); more(t, "g"); t(F, "grp", **E); t(F, "grp", "x", **E); t(F, "--multiple", "grp", "b", **E); t.both("config", "remotes.solo", "b"); t(F, "solo", state=False)
    there(t, "up", ("branch", "-D", "side")); t(F, "--all", "--prune", "-v", **E); there(t, "up", ("branch", "again")); t(F, "--all", "-q", **E); t(R, "update", **E); t(R, "update", "b", **E); t(R, "-v", "update", "-p", "grp", **E); t.both("config", "remotes.default", "b"); more(t, "h", "topic", "z", "two"); more(t, "i"); t(R, "update", **E); t(R, "update", "default", **E); t.both("config", "remote.b.skipDefaultUpdate", "true"); t(F, "--all", **E); t.both(R, "add", "bad", "../nothere"); t(F, "--multiple", "origin", "bad", "b"); t(F, "--append", "--all"); there(t, "up", ("branch", "k")); t(F, "--multiple", "--no-write-fetch-head", "origin", "b", **E); t(F, "--multiple", "--dry-run", "origin", "b", **E)
if section("pull"):
    def fresh(diverge=False):
        t = world(); t.both("fetch", "-q", "../up", "main"); t.both(R, "add", "-f", "origin", "../up"); t.both("checkout", "-q", "-b", "main", "origin/main")
        if diverge: t.commit("mine", mine="m\n"); more(t, "theirs", f="theirs")
        return t
    P = "pull"
    t = world(); t(P, **E); t(P, "../up", "main", **E); t(P, "../up", "main", **E); t.both(R, "add", "origin", "../up"); t(P, **E); t(P, "origin", **E); t(P, "--rebase", **E); more(t, "p1"); t(P, "origin", "main", **E); t(P, "origin", "refs/none/*:refs/x/*", **E); t.both("branch", "-u", "origin/main") if False else t.both("config", "branch.main.remote", "origin"); t(P, **E); t.both("config", "branch.main.merge", "refs/heads/gone"); t(P, **E); t.both("config", "branch.main.merge", "refs/heads/main"); more(t, "p2"); t(P, **E); t(P, **E); more(t, "p3"); t(P, "-q", **E); t(P, "../two", **E); more(t, "p4"); t(P, "--dry-run", **E); t(P, "--ff-only", **E); more(t, "p5"); t(P, "--rebase", **E); t.both("checkout", "-q", "--detach"); t(P, **E); t(P, "-r", **E)
    for a in ([], ["--no-rebase"], ["--rebase"], ["--ff-only"], ["--no-ff"], ["--ff"], ["--rebase=true", "origin", "main"], ["--rebase=false", "origin", "main"], ["--no-rebase", "../up", "main"], ["--no-rebase", "--squash"], ["--no-rebase", "--no-commit"], ["-q", "--no-rebase"], ["-q", "--rebase"], ["--no-rebase", "-n"], ["--no-rebase", "origin", "v1"], ["--rebase", "origin", "side", "main"], ["--rebase=bad"], ["--no-rebase", "--signoff"], ["--no-rebase", "origin", "main:refs/heads/x"]): t = fresh(True); t(P, *a, **E)
    for cfg, a in ((("pull.rebase", "true"), []), (("pull.rebase", "false"), []), (("pull.rebase", "bad"), []), (("pull.ff", "only"), []), (("pull.ff", "only"), ["--rebase"]), (("pull.ff", "false"), []), (("pull.ff", "true"), []), (("pull.ff", "bad"), []), (("branch.main.rebase", "true"), []), (("branch.main.rebase", "true"), ["--no-rebase"]), (("advice.diverging", "false"), ["--ff-only"])): t = fresh(True); t.both("config", *cfg); t(P, *a, **E)
    # Not clean, in conflict, unfinished.
    t = fresh(True); t.write("a", "changed\n"); t(P, "--rebase", **E); t.both("add", "a"); t(P, "--rebase", **E); t.write("a", "again\n"); t(P, "--rebase", **E)
    t = fresh(True); t.write("theirs", "in the way\n"); t(P, "--no-rebase", **E); t(P, "--rebase", **E)
    t = fresh(); t.commit("a", a="mine\n"); more(t, "clash"); t(P, "--no-rebase", **E); t(P, "--no-rebase", **E); t.both("merge", "--abort"); t(P, "--rebase", **E); t(P, **E); t.both("rebase", "--abort")
    for a in (["--rebase", "--autostash"], ["--no-rebase", "--autostash"], ["--rebase=merges"], ["--no-rebase", "--log"], ["--no-rebase", "origin", "side", "main"], ["--rebase", "--autostash", "--ff"]):
        t = fresh(True); (t.write("mine", "local\n") if "--autostash" in a else None); t(P, *a, **E)
    t = fresh(True); t.write("mine", "local\n"); t.both("config", "rebase.autostash", "true"); t(P, "--rebase", **E); more(t, "as"); t(P, "--rebase", **E)
    t = fresh(True); there(t, "up", ("checkout", "-q", "side"), ("write", "o1", "1\n"), ("commit", "o1"), ("checkout", "-q", "main")); t(P, "--no-rebase", "origin", "side", "main", **E); t(P, "--no-rebase", "--ff-only", "origin", "side", "main", **E)
    # The other side rewrites what was built upon.
    t = fresh(); more(t, "w1"); t.both("pull", "-q"); t.commit("mine", mine="m\n"); there(t, "up", ("reset", "-q", "--hard", "HEAD~1"), ("write", "a", "w2\n"), ("commit", "w2")); t(P, "--rebase", **E)
    t = fresh(); t.do(lambda d: os.makedirs(d + "/deep")); more(t, "d1"); t(P, cwd="deep", **E); more(t, "d2"); t(P, "origin", "main:main", **E); t.both("checkout", "-q", "-b", "loc"); t.both("branch", "-u", "main"); t.both("checkout", "-q", "main"); more(t, "d3"); t(P); t.both("checkout", "-q", "loc"); t(P, **E)
if section("subs"):
    def subs():
        t = world(); t.subs = ("lib", "lib/in"); there(t, "up", ("submodule", "add", "-q", "../two", "lib"), ("commit", "with lib")); 
        for d in (t.g, t.b): shutil.rmtree(d); r = sh("git", ["clone", "-q", "--recurse-submodules", "./up", "r"], os.path.dirname(d)); assert r.returncode == 0, r.stderr
        return t
    F = "fetch"; t = subs(); t(F, **E); more(t, "l1", "main", "z", "two"); t(F, **E); t(F, "--recurse-submodules", **E); more(t, "l2", "main", "z", "two"); there(t, "up/lib", ("pull", "-q")); there(t, "up", ("commit", "lib moves")); t(F, "--no-recurse-submodules", **E); t(F, **E); more(t, "l3", "main", "z", "two"); there(t, "up/lib", ("pull", "-q")); there(t, "up", ("commit", "lib moves again")); t(F, **E); t(F, "-q", "--recurse-submodules", **E)
    for v in ("fetch.recurseSubmodules", "submodule.recurse", "submodule.lib.fetchRecurseSubmodules"):
        for w in ("true", "false", "on-demand"):
            if v == "submodule.recurse" and w == "on-demand": continue
            more(t, v + w, "main", "z", "two"); t.both("config", v, w); t(F, **E); t.both("config", "--unset", v)
    # A commit that no branch has, a new submodule, one that is gone.
    there(t, "two", ("checkout", "-q", "-b", "tmp"), ("write", "z", "only here\n"), ("commit", "hidden")); there(t, "up/lib", ("fetch", "-q", "origin", "tmp"), ("checkout", "-q", "FETCH_HEAD")); there(t, "up", ("commit", "to hidden")); there(t, "two", ("update-ref", "refs/hidden/x", "tmp"), ("checkout", "-q", "main"), ("branch", "-D", "tmp"), ("config", "uploadpack.allowAnySHA1InWant", "true")); t(F, **E); t(F, "--dry-run", state=False)
    beside(t, "three"); there(t, "three", ("write", "t", "t\n"), ("commit", "t")); there(t, "up", ("submodule", "add", "-q", "../three", "new"), ("commit", "new sub")); t(F, **E); t.both("submodule", "deinit", "-q", "-f", "lib"); more(t, "l9", "main", "z", "two"); t(F, "--recurse-submodules", **E)
    t = subs(); more(t, "m1", "main", "z", "two"); there(t, "up/lib", ("pull", "-q")); there(t, "up", ("commit", "moves")); t("pull", "--recurse-submodules", **E); more(t, "m2", "main", "z", "two"); there(t, "up/lib", ("pull", "-q")); there(t, "up", ("commit", "moves 2")); t.commit("own", own="1\n"); t("pull", "--rebase", "--recurse-submodules", **E); t("pull", **E)
if section("push"):
    P = "push"; t = world(); beside(t, "bare", True); t.commit("one", a="1\n"); t.both(R, "add", "origin", "../bare")
    for d in (t.g, t.b): sh("git", ["config", "receive.denyCurrentBranch", "ignore"], d + "/../up")
    far = lambda n: check(*(lambda x, y: (x == y, "far", n, x, y))(*[sh("git", ["for-each-ref"], d + "/../" + n).stdout for d in (t.g, t.b)]))
    t(P, "origin", "main", **E); far("bare")
    hook = "#!/bin/sh\necho args $1 $2; cat; echo err >&2; exit %d\n"
    t.write(".git/hooks/pre-push", hook % 0, 0o755); t.commit("two", a="2\n"); t(P, "origin", "main", **E); far("bare"); t(P, "origin", "main", **E); t(P, "-n", "origin", "HEAD:refs/heads/x", ":refs/heads/main", **E); t(P, "../bare", "main:y", **E); t.write(".git/hooks/pre-push", hook % 1, 0o755); t.commit("three", a="3\n"); t(P, "origin", "main", **E); far("bare"); t(P, "--no-verify", "origin", "main", "main:z", **E); far("bare"); t(P, "origin", ":z", **E); t(P, "-q", "origin", ":z", **E); t.write(".git/hooks/pre-push", "#!/bin/sh\nexit 0\n", 0o644); t(P, "origin", "main:w", **E)
    for v in ("protocol.allow", "protocol.file.allow"):
        for w in ("never", "user", "always", "odd"): ENV["GIT_CONFIG_KEY_0"] = v; ENV["GIT_CONFIG_VALUE_0"] = w; t.commit("p" + v + w); t(P, "origin", "main", **E); t("fetch", "origin", **E); t("ls-remote", "origin", **E)
    ENV["GIT_CONFIG_KEY_0"] = "protocol.file.allow"; ENV["GIT_CONFIG_VALUE_0"] = "always"; ENV["GIT_ALLOW_PROTOCOL"] = "ssh:https"; t(P, "origin", "main:v", **E); ENV["GIT_ALLOW_PROTOCOL"] = "file"; t(P, "origin", "main:v", **E); del ENV["GIT_ALLOW_PROTOCOL"]
if section("pushsubs"):
    P = "push"
    def nest():
        t = Far(); t.subs = ("lib", "lib/in"); beside(t, "top.git", True); beside(t, "lib.git", True); beside(t, "in.git", True)
        for d in (t.g, t.b):
            b = os.path.dirname(d); run = lambda *a, cwd=b: check(sh("git", a, cwd).returncode == 0, "setup", a, sh("git", ["status"], cwd).stderr)
            for n, s in (("in", None), ("lib", "in"), ("top", "lib")):
                w = b + "/w" + n; run("clone", "-q", "./" + n + ".git", "w" + n); open(w + "/f", "w").write(n); run("add", ".", cwd=w)
                if s: run("submodule", "add", "-q", "../" + s + ".git", s, cwd=w)
                run("commit", "-q", "-m", n, cwd=w); run("push", "-q", "origin", "main", cwd=w)
            shutil.rmtree(d); run("clone", "-q", "--recurse-submodules", "./top.git", "r")
            for p in ("lib/in", "lib"): sh("git", ["checkout", "-q", "main"], d + "/" + p)
        return t
    def step(t, *paths):
        global clock
        clock += 7
        for p in paths:
            for d in (t.g, t.b): q = os.path.join(d, p); open(q + "/f", "a").write("more\n"); sh("git", ["commit", "-q", "-am", "more " + p], q)
    far = lambda t: [check(*(lambda x, y: (x == y, "far", n, x, y))(*[sh("git", ["for-each-ref"], os.path.dirname(d) + "/" + n).stdout for d in (t.g, t.b)])) for n in ("top.git", "lib.git", "in.git")]
    t = nest(); step(t, "."); t(P, "--recurse-submodules=check", **E); step(t, "lib", "."); t(P, "--recurse-submodules=check", **E); t(P, "-n", "--recurse-submodules=check", **E); t(P, "-n", "--recurse-submodules=on-demand", **E); far(t); t(P, "--recurse-submodules=on-demand", **E); far(t); step(t, "lib/in", "lib", "."); t(P, "--recurse-submodules=on-demand", "origin", "main", **E); far(t); step(t, "lib/in", "lib", "."); t(P, "--recurse-submodules=only", **E); far(t); t(P, "--recurse-submodules=bad", **E); t(P, "--recurse-submodules=yes", **E); t(P, **E); far(t)
    for v, w in (("push.recurseSubmodules", "check"), ("push.recurseSubmodules", "on-demand"), ("push.recurseSubmodules", "only"), ("submodule.recurse", "true"), ("push.recurseSubmodules", "no"), ("push.recurseSubmodules", "odd")): step(t, "lib", "."); t.both("config", v, w); t(P, **E); t(P, "--no-recurse-submodules", **E); far(t); t.both("config", "--unset", v)
    t = nest(); step(t, "lib", "."); O = "--recurse-submodules=on-demand"; t(P, O, "origin", "main:other", **E); far(t); step(t, "lib", "."); t(P, O, "../top.git", "main", **E); far(t); step(t, "lib", "."); t(P, O, "origin", "HEAD", **E); far(t); step(t, "lib", "."); t(P, O, "origin", "nobranch", **E); t.both("branch", "own"); t(P, O, "origin", "own", **E); t.both(R, "add", "second", "../top.git"); t(P, O, "second", "main", **E); far(t)
finish()
