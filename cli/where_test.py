"""Where the repository is (GIT_DIR, GIT_WORK_TREE, core.worktree, GIT_CEILING_DIRECTORIES) and rev-parse: the same commands with git and with bgit.
Run: python3 -I cli/where_test.py [--quick] [--no-build] [--only SECTION]. Uses the twins of worktree/test.py."""
import os, re, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(H + "/worktree/test.py").read(); exec(compile(src[:src.index("# ---- sections")].replace("/work/worktree/t\"", "/work/where/t\""), "twins", "exec"))
# The user's ceiling is what is tested, so it has to reach git as it is.
def sh(prog, a, cwd, inp=None, timeout=60):
    e = {**ENV, "GIT_AUTHOR_DATE": f"{clock} +0000", "GIT_COMMITTER_DATE": f"{clock} +0000"}; e.setdefault("GIT_CEILING_DIRECTORIES", H + "/work")
    return subprocess.run([prog, *a], cwd=cwd, input=inp, capture_output=True, env=e, timeout=timeout)
class Where(Twin):
    def run(self, env, *a, cwd=".", state=True, bases=("r",)):
        """The words BASE in the environment and the arguments are the folder around the repositories of each side."""
        global clock
        clock += 7; out = []
        for d, p in ((self.g, "git"), (self.b, B)):
            base = os.path.dirname(d); f = lambda x: x.replace("BASE", base); old = {k: ENV.get(k) for k in env}
            ENV.update({k: f(v) for k, v in env.items()}); r = sh(p, [f(x) for x in a], os.path.join(base, cwd))
            for k, v in old.items(): ENV.pop(k) if v is None else ENV.__setitem__(k, v)
            out.append((r.returncode, self.norm(d, r.stdout), r.stderr))
        x, y = out; name = f"{env} {' '.join(a)} in {cwd}"
        good = check(x[0] == y[0], name, "exit", x, "ours:", y) & check(x[1] == y[1], name, "output", x, "ours:", y)
        if state: good &= self.same(name)
        return good
ALL = ["--git-dir", "--absolute-git-dir", "--git-common-dir", "--show-toplevel", "--show-prefix", "--show-cdup", "--is-inside-work-tree", "--is-inside-git-dir", "--is-bare-repository"]
def world():
    t = Where(); t.commit("one", a="a\n", d__x="x\n", d__s__y="y\n"); t.do(lambda d: os.makedirs(os.path.dirname(d) + "/w/in")); return t
if section("ceiling"):
    t = world(); t.do(lambda d: os.symlink("r", os.path.dirname(d) + "/link"))
    for c in ("BASE", "BASE/", "BASE/r", "BASE/r/d", "BASE/r/d/", "BASE/r/d/s", "r/d", ":BASE/r", "BASE/link", ":BASE/link", "BASE/link/d", "/nowhere:BASE/r", "BASE/r/dd", "/", "BASE/r/.git", ""):
        for cwd in ("r", "r/d", "r/d/s", "r/.git/refs"): t.run({"GIT_CEILING_DIRECTORIES": c}, "rev-parse", "--git-dir", cwd=cwd, state=False)
    t.run({"GIT_CEILING_DIRECTORIES": "BASE/r"}, "status", "--porcelain", cwd="r/d", state=False); t.run({"GIT_CEILING_DIRECTORIES": "BASE/r"}, "config", "core.bare", cwd="r/d", state=False); t.run({"GIT_CEILING_DIRECTORIES": "BASE/r", "GIT_DIR": "../.git"}, "ls-files", cwd="r/d", state=False)
    t.run({"GIT_DISCOVERY_ACROSS_FILESYSTEM": "1"}, "rev-parse", "--git-dir", cwd="r/d", state=False)
