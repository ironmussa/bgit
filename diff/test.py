"""bgit.diff against git 2.43: python3 -I diff/test.py [--quick] [--only commits files snakes names renames damage gix looks paths]
looks and paths need bin/bgit, or the program that BGIT names. DIFF_BIN names a small binary to test instead of building bin/diff."""
import os, random, re, shutil, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = H + "/work/diff"; BIN = os.environ.get("DIFF_BIN", H + "/bin/diff")
QUICK = "--quick" in sys.argv; BIG = os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git"; EMPTY = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
DIFFTEST = os.environ.get("DIFFTEST", "/home/claude/spike/blame/rust/t3/release/difftest")
for _ in range(20 if "DIFF_BIN" not in os.environ else 0):
    # Another build in the same workspace may take the store away.
    if subprocess.run(["blood", "build", "bgit.diff.main", "-o", BIN], cwd=H, stdout=subprocess.DEVNULL).returncode == 0: break
    time.sleep(15)
else:
    if "DIFF_BIN" not in os.environ: sys.exit("build failed")
shutil.rmtree(T, ignore_errors=True); os.makedirs(T); R = random.Random(4711)
ENV = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C", "GIT_ATTR_SOURCE": EMPTY,
       **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "A"), ("EMAIL", "a@example.com"), ("DATE", "1700000000 +0000"))}}
def run(c, cwd=T, inp=None): return subprocess.run(c, cwd=cwd, input=inp, capture_output=True, env=ENV, timeout=900)
def git(d, *c, inp=None):
    p = run(["git", *c], d, inp)
    if p.returncode: sys.exit(f"setup: git {c}: {p.stderr.decode()}")
    return p.stdout.decode(errors="surrogateescape").strip()
count = {}; fails = []; known = {}
def bad(*m): fails.append(m); print("FAIL", *m, flush=True)
THEIRS = {"--harder": "--find-copies-harder", "--no-r": None}
def compare(kind, d, opts, a, b):
    g = run(["git", "-C", d, "diff-tree", *([] if "--no-r" in opts else ["-r"]), *[THEIRS.get(o, o) for o in opts if THEIRS.get(o, o)], *([EMPTY] if a == "-" else [a]), *([EMPTY] if b == "-" else [b])])
    o = run([BIN, "-C", d, "tree", *opts, a, b]); count[kind] = count.get(kind, 0) + 1
    if g.returncode != o.returncode or g.stdout != o.stdout:
        x, y = g.stdout.split(b"\n"), o.stdout.split(b"\n"); i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
        bad(kind, d, " ".join(opts), a, b, "exit", g.returncode, o.returncode, "line", i, x[i:i + 2], y[i:i + 2], o.stderr[-300:])
ALGOS = ["--myers", "--minimal", "--patience", "--histogram"]; THEIRS["--myers"] = "--diff-algorithm=myers"
FORMS = [["--raw"], ["--name-status"], ["--numstat"], ["--stat"], ["--shortstat"], ["-p", "-U0"], ["-p", "-U1"], ["-p", "-U10"], ["-p", "-U3", "--inter-hunk-context=4"], ["-p", "--full-index"], ["-p", "--abbrev=5"], ["-p", "--text"], ["--stat=60"], ["--stat=40,20,5"], ["--stat", "--stat-graph-width=7"], ["--raw", "--no-r"], ["--raw", "-t"], ["--raw", "-z"], ["--numstat", "-z"], ["--raw", "--abbrev=9"], ["--name-status", "--no-r"]]
FIND = [[], ["-M"], ["-C"], ["-C", "--harder"], ["-M90%"], ["-M20"], ["-C100%"], ["-M", "-l3"], ["-C", "-l2"], ["-C75", "--harder", "-l30"], ["-M1%"]]

def commits():
    revs = git(BIG, "rev-list", "--all").split(); n = 40 if QUICK else 400
    for c in R.sample(revs, n):
        p = git(BIG, "rev-parse", c + "^@").split(); p = p[0] if p else "-"
        for a in ALGOS: compare("commits " + a, BIG, ["-p", a], p, c)
        compare("commits -M", BIG, ["-p", "-M"], p, c); compare("commits -C", BIG, ["-p", "-C"], p, c)
        compare("commits other", BIG, R.choice(FORMS) + R.choice(FIND[:4]) + [R.choice(ALGOS)], p, c)
    tags = git(BIG, "tag").split()
    for _ in range(4 if QUICK else 40):
        a, b = R.sample(tags, 2) if R.random() < .5 else (lambda i: tags[i:i + 2])(R.randrange(len(tags) - 1))
        compare("releases", BIG, R.choice(FORMS + [["-p"], ["-p"]]) + R.choice(FIND) + [R.choice(ALGOS)], a + "^{tree}", b + "^{tree}")

