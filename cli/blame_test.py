#!/usr/bin/env python3
"""blame and annotate, each with git and with bgit: stdout byte for byte and the exit code. Random histories (blame/tests/fuzzrepo.py, and changes of our own in the worktree
and the index), hand-made cases, and files of the repository of git. Where git's choice among several origins is not known (-M, -C, --ignore-rev), another answer than git's
only counts as failed if it breaks the rules of blame/NOTES.md, and the share of equal lines is told. Run: python3 -I cli/blame_test.py [--quick] [--no-build] [--only SECTION] [--seeds FROM:TO]"""
import os, random, re, shutil, subprocess, sys, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = H + "/work/blame-cli"; WT = os.environ.get("REPOS", "/home/claude/bench/repos") + "/wt"
ARGS = sys.argv[1:]; QUICK = "--quick" in ARGS
BIN = os.environ.get("BGIT", W + "/bgit")
if "BGIT" not in os.environ and "--no-build" not in ARGS:
    os.makedirs(W, exist_ok=True)
    if subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "--db", W + "/db", "-o", BIN], cwd=H).returncode: sys.exit(1)
ENV = {"PATH": os.environ["PATH"], "HOME": W, "TZ": "Asia/Kolkata", "LC_ALL": "C.UTF-8", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_TEST_DATE_NOW": "1750000000",
       "GIT_AUTHOR_NAME": "Ann Author", "GIT_AUTHOR_EMAIL": "ann@x.org", "GIT_COMMITTER_NAME": "Cid", "GIT_COMMITTER_EMAIL": "cid@y.org"}
passed, failed, known = 0, 0, {}
only = ARGS[ARGS.index("--only") + 1] if "--only" in ARGS else None
def section(n): return only in (None, n)
def run(prog, a, d, inp=None, env={}):
    p = subprocess.run([prog, *a], cwd=d, input=inp or b"", capture_output=True, env={**ENV, **env}); return p.returncode, p.stdout, p.stderr
NOW = str(int(time.time()))[:5].encode()
def calm(b):
    """What is not committed has the time of the run."""
    b = re.sub(rb"(author|committer)-time " + NOW + rb"\d+", rb"\1-time NOW", b)
    b = re.sub(rb"((?:Not Committed Yet|External file \(--contents\)|not.committed.yet>)\s+)(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d|\d{10})", rb"\1NOW", b)
    return b
def steps(b):
    """The order in which --incremental tells the lines of one commit is our own: here they are sorted."""
    out, now, key = [], [], None
    for l in b.split(b"\n"):
        if re.match(rb"[0-9a-f]{40} \d+ \d+ \d+$", l) and l[:40] != key: out += sorted(now); now, key = [], l[:40]
        now.append(l)
    return b"\n".join(out + sorted(now))
def check(d, *a, inp=None, env={}, edit=None):
    global passed, failed
    g, b = run("git", a, d, inp, env), run(BIN, a, d, inp, env)
    if b[0] == 128 and b[2].startswith(b"fatal: unsupported:") and g[0] == 0:
        k = "refused: " + re.sub("[0-9a-f]{40}", "ID", b[2].decode(errors="replace").strip()); known[k] = known.get(k, 0) + 1; return b
    if g[0] < 0: g = (128, b"", g[2])  # git crashes on some -L behind the end of the file
    x, y = calm(g[1]), calm(b[1])
    if edit: x, y = edit(x), edit(y)
    if "--incremental" in a: x, y = steps(x), steps(y)
    # The numbers are those of our own work.
    if "--show-stats" in a: x, y = (re.sub(rb"(?m)^(num [a-z ]+): \d+$", rb"\1: N", q) for q in (x, y))
    if g[0] == b[0] and x == y and (g[0] == 0 or b[2]): passed += 1
    else:
        failed += 1
        if failed <= 25:
            l1, l2 = x.split(b"\n"), y.split(b"\n"); i = next((i for i in range(min(len(l1), len(l2))) if l1[i] != l2[i]), min(len(l1), len(l2)))
            print(f"FAILED in {d}: {' '.join(a)}\n  exit {g[0]} {b[0]}, line {i + 1}: git  {b' | '.join(l1[i:i + 2])[:200]}\n  {'':20} bgit {b' | '.join(l2[i:i + 2])[:200]}\n  git: {g[2][:150]} bgit: {b[2][:150]}")
    return g
def git(d, *a, inp=None, env={}, ok=True):
    r = run("git", a, d, inp, env)
    if ok and r[0]: sys.exit(f"git {a}: {r[2]}")
    return r[1]
def fresh(name):
    d = f"{W}/{name}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); git(d, "init", "-q", "-b", "m"); return d
def put(d, f, text):
    p = f"{d}/{f}"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(text if isinstance(text, bytes) else text.encode())
CLOCK = [1700000000]
def commit(d, msg="x", step=100, zone="+0130", **env):
    CLOCK[0] += step; git(d, "add", "-A"); w = f"{CLOCK[0]} {zone}"
    git(d, "commit", "-q", "--allow-empty", "--allow-empty-message", "-m", msg, env={"GIT_AUTHOR_DATE": w, "GIT_COMMITTER_DATE": f"{CLOCK[0]} -0200", **env})
# ---- -M, -C and --ignore-rev: the same as git, or else right by the rules ----
SHARE = {}
MARKS = ["-c", "blame.markUnblamableLines=true", "-c", "blame.markIgnoredLines=true"]
def origins(prog, d, *a):
    """For each line its marks, commit, path and number there, and its text."""
    e, out, err = run(prog, [*MARKS, "blame", "-l", "-n", "-f", "-s", *a], d); r = []
    for l in out.split(b"\n")[:-1]:
        m = re.match(rb"\^?([*?]*)([0-9a-f]+) (.*?) +(\d+) +\d+\) ?(.*)$", l, re.S); r.append((m[1], m[2], m[3].decode(errors="replace"), int(m[4]), m[5]))
    return e, r, err
class Texts:
    """The lines of files at commits, without line ends."""
    def __init__(s, d): s.d = d; s.p = subprocess.Popen(["git", "cat-file", "--batch"], cwd=d, env=ENV, stdin=subprocess.PIPE, stdout=subprocess.PIPE); s.known = {}
    def of(s, commit, path):
        k = commit, path
        if k not in s.known:
            s.p.stdin.write(f"{commit}:{path}\n".encode()); s.p.stdin.flush(); h = s.p.stdout.readline().split()
            if h[-1] == b"missing": s.known[k] = None
            else: v = s.p.stdout.read(int(h[2])).split(b"\n"); s.p.stdout.read(1); s.known[k] = v[:-1] if v[-1] == b"" else v
        return s.known[k]
    def close(s): s.p.stdin.close(); s.p.wait()
def weight(l): return len(re.findall(rb"[A-Za-z0-9]", l))
def squeezed(l, white): return re.sub(rb"[ \t\n\v\f\r]", b"", l) if white else l
def block(run_, old, white):
    """The heaviest block that two lists of lines share, by trying all places."""
    best = 0; a = [squeezed(x, white) for x in run_]; b = [squeezed(x, white) for x in old]
    for shift in range(-len(a) + 1, len(b)):
        w = 0
        for i in range(max(0, -shift), min(len(a), len(b) - shift)):
            w = w + weight(a[i]) if a[i] == b[i + shift] else 0
            best = max(best, w)
    return best