if section("where"):
    t = world(); t.do(lambda d: sh("git", ["worktree", "add", "-q", "../lt", "-b", "lt"], d)); t.do(lambda d: sh("git", ["clone", "-q", "--bare", "r", "bare"], os.path.dirname(d))); t.do(lambda d: sh("git", ["worktree", "add", "-q", "../lb"], os.path.dirname(d) + "/bare"))
    ENVS = [{}, {"GIT_DIR": "BASE/r/.git"}, {"GIT_DIR": "BASE/r/.git", "GIT_WORK_TREE": "BASE/r"}, {"GIT_DIR": "BASE/r/.git", "GIT_WORK_TREE": "BASE/w"}, {"GIT_WORK_TREE": "BASE/r"}, {"GIT_WORK_TREE": "BASE/r/d"}, {"GIT_DIR": "BASE/lt/.git"}, {"GIT_DIR": "BASE/bare"}, {"GIT_DIR": "BASE/bare", "GIT_WORK_TREE": "BASE/w"}, {"GIT_DIR": "BASE/nope"}, {"GIT_DIR": "BASE/r"}, {"GIT_DIR": ""}, {"GIT_WORK_TREE": ""}]
    def every(cwds, envs=ENVS):
        for cwd in cwds:
            for e in envs:
                for x in ALL: t.run(e, "rev-parse", x, cwd=cwd, state=False)
    every(("r", "r/d/s", "w", "w/in", "r/.git", "r/.git/refs", "lt", "lt/d", "bare", "bare/refs", "lb/d"))
    for cwd, g, w in (("r/d", "../.git", None), ("r/d", "../.git", ".."), ("r/d", "../.git", "."), ("r", ".git", "."), ("w", "../r/.git", "../r"), ("w/in", "../../r/.git", ".."), ("r", ".git", None), ("r", ".git", "d")):
        e = {"GIT_DIR": g}; e.update({"GIT_WORK_TREE": w} if w else {}); every((cwd,), [e])
        o = [f"--git-dir={g}"] + ([f"--work-tree={w}"] if w else []); t.run({}, *o, "rev-parse", *ALL[:3], cwd=cwd, state=False); t.run({}, *[y for x in o for y in x.split("=")], "ls-files", cwd=cwd, state=False); t.run({}, *o, "status", "--porcelain", cwd=cwd, state=False); t.run(e, "status", "-s", cwd=cwd, state=False); t.run(e, "diff", "--stat", cwd=cwd, state=False); t.run(e, "log", "--oneline", cwd=cwd, state=False); t.run(e, "config", "--local", "-l", cwd=cwd, state=False)
    for o in (["--bare"], ["--bare", "--git-dir=BASE/r/.git"], ["-C", "BASE/r", "--git-dir=.git"], ["--git-dir=.git", "-C", "BASE/r"], ["--no-pager"], ["-P"]):
        for cwd in ("bare", "r/.git", "w", "r"): t.run({}, *o, "rev-parse", *ALL[:3], "--is-bare-repository", "--is-inside-work-tree", cwd=cwd, state=False)
    for v in ("BASE/w", "../../w", "BASE/r", "..", "../d"):
        t.do(lambda d: sh("git", ["--git-dir=" + d + "/.git", "config", "core.worktree", v.replace("BASE", os.path.dirname(d))], T)); every(("r", "r/d", "w", "r/.git"), [{}, {"GIT_DIR": "BASE/r/.git"}])
        for cwd in ("r", "r/d", "w"): t.run({}, "status", "--porcelain", cwd=cwd, state=False); t.run({"GIT_DIR": "BASE/r/.git"}, "status", "-s", cwd=cwd, state=False)
    t.do(lambda d: sh("git", ["--git-dir=" + d + "/.git", "config", "--unset", "core.worktree"], T)); t.both("config", "core.bare", "true"); every(("r", "r/d", "r/.git", "lt"), ENVS[:5])
if section("work"):
    # Commands that write, from another folder.
    O = ["--git-dir=../r/.git", "--work-tree=../r"]; t = world(); t.write("a", "changed\n"); t.write("new", "n\n")
    for a in (["add", "a"], ["add", "."], ["commit", "-q", "-m", "x"], ["rm", "-q", "d/x"], ["mv", "a", "b"], ["commit", "-q", "-m", "y"], ["checkout", "-q", "HEAD~1"], ["reset", "-q", "--hard", "main"], ["branch", "z"], ["tag", "v"], ["stash", "list"], ["restore", "b"], ["update-ref", "refs/x", "HEAD"], ["gc", "-q"], ["clean", "-n"], ["show", "--stat"], ["merge", "-q", "z"], ["cherry-pick", "--allow-empty", "z"]): t.run({}, *O, *a, cwd="w")
    t = world(); t.write("a", "changed\n"); e = {"GIT_DIR": "BASE/r/.git", "GIT_WORK_TREE": "BASE/r"}
    for a in (["add", "../a"], ["add", "s"], ["commit", "-q", "-m", "x"], ["mv", "x", "s"], ["rm", "-q", "s/y"], ["commit", "-q", "-am", "y"], ["reset", "-q", "HEAD~1"], ["checkout", "--", "."], ["ls-files", "-d"]): t.run(e, *a, cwd="r/d")
    t = world(); t.do(lambda d: open(os.path.dirname(d) + "/w/f", "w").write("f\n"))
    for a in (["add", "."], ["status", "-s"], ["add", "f"], ["add", "-A", "."], ["commit", "-q", "-m", "x"]): t.run({"GIT_DIR": "BASE/r/.git"}, *a, cwd="w")
    # A dotfiles repository, as people have them.
    t = world(); O = ["--git-dir=../bare", "--work-tree=."]; t.do(lambda d: sh("git", ["init", "-q", "--bare", "bare"], os.path.dirname(d))); t.do(lambda d: open(os.path.dirname(d) + "/w/rc", "w").write("x\n"))
    for a in (["add", "rc"], ["commit", "-q", "-m", "x"], ["status", "-s"], ["log", "--format=%s"], ["ls-files"]): t.run({}, *O, *a, cwd="w", state=False)
    def hook(d): p = d + "/.git/hooks/pre-commit"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write("#!/bin/sh\necho hook; git rev-parse --show-toplevel; git ls-files\n"); os.chmod(p, 0o755)
    t = world(); t.do(hook); t.write("a", "2\n"); t.run({"GIT_DIR": "BASE/r/.git", "GIT_WORK_TREE": "BASE/r"}, "commit", "-a", "-m", "h", cwd="w")
    for a in (["fetch", "-q", "."], ["ls-remote", "."], ["push", "-q", "BASE/r", "HEAD:refs/heads/pushed"]): t.run({"GIT_DIR": "BASE/r/.git"}, *a, cwd="r")