def store(d, trees):
    """Writes the trees (path to (mode, bytes)) and returns their ids."""
    out = []
    for t in trees:
        out.append(b"commit refs/heads/x\ncommitter C <c@example.com> 1700000000 +0000\ndata 0\ndeleteall\n")
        for p, (mode, b) in t.items():
            q = b'"' + b"".join(bytes([c]) if 32 <= c < 127 and c not in b'"\\' else b"\\%03o" % c for c in p) + b'"'
            out.append(b"M 160000 " + b + b" " + q + b"\n" if mode == "160000" else b"M " + mode.encode() + b" inline " + q + b"\ndata %d\n" % len(b) + b + b"\n")
    if not os.path.exists(d): os.makedirs(d); git(d, "init", "-q", "--bare")
    run_ok = run(["git", "-c", "fastimport.unpackLimit=1", "fast-import", "--quiet", "--force"], d, b"".join(out))
    if run_ok.returncode: sys.exit(run_ok.stderr.decode())
    n = len(trees); return git(d, "rev-list", "--reverse", f"-n{n}", "refs/heads/x").split()

def text(n, words, style):
    lines = []
    for i in range(n):
        k = R.random()
        if style == "code": lines.append(b"\t" * R.choice([0, 0, 1, 1, 2]) + b" " * R.choice([0, 0, 0, 4]) + R.choice(words)) if k > .25 else lines.append(R.choice([b"", b"", b"}", b"{", b"\t}", b"  ", b"\f", b"\t", b" \v"]))
        elif style == "few": lines.append(R.choice(words[:4]))
        elif style == "unique": lines.append(b"line %d" % i if k > .1 else R.choice(words))
        else: lines.append(R.choice(words) if k > .3 else b"%d" % R.randrange(50))
    return lines
def edit(lines, words, k):
    out = list(lines)
    for _ in range(k):
        i = R.randrange(len(out) + 1); m = R.choice([1, 1, 2, 5, 30]); w = R.randrange(6)
        if w == 0: del out[i:i + m]
        elif w == 1: out[i:i] = [R.choice(words) for _ in range(m)]
        elif w == 2: out[i:i] = out[i:i + m]
        elif w == 3 and out: j = R.randrange(len(out)); seg = out[j:j + m]; del out[j:j + m]; out[i:i] = seg
        elif w == 4: out[i:i + 1] = [b"x " + x for x in out[i:i + 1]]
        else: out[i:i] = [b"", R.choice(words), b"\t" + R.choice(words)]
    return out
WORDS = [b"int main(void)", b"return 0;", b"if (x) {", b"} else {", b"a", b"b", b"c", b"_under", b"$dollar", b"1digit", b"for (;;)", b"\xc3\xa9t\xc3\xa9", b"\xff\xfe bad", b"function f() { \xe2\x82", b"x" * 90, b"y" * 78 + b"\xe2\x82\xac end", b"label:", b"/* c */", b"zz  ", b"fn long_name(a: u64)" * 5]
def join(lines, end, last): return end.join(lines) + (end if last and lines else b"")
def files():
    for k in range(6 if QUICK else 60):
        old, new = {}, {}
        for i in range(60):
            style = R.choice(["code", "code", "few", "mixed", "unique"]); n = R.choice([0, 1, 2, 5, 20, 60, 200, 700])
            a = text(n, WORDS, style); b = edit(a, WORDS, R.choice([0, 1, 2, 5, 20])) if R.random() < .85 else text(n, WORDS, style)
            e = R.choice([b"\n", b"\n", b"\n", b"\r\n"]); f = b"\n" if R.random() < .1 else e
            x, y = join(a, e, R.random() < .8), join(b, f, R.random() < .8)
            if R.random() < .04: x += b"\0"
            if R.random() < .04: y = b"\0" * 5 + y
            if R.random() < .04: y += b"\n" * 8000 + b"\0"
            m = lambda: R.choice(["100644"] * 8 + ["100755"])
            if R.random() < .93: old[b"f%d" % i] = (m(), x)
            if R.random() < .93: new[b"f%d" % i] = (m(), y)
        if k % 6 == 5:
            # large and very different, for the shortcuts of the search
            for i in range(3): a = text(4000, WORDS + [b"w%d" % j for j in range(R.choice([20, 300, 3000]))], "mixed"); old[b"big%d" % i] = ("100644", join(a, b"\n", 1)); new[b"big%d" % i] = ("100644", join(R.choice([lambda: edit(a, WORDS, 900), lambda: text(4000, WORDS + [b"w%d" % j for j in range(300)], "mixed"), lambda: list(reversed(a))])(), b"\n", 1))
        a, b = store(T + "/files", [old, new])
        for x, y in ((a, b), (b, a)):
            for g in ALGOS:
                compare("files", T + "/files", ["-p", g], x, y)
                compare("files", T + "/files", ["-p", g, R.choice(["-U0", "-U1", "-U7", "-U100", "--text"])], x, y)
            compare("files", T + "/files", R.choice(FORMS) + R.choice(FIND) + [R.choice(ALGOS)], x, y)