def like(kind, d, tx, *a, rules=None):
    """`a` in both. Lines that are not where git says are checked with `rules`, a function of what bgit shows; without one the lines only have to be at the place that is named."""
    global passed, failed
    g, b = origins("git", d, *a), origins(BIN, d, *a); why = None
    if g[0] or b[0] or len(g[1]) != len(b[1]): why = f"exit {g[0]} {b[0]}, lines {len(g[1])} {len(b[1])}, {b[2][:200]}"
    else:
        n = SHARE.setdefault(kind, [0] * 6); same = sum(x == y for x, y in zip(g[1], b[1])); n[0] += len(g[1]); n[1] += same; n[2] += 1; n[3] += same == len(g[1])
        rest = [x for i, x in enumerate(a) if x[:2] not in ("-M", "-C") and x != "--ignore-rev" and (not i or a[i - 1] != "--ignore-rev")]
        for x, y, z in zip(g[1], b[1], origins(BIN, d, *rest)[1]):
            if x != z or y != z: n[4] += 1; n[5] += x == y
        if g[1] != b[1]:
            white = "-w" in a
            for i, (mark, c, f, k, text) in enumerate(b[1]):
                v = tx.of(c.decode(), f)
                if v is None or k > len(v): why = f"line {i + 1}: {c.decode()} has no line {k} of {f}"; break
                if b"?" not in mark and squeezed(v[k - 1], white) != squeezed(text, white): why = f"line {i + 1} is not line {k} of {f} in {c.decode()}"; break
        if not why and rules: why = rules(b[1])
    if why is None: passed += 1
    else:
        failed += 1
        if failed <= 25: print(f"FAILED in {d}: {' '.join(a)}\n  {why}")
def hop(d, tx, c, up, f, o):
    """The rules of -M and -C for one commit `c` and its parent `up`."""
    m, w = 20, 40; depth = 0; white = "-w" in o
    for x in o:
        if x.startswith("-M"): m = int(x[2:] or 20)
        if x.startswith("-C"): w = int(x[2:] or w); depth += 1
    def rules(b):
        plain = origins(BIN, d, *[x for x in o if x[:2] not in ("-M", "-C")], f"{up}..{c}", "--", f)[1]
        for i in range(len(b)):
            # What the options moved is in blocks that are heavy enough.
            if b[i][1:4] == plain[i][1:4]: continue
            if i and b[i - 1][1:4] == (b[i][1], b[i][2], b[i][3] - 1) and b[i - 1][1:4] != plain[i - 1][1:4]: continue
            j = i; n = 0
            while j < len(b) and b[j][1:4] == (b[i][1], b[i][2], b[i][3] + j - i) and b[j][1:4] != plain[j][1:4]: n += weight(b[j][4]); j += 1
            if n < (m if b[i][2] == plainpath else w): return f"the block at line {i + 1} has only {n}"
        # And what is left has no such block.
        others = []
        if depth:
            diff = git(d, "diff-tree", "-r", "--no-renames", "--name-status", "-z", up, c).decode().split("\0")[:-1]; others = [q for s, q in zip(diff[::2], diff[1::2]) if s != "A"]
            if depth > 2 or (depth > 1 and tx.of(up, f) is None): others = git(d, "ls-tree", "-r", "--name-only", "-z", up).decode().split("\0")[:-1]
        i = 0
        while i < len(b):
            j = i + 1
            if not up.startswith(b[i][1].decode()):
                while j < len(b) and b[j][1:4] == (b[i][1], b[i][2], b[i][3] + j - i): j += 1
                run_ = [x[4] for x in b[i:j]]
                if tx.of(up, plainpath) and block(run_, tx.of(up, plainpath), white) >= m: return f"lines {i + 1} to {j} have a block that is in the file before"
                for q in others:
                    if q != plainpath and block(run_, tx.of(up, q), white) >= w: return f"lines {i + 1} to {j} have a block that is in {q} before"
            i = j
    plainpath = f
    if tx.of(up, f) is None:
        for x in origins(BIN, d, f"{up}..{c}", "--", f)[1]:
            if x[2] != f: plainpath = x[2]
    return rules
def blocks_repo(seed):
    """A history in which blocks move and are copied within and between files."""
    r = random.Random(seed); d = fresh("blocks"); n = [0]
    def new(k):
        out = []
        for _ in range(k): n[0] += 1; out.append(r.choice([f"\tvalue_{n[0]} = call({n[0]}, {r.randrange(99)});\n", f"text {n[0]} of it\n", f"  x{n[0]}\n", "}\n", "\n", "\treturn 0;\n", "\tbreak;\n", "{\n"]))
        return out
    files = {f: new(r.randrange(12, 40)) for f in ("a.c", "b.c", "d/c.c")}
    for f, l in files.items(): put(d, f, "".join(l))
    commit(d, "base")
    for i in range(r.randrange(3, 7)):
        for _ in range(r.randrange(1, 4)):
            fs = sorted(files); f = r.choice(fs); g = r.choice([f, f, *fs]); l = files[f]
            if len(l) < 4: continue
            i0 = r.randrange(len(l) - 2); b = l[i0:i0 + r.randrange(2, 14)]; k = r.random()
            if k < 0.5: del l[i0:i0 + len(b)]
            if k > 0.8: b = [("\t" + x if x.strip() else x) for x in b] if r.random() < 0.5 else [x for x in b if r.random() < 0.8]
            if r.random() < 0.3: b.insert(r.randrange(len(b) + 1), new(1)[0])
            if r.random() < 0.15: g = f"new{i}.c"; files.setdefault(g, new(r.randrange(0, 6)))
            at = r.randrange(len(files[g]) + 1); files[g][at:at] = b
        f = r.choice(sorted(files)); at = r.randrange(len(files[f]) + 1); files[f][at:at + r.randrange(3)] = new(r.randrange(1, 4))
        if r.random() < 0.15 and len(files) > 2: f = r.choice(sorted(files)); files["r" + f.replace("/", "")] = files.pop(f); os.path.exists(f"{d}/{f}") and os.remove(f"{d}/{f}")
        for f, l in files.items(): put(d, f, "".join(l))
        commit(d, f"c{i}")
    return d, r
def numbered(a, b, word="line"): return "".join(f"{word} {i} of the text\n" for i in range(a, b + 1))
OUT = [["-s"], ["-p"], ["--line-porcelain"], ["--incremental"], ["-n", "-f"], ["-c"], ["-e", "-t"], ["-l", "-b"], ["--root"], ["-s", "--abbrev=5"], ["--show-stats"], ["--color-lines"], ["--color-by-age"], ["--root", "-b", "-n"], ["--date=short"], ["--date=relative"], ["-p", "--root"], ["--no-abbrev", "-s"], ["-c", "-b", "-l", "-e"], ["--porcelain", "--incremental"]]

