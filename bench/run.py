#!/usr/bin/env python3
"""The benchmark that guards the reason for this library: being faster than gix.
usage: bench/run.py [--runs N] [--save] [--check] [NAME...]
Each case first checks that the output or the repository it leaves equals the reference, then times all programs in turn; what changes a repository works on copies in a
temporary folder that are brought back after each run. --check stops after the first part. BIN is where the programs are. Exit 1 if an output is wrong,
bgit is slower than gix (or than git where gix has no such command), or bgit got more than 15 % slower relative to gix than in bench/baseline.json. Use a quiet machine."""
import atexit, json, os, shutil, statistics, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BIN", H + "/bin") + "/"
GIX = os.environ.get("GIX", "/home/claude/src/gitoxide/target/release/gix"); R = os.environ.get("REPOS", "/home/claude/bench/repos")
WT = R + "/wt"; BIG = os.environ.get("STATUS_WT", "/home/claude/spike/status/big")
PACK = [R + "/git.git/objects/pack/" + f for f in sorted(os.listdir(R + "/git.git/objects/pack")) if f.endswith(".pack")][0]
T = tempfile.mkdtemp(prefix="bgit-bench-"); atexit.register(shutil.rmtree, T, ignore_errors=True)
status_set = lambda b: sorted(x for x in b.split(b"\0") if x)
same = lambda a, b: a == b
def idx(d): return lambda: shutil.rmtree(d, ignore_errors=True)
CASES = {
    # name: (cwd, {program: command}, reference to compare bgit with, comparison)
    "log": (WT, {"gix": [GIX, "log"], "bgit": [B + "log", "."]}, "gix", same),
    "blame": (WT, {"git": ["git", "blame", "-s", "revision.c"], "gix": [GIX, "blame", "revision.c"], "bgit": [B + "blame", ".", "revision.c"]}, "gix", same),
    "status": (BIG, {"git": ["git", "--no-optional-locks", "status", "--porcelain", "-z", "--no-renames"], "gix": [GIX, "status"], "bgit": [B + "status", "."]}, "git", same),
    "pack verify": (R, {"gix": [GIX, "--no-verbose", "free", "pack", "verify", PACK[:-5] + ".idx"], "bgit": [B + "verify", PACK[:-5], "2"]}, None, None),
    "index-pack": (R, {"git": ["git", "index-pack", "--threads=2", "--no-rev-index", "-o", T + "/git.idx", PACK],
                       "gix": [GIX, "--no-verbose", "free", "pack", "index", "create", "-p", PACK, T + "/gix"], "bgit": [B + "indexpack", "--idx", T + "/bgit.idx", PACK, "2"]}, "files", None),
}
CASES["merge-base"] = (WT, {"git": ["git", "merge-base", "v2.0.0", "HEAD"], "gix": [GIX, "merge-base", "v2.0.0", "HEAD"], "bgit": [B + "rev", "base", "v2.0.0", "HEAD"]}, "git", same)
CASES["rev-list"] = (WT, {"git": ["git", "rev-list", "HEAD"], "gix": [GIX, "revision", "list", "HEAD"], "bgit": [B + "rev", "list", "HEAD"]}, "git", same)
CASES["clone --bare"] = (R, {"git": ["git", "clone", "-q", "--bare", "file://" + R + "/git.git", T + "/clone"], "gix": [GIX, "clone", "--bare", "file://" + R + "/git.git", T + "/clone"], "bgit": [B + "net", "clone", "--bare", R + "/git.git", T + "/clone"]}, None, None)
# with a worktree
CASES["clone"] = (R, {"git": ["git", "clone", "-q", "file://" + R + "/git.git", T + "/clone"], "gix": [GIX, "clone", "file://" + R + "/git.git", T + "/clone"], "bgit": [B + "bgit", "clone", "-q", "file://" + R + "/git.git", T + "/clone"]}, None, None)
CASES["patch"] = (WT, {"git": ["git", "--attr-source=4b825dc642cb6eb9a060e54bf8d69288fbee4904", "diff-tree", "-r", "-M", "-p", "v2.40.0", "v2.43.0"], "bgit": [B + "diff", "tree", "-M", "-p", "v2.40.0", "v2.43.0"]}, "git", same)
# the whole program, as a user calls it
CASES["bgit status"] = (BIG, {"git": CASES["status"][1]["git"], "gix": [GIX, "status"], "bgit": [B + "bgit", "status", "--porcelain", "-z", "--no-renames"]}, "git", same)
# gix log prints one line for each commit
CASES["bgit blame"] = (WT, {"git": ["git", "blame", "revision.c"], "gix": [GIX, "blame", "revision.c"], "bgit": [B + "bgit", "blame", "revision.c"]}, "git", same)
CASES["bgit log -1line"] = (WT, {"git": ["git", "log", "--oneline"], "gix": [GIX, "log"], "bgit": [B + "bgit", "log", "--oneline"]}, "git", same)
CASES["bgit log"] = (WT, {"git": ["git", "log"], "bgit": [B + "bgit", "log"]}, "git", same)
CASES["bgit fsck"] = (R + "/git.git", {"git": ["git", "fsck", "--no-dangling"], "bgit": [B + "bgit", "fsck", "--no-dangling"]}, "git", same)
# ---- what changes a repository, or needs one of its own: each program works on a copy of what `make` builds in the temporary folder ----
V = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_ADVICE": "0", **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@x"), ("DATE", "1700000000 +0000"))}}
BG = B + "bgit"
def sh(*a, cwd=None, inp=None):
    p = subprocess.run(a, cwd=cwd, input=inp, capture_output=True, env={**os.environ, **V})
    if p.returncode: sys.exit(f"failed: {a}: {p.stderr.decode()[-500:]}")
    return p.stdout