def snakes():
    """Texts so long (65536 lines) that the search stops at long snakes: a short text, with about so many changes as rounds before that, in a long one."""
    kept = R.getstate()
    for k in range(1 if QUICK else 12):
        old, new = {}, {}
        for i in range(12):
            m = R.choice([1500, 3000]); w = [b"w%d" % j for j in range(m)]; c = list(w)
            for j in sorted(R.sample(range(60, m - 60, 3), R.choice([100, 200, 255, 256, 257, 258, 259])), reverse=True):
                if R.random() < .5: del c[j]
                else: c.insert(j, R.choice(w))
            rest = [R.choice(w) for _ in range(70000)]
            for _ in range(R.choice([0, 4, 12])): z = R.choice([0, 0, R.randrange(len(rest))]); rest[z:z] = edit(w, w, R.choice([3, 100, 300]))[R.choice([0, 0, R.randrange(m)]):]
            x, y = (w, c) if R.random() < .5 else (c, w); y = y + rest if R.random() < .5 else rest + y
            old[b"f%d" % i], new[b"f%d" % i] = [("100644", join(t, b"\n", 1)) for t in ((x, y) if R.random() < .5 else (y, x))]
        a, b = store(T + "/snakes", [old, new])
        for x, y in ((a, b), (b, a)): compare("snakes", T + "/snakes", ["-p", "--myers"], x, y)
    R.setstate(kept)

def names():
    paths = [b"plain", b"with space", b"tab\there", b'quo"te', b"back\\slash", b"new\nline", b"\xc3\xa9", b"\xff\x01", b"dir/a", b"dir/a b/c", b"dir.x", b"dir0", b"dir/sub/deep/er", b"\x07\x08\x0b\x0c\r\x7f", b"-dash", b"z" * 120, b"dir/" + b"y" * 90 + b"/end"]
    for k in range(10 if QUICK else 80):
        def tree():
            t = {}
            for p in R.sample(paths, R.randrange(len(paths) + 1)):
                m = R.choice(["100644", "100644", "100644", "100755", "120000", "160000"])
                t[p] = (m, b"%040x" % R.randrange(1, 4) if m == "160000" else R.choice([b"", b"one\n", b"two\n", b"one", b"a\nb\nc\n", b"\0bin", b"\0bin2", b"target/x"]))
            for p in list(t):
                if any(p.startswith(q + b"/") for q in t): t.pop(p, 0)
            return t
        a, b = store(T + "/names", [tree(), tree()])
        for f in FORMS + [["-p"]]: compare("names", T + "/names", f + R.choice(FIND), a, b)
        compare("names", T + "/names", ["-p"], "-", b); compare("names", T + "/names", ["--raw"], a, "-"); compare("names", T + "/names", ["--raw", "-C", "--harder", "--no-r"], a, b); compare("names", T + "/names", ["--raw", "-M", "-t"], a, b)

def renames():
    for k in range(15 if QUICK else 150):
        base = [text(R.choice([1, 3, 10, 40, 150]), WORDS, R.choice(["unique", "mixed", "few"])) for _ in range(R.choice([1, 3, 6]))]
        def tree(n):
            t = {}
            for i in range(n):
                p = R.choice([b"", b"d1/", b"d2/", b"d2/e/"]) + R.choice([b"a", b"b", b"c", b"d", b"e", b"f%d" % R.randrange(20)]) + R.choice([b"", b".c"])
                if any(q.startswith(p + b"/") or p.startswith(q + b"/") for q in t): continue
                b = R.choice(base); b = edit(b, WORDS, R.choice([0, 0, 1, 2, 5])); m = R.choice(["100644"] * 9 + ["100755", "120000"])
                t[p] = (m, join(b, R.choice([b"\n", b"\n", b"\r\n"]), R.random() < .8)) if R.random() < .95 else ("100644", R.choice([b"", b"\0\1\2" * 30, b"\0\1\2" * 31 + b"\n"]))
            return t
        o = tree(R.choice([2, 8, 30])); n = {**{p: v for p, v in o.items() if R.random() < .5}}; n.update(tree(R.choice([1, 5, 25])))
        for p in list(n):
            if any(q.startswith(p + b"/") for q in n): n.pop(p)
        a, b = store(T + "/renames", [o, n])
        for f in FIND[1:]: compare("renames", T + "/renames", ["--raw"] + f, a, b); compare("renames", T + "/renames", R.choice([["-p"], ["--stat"], ["--numstat"], ["--raw", "--no-r"]]) + f, b, a)