def fuzz(seed):
    r = random.Random(seed * 7919); d = f"{W}/fuzz"; shutil.rmtree(d, ignore_errors=True)
    p = subprocess.run([sys.executable, "-I", H + "/blame/tests/fuzzrepo.py", d, str(seed)], env=ENV, capture_output=True)
    if p.returncode: sys.exit(p.stderr)
    files = git(d, "ls-files", "-z").decode().split("\0")[:-1]; revs = git(d, "rev-list", "--all").decode().split()
    when = {l.split()[0]: (int(l.split()[1]), l.split()[2:]) for l in git(d, "log", "--all", "--format=%H %ct %P").decode().splitlines()}
    skewed = any(when[p][0] > t for t, ps in when.values() for p in ps)
    def some():
        a = []
        for _ in range(r.choice([0, 1, 1, 2, 3])):
            a += r.choice([["-w"], ["--first-parent"], ["--minimal"], ["-L", f"{r.randrange(1, 30)},+{r.randrange(1, 20)}"], ["-L", f"/word{r.randrange(9)}/,{r.choice(['+3', '-3', '/x/', ''])}"], ["--since=1700000%03d" % r.randrange(900)], ["--indent-heuristic"], ["--no-indent-heuristic"], ["--patience"], ["--diff-algorithm=histogram"], *OUT])
        return a
    for f in files:
        check(d, "blame", "-s", f); check(d, "blame", "-p", f)
        for _ in range(1 if QUICK else 4): check(d, "blame", *some(), f)
    for _ in range(6 if QUICK else 20):
        v = r.choice(revs); fs = git(d, "ls-tree", "-r", "--name-only", v).decode().split("\n")[:-1]; f = r.choice(fs)
        how = r.choice([[v], [v], [f"{r.choice(revs)}..{v}"], [f"^{r.choice(revs)}", v], [f"^{r.choice(revs)}"], [f"{r.choice(revs)}.."]])
        # With wrong dates git does not always know what is behind the end of a range.
        if len(how[0]) > 40 and skewed: how = [v]
        check(d, "blame", *some(), *how, "--", f)
    tx = None
    for _ in range(4 if QUICK else 12):
        v = r.choice(revs); fs = git(d, "ls-tree", "-r", "--name-only", v).decode().split("\n")[:-1]; f = r.choice(fs); old = r.choice(git(d, "rev-list", v).decode().split())
        check(d, "blame", "--reverse", *some(), r.choice([f"{old}..{v}", f"{old}..{v}", old]), "--", f)
        tx = tx or Texts(d); like("--ignore-rev, random", d, tx, *r.choice([[], [], ["-w"], ["-M5"]]), *[x for _ in range(r.randrange(1, 4)) for x in ("--ignore-rev", r.choice(revs))], v, "--", f)
    if tx: tx.close()
    # Not committed: edits, renames in the index, files added and taken away, a merge that is not finished.
    if len(revs) > 3 and r.random() < 0.6:
        git(d, "reset", "-q", "--hard"); git(d, "merge", "-q", "--no-commit", r.choice(revs), ok=False)
    for f in git(d, "ls-files", "-z").decode().split("\0")[:-1]:
        q = f"{d}/{f}"
        if not os.path.isfile(q) or r.random() < 0.3: continue
        k = r.random(); l = open(q, "rb").read().splitlines(True)
        if k < 0.5 and l: l[r.randrange(len(l))] = b"changed\n"; l.insert(r.randrange(len(l)), b"new here\n"); open(q, "wb").write(b"".join(l))
        elif k < 0.8: os.rename(q, q + "-new")
        if r.random() < 0.6: git(d, "add", "-A", ok=False)
    for f in sorted(set(git(d, "ls-files", "-z").decode().split("\0")[:-1])): check(d, "blame", "-s", f); check(d, "blame", *some(), f)

if section("options"):
    d = fresh("options"); put(d, "f", numbered(1, 12)); commit(d, "one\nsecond line\n\nbody"); put(d, "f", numbered(1, 12).replace("line 5 ", "five ")); commit(d, "two", GIT_AUTHOR_NAME="日本 太郎", GIT_AUTHOR_EMAIL="t@jp")
    git(d, "mv", "f", "g h"); put(d, "g h", numbered(1, 14).replace("line 5 ", "five ").replace("line 9 ", "nine ")); commit(d, "", GIT_AUTHOR_NAME="Jörg", zone="-0800"); put(d, "ä\tq", numbered(1, 3)); commit(d, "\n\n  odd  \nx", GIT_AUTHOR_NAME="A Very Long Name Of Someone")
    for o in OUT + [[]]:
        check(d, "blame", *o, "g h"); check(d, "annotate", *o, "g h"); check(d, "blame", *o, "HEAD~2", "f"); check(d, "blame", *o, "ä\tq"); check(d, "blame", *o, "HEAD~2..", "--", "g h")
    for x in ("relative", "short", "human", "default", "rfc", "rfc2822", "raw", "unix", "iso", "iso8601", "iso-strict", "local", "iso-local", "short-local", "relative-local", "default-local", "raw-local", "format:%Y%m", "format:", "format:%H:%M:%S on %d.%m.%Y", "format:日", "format:日日日日日日", "format:é%Y", "format-local:%c", "bogus", "auto:short"):
        check(d, "blame", "--date=" + x, "g h"); check(d, "blame", "-c", "--date=" + x, "g h"); check(d, "-c", "blame.date=" + x, "blame", "g h"); check(d, "blame", "-t", "--date=" + x, "g h")
    for a in range(0, 45, 3 if QUICK else 1): check(d, "blame", f"--abbrev={a}", "g h"); check(d, "-c", f"core.abbrev={a}", "blame", "g h"); check(d, "blame", "-b", "-s", f"--abbrev={a}", "g h")
    for s in ("blame.showRoot", "blame.blankBoundary", "blame.showEmail"):
        for v in ("true", "false"):
            for o in ([], ["-b"], ["--root"], ["--no-root"], ["-e"], ["--no-show-email"], ["-c"]): check(d, "-c", f"{s}={v}", "blame", *o, "g h")
    for s in ("blame.coloring=repeatedLines", "blame.coloring=highlightRecent", "blame.coloring=none", "color.blame.repeatedLines=red bold", "color.blame.highlightRecent=red,2 years ago,green,1 month ago,blue", "color.blame.highlightRecent=red", "core.abbrev=no", "core.abbrev=auto", "core.abbrev=12", "log.date=short", "diff.algorithm=patience", "core.quotePath=false"):
        for o in ([], ["--color-lines"], ["--color-by-age"], ["--color-lines", "--color-by-age"], ["-c", "--color-lines"], ["-p", "--color-lines"], ["-c", "--color-by-age"], ["-p"]): check(d, "-c", s, "blame", *o, "g h"); check(d, "-c", s, "blame", *o, "ä\tq")
    for a in (["g h", "HEAD"], ["HEAD", "g h"], ["--", "g h", "HEAD"], ["--", "HEAD", "g h"], ["HEAD", "--", "g h"], ["g h", "--", "HEAD"], ["HEAD", "HEAD~1", "--", "g h"], ["f"], ["HEAD~2", "f"], ["HEAD~2", "g h"], ["no"], ["HEAD", "no"], ["nope", "--", "g h"], [], ["--"], ["a", "b", "c"], ["--bogus", "g h"], ["HEAD", "--", "g h", "f"], ["HEAD:g h"], ["HEAD^{tree}", "--", "g h"], ["HEAD~1", "HEAD~1", "--", "g h"], ["HEAD..HEAD", "--", "g h"], ["HEAD...HEAD~2", "--", "g h"], ["^HEAD~2", "HEAD", "g h"], ["HEAD^!", "--", "g h"], ["./g h"], ["HEAD~3..HEAD~1", "--", "g h"]):
        for o in ([], ["-p"]): check(d, "blame", *o, *a)
    check(d + "/.git", "blame", "HEAD", "g h"); check(d + "/.git", "blame", "g h")
    put(d, ".mailmap", "Ann New <ann@new> <ann@x.org>\n<jp@new> <t@jp>\nCid New <cid@y.org>\n")
    for o in OUT + [[]]: check(d, "blame", *o, "g h")
    os.makedirs(d + "/sub"); put(d, "sub/z", "1\n2\n"); commit(d, "sub"); check(d + "/sub", "blame", "z"); check(d + "/sub", "blame", "../g h"); check(d + "/sub", "blame", "-f", "HEAD", "--", "../g h"); check(d + "/sub", "blame", "HEAD", "sub/z"); check(d, "blame", "sub"); check(d, "blame", "HEAD", "--", "sub");
    for v in ("", "a\n", "no newline", "\n\n\n", "a\0b\n\0", "\r\na\r\n"): put(d, "e", v); commit(d, "e"); [check(d, "blame", *o, "e") for o in ([], ["-p"], ["-w"], ["--incremental"])]