if section("rev-parse"):
    t = standard(); t.do(lambda d: sh("git", ["clone", "-q", d, "up"], os.path.dirname(d))); t.both("remote", "add", "origin", "../up"); t.both("fetch", "-q"); t.both("branch", "-q", "-u", "origin/main"); t.both("branch", "dir/deep"); t.both("checkout", "-q", "side"); t.both("checkout", "-q", "main")
    for x in ["", "HEAD v1 HEAD^ ^side", "--symbolic HEAD v1 HEAD^ ^side a", "--symbolic-full-name HEAD v1 HEAD^ ^side", "--abbrev-ref HEAD v1 HEAD^", "--foo HEAD", "--revs-only --foo -n5 --max-count=3 HEAD a", "--no-revs --foo -n5 HEAD a", "--flags --foo HEAD a", "--no-flags --foo HEAD a", "--default side", "--default side v1", "--not HEAD ^side", "--sq HEAD v1", "--sq-quote a'b c d!e", "--sq-quote", "--all", "--branches", "--tags --symbolic", "--symbolic --branches", "--symbolic --all", "--symbolic-full-name --remotes", "--abbrev-ref --branches",
              "--branches=s*", "--branches=dir", "--glob=refs/heads/m*", "--glob=heads", "--exclude=refs/heads/side --all", "--exclude=side --branches", "--exclude=side --branches --branches", "HEAD..side", "side..", "..side", "HEAD...side", "--symbolic HEAD..side", "--symbolic-full-name HEAD..side", "--verify HEAD..side", "--verify --short=5 HEAD", "--verify --short=2 HEAD", "--short HEAD side", "--short v1", "--verify --foo", "--is-shallow-repository --show-object-format", "--show-object-format=storage", "--show-object-format=x", "--show-superproject-working-tree", "--git-path HEAD --git-path objects/x --git-path hooks/y --git-path logs/HEAD",
              "--path-format=absolute --git-dir --git-path a --git-common-dir --show-toplevel", "--path-format=relative --git-dir --git-common-dir --show-toplevel", "--path-format=x", "--resolve-git-dir .git", "--resolve-git-dir nope", "--resolve-git-dir", "--prefix d/ x", "-- HEAD", "HEAD -- a", "HEAD a", "a HEAD", "--local-env-vars", "--verify", "--verify -q nope", "nope", "-5", "HEAD:a", "HEAD^{tree}", "--symbolic-full-name @{u}", "--abbrev-ref --symbolic-full-name @{u}", "--abbrev-ref @{upstream}", "--abbrev-ref main@{u}", "--abbrev-ref side@{u}", "@{u}", "main@{U}", "nobranch@{u}",
              "--abbrev-ref @{-1}", "--symbolic-full-name @{-1}", "--abbrev-ref=strict v1", "--abbrev-ref=loose heads/main", "--default nope", "--verify --default side", "--revs-only nope", "--revs-only HEAD nope", "--no-revs nope HEAD", "--all --not", "--not --branches", "v1^@", "side^!", "v2 v2^{} v2^0", "--verify v2^{commit}", "--sq --verify HEAD", "--verify -q HEAD side", "--git-dir --is-inside-work-tree", "HEAD --git-dir", "--flags --all --foo", "--no-revs --all a", "--verify HEAD --", "--quiet HEAD", "--show-cdup", "--symbolic @", "--abbrev-ref @", "d/x", "--revs-only -- a"]: t("rev-parse", *x.split(), state=False)
    for x in ["--git-path HEAD", "--path-format=absolute --git-path x", "--path-format=relative --git-path x --git-dir", "x", "--prefix d/ x", "HEAD:./x", "--resolve-git-dir ../.git"]: t("rev-parse", *x.split(), state=False, cwd="d")
    for x in ["origin/main..", "@{u}..", "main@{u}", "@{u}^", "@{u}~0"]: t("rev-list", x, state=False); t("log", "--oneline", x, state=False)
    t.both("checkout", "-q", "--detach"); [t("rev-parse", *x.split(), state=False) for x in ("--abbrev-ref HEAD", "--symbolic-full-name HEAD", "@{u}", "--symbolic HEAD")]
    for v in ("now", "2005-04-07", "@1700000000", "1700000000"):
        for o in ("--since", "--until", "--after", "--before"):
            if v != "now": t("rev-parse", f"{o}={v} 00:00:00 +0000" if "-" in v else f"{o}={v}", state=False)
finish()