def git(d, *a, inp=None): return sh("git", *a, cwd=d, inp=inp)
class Case:
    """`make(folder)` builds the start, `progs` are the commands (HERE is the copy of the program), `judge(folder, output)` gives what has to be equal for all
    in `equal`, `back(folder)` brings the start back after a run, without being timed. Without `back` the command changes nothing."""
    def __init__(self, progs, judge, make=None, back=None, equal=("git", "bgit"), cwd=None): self.progs, self.judge, self.make, self.back, self.equal, self.cwd, self.at = progs, judge, make, back, equal, cwd, {}
    def ready(self, name):
        root = f"{T}/{name.replace(' ', '-')}"
        if self.make:
            os.makedirs(root); self.make(root + "/start")
            for p in self.progs: shutil.copytree(root + "/start", f"{root}/{p}", symlinks=True); self.at[p] = f"{root}/{p}"; git(self.at[p], "update-index", "-q", "--refresh") if os.path.exists(f"{root}/{p}/.git/index") else None
        else: self.at = {p: self.cwd for p in self.progs}
    def go(self, p, out):
        d = self.at[p]; c = [x.replace("HERE", d) for x in self.progs[p]]
        a = time.perf_counter(); q = subprocess.run(c, cwd=d, stdout=out, stderr=subprocess.PIPE, env={**os.environ, **V}); t = time.perf_counter() - a
        if q.returncode: sys.exit(f"failed: {c}: {q.stderr.decode()[-500:]}")
        return t, q.stdout
    def restore(self, p):
        if self.back: self.back(self.at[p])
    def clear(self, name): shutil.rmtree(f"{T}/{name.replace(' ', '-')}", ignore_errors=True)
SRC = R + "/git.git"; NEW, OLD = "v2.43.0", "v2.0.0"
def clone(d, rev=None):
    """The history of git without a copy of its objects."""
    sh("git", "clone", "-q", "--shared", "--no-checkout", SRC, d); git(d, "config", "gc.auto", "0"); git(d, "config", "advice.detachedHead", "false")
    if rev: git(d, "checkout", "-q", "--detach", rev)
def loose(d):
    """Forgets the loose objects."""
    o = d + "/.git/objects/"
    for x in os.listdir(o):
        if len(x) == 2: shutil.rmtree(o + x)
def state(d, *_): return git(d, "rev-parse", "HEAD^{tree}") + git(d, "status", "--porcelain") + git(d, "ls-files", "-s")
def make_merge(d):
    """One side moves a folder with a thousand files and changes some of them, the other changes files all over."""
    clone(d, NEW); git(d, "checkout", "-q", "-b", "one"); git(d, "mv", "t", "tests")
    files = [x.decode() for x in git(d, "ls-files", "-z").split(b"\0") if x]
    def edit(names, line, top):
        for n in names:
            p = d + "/" + n
            if os.path.islink(p) or not os.path.isfile(p): continue
            x = open(p, "rb").read(); open(p, "wb").write(line + x if top else x + line)
    edit([x for x in files if x.startswith("tests/")][::9], b"# one side\n", True); git(d, "commit", "-q", "-am", "one"); git(d, "tag", "start"); git(d, "checkout", "-q", "-b", "two", NEW)
    edit([x.replace("tests/", "t/", 1) if x.startswith("tests/") else x for x in files][::7], b"# other side\n", False); git(d, "commit", "-q", "-am", "two"); git(d, "checkout", "-q", "one")