if section("ranges"):
    d = fresh("ranges"); put(d, "f.c", "#include <a>\n\n/* comment a */\nint alpha(int x)\n{\n\treturn x;\n}\n\n/* comment b */\nstatic void beta(void)\n{\n\talpha(1);\n\ta/b\n}\n\nint alpha2(int y)\n{\n\treturn 2;\n}\n"); commit(d); put(d, "f.c", open(d + "/f.c").read().replace("return x", "return x + 1").replace("a/b", "a / b;\n\tmore();")); commit(d); shutil.copy(d + "/f.c", d + "/f.txt"); put(d, "e", ""); put(d, "one", "x"); put(d, ".gitattributes", "f.c diff=cpp\nz.x diff=mine\n"); put(d, "z.x", "= a\n1\n= b\n2\n"); git(d, "config", "diff.mine.xfuncname", "^= .*"); commit(d)
    L = ["/alpha/", "/alpha/,/alpha/", "/alpha/,/}/", "6,/}/", "7,/}/", "/alpha/,+2", "/alpha/,-2", ":alpha", ":beta", ":alpha2", ":alpha(", ":alpha\\|beta", ":^int", "/a\\/b/,+1", ",", "", "3,,", "3x", "/zz", "/a/x", "5,+", "5,-", "5,+1000", "5,-1000", "19,30", "20", "21", "20,30", "30,20", "19", "/ALPHA/", "/^$/,+1", "/^{/,/^}$/", "/}$/,/^/", "1,0", "0", "0,3", "1,-1", "5,-0", "5,+0", "+3", "+3,5", ":", ":alpha:", ":alpha,5", "^5", "5,^/a/", "99,2", "2,/zzz/", "/x+/,+1", "/x\\+/,+1", "/(int x)/,+1", "$", "-1,3", "1,2,3", " 4 , 6", ",4", ",+4", ",+1", ",+2", "/^$/", "4,/^$/", ",/beta/", ",-3", "4,", "^/alpha/", "^:alpha", "^:beta", "/[/", ":[", "/.*x/", "//", "2,2", "1", "12,3", ":= b", "/a.b/,/m[o]re/", "3,/^$/"]
    for f in ("f.c", "f.txt", "e", "one", "z.x"):
        for x in L: check(d, "blame", "-s", "-L", x, f)
        r = random.Random(5)
        for _ in range(60 if QUICK else 600): a = []; [a.extend(["-L", r.choice(L)]) for _ in range(r.randrange(2, 5))]; check(d, "blame", r.choice(["-s", "-p", "-n", "--incremental"]), *a, f)
    check(d, "blame", "-L2,3", "HEAD~2", "f.c"); check(d, "blame", "-L", ":alpha", "HEAD~1", "f.c"); check(d, "blame", "f.c", "-L"); check(d, "blame", "-L2,3", "-L", "5", "--since=1700000200", "f.txt")
if section("worktree"):
    d = fresh("worktree"); put(d, "f", numbered(1, 30)); put(d, "k", "keep\n"); commit(d); put(d, "f", numbered(1, 30).replace("line 3 ", "three ")); commit(d)
    def all_of(f, *more):
        for o in ([], ["-p"], ["--incremental"], ["-s", "-n"], ["-c"], ["-e"], ["--line-porcelain"], ["--since=2099-01-01"], ["-t"], ["-w"], ["-b"], ["HEAD", "--"], ["HEAD..", "--"], ["HEAD~1..", "--"], ["^HEAD~1", "--"], ["--show-stats"], *more): check(d, "blame", *o, f)
    put(d, "f", numbered(1, 31).replace("line 7 ", "seven ")); all_of("f"); git(d, "add", "f"); all_of("f"); git(d, "mv", "f", "g"); all_of("g"); all_of("f"); git(d, "reset", "-q"); all_of("g"); git(d, "add", "-N", "g"); all_of("g"); git(d, "add", "-A"); all_of("g"); put(d, "g", "all new\n"); all_of("g"); os.remove(d + "/g"); all_of("g")
    git(d, "reset", "-q", "--hard"); os.remove(d + "/f"); os.symlink("target", d + "/f"); all_of("f"); os.remove(d + "/f"); os.mkdir(d + "/f"); all_of("f"); os.rmdir(d + "/f"); git(d, "reset", "-q", "--hard")
    put(d, "f", numbered(1, 30).replace("line", "  line ")); all_of("f", ["-w", "-p"], ["-w", "HEAD~1", "--"]); os.chmod(d + "/f", 0o755); all_of("f"); git(d, "checkout", "-q", "f")
    for x, t in (("-", numbered(5, 9)), ("k", None), ("no", None), ("-", numbered(1, 30)), ("-", "")):
        for o in ([], ["-p"], ["HEAD~1"], ["-s", "HEAD"]): check(d, "blame", *o, "--contents", x, "--", "f", inp=t and t.encode())
    # a merge in the works
    git(d, "checkout", "-q", "-b", "s", "HEAD~1"); put(d, "f", numbered(1, 30).replace("line 3 ", "drei ").replace("line 20 ", "zwanzig ")); put(d, "n", numbered(40, 60)); commit(d, "side"); git(d, "checkout", "-q", "m"); put(d, "f", numbered(0, 30)); commit(d, "main")
    git(d, "merge", "s", ok=False); all_of("f"); all_of("n"); git(d, "add", "f"); all_of("f"); put(d, "n", numbered(41, 62)); all_of("n"); git(d, "mv", "n", "n2"); all_of("n2"); commit(d, "merged"); all_of("f"); all_of("n2")
    git(d, "checkout", "-q", "--orphan", "fresh"); check(d, "blame", "f"); check(d, "blame", "HEAD", "--", "f"); check(d, "blame", "m", "--", "f")
if section("ignore"):
    d = fresh("ignore"); put(d, "z", "z\n"); commit(d, "root"); put(d, "f", "a\nb\nc\n"); commit(d, "made"); put(d, "f", "a\nb\nadded\nc\nadded\n"); commit(d, "added"); a = git(d, "rev-parse", "HEAD").decode().strip(); git(d, "mv", "f", "g"); put(d, "g", "0\n" + open(d + "/g").read()); commit(d, "moved"); put(d, "z", "z\ny\n"); commit(d, "other"); os.mkdir(d + "/s"); git(d, "tag", "-m", "x", "tag", a)
    put(d, "g", open(d + "/g").read().replace("added", "new")); commit(d, "added is gone")  # what it added is not left, so that it can be ignored
    M = ["-c", "blame.markUnblamableLines=true"]
    for o in OUT + [[]]:
        if "--show-stats" in o: continue
        for i in ([a], [a, "HEAD~1"], ["HEAD~3"], ["HEAD"], ["tag"], ["nope"], [a, "HEAD~3", "HEAD~4"]):
            v = [x for k in i for x in ("--ignore-rev", k)]; check(d, *M, "blame", *o, *v, "g"); check(d, "blame", *o, *v, "g")
        check(d, *M, "blame", *o, "--ignore-rev", "HEAD~4", "z")
    for t in (a + "\n", f"# c\n\n  {a}  \n", a + " # x\n", a[:10] + "\n", "01" * 20 + "\n", "junk\n", a, a.upper() + "\n", git(d, "rev-parse", "HEAD^{tree}").decode(), ""):
        put(d, "list", t)
        for x in (["--ignore-revs-file", "list"], ["--ignore-revs-file=list", "--ignore-revs-file="], ["--ignore-revs-file=list", "--no-ignore-revs-file"], ["--ignore-revs-file=", "--ignore-revs-file=list"]): check(d, *M, "blame", *x, "g"); check(d, *M, "-c", "blame.ignoreRevsFile=list", "blame", *x, "g"); check(d + "/s", *M, "blame", *x, "../g")
        check(d, *M, "-c", "blame.ignoreRevsFile=list", "blame", "g"); check(d, *M, "-c", "blame.ignoreRevsFile=no", "blame", "g"); check(d, "blame", "--ignore-revs-file=no", "g")
