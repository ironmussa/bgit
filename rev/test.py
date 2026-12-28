"""bgit.rev against git 2.43: python3 -I rev/test.py [--quick] [--only small special damage big]"""
import os, random, re, shutil, subprocess, sys, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = H + "/work/rev"; BIN = H + "/bin/rev"
QUICK = "--quick" in sys.argv
BIG = os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git"; GRAPH = os.environ.get("REPOS", "/home/claude/bench/repos") + "/wt-cg/.git"
for _ in range(20):
    # Another build in the same workspace may take the store away.
    if subprocess.run(["blood", "build", "bgit.rev.main", "-o", BIN], cwd=H, stdout=subprocess.DEVNULL).returncode == 0: break
    time.sleep(15)
else: sys.exit("build failed")
shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
R = random.Random(20261227)
ENV = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C", "TZ": "UTC", "GIT_OPTIONAL_LOCKS": "0",
       **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "A"), ("EMAIL", "a@example.com"), ("DATE", "1700000000 +0000"))}}
def run(c, cwd=T, inp=None, env={}): return subprocess.run(c, cwd=cwd, input=inp, capture_output=True, env={**ENV, **env}, timeout=600)
def git(d, *c, **k):
    p = run(["git", *c], d, **k)
    if p.returncode: sys.exit(f"setup: git {c}: {p.stderr.decode()}")
    return p.stdout.decode(errors="surrogateescape").strip()
count = {}; fails = []; unsupported = {}; known = {}
def bad(*m): fails.append(m); print("FAIL", *m, flush=True)
def hidden(d, args, flags):
    """Whether bgit is right where git is not, or takes another border for objects: the commits are those that the ends reach and the excluded ends do not, in
    git's order; the objects are all that these commits have and no excluded commit has, and nothing else but objects of these commits."""
    args = [x for x in args if x not in ("--count", "--parents") and not x.startswith(("-n", "--skip"))]; commits = [x for x in args if x != "--objects"]; ends = [x for x in commits if x[0] != "-" or x == "--all"]; first = "--first-parent" in args
    lines = lambda c: run(c).stdout.decode().split("\n")[:-1]
    G = ["git", "-C", d]; O = [BIN, "-C", d, *flags, "list"]; plain = commits
    up = {x.split()[0]: x.split()[1:] for x in lines(G + ["rev-list", "--parents", "--all"])}
    named = [x for e in ends for x in (lines(G + ["rev-parse", e]) if e != "--all" else lines(G + ["rev-list", "--no-walk", "--all"]))]
    def reach(start, one):
        seen = set(); todo = [x for x in start if x in up]
        while todo:
            x = todo.pop()
            if x not in seen: seen.add(x); todo += up[x][:1 if one else None]
        return seen
    peel = lambda v: [lines(G + ["rev-parse", x + "^{}"])[0] for x in v]
    out = reach(peel(x[1:] for x in named if x[0] == "^"), False); want = reach(peel(x for x in named if x[0] != "^"), first)
    if first:
        # The way along first parents ends at an excluded commit.
        want = set(); todo = [x for x in peel(x for x in named if x[0] != "^") if x in up and x not in out]
        while todo:
            x = todo.pop()
            if x not in want: want.add(x); todo += [y for y in up[x][:1] if y not in out]
    want -= out
    o = lines(O + plain); g = lines(G + ["rev-list", *plain])
    if set(o) != want or len(o) != len(want) or [x for x in g if x in want] != o: return False
    if "--objects" not in args: return g != o
    have = lambda v, more=(): {x.split()[0] for c in v for x in [lines(G + ["rev-parse", c + "^{tree}"])[0]] + [y.split()[2] for y in lines(G + ["ls-tree", "-rt", c])]} | set(more)
    ob = [x for x in lines(O + args)]; gb = [x for x in lines(G + ["rev-list", *args])]
    oo = [x.split()[0] for x in ob if " " in x]; go = [x.split()[0] for x in gb if " " in x]
    extra = {y for e in named if e[0] != "^" and e not in up for y in lines(G + ["rev-list", "--objects", "--no-walk", e]) for y in [y.split()[0]]}
    return len(set(oo)) == len(oo) and have(want) - have(out) <= set(oo) <= have(want, extra)