def remember(make):
    """As `make`, but in `start` the objects are packed, so that all loose ones are of the run."""
    def f(d): make(d); git(d, "repack", "-q", "-d", "-l"); git(d, "prune-packed")
    return f
def back_loose(d, *a): git(d, *a); loose(d)
CASES["merge"] = Case({"git": ["git", "merge", "-q", "--no-edit", "two"], "bgit": [BG, "merge", "-q", "--no-edit", "two"]}, state, remember(make_merge), lambda d: back_loose(d, "reset", "-q", "--hard", "start"))
CASES["merge-tree"] = Case({"git": ["git", "merge-tree", "--write-tree", "one", "two"], "gix": [GIX, "--no-verbose", "merge", "commit", "one", "two"], "bgit": [BG, "merge-tree", "--write-tree", "one", "two"]}, lambda d, o: o, remember(make_merge), loose)
CASES["switch"] = Case({"git": ["git", "checkout", "-q", "--detach", OLD], "bgit": [BG, "checkout", "-q", "--detach", OLD]}, state, lambda d: clone(d, NEW), lambda d: git(d, "checkout", "-q", "--detach", NEW))
def unstage(d): os.unlink(d + "/.git/index"); loose(d)
def make_add(d): clone(d, NEW); shutil.rmtree(d + "/.git"); git(d, "init", "-q")
CASES["add"] = Case({"git": ["git", "add", "-A"], "bgit": [BG, "add", "-A"]}, lambda d, o: git(d, "ls-files", "-s") + git(d, "status", "--porcelain"), make_add, unstage)
def make_add_more(d):
    clone(d, NEW)
    for x in git(d, "ls-files", "-z").split(b"\0")[::5]:
        p = os.fsencode(d) + b"/" + x
        if x and os.path.isfile(p) and not os.path.islink(p): open(p, "ab").write(b"more\n"); shutil.copy(p, p + b".new")
CASES["add changes"] = Case({"git": ["git", "add", "-A"], "bgit": [BG, "add", "-A"]}, lambda d, o: git(d, "ls-files", "-s") + git(d, "status", "--porcelain"), make_add_more, lambda d: back_loose(d, "read-tree", NEW))
def back_commit(d): git(d, "update-ref", "refs/heads/work", NEW + "^{commit}"); shutil.copy(d + "/.git/index.start", d + "/.git/index"); loose(d)
def make_commit(d):
    make_add_more(d); git(d, "checkout", "-q", "-b", "work"); git(d, "add", "-A"); list_ = git(d, "ls-files", "-s"); os.unlink(d + "/.git/index"); git(d, "update-index", "--index-info", inp=list_); git(d, "update-index", "-q", "--refresh"); shutil.copy(d + "/.git/index", d + "/.git/index.start"); blobs(d)
def blobs(d):
    """Packs the blobs and nothing else of what is loose."""
    ids = [l.split()[1] for l in git(d, "ls-files", "-s").splitlines() if not l.startswith(b"160000")]; git(d, "pack-objects", "-q", "--local", ".git/objects/pack/pack", inp=b"\n".join(ids) + b"\n"); loose(d)
CASES["commit"] = Case({"git": ["git", "commit", "-q", "-m", "all of it"], "bgit": [BG, "commit", "-q", "-m", "all of it"]}, lambda d, o: git(d, "rev-parse", "HEAD") + state(d), make_commit, back_commit)
def make_repack(d):
    """The history up to 1.7.0 in one pack, and what came until 1.7.3 as loose objects."""
    sh("git", "init", "-q", "--bare", d); git(SRC, "push", "-q", d, "v1.7.0^{commit}:refs/heads/old"); git(d, "repack", "-adq"); git(d, "config", "gc.auto", "0"); git(d, "config", "pack.threads", "1")
    pack = sh("git", "pack-objects", "-q", "--stdout", "--revs", cwd=SRC, inp=b"v1.7.3^{commit}\n^v1.7.0^{commit}\n"); git(d, "unpack-objects", "-q", inp=pack); git(d, "update-ref", "refs/heads/new", git(SRC, "rev-parse", "v1.7.3^{commit}").decode().strip())