if section("filters"):
    d = fresh("filters"); body = "a\r\nb\r\nc\r\n"
    for name, conf, attr in (("plain", [], ""), ("auto", [("core.autocrlf", "true")], ""), ("input", [("core.autocrlf", "input")], ""), ("text", [], "* text\n"), ("textauto", [], "* text=auto\n"), ("eol", [], "* eol=crlf\n"), ("off", [("core.autocrlf", "true")], "* -text\n"), ("ident", [], "* ident\n"), ("filter", [("filter.up.clean", "tr a-z A-Z"), ("filter.up.smudge", "tr A-Z a-z")], "* filter=up\n"), ("enc", [], "f working-tree-encoding=UTF-16LE\n"), ("both", [("core.autocrlf", "true"), ("filter.up.clean", "tr a-z A-Z")], "f filter=up\n"), ("safe", [("core.autocrlf", "true"), ("core.safecrlf", "true")], "")):
        for old in (body, body.replace("\r", ""), "$Id$\nx\n", "a\0\r\nb\r\n"):
            d = fresh("filters"); put(d, "f", old); commit(d); put(d, "f", old + "d\n"); commit(d)
            for k, v in conf: git(d, "config", k, v)
            put(d, ".gitattributes", attr); git(d, "add", ".gitattributes")
            for new in (old, body, body.replace("\r", "") + "$Id: abc $\n", body + "e\n", "a\r\nb\n", old + "é\r\n"):
                put(d, "f", new.encode("utf-16le") if name == "enc" else new); check(d, "blame", "f"); check(d, "blame", "-p", "f"); check(d, "blame", "-w", "f"); check(d, "blame", "HEAD", "--", "f")
            os.remove(d + "/.gitattributes"); check(d, "blame", "f")
if section("merges"):
    # which parent takes what: equal files under the same and under other names, on both sides
    for i in range(40 if QUICK else 300):
        r = random.Random(i); d = fresh("merges"); base = numbered(1, r.choice([12, 30])); put(d, "f", base); put(d, "other", numbered(100, 130)); commit(d, "base")
        def change(t): l = t.splitlines(True); [l.__setitem__(r.randrange(len(l)), f"new {r.randrange(4)}\n") if r.random() < 0.7 else l.insert(r.randrange(len(l)), f"more {r.randrange(4)}\n") for _ in range(r.randrange(1, 4))]; return "".join(l)
        for b in ("a", "b", "c")[:r.choice([2, 2, 3])]:
            git(d, "checkout", "-q", "-b", b, "m"); k = r.choice(["edit", "move", "move edit", "none", "copy", "gone", "swap"]); t = open(d + "/f").read(); n = r.choice(["g", "h", "dir/f"])
            if "move" in k: os.makedirs(d + "/dir", exist_ok=True); git(d, "mv", "f", n)
            if "edit" in k: put(d, n if "move" in k else "f", change(t))
            if k == "copy": put(d, n, change(t))
            if k == "gone": os.remove(d + "/f")
            if k == "swap": os.rename(d + "/f", d + "/t"); os.rename(d + "/other", d + "/f"); os.rename(d + "/t", d + "/other")
            commit(d, b, step=r.choice([0, 100, -50]))
        tree = {}
        for b in git(d, "for-each-ref", "--format=%(refname:short)", "refs/heads").decode().split():
            for f in git(d, "ls-tree", "-r", "--name-only", b).decode().split("\n")[:-1]: tree.setdefault(f, []).append(git(d, "show", f"{b}:{f}").decode())
        git(d, "read-tree", "--empty"); git(d, "clean", "-dfxq"); parts = sorted(tree)
        for f in parts:
            t = r.choice(tree[f] + [x for v in tree.values() for x in v]); put(d, f, change(t) if r.random() < 0.3 else t)
        git(d, "add", "-A"); t = git(d, "write-tree").decode().strip(); ps = git(d, "for-each-ref", "--format=%(objectname)", "refs/heads/a", "refs/heads/b", "refs/heads/c").decode().split(); r.shuffle(ps); CLOCK[0] += 100
        c = git(d, "commit-tree", t, *[x for q in ps for x in ("-p", q)], "-m", "merge", env={"GIT_AUTHOR_DATE": f"{CLOCK[0]} +0000", "GIT_COMMITTER_DATE": f"{CLOCK[0]} +0000"}).decode().strip()
        for f in parts:
            for o in (["-s", "-f"], ["-p"], ["--incremental"], ["--first-parent", "-s"], ["--show-stats"]): check(d, "blame", *o, c, "--", f)
if section("textconv"):
    d = fresh("textconv"); git(d, "config", "diff.up.textconv", "tr a-m A-M <"); git(d, "config", "diff.cut.textconv", "sed 's/ of.*//'"); git(d, "config", "diff.bad.textconv", "false"); put(d, ".gitattributes", "*.u diff=up\n*.c diff=cut\n*.b diff=bad\nf diff=other\n")
    for n in ("a.u", "a.c", "f", "x y'.u", "a.b", "k.u"): put(d, n, numbered(1, 12) + n)
    commit(d)
    for n in ("a.u", "a.c", "f", "x y'.u"): put(d, n, numbered(1, 14).replace("line 3 of the", "line 3 of a").replace("line 5 ", "LINE 5 "))
    commit(d); git(d, "mv", "a.u", "b.u"); git(d, "mv", "k.u", "k.c"); commit(d); put(d, "b.u", open(d + "/b.u").read().replace("line 9 ", "line 99 ").replace("text", "TEXT")); os.symlink("a line of", d + "/l.u"); commit(d)
    for dirty in (False, True):
        if dirty: put(d, "b.u", open(d + "/b.u").read() + "more of it\n"); put(d, "a.c", numbered(0, 14)); put(d, "a.b", "x\n"); git(d, "mv", "x y'.u", "z.u")
        for n in ("a.c", "b.u", "f", "x y'.u", "l.u", "a.b", "z.u"):
            for o in ([], ["-p"], ["-w"], ["--no-textconv"], ["--no-textconv", "--textconv"], ["HEAD", "--"], ["HEAD~2", "--"], ["-L/line 9/,+2"], ["-L:line"], ["--reverse", "HEAD~3", "--"], ["--incremental"]): check(d, "blame", *o, n)
    # An equal file that moved to a path with another driver: each version is converted by its own path here, git does otherwise. So only the text has to be git's.
    check(d, "blame", "k.c", edit=lambda b: re.sub(rb"(?m)^.*?\) ", b"", b))