def damage():
    d = T + "/names"; c = T + "/copy"
    if not os.path.exists(d): names()
    every = [x.split() for x in git(d, "cat-file", "--batch-check=%(objectname) %(objecttype)", "--batch-all-objects").split("\n")]
    com = [i for i, t in every if t == "commit"]
    for i in range(40 if QUICK else 300):
        shutil.rmtree(c, ignore_errors=True); shutil.copytree(d, c); a, b = R.sample(com, 2)
        if i % 3 == 0:
            p = R.choice([os.path.join(q, f) for q, _, fs in os.walk(c + "/objects") for f in fs if f.endswith((".pack", ".idx"))]); os.chmod(p, 0o644); x = bytearray(open(p, "rb").read())
            for _ in range(R.choice([1, 5, 50])): x[R.randrange(len(x))] = R.randrange(256)
            open(p, "wb").write(x)
        else:
            # trees that are wrong in themselves, but whose ids are right
            raw = lambda x: run(["git", "cat-file", "tree", x + "^{tree}"], d).stdout; x = bytearray(raw(a))
            if not x: continue
            for _ in range(R.choice([1, 3])): x[R.randrange(len(x))] = R.randrange(256)
            if R.random() < .3: x = x[:R.randrange(len(x))]
            b = git(c, "hash-object", "-w", "--stdin", "-t", "tree", "--literally", inp=bytes(x))
        for o in (["--raw"], ["-p", "-C", "--harder"], ["--stat", "-M"]):
            p = run([BIN, "-C", c, "tree", *o, a, b]); count["damaged"] = count.get("damaged", 0) + 1
            if p.returncode not in (0, 128) or (p.returncode and not p.stderr.startswith(b"diff: ")): bad("damage", i, o, a, b, p.returncode, p.stderr[-400:])

def gix():
    """The rules of gix, against gix-imara-diff through the Rust control."""
    if not os.path.exists(DIFFTEST): print("gix rules: skipped, there is no DIFFTEST"); return
    for seed in ([5] if QUICK else [11, 22, 33]):
        w = run([DIFFTEST, "300" if QUICK else "1500", str(seed), T + "/d"]).stdout.split(b"\n"); o = run([BIN, "check", T + "/d"]).stdout.split(b"\n")
        count["gix rules"] = count.get("gix rules", 0) + int(o[1].split()[0])
        if w[0] != o[0] or b", 0 bad" not in o[1]: bad("gix", seed, w, o)

BGIT = os.environ.get("BGIT", H + "/bin/bgit")
if "BGIT" not in os.environ and subprocess.run(["blood", "build", "bgit.cli.main", "-o", BGIT], cwd=H, stdout=subprocess.DEVNULL).returncode: sys.exit("the build of bgit fails")
PAINT = rb"(?:\x1b\[[0-9;]*m)*"; HUNK = re.compile(rb"(" + PAINT + rb")@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)$", re.S); bare = lambda l: re.sub(rb"\x1b\[[0-9;]*m", b"", l)
def joined(patch, unit):
    """The patch with the ends of the ranges in the heads of its hunks, where hunks that touch or show the same lines are made into one; and whether there
    were such. A line that did not change takes `unit` lines of output."""
    out, last, seen = [], None, False  # last: the index of a head in out, where its hunk ends in both files, and what the head has
    for part in re.split(rb"\n(?=" + PAINT + rb"(?:@@ -\d|diff --git ))", patch):
        head, *body = part.split(b"\n"); m = HUNK.match(head)
        if not m: out.append(part); last = None; continue
        a, n, b, k = int(m[2]), int(m[3] or 1), int(m[4]), int(m[5] or 1); name = bare(m[6])[1:]
        if last and n and k and a <= last[1] and last[1] - a == last[2] - b < min(n, k):
            same = (last[1] - a) * unit; old = out[-1].split(b"\n")
            # The second is named after a line that the first shows, or as the first; and what both show is the same.
            if m[1] == last[0] and (m[6] == last[5] or bare(m[6])[:1] == b" " and any(l[z:].lstrip().startswith(name) for x in old[1:] for l in [bare(x)] for z in (0, 1))) and (not same or old[1:][-same:] == body[:same]):
                paint, _, _, a0, b0, title = last; last = (paint, a + n, b + k, a0, b0, title); seen = True
                out[-1] = b"\n".join([b"%s@@ %d-%d %d-%d @@%s" % (paint, a0, a + n, b0, b + k, title), *old[1:], *body[same:]]); continue
        last = (m[1], a + n, b + k, a, b, m[6]); out.append(b"\n".join([b"%s@@ %d-%d %d-%d @@%s" % (m[1], a, a + n, b, b + k, m[6]), *body]))
    return b"\n".join(out), seen
def touching(c, g, o):
    """With `-W`, where a function ends right before the next, git prints one hunk or two, by rules of its own that are not followed here
    (diff/NOTES.md, Differences). Only then, and only if all lines and the ends of what is shown are the same, that is no failure."""
    if "-W" not in c or g.returncode != o.returncode: return False
    ways = [x for x in c if x.startswith(("--word-diff", "--color-words"))]; unit = 2 if any(x == "--word-diff=porcelain" for x in ways) else 1
    (x, p), (y, q) = joined(g.stdout, unit), joined(o.stdout, unit); return (p or q) and x == y