def compare(kind, d, ours, theirs, flags=()):
    """Same output, and both succeed or both fail."""
    g = run(["git", "-C", d, *theirs]); o = run([BIN, "-C", d, *flags, *ours])
    count[kind] = count.get(kind, 0) + 1
    if o.returncode not in (0, 1, 128): return bad(kind, d, ours, "crash", o.returncode, o.stderr[-300:])
    # `git rev-parse` also succeeds with the name of a file, and then prints it.
    file = kind.startswith("rev-parse") and re.search(rb"(?m)^(?!\^?[0-9a-f]{40}$)", g.stdout[:-1]) and g.stdout and g.returncode == 0
    if file: g.returncode = 1
    if b"unsupported:" in o.stderr: unsupported[kind] = unsupported.get(kind, 0) + 1; return "unsupported"
    if (g.returncode == 0) != (o.returncode == 0) or (g.returncode == 0 and g.stdout != o.stdout):
        # Git ends a walk early, so with wrong dates or with --first-parent it now and then shows an excluded commit. Which objects it leaves out depends on where it ended.
        if kind == "rev-list" and hidden(d, ours[1:], flags):
            why = "objects of excluded commits are left out or not" if "--objects" in ours else "git shows an excluded commit"
            known[why] = known.get(why, 0) + 1; return True
        bad(kind, d, flags, ours, theirs, g.returncode, g.stdout[:200], g.stderr[:100], "| ours", o.returncode, o.stdout[:200], o.stderr[:100])
    return g.returncode == 0
good = {}
def parse(d, *s, kind="rev-parse", flags=()):
    r = compare(kind, d, ["parse", *s], ["rev-parse", *s], flags)
    good[(kind, r)] = good.get((kind, r), 0) + 1
def lst(d, *a, flags=(), kind="rev-list"): compare(kind, d, ["list", *a], ["rev-list", *a], flags)
def base(d, *a, flags=()): compare("merge-base", d, ["base", *a], ["merge-base", *a], flags)
def desc(d, *a, flags=()): compare("describe", d, ["describe", *a], ["describe", *a], flags)

def expression(tips, ids, tags, words, paths):
    """A random expression; most of them name something."""
    def simple():
        k = R.randrange(12)
        if k < 4: return R.choice(tips)
        if k < 6: return R.choice(ids)[:R.choice([4, 5, 6, 7, 8, 10, 12, 20, 39, 40])]
        if k < 8: return R.choice(tags)
        if k == 8: return R.choice(["HEAD", "@", "@", "HEAD"])
        if k == 9: return R.choice(tags) + f"-{R.randrange(99)}-g" + R.choice(ids)[:R.choice([7, 9, 12])]
        if k == 10: return R.choice(ids)[:9].upper()
        return R.choice(tags) + R.choice(["^{}", "^{commit}", "^{tag}", "^{object}", "^0"])
    def more(x):
        for _ in range(R.choice([0, 0, 1, 1, 2, 3])):
            x += R.choice(["^", "~", "^^", "^2", "^1", "^0", "~0", "~1", "~3", "~17", f"~{R.randrange(300)}", "^{}", "^{commit}", "^3", "^{/" + R.choice(words) + "}", "^{/!-" + R.choice(words) + "}"])
        return x
    k = R.randrange(20)
    a, b = more(simple()), more(simple())
    if k < 8: return a
    if k == 8: return a + "^{tree}"
    if k == 9: return a + ":" + R.choice(paths)
    if k == 10: return a + "^{tree}:" + R.choice(paths)
    if k == 11: return ":/" + R.choice(["", "!-", "!!", "^", "!"]) + R.choice(words)
    if k == 12: return a + ".." + b
    if k == 13: return a + "..." + b
    if k == 14: return R.choice(["..", "...", a + "..", ".." + a, "..." + a, a + "..."])
    if k == 15: return "^" + a
    if k == 16: return a + "^@"
    if k == 17: return a + "^!"
    if k == 18: return a + R.choice(["^-", "^-1", "^-2", "^-3", "^-0", "^-x"])
    return a + R.choice(["^{blob}", "^{foo}", "^{", "}", "^{commit}@{1}", "^4", "~99999", "^{tree}^{commit}", ":", "@{0}", ".", "~x", "^{/zzzzq}"])