if section("rules"):
    # The rules of blame/NOTES.md: for each a history where another rule would give other commits, and which ones git shows.
    def shows(d, want, *a):
        """`want` has the subject of the commit of each line; git must say so, and bgit the same as git."""
        global passed, failed
        got = [l[8:].decode() for l in git(d, "blame", "--line-porcelain", *a).split(b"\n") if l.startswith(b"summary ")]
        got = ["-" if x.startswith("Version of ") else x for x in got]
        if got == want.split(): passed += 1
        else: failed += 1; print(f"FAILED rule in {d}: {a}: git shows {got}, expected {want}")
        for o in ([], ["-p"], ["-s", "-f"]): check(d, "blame", *o, *a)
    BASE = numbered(1, 12); NEW = "the same new line\n"
    def merge(first, second, result, base={"f": BASE}):
        """Two sides `one` and `two` of `base`, and their merge; `None` takes a file away."""
        d = fresh("rules")
        def files(x):
            for n, t in x.items():
                p = f"{d}/{n}"
                if os.path.lexists(p): os.remove(p)
                if isinstance(t, tuple): os.symlink(t[0], p)
                elif t is not None: put(d, n, t)
        files(base); commit(d, "base")
        for b, x in (("one", first), ("two", second)): git(d, "checkout", "-q", "-b", b, "m"); files(x); commit(d, b)
        git(d, "checkout", "-q", "one"); git(d, "merge", "-q", "--no-commit", "-s", "ours", "two"); files({n: None for n in git(d, "ls-files").decode().split()}); files(result); commit(d, "merge"); return d
    A, B = NEW + BASE, NEW + BASE + "two only\n"; b12 = "base " * 12
    # 1a. an equal file takes all lines, even if an earlier parent has the line too
    shows(merge({"f": A}, {"f": B}, {"f": B}), "two " + b12 + "two", "f")
    # 1b. of two equal files the first parent's
    shows(merge({"f": A}, {"f": A}, {"f": A}), "one " + b12, "f")
    # 1c. equal at the same path comes before equal at another, whatever the order of the parents
    shows(merge({"f": None, "g": A}, {"f": A}, {"f": A}), "two " + b12, "f"); shows(merge({"f": A}, {"f": None, "g": A}, {"f": A}), "one " + b12, "f")
    # 1d. equal at another path comes before a changed file at the same
    shows(merge({"f": A}, {"f": None, "g": B}, {"f": B}), "two " + b12 + "two", "f")
    # 2a. without an equal file the parents take lines in their order
    shows(merge({"f": A}, {"f": B}, {"f": B + "last\n"}), "one " + b12 + "two merge", "f"); shows(merge({"f": B}, {"f": A}, {"f": B + "last\n"}), "one " + b12 + "one merge", "f")
    # 2b. also if the first has the file at another path
    shows(merge({"f": None, "g": A}, {"f": B}, {"f": B + "last\n"}), "one " + b12 + "two merge", "f")
    # 3. a link at the path has no lines for the file, and then no other file is looked for
    shows(merge({"f": ("x",), "g": A}, {"f": ("x",)}, {"f": A}), "merge " * 13, "f")
    # What is not committed (`-`)
    def two(): d = fresh("rules"); put(d, "f", BASE); commit(d, "base"); put(d, "f", BASE + "more\n"); commit(d, "more"); return d
    # 4a. a file without changes shows no more than HEAD; a changed line is not committed
    d = two(); shows(d, b12 + "more", "f"); put(d, "f", BASE + "more\n" + NEW); shows(d, b12 + "more -", "f"); shows(d, b12 + "more", "HEAD", "--", "f")
    # 4b. what counts is the worktree, not the index
    git(d, "add", "f"); put(d, "f", BASE + "more\n"); shows(d, b12 + "more", "f")
    # 4c. a file that moved is followed if the index has the move, and not as long as the index has the old path
    d = two(); git(d, "mv", "f", "g"); shows(d, b12 + "more", "g"); put(d, "g", BASE + "more\n" + NEW); shows(d, b12 + "more -", "g")
    d = two(); os.rename(d + "/f", d + "/g"); git(d, "add", "g"); shows(d, "- " * 13, "g")
    # 4d. in a merge that is not finished the other side has its lines, and without MERGE_HEAD not
    d = merge({"f": A}, {"f": BASE + "two only\n"}, {"f": BASE}); git(d, "reset", "-q", "--hard", "HEAD^1"); git(d, "merge", "-q", "--no-commit", "two"); shows(d, "one " + b12 + "two", "f"); put(d, "f", A + "two only\nmine\n"); shows(d, "one " + b12 + "two -", "f")
    os.remove(d + "/.git/MERGE_HEAD"); shows(d, "one " + b12 + "- -", "f")
    # 4e. it has the time of the run: --since a later one ends there
    shows(two(), "- " * 13, "--since=2099-01-01", "f")
if section("repos"):
    d = fresh("repos"); [(put(d, "dir/f", numbered(1, 10 + i).replace(f"line {i} ", "new ")), commit(d, f"c{i}")) for i in range(1, 7)]; put(d, ".mailmap", "Ann New <ann@x.org>\n"); commit(d, "map")
    git(d, "tag", "-m", "x", "v1", "HEAD~2"); git(d, "branch", "dir/f"); git(d, "update-ref", "refs/remotes/o/x", "HEAD~3")
    for n, a in (("shallow", ["--depth=3", "file://" + d]), ("bare", ["--bare", d])): shutil.rmtree(f"{W}/{n}", ignore_errors=True); git(W, "clone", "-q", *a, f"{W}/{n}")
    git(d, "worktree", "add", "-q", "-f", d + "/linked", "HEAD~1"); put(d, "linked/dir/f", numbered(0, 12))
    for e in (d, W + "/shallow", W + "/bare", d + "/linked", d + "/dir"):
        for o in OUT + [[], ["HEAD", "--"], ["HEAD~1", "--"], ["v1", "--"], ["dir/f", "--"], ["o/x..", "--"], ["v1~1..HEAD", "--"], ["--reverse", "HEAD~2", "--"], ["HEAD~2^!", "--"], ["@{0}", "--"], ["--since=1 day ago"], ["--since=1700000300"], ["-L3", "--first-parent"]]: check(e, "blame", *o, "f" if e.endswith("/dir") else "dir/f")
    # people and dates that are not as they should be
    tree = git(d, "rev-parse", "HEAD^{tree}").decode().strip(); up = None
    for i, who in enumerate((" <x@y> 1700000000 +0000", "A <> 1700000100 -0000", "A  B <a b@c> 5 +0000", "Z <z@z> 99999999999 +1400", "Q. \"R\" <q@r> 1700000300 -1130", "T <t@t> 1700000400 +0545", "\u00e9\u0301 <\u65e5@x> 1700000500 +0000", "tab\tname <t@n> 1700000600 +0000")):
        put(d, "dir/f", numbered(1, 3 + i)); git(d, "add", "dir/f"); tree = git(d, "write-tree").decode().strip()
        for form in ("%s", "%s\n"): up = git(d, "hash-object", "-t", "commit", "-w", "--stdin", "--literally", inp=(f"tree {tree}\n" + (f"parent {up}\n" if up else "") + f"author {who}\ncommitter C <c@c> {1700000000 + 100 * i} +0000\n\n" + form % ("\n\n subject  \nmore" if i % 2 else "s \t")).encode()).decode().strip()
    for o in OUT + [["--date=" + x] for x in ("raw", "unix", "short", "rfc", "iso-strict", "human", "relative", "default", "local")]: check(d, "blame", *o, up, "--", "dir/f")
if section("fuzz"):
    a, b = (1, 40) if QUICK else (1, 400)
    if "--seeds" in ARGS: a, b = map(int, ARGS[ARGS.index("--seeds") + 1].split(":"))
    for seed in range(a, b + 1): fuzz(seed)