def back_repack(d): shutil.rmtree(d); shutil.copytree(os.path.dirname(d) + "/start", d, symlinks=True)
def packed(d, *_): n = dict(l.split(b": ") for l in git(d, "count-objects", "-v").splitlines()); git(d, "fsck", "--connectivity-only"); return n[b"count"], n[b"in-pack"], n[b"packs"]
CASES["repack"] = Case({"git": ["git", "repack", "-a", "-d", "-q"], "bgit": [BG, "repack", "-a", "-d", "-q"]}, packed, make_repack, back_repack)
CASES["gc"] = Case({"git": ["git", "gc", "-q", "--prune=now"], "bgit": [BG, "gc", "-q", "--prune=now"]}, lambda d, o: packed(d) + (git(d, "for-each-ref"),), make_repack, back_repack)
CASES["archive"] = Case({"git": ["git", "archive", "--format=tar", NEW], "bgit": [BG, "archive", "--format=tar", NEW]}, lambda d, o: o, cwd=SRC)
CASES["archive file"] = Case({"git": ["git", "archive", "--format=tar", "-o", "HERE/out.tar", NEW], "gix": [GIX, "--no-verbose", "archive", "--format", "tar", "HERE/out.tar", NEW], "bgit": [BG, "archive", "--format=tar", "-o", "HERE/out.tar", NEW]}, lambda d, o: open(d + "/out.tar", "rb").read(), clone, lambda d: os.unlink(d + "/out.tar"))
def make_push(d): clone(d); make_far(d + "/far.git", "v2.30.0")
def make_far(d, rev): sh("git", "init", "-q", "--bare", d); git(SRC, "push", "-q", d, rev + "^{commit}:refs/heads/old"); git(d, "config", "receive.autogc", "false"); shutil.copytree(d, d + ".start")
def back_far(d): shutil.rmtree(d + "/far.git"); shutil.copytree(d + "/far.git.start", d + "/far.git")
far = lambda d, *_: (git(d + "/far.git", "for-each-ref"), git(d + "/far.git", "fsck", "--connectivity-only"))
CASES["push"] = Case({"git": ["git", "push", "-q", "HERE/far.git", "v2.40.0^{commit}:refs/heads/new"], "bgit": [BG, "push", "-q", "HERE/far.git", "v2.40.0^{commit}:refs/heads/new"]}, far, make_push, back_far)
def make_fetch(d): os.makedirs(d); make_far(d + "/far.git", "v2.30.0"); [git(x, "config", "remote.origin.url", "file://" + SRC) for x in (d + "/far.git", d + "/far.git.start")]
REF = "refs/tags/v2.40.0:refs/tags/new"
CASES["fetch"] = Case({"git": ["git", "-C", "far.git", "fetch", "-q", "--no-tags", "origin", REF], "bgit": [BG, "-C", "far.git", "fetch", "-q", "--no-tags", "origin", REF]}, far, make_fetch, back_far)
CASES["describe"] = Case({"git": ["git", "describe", "HEAD"], "gix": [GIX, "commit", "describe", "-t", "HEAD"], "bgit": [BG, "describe", "HEAD"]}, lambda d, o: o, cwd=SRC)
CASES["describe far"] = Case({"git": ["git", "describe", "--candidates=100", "--tags", "v2.43.0~700^2"], "bgit": [BG, "describe", "--candidates=100", "--tags", "v2.43.0~700^2"]}, lambda d, o: o, cwd=SRC)
CASES["for-each-ref"] = Case({"git": ["git", "for-each-ref"], "bgit": [BG, "for-each-ref"]}, lambda d, o: o, cwd=SRC)
CASES["for-each-ref dates"] = Case({"git": ["git", "for-each-ref", "--sort=-committerdate", "--format=%(refname) %(objectname)"], "bgit": [BG, "for-each-ref", "--sort=-committerdate", "--format=%(refname) %(objectname)"]}, lambda d, o: o, cwd=SRC)
CASES["ls-files"] = Case({"git": ["git", "ls-files", "-s"], "gix": [GIX, "index", "entries", "--no-attributes"], "bgit": [BG, "ls-files", "-s"]}, lambda d, o: o, cwd=BIG)
CASES["ls-files others"] = Case({"git": ["git", "ls-files", "-o", "--exclude-standard"], "bgit": [BG, "ls-files", "-o", "--exclude-standard"]}, lambda d, o: o, cwd=BIG)
CASES["grep"] = Case({"git": ["git", "grep", "-n", "strbuf_add"], "bgit": [BG, "grep", "-n", "strbuf_add"]}, lambda d, o: o, cwd=WT)
def make_diff(d): make_add_more(d); [os.unlink(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs if f.endswith(".new")]
CASES["diff files"] = Case({"git": ["git", "diff"], "bgit": [BG, "diff"]}, lambda d, o: o, make_diff)
CASES["diff --stat"] = Case({"git": ["git", "diff", "--stat"], "bgit": [BG, "diff", "--stat"]}, lambda d, o: o, make_diff)
CASES["rev-parse"] = Case({"git": ["git", "rev-parse", "HEAD"], "gix": [GIX, "revision", "resolve", "HEAD"], "bgit": [BG, "rev-parse", "HEAD"]}, lambda d, o: o, cwd=SRC)
CASES["mv"] = Case({"git": ["git", "mv", "t", "tests"], "bgit": [BG, "mv", "t", "tests"]}, lambda d, o: git(d, "status", "--porcelain") + git(d, "ls-files", "-s"), lambda d: clone(d, NEW), lambda d: git(d, "mv", "tests", "t"))
CASES["mv file"] = Case({"git": ["git", "mv", "README.md", "READ.md"], "bgit": [BG, "mv", "README.md", "READ.md"]}, lambda d, o: git(d, "status", "--porcelain") + git(d, "ls-files", "-s"), lambda d: clone(d, NEW), lambda d: git(d, "mv", "READ.md", "README.md"))
def go(c, cwd, out):
    if T + "/clone" in c: shutil.rmtree(T + "/clone", ignore_errors=True)
    if c[0] == GIX: shutil.rmtree(T + "/gix", ignore_errors=True)
    a = time.perf_counter(); p = subprocess.run(c, cwd=cwd, stdout=out, stderr=subprocess.PIPE); d = time.perf_counter() - a
    if p.returncode: sys.exit(f"failed: {c}: {p.stderr.decode()[-300:]}")
    return d, p.stdout
args = sys.argv[1:]; runs = 0; save = "--save" in args; only = "--check" in args
if save: args.remove("--save")
if only: args.remove("--check")
if "--runs" in args: i = args.index("--runs"); runs = int(args[i + 1]); del args[i:i + 2]
base = {}
if os.path.exists(H + "/bench/baseline.json"): base = json.load(open(H + "/bench/baseline.json"))
bad = []; out = dict(base)
if not only: print(f"{'':15}" + "".join(f"{p:>12}" for p in ("git", "gix", "bgit")) + f"{'vs gix':>10}")
for name, case in CASES.items():
    if args and name not in args: continue
    progs = case.progs if isinstance(case, Case) else case[1]
    if not os.path.exists(progs["bgit"][0]): print(f"{name:15} not built"); bad.append(name); continue
    if isinstance(case, Case):
        case.ready(name); got = {}; seen = {}
        for p in progs: got[p] = case.go(p, subprocess.PIPE); seen[p] = case.judge(case.at[p], got[p][1]) if p in case.equal else None; case.restore(p)
        ok = seen["git"] == seen["bgit"]; run = lambda p: (case.go(p, subprocess.DEVNULL)[0], case.restore(p))[0]
    else:
        cwd, _, ref, eq = case; got = {p: go(c, cwd, subprocess.PIPE) for p, c in progs.items()}; run = lambda p: go(progs[p], cwd, subprocess.DEVNULL)[0]
        if ref == "files": ok = open(T + "/git.idx", "rb").read() == open(T + "/bgit.idx", "rb").read()
        else: ok = ref is None or eq(got["bgit"][1], got[ref][1])
    if not ok: bad.append(name + ": wrong output")
    if only: print(f"{name:15}" + ("right" if ok else "WRONG"), flush=True); case.clear(name) if isinstance(case, Case) else None; continue
    n = runs or max(3, min(60, int(6 / sum(g[0] for g in got.values()))))
    t = {p: [] for p in progs}
    for _ in range(n):
        for p in progs: t[p].append(run(p))
    if isinstance(case, Case): case.clear(name)
    m = {p: statistics.median(v) * 1000 for p, v in t.items()}; x = m.get("gix", m.get("git")) / m["bgit"]; out[name] = round(x, 3)
    note = "" if ok else "  WRONG OUTPUT"
    if x < 1: bad.append(name + ": slower than " + ("gix" if "gix" in m else "git")); note += "  SLOWER"
    if name in base and x < base[name] * 0.85 and not save: bad.append(f"{name}: {base[name]}x before"); note += f"  was {base[name]}x"
    print(f"{name:15}" + "".join(f"{m[p]:10.1f}ms" if p in m else f"{'-':>12}" for p in ("git", "gix", "bgit")) + f"{x:9.2f}x{note}", flush=True)
shutil.rmtree(T, ignore_errors=True)
if save and not any("wrong" in b for b in bad): json.dump(out, open(H + "/bench/baseline.json", "w"), indent=1); print("saved")
if bad: print("PROBLEMS:", *bad, sep="\n  "); sys.exit(1)