def cut_at_nul(c, g, o):
    """With words, git forgets what follows a NUL up to the end of that piece of a word, with the mark, colour or line end that closes it; here it is
    written (diff/NOTES.md, Differences). Nothing else may differ."""
    if g.returncode != o.returncode or not any(x.startswith(("--word-diff", "--color-words")) for x in c) or b"\0" in g.stdout: return False
    first, *rest = o.stdout.split(b"\0")
    if not rest or not g.stdout.startswith(first): return False
    ends = {len(first)}  # how much of git's output may be used up so far
    for x in rest:
        line = x.split(b"\n", 1)[0]; cuts = {m.end() for m in re.finditer(rb"-\]|\+\}|\x1b\[m", line)} | {len(line)} | ({len(line) + 1} if len(x) > len(line) else set())
        if len(x) == len(line): cuts.add(None)  # another NUL in what is lost
        ends = {e if k is None else e + len(x) - k for e in ends for k in cuts if k is None or g.stdout.startswith(x[k:], e)}
    return len(g.stdout) in ends
def looks():
    """Drivers, attributes, white space, whole functions, words and colours, through `bgit diff` and `diff-tree`."""
    env = {k: v for k, v in ENV.items() if k != "GIT_ATTR_SOURCE"}; env["GIT_CEILING_DIRECTORIES"] = T
    def both(kind, d, c, more={}):
        e = {**env, **more}; count[kind] = count.get(kind, 0) + 1
        g = subprocess.run(["git", *c], cwd=d, capture_output=True, env=e); e.pop("GIT_CEILING_DIRECTORIES"); o = subprocess.run([BGIT, *c], cwd=d, capture_output=True, env=e, timeout=600)
        if o.stderr.startswith(b"unsupported:") or b"unsupported:" in o.stderr[:40]: known[kind + " refused"] = known.get(kind + " refused", 0) + 1; return
        if g.stdout != o.stdout and cut_at_nul(c, g, o): known["words with a NUL"] = known.get("words with a NUL", 0) + 1; return
        if g.stdout != o.stdout and touching(c, g, o): known["-W, functions that touch"] = known.get("-W, functions that touch", 0) + 1; return
        if g.returncode != o.returncode or g.stdout != o.stdout:
            x, y = g.stdout.split(b"\n"), o.stdout.split(b"\n"); i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
            if kind == "looks" and len(fails) < 5: shutil.rmtree(f"{T}/failed-{len(fails)}", ignore_errors=True); shutil.copytree(d, f"{T}/failed-{len(fails)}")
            bad(kind, d, " ".join(c), "exit", g.returncode, o.returncode, "line", i, x[max(0, i - 1):i + 2], y[max(0, i - 1):i + 2], o.stderr[-300:], g.stderr[-200:])
    show = lambda p: run(["git", "-C", BIG, "show", "v2.43.0:" + p]).stdout
    names = lambda p: [x for x in run(["git", "-C", BIG, "ls-tree", "--name-only", "v2.43.0:" + p]).stdout.decode().split("\n") if x]
    def repo(name, old, new, attrs="", config=()):
        d = T + "/" + name; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); subprocess.run(["git", "init", "-q"], cwd=d, env=env, check=True)
        for k, v in config: subprocess.run(["git", "config", "--add", k, v], cwd=d, env=env, check=True)
        for t in (old, new):
            for p, b in t.items(): os.makedirs(os.path.dirname(d + "/" + p), exist_ok=True); open(d + "/" + p, "wb").write(b)
            open(d + "/.gitattributes", "w").write(attrs)
            subprocess.run("git add -A && git commit -q --allow-empty -m x", shell=True, cwd=d, env=env, check=True)
        return d
    LANGS = "ada bash bibtex cpp csharp css dts elixir fortran fountain golang html java kotlin markdown matlab objc pascal perl php python ruby rust scheme tex".split()
    samples = {n: show("t/t4018/" + n) for n in names("t/t4018") if n != "README"}
    of = lambda n: next((l for l in LANGS if n.startswith(l + "-")), "java" if n.startswith("java") else "default")
    old = {f"{of(n)}/{n}": b for n, b in samples.items()}; new = {n: b.replace(b"ChangeMe", b"IWasChanged") for n, b in old.items()}
    for l in names("t/t4034"):
        old[f"{l}/words"] = show(f"t/t4034/{l}/pre"); new[f"{l}/words"] = show(f"t/t4034/{l}/post")
    attrs = "".join(f"/{l}/** diff={l}\n" for l in LANGS)
    d = repo("languages", old, new, attrs)
    for o in [["-U1"], ["-U0"], [], ["-W"], ["-W", "-U0"], ["--word-diff"], ["--word-diff=color"], ["--word-diff=porcelain"], ["--color-words"], ["--color"], ["-w", "--color=always"], ["--word-diff", "-U0"], ["--word-diff-regex=[a-z]+"], ["--word-diff-regex=.", "--word-diff=porcelain"], ["--word-diff-regex=^a|b$", "-U1"], ["--stat"]]:
        both("languages", d, ["diff", *o, "HEAD^", "HEAD"]); both("languages", d, ["diff-tree", "-r", "-p", *o, "HEAD^", "HEAD"])
    # random mixtures of those lines, with random changes of white space
    every = {l: [x for n, b in samples.items() if of(n) == l for x in b.split(b"\n")] + [b"", b"", b"  ", b"\t"] for l in LANGS + ["default"]}
    SPACE = [["-w"], ["-b"], ["--ignore-space-at-eol"], ["--ignore-cr-at-eol"], ["--ignore-blank-lines"], ["-w", "--ignore-blank-lines"], ["-b", "--ignore-space-at-eol"], ["--ignore-blank-lines", "--ignore-cr-at-eol"]]
    MORE = [[], [], ["-U0"], ["-U1"], ["-U2", "--inter-hunk-context=3"], ["-U20"], ["-W"], ["--color"], ["--word-diff"], ["--color-words"], ["--word-diff=porcelain"], ["--ws-error-highlight=all", "--color"], ["--ws-error-highlight=old,context", "--color"], ["--patience"], ["--histogram"], ["--minimal"], ["--no-indent-heuristic"], ["--no-prefix"], ["--src-prefix=x y/", "--dst-prefix=z/"], ["--no-textconv"], ["-a"]]
    FORM = [[], [], [], [], [], ["--stat"], ["--numstat"], ["--shortstat"], ["--name-status"], ["--raw"], ["--quiet"], ["--name-only"]]
    def spaces(l):
        w = R.randrange(9)
        if w == 0: return l + b" "
        if w == 1: return l + b"\r"
        if w == 2: return b" " + l
        if w == 3: return l.replace(b" ", b"  ", 1)
        if w == 4: return l.replace(b" ", b"", 1)
        if w == 5: return l.replace(b"\t", b"        ")
        if w == 6: return b"  \t" + l
        if w == 7: return l.replace(b"\t", b" \t") + b"\t "
        return l + b"\r\r"
    CONFIG = [("diff.context", "1"), ("diff.interhunkcontext", "2"), ("diff.algorithm", "histogram"), ("diff.noprefix", "true"), ("diff.suppressblankempty", "true"), ("core.whitespace", "-blank-at-eof,tabwidth=4,indent-with-non-tab"), ("core.whitespace", "cr-at-eol,tab-in-indent"), ("core.whitespace", "-trailing-space,-space-before-tab"),
              ("diff.wserrorhighlight", "all"), ("color.diff.new", "bold blue"), ("color.diff.whitespace", ""), ("color.diff.context", "yellow"), ("color.diff.frag", "red reverse"), ("color.diff.func", "magenta"), ("diff.wordregex", "[A-Za-z]+"), ("diff.default.xfuncname", "^([a-z].*)$"),
              ("diff.mine.xfuncname", "!^ *(if|for)\n^ *([a-z]+ .*)$"), ("diff.mine.wordregex", "[^ ]"), ("diff.mine.algorithm", "patience"), ("diff.basic.funcname", "^\\(func\\|def\\) *\\([a-z]*\\)"), ("diff.basic.binary", "auto"), ("diff.bin.binary", "true"), ("diff.python.xfuncname", "^(def.*)$"), ("diff.conv.textconv", "tr a-z A-Z <"), ("diff.conv.binary", "true"), ("diff.default.algorithm", "minimal"), ("color.ui", "always")]
    ATTRS = ["diff=mine", "diff=basic", "diff=bin", "diff=conv", "diff", "-diff", "binary", "!diff", "diff=nothing", "whitespace", "-whitespace", "whitespace=tab-in-indent,-blank-at-eol", "diff=python whitespace=trailing-space"]
    for k in range(12 if QUICK else 150):
        old, new, attrs = {}, {}, "*.none -diff\n"
        for i in range(12):
            l = R.choice(LANGS + ["default"]); n = R.choice([0, 1, 4, 10, 30, 90]); a = [R.choice(every[l]) for _ in range(n)]
            b = edit(a, every[l], R.choice([0, 1, 3, 8])); b = [spaces(x) if R.random() < .15 else x for x in b]
            if R.random() < .3: b = [y for x in b for y in ([x, b""] if R.random() < .1 else [x])]
            if R.random() < .2: b += [b""] * R.randrange(4)
            p = f"{l}{i}" + (".none" if R.random() < .03 else ""); x, y = join(a, b"\n", R.random() < .85), join(b, b"\n", R.random() < .85)
            if R.random() < .05: y += b"\0"
            if R.random() < .95: old[p] = x
            new[p] = y
            attrs += f"{p} diff={l}\n" if R.random() < .7 else f"{p} {R.choice(ATTRS)}\n"
        d = repo("looks", old, new, attrs, R.sample(CONFIG, R.choice([0, 0, 2, 5])))
        if R.random() < .3: open(d + "/.git/info/attributes", "w").write(f"*1 {R.choice(ATTRS)}\n")
        if R.random() < .2: os.unlink(d + "/.gitattributes")
        for _ in range(12):
            o = R.choice(FORM) + R.choice(MORE) + R.choice(MORE) + (R.choice(SPACE) if R.random() < .5 else []) + (["--exit-code"] if R.random() < .2 else [])
            # In a word that holds a NUL git stops writing, here it goes on; so no binary file is shown word by word.
            if "-a" in o and any(x.startswith(("--word", "--color-w")) for x in o): o.remove("-a")
            ends = R.choice([["HEAD^", "HEAD"], ["HEAD", "HEAD^"]])
            if R.random() < .15 and "--quiet" not in o: both("looks", d, ["diff-tree", "-r", *o, *ends])
            elif R.random() < .3: both("looks", d, ["diff", *o, "HEAD^"])
            else: both("looks", d, ["diff", *o, *ends])
    bare = T + "/bare.git"; shutil.rmtree(bare, ignore_errors=True); subprocess.run(["git", "clone", "-q", "--bare", T + "/languages", bare], env=env, check=True); both("bare", bare, ["diff", "HEAD^", "HEAD"]); both("bare", bare, ["diff", "HEAD^", "HEAD"], {"GIT_ATTR_SOURCE": "HEAD^{tree}"}); both("bare", bare, ["diff", "HEAD^", "HEAD"], {"GIT_ATTR_SOURCE": EMPTY})
    tags = git(BIG, "tag").split()
    for _ in range(4 if QUICK else 40):
        i = R.randrange(len(tags) - 1); both("git.git", BIG, ["diff", *R.choice(MORE), *R.choice([[], [], ["-w"], ["-b"], ["--stat"]]), tags[i], tags[i + 1]], {"GIT_ATTR_SOURCE": "v2.43.0"})
    print("known:", known)