# --- git.git, with and without a commit-graph
def big():
    revs = git(BIG, "rev-list", "--all").split(); tags = git(BIG, "tag").split(); allids = [x.split()[0] for x in git(BIG, "rev-list", "--objects", "-n40", "v2.40.0").split("\n")]
    ids = R.sample(revs, 400) + R.sample(allids, 100) + [git(BIG, "rev-parse", t) for t in R.sample(tags, 30)]
    paths = ["", "Makefile", "t", "t/", "t/t0000-basic.sh", "Documentation/RelNotes", "nope", "Makefile/x", "t/nope", "/t", "xdiff/xdiffi.c", "t//t0000-basic.sh", "RelNotes"]
    words = ["Git 2\\.[0-9]+", "Merge branch", "^diff", "(fix|bug)", "typo$", "[A-Z]{12}", "a.b.c", "xyzzy|frotz", "\\bfoo\\b", "^t[0-9]{4}:", "revert", "*", "(a", "sq?u[^a]sh"]
    tips = tags + ["HEAD", "HEAD", "refs/heads/" + git(BIG, "symbolic-ref", "--short", "HEAD"), git(BIG, "symbolic-ref", "--short", "HEAD")]
    for i in range(150 if QUICK else 700): parse(BIG, expression(tips, ids, tags, words, paths))
    for i in range(20 if QUICK else 100):
        x = R.choice(ids); compare("short", BIG, ["short", x], ["rev-parse", "--short", x])
        n = R.choice([4, 5, 7, 12, 39, 40]); compare("short", BIG, ["short", str(n), x], ["rev-parse", f"--short={n}", x])
    c = lambda: R.choice(revs)
    near = lambda: R.choice(tags[-300:]) + f"^{{commit}}~{R.randrange(40)}"
    for d, flags in ((GRAPH, ()), (GRAPH, ("--no-graph",)), (BIG, ())):
        inside = [x for x in revs[::50] if run(["git", "-C", d, "cat-file", "-e", x]).returncode == 0]
        t = git(d, "tag").split() or inside; near2 = lambda: R.choice(t[-300:]) + f"^{{commit}}~{R.randrange(40)}"
        n = 8 if QUICK else 60
        for i in range(n):
            base(d, "--all", R.choice(inside), R.choice(inside), flags=flags); base(d, near2(), near2(), flags=flags)
            base(d, "--is-ancestor", near2(), near2(), flags=flags)
            if i % 4 == 0: base(d, "--octopus", *(near2() for _ in range(3)), flags=flags); base(d, "--independent", *(near2() for _ in range(5)), flags=flags); base(d, "--all", *(near2() for _ in range(3)), flags=flags)
            o = R.choice([[], [], ["--topo-order"], ["--date-order"], ["--first-parent"], ["--topo-order", "--first-parent"], ["--date-order", "--parents"], ["--parents"], ["--count"], ["--topo-order", "--skip=7"]])
            # Without a graph git always sorts another way, so take a graph away from git too.
            if flags and ("--topo-order" in o or "--date-order" in o): continue
            lst(d, *o, f"-n{R.choice([1, 10, 300, 5000])}", R.choice([near2(), R.choice(inside)]), flags=flags)
            lst(d, *o, near2() + ".." + near2(), flags=flags)
            if i % 3 == 0: lst(d, *o, near2() + "..." + near2(), "^" + near2(), flags=flags)
            if i % 6 == 0: lst(d, "--objects", *o, near2() + ".." + near2(), flags=flags)
            if i % 6 == 1: lst(d, "--objects", *[x for x in o if x != "--count"], f"-n{R.choice([1, 9])}", near2(), "^" + near2(), flags=flags)
            desc(d, *R.choice([[], ["--tags"], ["--all"], ["--long"], ["--abbrev=0"], ["--abbrev=12"], ["--exact-match"], ["--always"], ["--first-parent"], ["--candidates=1"], ["--candidates=40", "--tags"], ["--tags", "--always", "--abbrev=4"]]), R.choice([near2(), R.choice(inside)]), flags=flags)
    if not QUICK:
        for o in ([], ["--topo-order"], ["--date-order"], ["--count"], ["--parents", "--topo-order"]): lst(GRAPH, *o, "HEAD"); lst(BIG, *o, "--all" if o == [] else "HEAD")
        lst(BIG, "--objects", "v1.0.0"); lst(BIG, "--objects", "v1.5.0", "v1.4.0", "^v1.0.0"); lst(BIG, "--objects", "HEAD:Documentation", "HEAD:Makefile", "v2.43.0", "^v2.42.0"); lst(BIG, "--objects", "v2.43.0^{tree}", "^v2.42.0^{tree}")