if section("files"):
    for f in ["revision.c", "Makefile"] + ([] if QUICK else ["diff.c", "builtin/log.c", "read-cache.c", "t/test-lib.sh", "builtin/blame.c", "Documentation/git-blame.adoc", "builtin/pack-objects.c", "git-compat-util.h", "contrib/completion/git-completion.bash", "git-gui/git-gui.sh", "gitk-git/gitk", "po/de.po"]):
        for o in ([], ["-w", "-s"], ["-p"], ["--incremental"], ["--first-parent", "-n"], ["--since=2015-01-01"], ["--show-stats", "--minimal"], ["v2.20.0..v2.40.0", "--"], ["-L", "100,+400", "--no-abbrev", "-e"], ["-c", "v2.10.0", "--"]): check(WT, "blame", *o, f)
        check(WT, "-c", "diff.indentHeuristic=false", "blame", "-s", f)
if section("moves"):
    BASE = numbered(1, 9, "base"); B = "".join(f"m{i:04d}\n" for i in range(12)); P = lambda a, b: "".join(f"m{i:04d}\n" for i in range(a, b))
    M1, C1, C2, C3 = ["-M"], ["-C"], ["-C", "-C"], ["-C", "-C", "-C"]; ALL = (M1, C1, C2, C3)
    def case(opts, *trees, f="f"):
        """Commits with these files (`None` takes one away); all formats have to be git's."""
        d = fresh("moves")
        for i, x in enumerate(trees):
            for n, t in x.items(): os.remove(f"{d}/{n}") if t is None else put(d, n, t)
            commit(d, f"c{i}")
        for o in opts:
            for q in ([], ["-p"], ["--incremental"], ["-s", "-n", "-f"], ["-w"]): check(d, "blame", *o, *q, f)
        return d
    # the thresholds: 4 lines of 5 are 20
    for n in (3, 4, 5): case([["-M"], [f"-M{5 * n}"], [f"-M{5 * n + 1}"], [f"-M{5 * n - 1}"], ["-M0"], ["-M5", "-M"], ["-M5", "-M20"], ["-C5"], ["-C", "-M5"]], {"f": P(0, n) + BASE}, {"f": BASE + P(0, n)})
    for n in (7, 8, 9): case([["-C"], [f"-C{5 * n}"], [f"-C{5 * n + 1}"], ["-C5", "-C"], ["-C", "-C5"], ["-M100", "-C5"], ["-C0"]], {"f": BASE, "g": P(0, n) + "g\n"}, {"f": BASE + P(0, n), "g": "g\n"})
    for x in "_-Z7 \té": case([M1], {"f": "abcdefghijklmnopqrs" + x + "\n" + BASE}, {"f": BASE + "abcdefghijklmnopqrs" + x + "\n"})
    # which files each -C looks in
    case(ALL, {"f": BASE, "g": B}, {"f": BASE + B}); case(ALL, {"f": BASE, "g": B}, {"f": BASE + B, "g": B + "x\n"}); case(ALL, {"g": B}, {"f": BASE + B}); case(ALL, {"g": B}, {"f": BASE + B, "g": "q\n" + B})
    case(ALL, {"g": B, "h": BASE}, {"f": BASE + B, "h": None}); case(ALL, {"f": BASE, "g": B}, {"f": BASE + B, "g": None}); case(ALL, {"f": BASE, "g": B}, {"f": BASE + B, "g": None, "h": B}); case(ALL, {"f": BASE, "g": "\0\n" + B}, {"f": BASE + B, "g": "x\n"})
    # several blocks among new lines, what is left around a block, the same block twice, and more than one commit
    case(ALL, {"f": B + P(20, 25) + P(50, 60) + BASE}, {"f": BASE + "new1\n" + P(50, 60) + "new2\n" + B + "new3\n"}); case((M1, ["-M10"], C1), {"f": P(0, 3) + "zz\n" + P(10, 20) + BASE}, {"f": BASE + P(0, 3) + P(10, 20)})
    case(ALL, {"f": B + BASE}, {"f": BASE + B + "q\n" + B}); case(ALL, {"f": B + BASE}, {"f": BASE + B + B}); case(([], ["-M", "-w"]), {"f": B + BASE}, {"f": BASE + B.replace("m", "  m")}); case((M1, ["-M10"]), {"f": P(0, 4) + BASE}, {"f": BASE + P(0, 4)}, {"f": BASE + P(0, 2) + "later\n" + P(2, 4)})
    case(ALL, {"g": B + "gg\n"}, {"g": "new\n" + B + "gg\n", "f": BASE}, {"g": "x\n", "f": BASE + B}, {"f": B + BASE}); case((C1, ["-C10"]), {"f": P(3, 8) + BASE, "g": B}, {"f": BASE + B, "g": "x\n"})
    d = case(([],), {"f": B + BASE}, {"f": BASE + B})
    for o in (["-L10,12"], ["-L10,13"], ["-L10,12", "-L14,15"], ["-L10,12", "-L13,15"]): check(d, "blame", "-M", *o, "f"); check(d, "blame", "-M", *o, "-p", "f")
    # the later path among equal ones; the first place, or the one with more lines
    case((C1, C3), {"f": BASE, "a/b": B, "a.b": B, "B": B, "a-": B}, {"f": BASE + B, "a/b": "x\n", "a.b": "x\n", "B": "x\n", "a-": "x\n"}); case((M1,), {"f": "s0\n" + B + "s1\n" + B + "s2\n" + BASE}, {"f": "s0\n" + B + "s1\n" + B + "s2\n" + BASE + B}); case((M1,), {"f": "s0\n" + B + "s1\n}\n" + B + "}\ns2\n" + BASE}, {"f": "s0\n" + B + "s1\n}\n" + B + "}\ns2\n" + BASE + "}\n" + B + "}\n"})
    # not committed, a link as source, reverse
    d = case(([],), {"f": BASE, "g": B, "h": B})
    put(d, "f", BASE + B); [check(d, "blame", *o, "f") for o in ALL]; put(d, "g", "x\n"); [check(d, "blame", *o, "f") for o in ALL]; git(d, "add", "g"); [check(d, "blame", *o, "f") for o in ALL]; put(d, "n", B + BASE); git(d, "add", "n"); [check(d, "blame", *o, "n") for o in ALL]
    d = case(([],), {"f": BASE}); os.symlink("m" * 30 + "\n" + "n" * 30 + "\n", d + "/l"); commit(d, "link"); put(d, "f", BASE + "m" * 30 + "\n" + "n" * 30 + "\n"); os.remove(d + "/l"); commit(d, "used"); [check(d, "blame", *o, "f") for o in ALL]
    d = case(([],), {"f": B + BASE}, {"f": BASE + B}, {"f": BASE + B + "x\n"}, {"f": BASE, "g": B}); when = git(d, "log", "--reverse", "--format=%ct").decode().split()
    for o in ([], *ALL, *[["--since=" + w] for w in when]):
        for v in ("HEAD~3..HEAD", "HEAD~2..HEAD", "HEAD~3"): check(d, "blame", "--reverse", *o, v, "--", "f"); check(d, "blame", "--reverse", "-p", *o, v, "--", "f")
    # merges: parents in their order, and each with -M before any with -C
    for one, two, res in (({"f": B + BASE}, {"f": "s\n" + B + BASE}, {"f": BASE + B}), ({"f": P(0, 8) + BASE}, {"f": "s\n" + B + BASE}, {"f": BASE + B}), ({"f": "s\n" + BASE}, {"g": B}, {"f": "s\n" + BASE + B, "g": "g\n"}), ({"f": "s\n" + BASE}, {"g": B}, {"f": "s\n" + BASE + B, "g": B}), ({"g": B}, {"f": B + BASE}, {"f": BASE + B, "g": "x\n"}), ({"g": "g\n", "h": B}, {"n": BASE}, {"n": BASE + B})):
        d = fresh("moves"); put(d, "f", BASE); put(d, "g", "g\n"); put(d, "h", B); commit(d, "base")
        for b, x in (("one", one), ("two", two)): git(d, "checkout", "-q", "-b", b, "m"); [put(d, n, t) for n, t in x.items()]; commit(d, b)
        git(d, "checkout", "-q", "one"); git(d, "merge", "-q", "--no-commit", "-s", "ours", "two"); [put(d, n, t) for n, t in res.items()]; commit(d, "merge")
        for f in res:
            for o in (*ALL, ["-M", "--first-parent"]): check(d, "blame", *o, "HEAD", "--", f); check(d, "blame", "-p", *o, "HEAD", "--", f)