def paths():
    """Prefixes, quoted paths, `--binary` (the patch must give the new files back) and `--no-index`."""
    env = {k: v for k, v in ENV.items() if k != "GIT_ATTR_SOURCE"}; out = tempfile.mkdtemp(prefix="bgit-diff-test-")  # bgit would find the repository around T
    def both(d, c, data=None, unpacked=False):
        count["paths"] = count.get("paths", 0) + 1; e = {**env, "GIT_CEILING_DIRECTORIES": T}
        g = subprocess.run(["git", *c], cwd=d, capture_output=True, env=e, input=data or b""); o = subprocess.run([BGIT, *c], cwd=d, capture_output=True, env=env, input=data or b"", timeout=600)
        a, b = g.stdout, o.stdout
        if unpacked:  # The packed bytes are not those of zlib.
            a, b = (re.sub(rb"(?m)^(literal|delta) \d+\n(?:[A-Za-z][!-~]+\n)*", b"<packed>\n", x) for x in (a, b))
        if data is not None: a, b = (re.sub(rb"(?m)^index \S+", b"index", x) for x in (a, b))  # git shows no id for the standard input
        if o.stderr.startswith(b"fatal: unsupported:"): known["paths refused"] = known.get("paths refused", 0) + 1; return b""
        if g.returncode != o.returncode or a != b or (g.stderr != o.stderr and g.returncode != 129): bad("paths", d, " ".join(c), "exit", g.returncode, o.returncode, a[-600:], b[-600:], g.stderr[-200:], o.stderr[-300:])
        return o.stdout
    d = T + "/repo"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/dir"); subprocess.run(["git", "init", "-q"], cwd=d, env=env, check=True)
    put = lambda p, b: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, "wb").write(b))
    big = R.randbytes(3000)
    first = {"plain": b"a\nb\n", "dir/sp ace": b"1\n", "gr\u00fcn\u00df": b"x\n" * 30, "qu\"ote\u00e4": b"q\n", "bin": big, "gone.bin": b"\0gone", "small.bin": b"\0a", "moved.bin": big + b"m" * 500, "tab\there": b"t\n"}
    second = {"plain": b"a\nB\n", "dir/sp ace": b"2\n", "gr\u00fcn\u00df 2": b"x\n" * 30 + b"y\n", "qu\"ote\u00e4": b"Q\n", "bin": big[:1000] + b"new" + big[1100:], "new.bin": R.randbytes(200), "small.bin": b"\0b", "dir/moved.bin": big + b"m" * 400 + b"!", "tab\there": b"T\n", "empty": b""}
    for n, t in enumerate((first, second)):
        for f in run(["git", "-C", d, "ls-files", "-z"]).stdout.split(b"\0"):
            if f: os.unlink(os.path.join(d.encode(), f))
        for f, b in t.items(): put(f"{d}/{f}", b)
        subprocess.run("git add -A && git commit -q -m x", shell=True, cwd=d, env=env, check=True)
    ends = ["HEAD^", "HEAD"]; forms = [[], ["--stat"], ["--numstat"], ["--raw"], ["--name-status"], ["--name-only"], ["--summary"], ["--no-renames"], ["--stat", "-p"], ["--numstat", "-z"], ["-U0", "--full-index"], ["--color"]]
    for c in ([], ["core.quotepath=false"], ["diff.mnemonicprefix=true"], ["diff.mnemonicprefix=true", "diff.noprefix=true"]):
        for x in c: subprocess.run(["git", "config", *x.split("=")], cwd=d, env=env, check=True)
        for f in forms: both(d, ["diff", *f, *ends])
        if c: subprocess.run("echo w >>plain; echo i >>'dir/sp ace'; git add dir", shell=True, cwd=d, env=env)
        for a in (["diff"], ["diff", "--cached"], ["diff", "HEAD"], ["diff", "--src-prefix=x/"], ["diff", "--no-prefix", "HEAD"], ["diff", "--default-prefix"], ["diff-files", "-p"], ["diff-index", "-p", "HEAD"], ["diff", "HEAD^"], ["diff", "--stat", "HEAD^"], ["diff", "--name-only", "HEAD^"]): both(d, a)
        subprocess.run("git reset -q --hard; git config --unset core.quotepath; git config --unset diff.mnemonicprefix; git config --unset diff.noprefix", shell=True, cwd=d, env=env)
    for f in ([], ["--no-renames"], ["--stat"], ["--color"], ["--abbrev=10"], ["--full-index"]):
        for e in (ends, ends[::-1]): both(d, ["diff", "--binary", *f, *e], unpacked=True); both(d, ["diff-tree", "-r", "--binary", *f, *e], unpacked=True)
    top = [subprocess.run(["git", "rev-parse", x], cwd=d, capture_output=True, env=env).stdout.decode().strip() for x in ends]
    for i, f in ((0, []), (1, []), (0, ["--no-renames"]), (1, ["--no-renames"])):
        text = subprocess.run([BGIT, "diff", "--binary", *f, top[i], top[1 - i]], cwd=d, capture_output=True, env=env).stdout
        for start, back in ((i, []), (1 - i, ["-R"])):
            subprocess.run(["git", "checkout", "-q", "-f", "--detach", top[start]], cwd=d, env=env, check=True)
            r = subprocess.run(["git", "apply", "--index", *back], cwd=d, input=text, capture_output=True, env=env); count["paths"] += 1
            if r.returncode or subprocess.run(["git", "diff", "--quiet", top[1 - start]], cwd=d, env=env).returncode: bad("paths", d, "apply of --binary", *f, i, *back, r.stderr[-300:])
    subprocess.run(["git", "checkout", "-q", "-f", "--detach", top[1]], cwd=d, env=env, check=True)
    for i, t in enumerate((first, second)):
        for f, b in t.items(): put(f"{out}/{'one' if i == 0 else 'two'}/{f}", b)
    os.symlink("plain", out + "/one/link"); os.symlink("bin", out + "/two/link"); os.makedirs(out + "/one/x"); put(out + "/one/x/y", b"y\n"); put(out + "/two/x", b"x\n"); os.chmod(out + "/two/plain", 0o755); put(out + "/loose", b"loose\n")
    for w in (["one", "two"], ["one/", "two/"], ["one/plain", "two/plain"], ["one/plain", "two"], ["one", "loose"], ["one", "one"], ["one/plain", "nowhere"], ["/dev/null", "loose"], ["loose", "/dev/null"], ["one", "/dev/null"], [out + "/one", out + "/two"], [out + "/loose", "one/plain"], ["one/bin", "two/bin"], ["one/link", "two/link"], ["one"], ["one", "two", "loose"], ["./one/../loose", "two/plain"], ["one/x", "two/x"]):
        for f in (forms if len(w) == 2 and w[0] in ("one", "one/plain") else forms[:4]) + [["-w", "--exit-code"], ["--quiet"], ["--no-renames", "--name-status"]]: both(out, ["diff", "--no-index", *f, *w])
        both(out, ["diff", *w]); both(out, ["diff", "--no-index", "--binary", *w], unpacked=True)
    both(out, ["diff", "--no-index", "-", "loose"], b"loose\nstdin\n"); both(out, ["diff", "--no-index", "loose", "-"], b"\0"); both(out, ["diff", "--no-index", "-", "one"], b"")
    both(d, ["diff", "plain", out + "/loose"]); both(d, ["diff", "--no-index", "plain", "dir/sp ace"]); both(d + "/dir", ["diff", "--no-index", "../plain", "sp ace"]); subprocess.run(["git", "config", "diff.mnemonicprefix", "true"], cwd=d, env=env); both(d, ["diff", "--no-index", "plain", "dir/sp ace"]); shutil.rmtree(out)


for part in (files, snakes, names, renames, damage, gix, commits, looks, paths):
    if "--only" in sys.argv and part.__name__ not in sys.argv[sys.argv.index("--only") + 1:]: continue
    part(); print(part.__name__, "done,", len(fails), "failed so far", flush=True)
print("comparisons:", count, "total", sum(count.values())); print(f"{len(fails)} failed"); sys.exit(bool(fails))