# --- small repositories with random histories
def history(d, n, merges, dates):
    """n commits by fast-import, each with one of a few files changed; returns nothing, refs are b0.. and tags."""
    os.makedirs(d); git(d, "init", "-q", "-b", "main", "--bare"); out = []
    for i in range(1, n + 1):
        t = dates(i)
        ps = []
        if i > 1 and R.random() > .03:
            ps = [max(1, i - 1 - int(R.expovariate(.4)))]
            while R.random() < merges:
                p = R.randrange(max(1, i - 12), i)
                if p not in ps: ps.append(p)
        msg = R.choice(["one", "two fish", "Merge x", "three\n\nbody zero", "", "\n\nlead"]) + f" {i}\n"
        out.append(f"commit refs/heads/tmp\nmark :{i}\nauthor A <a@example.com> {t} +0000\ncommitter C <c@example.com> {t} +0000\ndata {len(msg)}\n{msg}")
        if ps: out.append(f"from :{ps[0]}\n" + "".join(f"merge :{p}\n" for p in ps[1:]))
        else: out[-1] = out[-1].replace("commit refs/heads/tmp", f"reset refs/heads/tmp\ncommit refs/heads/tmp")
        out.append(f"M 100644 inline {R.choice(['a', 'b', 'dir/c', 'dir/sub/d', 'e'])}\ndata {len(str(i % 9)) + 1}\n{i % 9}\n\n")
    for k in range(6): out.append(f"reset refs/heads/b{k}\nfrom :{R.randrange(max(1, n - 15), n + 1)}\n\n")
    for k in range(n // 12 + 1):
        c = R.randrange(1, n + 1); w = R.choice([1000, 1000, 2000])
        if R.random() < .6: out.append(f"tag a{k}\nfrom :{c}\ntagger T <t@example.com> {w} +0000\ndata 2\nx\n")
        else: out.append(f"reset refs/tags/l{k}\nfrom :{c}\n\n")
    out.append(f"reset refs/heads/main\nfrom :{n}\n\n")
    run_ok(d, ["git", "fast-import", "--quiet", "--force"], "".join(out).encode())
    git(d, "update-ref", "-d", "refs/heads/tmp")
def run_ok(d, c, inp):
    p = run(c, d, inp)
    if p.returncode: sys.exit(f"setup: {c}: {p.stderr.decode()}")
def small():
    for k in range(10 if QUICK else 60):
        d = f"{T}/h{k}"; n = R.choice([5, 25, 60, 150])
        style = R.choice(["same", "steps", "skew", "up", "wild"])
        dates = {"same": lambda i: 10**9, "steps": lambda i: 10**9 + i // 4, "up": lambda i: 10**9 + i * 60, "skew": lambda i: 10**9 + i * 60 + R.randrange(-600, 600), "wild": lambda i: 10**9 + R.randrange(10**8)}[style]
        history(d, n, R.choice([0, .2, .5, .7]), dates)
        modes = [("none", None), ("v2", ["-c", "commitGraph.generationVersion=2"]), ("v1", ["-c", "commitGraph.generationVersion=1"]), ("split", [])]
        revs = git(d, "rev-list", "--all").split(); tags = git(d, "tag").split() or ["main"]; b = [f"b{i}" for i in range(6)] + ["main"]
        for name, cfg in modes[:2] if QUICK else modes:
            shutil.rmtree(d + "/objects/info/commit-graphs", ignore_errors=True)
            if os.path.exists(d + "/objects/info/commit-graph"): os.remove(d + "/objects/info/commit-graph")
            if name == "split":
                run_ok(d, ["git", "commit-graph", "write", "--stdin-commits", "--split=no-merge"], (R.choice(revs) + "\n").encode()); run_ok(d, ["git", "commit-graph", "write", "--stdin-commits", "--split=no-merge"], (R.choice(revs) + "\n").encode())
            elif cfg is not None: git(d, *cfg, "commit-graph", "write", "--reachable")
            c = lambda: R.choice(revs)
            for i in range(6 if QUICK else 12):
                base(d, "--all", c(), c()); base(d, "--all", R.choice(b), R.choice(b), c()); base(d, "--octopus", "--all", *(R.choice(b) for _ in range(R.choice([1, 2, 3, 4])))); base(d, "--independent", *(c() for _ in range(R.choice([1, 3, 6])))); base(d, "--is-ancestor", c(), c())
                o = R.choice([[], ["--topo-order"], ["--date-order"]]) + R.choice([[], [], ["--first-parent"]]) + R.choice([[], [], ["--parents"], ["--count"], ["-n4"], ["--skip=3", "-n9"]])
                lst(d, *o, "--all"); lst(d, *o, R.choice(b), R.choice(b), "^" + c()); lst(d, *o, c() + "..." + c()); lst(d, *o, c() + "^!", c()); lst(d, "--objects", *o, R.choice(b), "^" + c(), R.choice(tags)); lst(d, "--objects", *o, c() + ".." + R.choice(b), "main:dir")
                desc(d, *R.choice([[], ["--tags"], ["--all"], ["--tags", "--long"], ["--always"], ["--first-parent", "--tags"], ["--abbrev=0", "--tags"], ["--candidates=2", "--tags"], ["--exact-match", "--tags"]]), c())
                parse(d, expression(b, revs, tags, ["one", "fish 1", "^three", "zero", "(two|Merge) ?.*[3-5]", "e +1", ""], ["", "a", "dir", "dir/sub/d", "x"]), kind="rev-parse small")

# --- refs, reflogs, index, ambiguous ids
def special():
    d = T + "/special"; os.makedirs(d); git(d, "init", "-q", "-b", "main")
    def commit(i, **k):
        open(f"{d}/f{i % 3}", "w").write(f"{i}\n"); git(d, "add", "."); t = f"{1600000000 + i * 1000} +0000"; git(d, "commit", "-qm", f"c{i}", env={"GIT_COMMITTER_DATE": t, "GIT_AUTHOR_DATE": t})
    for i in range(5): commit(i)
    git(d, "checkout", "-qb", "side", env={"GIT_COMMITTER_DATE": "1600006000 +0000"})
    for i in range(7, 10): commit(i)
    git(d, "checkout", "-q", "main~2", env={"GIT_COMMITTER_DATE": "1600010500 +0000"}); git(d, "checkout", "-q", "main", env={"GIT_COMMITTER_DATE": "1600010600 +0000"}); git(d, "reset", "-q", "--hard", "HEAD~1", env={"GIT_COMMITTER_DATE": "1600010700 +0000"})
    for c in (["tag", "v1"], ["tag", "-am", "x", "ann"], ["tag", "main", "side"], ["tag", "-am", "y", "nested", "ann"], ["update-ref", "refs/remotes/origin/main", "side"], ["symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main"], ["update-ref", "refs/odd/name", "main"], ["update-ref", "refs/heads/a/b.c", "side"], ["tag", "tree", "HEAD^{tree}"], ["tag", "blob", "HEAD:f0"], ["tag", "-am", "z", "atree", "HEAD^{tree}"], ["update-ref", "refs/heads/deadbeef", "HEAD"], ["symbolic-ref", "refs/heads/dangle", "refs/heads/none"]): git(d, *c)
    ids = [git(d, "rev-parse", x) for x in ("HEAD", "side", "ann", "HEAD^{tree}")]
    names = ["main", "side", "heads/main", "tags/main", "refs/heads/main", "refs/tags/main", "origin", "origin/main", "remotes/origin", "odd/name", "a/b.c", "a", "dangle", "HEAD", "@", "@@", "@foo", "config", "refs", "index", "objects", "../x", "a//b.c", "/main", "main/", "main.lock", ".", "", "tree", "blob", "atree", "nested", "ann", "deadbeef", "FETCH_HEAD", "ORIG_HEAD", ids[0], ids[0].upper(), "0" * 40, "f" * 40, "1234", "123", ids[1] + "0", "master"]
    suf = ["", "@{0}", "@{1}", "@{2}", "@{3}", "@{7}", "@{8}", "@{12}", "@{99}", "@{1600002500}", "@{1600003000}", "@{1500000000}", "@{1900000000}", "@{2020-09-13 13:00:00 +0000}", "@{2020-09-13T14:16:40+0200}", "@{2020-09-13T14:30:00+02:00}", "@{2020-09-13 13:16:40Z}", "@{-1}", "@{}", "@{x", "^{}", "^{tree}", "^{blob}", "^{tag}", "^{commit}", "^{object}", "~1", "^", "@{1}~1", "@{1}^{tree}:f1", ":f0", "^{tree}^{tree}", "@{u}", "@{UPSTREAM}", "@{push}", "@{yesterday}"]
    for a in names:
        for s in suf if a in ("main", "side", "HEAD", "@", "", "origin", "nested", "atree") else R.sample(suf, 6) + [""]: parse(d, a + s, kind="rev-parse names")
    for s in ["@{-1}", "@{-2}", "@{-3}", "@{-4}", "@{-9}", "@{-0}", "@{-1}~1", "@{-1}^{tree}", "@{-2}@{0}", "@{-1}@{1}", "@{-x}", "@{-1", "x@{-1}", "main..side", "side..", "..side", "main...side", "..", "...", "side^!", "side^@", "side^-", "main..nope", "nope..main", "^side", "^^side", "main..side..x", "main....side", "tree..side", "tree^@", "blob^!", "a..b..", "-", "--", "^", "~", ":", "::", ":0", ":0:", ":4:f0", ":/", ":/c1", ":/c[12]$", ":/!-c", "HEAD^{/c1}", "HEAD^{/}", "side^{/^c8}", "tree:f1", "atree:f1", "blob:f1", "HEAD:", "HEAD::f0", "HEAD:./f0", ":./f0"]:
        if not s.startswith("-"): parse(d, s, kind="rev-parse names")
    for x in range(0, 256): parse(d, f"{x:02x}{R.randrange(256):02x}", kind="rev-parse short")
    # many objects, so that short ids are ambiguous: loose, packed, and both
    run_ok(d, ["git", "fast-import", "--quiet"], "".join(f"blob\ndata {len(str(i))}\n{i}\n" for i in range(6000)).encode())
    for i in range(400): git(d, "hash-object", "-w", "--stdin", inp=f"loose {i}".encode()) if i % 4 == 0 else None
    every = git(d, "cat-file", "--batch-check=%(objectname) %(objecttype)", "--batch-all-objects").split("\n"); com = [x.split()[0] for x in every if "blob" not in x]
    for i in range(60 if QUICK else 400):
        x = R.choice(com + [e.split()[0] for e in R.sample(every, 60)]); p = x[:R.choice([4, 4, 5, 6])]
        parse(d, R.choice([p, p, p + "^{commit}", p + "^{tree}", p + "~0", p + "^{}", p + "..HEAD", "v1-3-g" + p, p + ":f0"]), kind="rev-parse short")
        n = R.choice([4, 5, 6, 7]); compare("short", d, ["short", str(n), x], ["rev-parse", f"--short={n}", x]); compare("short", d, ["short", x], ["rev-parse", "--short", x])
    git(d, "repack", "-adq"); git(d, "pack-refs", "--all")
    for a in names: parse(d, a, kind="rev-parse names")
    for o in ([], ["--all"], ["--tags"], ["--tags", "--long"], ["--long"]):
        for c in ("HEAD", "side", "side~2", "HEAD~2", "tree"): desc(d, *o, c)
    git(d, "tag", "-am", "q", "renamed", "side"); git(d, "update-ref", "refs/tags/other", "refs/tags/renamed"); git(d, "tag", "-d", "renamed")
    for o in ([], ["--all"], ["--long"], ["--abbrev=0"]): desc(d, *o, "side"); desc(d, *o, "side~1"); desc(d, *o, "HEAD")
    # index versions and stages
    git(d, "checkout", "-q", "main"); m = run(["git", "merge", "side"], d)
    for v in ("2", "3", "4"):
        git(d, "update-index", "--index-version", v)
        if v == "3": open(d + "/new", "w").write("x"); git(d, "add", "-N", "new")
        for p in ("f0", "f1", "f2", "new", "nope", "f", "f1/"):
            for s in ("", "0:", "1:", "2:", "3:"): parse(d, ":" + s + p, kind="rev-parse index")
    git(d, "reset", "-q", "--hard"); w = T + "/linked"; git(d, "worktree", "add", "-q", w, "side~1", "-b", "lb"); git(w, "bisect", "start", "side", "side~2")
    for x in ("HEAD", "@{0}", "HEAD@{0}", "main", "lb", "bisect/bad", "refs/bisect/bad", ":f0", "@{-1}", ":/c"): parse(w, x, kind="rev-parse names")
    lst(w, "--all"); lst(d, "--all")
    s = T + "/shallow"; git(T, "clone", "-q", "--depth", "2", "file://" + d, s)
    for x in ("HEAD", "HEAD~1", "HEAD~2", "HEAD^@"): parse(s, x, kind="rev-parse names")
    lst(s, "--parents", "HEAD"); base(s, "--all", "HEAD", "HEAD~1")

# --- what must be refused, and damage
def damage():
    d = T + "/special"; c = f"{T}/copy"
    def refuse(name, *cmd, want=b"unsupported:"):
        o = run([BIN, "-C", c, *cmd]); count["refused"] = count.get("refused", 0) + 1
        if o.returncode != 128 or want not in o.stderr: bad("refuse", name, o.returncode, o.stdout[:80], o.stderr[:200])
    def fresh(): shutil.rmtree(c, ignore_errors=True); shutil.copytree(d, c)
    fresh(); git(c, "replace", "side", "main~1"); refuse("replace", "parse", "side")
    fresh(); open(c + "/.git/info/grafts", "w").write(""); refuse("grafts", "parse", "HEAD")
    fresh(); git(c, "update-index", "--split-index"); refuse("split index", "parse", ":f0")
    h = f"{T}/h1"
    for i in range(60 if QUICK else 400):
        shutil.rmtree(c, ignore_errors=True); shutil.copytree(R.choice([h, d]), c); g = c if os.path.exists(c + "/HEAD") else c + "/.git"
        if R.random() < .5 and not os.path.exists(g + "/objects/info/commit-graph"): run(["git", "commit-graph", "write", "--reachable"], c)
        files = [x for x in subprocess.run(["find", g + "/objects", g + "/packed-refs", g + "/index", g + "/refs", g + "/logs", g + "/HEAD", "-type", "f"], capture_output=True).stdout.decode().split()]
        big = [x for x in files if x.endswith((".idx", ".pack", "commit-graph", "packed-refs", "index", "/HEAD"))]
        p = R.choice(big if R.random() < .7 else files); os.chmod(p, 0o644); b = bytearray(open(p, "rb").read())
        k = R.randrange(4)
        if not b: continue
        if k == 0: b = b[:R.randrange(len(b))]
        elif k == 1: b += bytes(R.randrange(256) for _ in range(30))
        else:
            for _ in range(R.choice([1, 3, 40])): b[R.randrange(len(b)) if k == 2 else R.randrange(min(len(b), 1200))] = R.randrange(256)
        open(p, "wb").write(b)
        for cmd in (["list", "--topo-order", "--all"], ["list", "--objects", "--all"], ["parse", "main~2", ":f0", "@{1}"], ["base", "--all", "main", "side" if g != c else "b1"], ["describe", "--tags", "--always", "main"], ["parse", ":/c1", "12ab"], ["short", "main"]):
            o = run([BIN, "-C", c, *cmd]); count["damaged"] = count.get("damaged", 0) + 1
            if o.returncode not in (0, 1, 128) or (o.returncode == 128 and not o.stderr.startswith(b"rev: ")): bad("damage", i, os.path.relpath(p, c), k, cmd, o.returncode, o.stderr[-400:])

for part in (small, special, damage, big):
    if "--only" in sys.argv and part.__name__ not in sys.argv[sys.argv.index("--only") + 1:]: continue
    part(); print(part.__name__, "done,", len(fails), "failed so far", flush=True)
print("comparisons:", count, "total", sum(count.values())); print("answered unsupported:", unsupported); print("known differences:", known); print("rev-parse outcomes:", {f"{k[0]}: {k[1]}": v for k, v in good.items()})
print(f"{len(fails)} failed"); sys.exit(bool(fails))