if section("grafts"):
    d = fresh("grafts"); [(put(d, "f", numbered(1, 3 + i)), commit(d, f"c{i}")) for i in range(3)]; put(d, "g", "x\n"); commit(d, "c3"); a, b, c, e = git(d, "log", "--reverse", "--format=%H").decode().split()
    for t in ("", f"{e} {b}\n", f"{e} {c}\n{c}\n", f"{e}\n{c}\n", f"{c} {a}\n# c\n\njunk\n{b} junk\n", f"{c} {a} {b}\n", f"{c} {a}", f"{c[:9]} {a}\n", f"{c}  {a}\n", f"{c} {a} \n", f"{c} {a}\n{c} {b}\n", f"{'01' * 20} {a}\n"):
        put(d, "revs", t)
        for o in ([], ["HEAD", "--"], ["-p"], ["--first-parent"], ["HEAD~1", "--"]): check(d, "blame", "-S", "revs", *o, "f")
    check(d, "blame", "-S", "none", "f")
if section("guesses"):
    # One old line is clearly the origin, or none can be.
    L = lambda *x: "".join(i + "\n" for i in x)
    for old, new in ((("int a;", "int b;", "int c;"), ("int a;", "  int b;", "int c;")), (("aa", "bb"), ("aa", "111", "bb")), (("aa", "foo(alpha, beta);", "bb"), ("aa", "foo(alpha,", "    beta);", "bb")), (("aa", "qwerty", "asdfgh", "bb"), ("aa", "111", "222", "333", "bb")),
            (("aa", "qwerty uiop", "asdfgh jkl", "bb"), ("aa", "111", "222", "qwerty uiop;", "asdfgh jkl;", "bb")), (("aa", "value = compute(x);", "bb"), ("aa", "// comment", "value = compute(x, y);", "// more", "bb")), (("aa", "value = compute(x);", "bb", "cc"), ("aa", "bb", "value = compute(x);", "cc")),
            (("aa", "", "xx", "bb"), ("aa", "{", "", "bb")), (("aa", "abcdef", "bb"), ("aa", "azzzzz", "bb")), (("aa", "ab  cd", "bb"), ("aa", "xy  zw", "bb")), (("aa", "ABCDEF", "bb"), ("aa", "abcdef", "bb")), (("aa", "b b", "c c", "dd"), ("aa", "bb b", "cc c", "dd", "new thing"))):
        d = fresh("guesses"); put(d, "f", L(*old)); commit(d, "old"); put(d, "f", L(*new)); commit(d, "new")
        for q in ([], ["-p"], ["--line-porcelain"], ["--incremental"], ["-c"], ["-s"], ["-n", "-f"], ["-l"], ["-b"], ["--abbrev=6"], ["--no-abbrev"], ["--color-lines"], ["-M"]):
            for m in ([], MARKS, MARKS[:2], MARKS[2:]): check(d, *m, "blame", "--ignore-rev", "HEAD", *q, "f")
            check(d, *MARKS, "blame", "--ignore-rev", "HEAD~1", *q, "f"); check(d, *MARKS, "blame", "--ignore-rev", "HEAD", "--ignore-rev", "HEAD~1", *q, "f")
    d = fresh("guesses"); [(put(d, "f", L("aa", *x, "dd")), commit(d)) for x in ((), ("value x = 1;",), ("value x = 12;",), ("value x = 123;",), ("value x = 1234;",))]
    for k in range(32): check(d, *MARKS, "blame", "-n", *[x for i in range(5) if k >> i & 1 for x in ("--ignore-rev", f"HEAD~{i}")], "f")
if section("blocks"):
    a, b = (1, 25) if QUICK else (1, 100)
    if "--seeds" in ARGS: a, b = map(int, ARGS[ARGS.index("--seeds") + 1].split(":"))
    for seed in range(a, b + 1):
        d, r = blocks_repo(seed); tx = Texts(d); cs = [l.split() for l in git(d, "log", "--format=%H %P").decode().splitlines()]
        for c, *up in cs[:-1]:
            for f in git(d, "ls-tree", "-r", "--name-only", c).decode().split():
                o = r.choice([["-M"], ["-M10"], ["-C"], ["-C", "-C"], ["-C", "-C", "-C"], ["-C20"], ["-M", "-w"], ["-C", "-C", "-C10", "-w"]]); like("-M and -C, one commit", d, tx, *o, f"{up[0]}..{c}", "--", f, rules=hop(d, tx, c, up[0], f, o))
        for f in git(d, "ls-files").decode().split():
            for o in (["-M"], ["-C"], ["-C", "-C", "-C"], ["-M", "-w"]): like("-M and -C, whole history", d, tx, *o, "HEAD", "--", f)
            for _ in range(2): like("--ignore-rev, blocks", d, tx, *[x for _ in range(r.randrange(1, 3)) for x in ("--ignore-rev", r.choice(cs)[0])], *r.choice([[], ["-M"], ["-C"], ["-C", "-w"]]), "HEAD", "--", f)
        tx.close()
if section("real"):
    # Only ids, paths and counts of this repository are ever shown.
    tx = Texts(WT); fs = ["path.c", "builtin/blame.c", "wt-status.c", "revision.c"] + ([] if QUICK else ["read-cache.c", "builtin/log.c", "diff.c", "object-file.c", "t/test-lib.sh", "Makefile", "builtin/pack-objects.c", "refs.c"])
    for f in fs:
        for o in (["-M"], ["-C"], ["-C", "-C"], ["-M", "-w"], ["--reverse", "-M", "v2.30.0..v2.40.0", "--"]) if QUICK else (["-M"], ["-M10"], ["-C"], ["-C", "-C"], ["-M", "-w"], ["-C", "-w"], ["-C10"], ["--reverse", "-C", "v2.20.0..v2.40.0", "--"]):
            if "--reverse" in o and run("git", ["cat-file", "-e", o[-2].split("..")[0] + ":" + f], WT)[0]: continue
            like("real files, " + " ".join(x for x in o if x[1:2] in "MCw-"[:3]), WT, tx, *o, f)
        log = git(WT, "log", "--no-merges", "--format=%H", "v2.43.0", "--", f).decode().split()
        for c in random.Random(f).sample(log, min(len(log), 6 if QUICK else 40)): like("real files, --ignore-rev", WT, tx, "--ignore-rev", c, f"{c}~1..{c}" if run("git", ["rev-parse", "-q", "--verify", c + "~1"], WT)[0] == 0 else c, "--", f)
    if not QUICK: like("real files, -C -C -C", WT, tx, "-C", "-C", "-C", "path.c"); like("real files, -C -C -C", WT, tx, "-C", "-C", "-C", "builtin/blame.c")
    tx.close()
for k, n in sorted(known.items()): print(f"{n} times {k}")
for k, n in sorted(SHARE.items()): print(f"{k}: {100 * n[1] / max(n[0], 1):.2f}% of {n[0]} lines are where git says, {100 * n[5] / max(n[4], 1):.1f}% of the {n[4]} that the option changes; {n[3]} of {n[2]} answers are the same in all lines")
print(f"{passed} passed, {failed} failed"); sys.exit(1 if failed else 0)
