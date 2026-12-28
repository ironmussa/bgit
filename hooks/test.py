"""Hooks: the same commands with git and with bgit, with hooks that note how they were called. Run: python3 -I hooks/test.py [--quick] [--no-build] [--only SECTION].
Uses the twins of worktree/test.py."""
import difflib, os, re, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(H + "/worktree/test.py").read(); exec(compile(src[:src.index("# ---- sections")].replace("/work/worktree/t\"", "/work/hooks/t\""), "twins", "exec"))
NAMES = ["pre-commit", "prepare-commit-msg", "commit-msg", "post-commit", "post-checkout", "post-index-change"]
NOTE = """#!/bin/sh
base=$(pwd | sed 's,\\(/t/[0-9]*/[gb]\\)/.*,\\1,')
{ echo "== $0 [$*] in $(pwd)"; for v in GIT_DIR GIT_INDEX_FILE GIT_PREFIX GIT_EDITOR GIT_WORK_TREE GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_AUTHOR_DATE; do eval "x=\\${$v-unset}"; echo "$v=$x"; done; echo "stdin: $(cat)"
case ${0##*/} in *-msg) sed 's/^/| /' "$1";; esac; } >> "$base/log"
echo "out of ${0##*/}"; echo "err of ${0##*/}" >&2
"""
def hook(t, name, text=NOTE, mode=0o755, where="{d}/.git/hooks"):
    for d in (t.g, t.b):
        p = where.format(d=d); os.makedirs(p, exist_ok=True); open(f"{p}/{name}", "w").write(text); os.chmod(f"{p}/{name}", mode)
def log(t, d):
    p = d + "/../log"; v = t.norm(d, open(p, "rb").read()) if os.path.exists(p) else b""
    if os.path.exists(p): os.unlink(p)
    return re.sub(rb"GIT_INDEX_FILE=.*(index\.lock|next-index-\d+\.lock)", b"GIT_INDEX_FILE=<COPY>", v)
def go(t, *a, times=True, **k):
    """`times`: post-index-change has to come as often as with git."""
    r = t(*a, err=k.pop("err", True), state=False, **k); x, y = log(t, t.g), log(t, t.b); t.same(" ".join(a)); log(t, t.g); log(t, t.b)
    if not times: x, y = [re.sub(rb"== post-index-change (.|\n)*?stdin: \n", b"", z) for z in (x, y)]
    if x != y: x, y = [b"\n".join(l for l in difflib.ndiff(*[[k.decode() for k in z.split(b"\n")] for z in (x, y)]) for l in [l.encode()] if l[:1] in b"-+")] * 2
    check(not x or x is not y, " ".join(a), "log (- git, + ours)", x.decode()); return r
def all_of(t, skip=()):
    for n in NAMES:
        if n not in skip: hook(t, n)
if section("commit"):
    t = Twin(); all_of(t, ["post-index-change"]); t.write("a", "1\n"); t.write("s/b", "1\n"); t.both("add", ".")
    q = ("commit", "-q")
    go(t, *q, "-m", "one"); go(t, *q, "--allow-empty", "-m", "two", "-m", "more", cwd="s"); go(t, *q, "--allow-empty", "-n", "-m", "three"); go(t, *q, "--allow-empty", "-m", "four", "--author", "X Y <x@y>", "--date", "@5 +0100"); go(t, *q, "--allow-empty", "-m", "  # five\n\n\nx  \n"); go(t, *q, "--allow-empty", "--cleanup=verbatim", "-m", "  # six\n\n\nx  ")
    t.write("a", "2\n"); go(t, *q, "-a", "-m", "all"); go(t, "commit", "--allow-empty", "-m", "told", err=False); go(t, *q, "--allow-empty", "-m", "")
    for n in NAMES[:4]:
        for code in (1, 7):
            hook(t, n, NOTE + f"exit {code}\n"); go(t, *q, "--allow-empty", "-m", f"{n} {code}"); go(t, *q, "--allow-empty", "-n", "-m", f"{n} {code} -n"); t.write("a", f"{n}{code}\n"); go(t, *q, "-a", "-m", "with a")
        hook(t, n)
    # Hooks that change the message or the index.
    hook(t, "commit-msg", NOTE + 'echo "added by $0" | sed "s,/.*/,," >> "$1"\n'); hook(t, "prepare-commit-msg", NOTE + 'sed "s/^/$2: /" "$1" > "$1.x"; mv "$1.x" "$1"\n'); go(t, *q, "--allow-empty", "-m", "text"); hook(t, "commit-msg", ': > "$1"\n'); go(t, *q, "--allow-empty", "-m", "text"); go(t, *q, "--allow-empty", "--allow-empty-message", "-m", "text"); hook(t, "commit-msg"); hook(t, "prepare-commit-msg")
    hook(t, "pre-commit", "#!/bin/sh\necho gen > generated; git add generated\n"); t.write("a", "9\n"); t.both("add", "a"); go(t, *q, "-m", "adds a file"); hook(t, "pre-commit", "#!/bin/sh\necho gen2 > generated; git add generated\n"); t.write("a", "10\n"); go(t, *q, "-a", "-m", "with a"); hook(t, "pre-commit", "#!/bin/sh\ngit reset -q\n"); t.write("a", "11\n"); t.both("add", "a"); go(t, *q, "-m", "nothing left", out=False); hook(t, "pre-commit")
    # A merge.
    t.both("reset", "-q", "--hard"); t.both("checkout", "-q", "-b", "o", "HEAD~2"); t.both("commit", "-q", "-n", "--allow-empty", "-m", "side"); t.both("merge", "-q", "--no-commit", "--no-ff", "main", ok=False); log(t, t.g), log(t, t.b); go(t, *q, "--no-edit")
    # A linked worktree, a file that is not executable, one without `#!`, one that is no program.
    t.both("worktree", "add", "-q", "../w"); log(t, t.g), log(t, t.b); go(t, *q, "--allow-empty", "-m", "linked", cwd="../w")
    hook(t, "pre-commit", NOTE, 0o644); go(t, *q, "--allow-empty", "-m", "ignored"); t.both("config", "advice.ignoredHook", "false"); go(t, *q, "--allow-empty", "-m", "ignored"); hook(t, "pre-commit", NOTE.split("\n", 1)[1]); go(t, *q, "--allow-empty", "-m", "plain"); hook(t, "pre-commit", "#!/no/such/program\n"); go(t, *q, "--allow-empty", "-m", "bad", err=False); hook(t, "pre-commit", "#!/bin/sh\nkill -9 $$\n"); go(t, *q, "--allow-empty", "-m", "killed"); hook(t, "pre-commit", "#!/bin/sh\nexit 0\n")
    # core.hooksPath, relative to the top, and with a name that needs quotes.
    for d in (t.g, t.b): sh("git", ["config", "core.hooksPath", "my 'hooks"], d)
    hook(t, "pre-commit", where="{d}/my 'hooks"); go(t, *q, "--allow-empty", "-m", "path", cwd="s")
if section("checkout"):
    for skip in ((), ("post-index-change",)):
        t = standard(); all_of(t, skip); t.both("config", "advice.detachedHead", "false")
        for a in (["checkout", "side"], ["checkout", "main"], ["checkout"], ["checkout", "-f"], ["checkout", "-b", "n1"], ["checkout", "-b", "n2", "v1"], ["checkout", "-B", "n2", "main"], ["checkout", "nope"], ["checkout", "v1", "--", "a"], ["checkout", "--", "a"], ["checkout", "--", "nope"], ["checkout", "--orphan", "x"], ["checkout", "-f", "main"], ["checkout", "--detach"], ["switch", "side"], ["switch", "-c", "n3"], ["switch", "-d", "v1"], ["restore", "a"], ["restore", "-S", "a"], ["restore", "-s", "main", "-SW", "."], ["reset", "--hard"], ["reset", "--soft", "HEAD~1"], ["reset"], ["reset", "-q", "main"], ["reset", "-q", "a"], ["reset", "--keep", "HEAD"], ["reset", "--merge", "side"], ["reset", "--hard", "main"]): go(t, *a, err=False)
        go(t, "checkout", "side", cwd="d", err=False); t.write("a", "changed\n"); go(t, "checkout", "main", err=False); go(t, "checkout", "-f", "main", err=False)
        go(t, "worktree", "add", "../w1", err=False); go(t, "worktree", "add", "--no-checkout", "../w2", err=False); go(t, "checkout", "-b", "linked", cwd="../w1", err=False); go(t, "checkout", "side", cwd="../w1/d", err=False)
        hook(t, "post-checkout", NOTE + "exit 5\n"); go(t, "checkout", "n1", err=False); go(t, "checkout", "--", "a", err=False); go(t, "worktree", "add", "../w3", err=False)
    t = Twin(); all_of(t); go(t, "checkout", "-b", "x"); t.write("a", "1"); go(t, "add", "a", err=False, times=False); go(t, "reset", err=False)
REFS = """#!/bin/sh
base=$(pwd | sed 's,\\(/t/[0-9]*/[gb]\\)/.*,\\1,')
{ echo "== $0 [$*] in $(pwd)"; cat; } >> "$base/log"; echo told; [ "$1" != "$STOP" ]
"""
def told(t, *a, **k):
    """git also tells of its work on `packed-refs` (an extra `aborted`), and gives no old id for deletions."""
    global clock
    x = t(*a, state=False, err=False, **k); l = []
    for d in (t.g, t.b):
        v = re.sub(rb"(?m)^[0-9a-f]{40} (0{40}) ", rb"- \1 ", log(t, d)); parts = re.split(rb"(?m)^(?=== )", v)[1:]; keep = []
        for i, p in enumerate(parts):
            if b"[aborted]" in p and not (keep and p.split(b"\n", 1)[1] == keep[-1].split(b"\n", 1)[1] and b"[prepared]" in keep[-1]): continue
            if keep and p == keep[-2 if len(keep) > 1 else -1] and b"[prepared]" in p and b" " + b"0" * 40 + b" " in p: keep.append(p); continue
            keep.append(p)
        out = []
        for p in keep:  # a deletion that git tells twice
            if len(out) > 1 and b"- " + b"0" * 40 in p and p == out[-2]: out.append(p); continue
            out.append(p)
        while len(out) > 3 and out[-2:] == out[-4:-2]: out = out[:-2]
        l.append(out)
    check(l[0] == l[1], " ".join(a), "told", l[0], "ours:", l[1]); t.same(" ".join(a)); log(t, t.g); log(t, t.b)
if section("refs"):
    t = standard(); hook(t, "reference-transaction", REFS); t.both("config", "advice.detachedHead", "false"); n = 0
    many = (["branch", "y"], ["branch", "-f", "y", "v1"], ["branch", "-m", "y", "z"], ["branch", "-m", "main", "m2"], ["branch", "-m", "m2", "m2/s"], ["branch", "-c", "z", "z2"], ["tag", "q"], ["tag", "-m", "x", "q2"], ["tag", "-d", "q"], ["update-ref", "refs/x/y", "HEAD"], ["update-ref", "refs/heads/m2/s", "HEAD~1", "HEAD"], ["update-ref", "-d", "refs/x/y"], ["update-ref", "refs/heads/z", "HEAD", "v1"], ["update-ref", "refs/heads/z", "HEAD", "HEAD"], ["symbolic-ref", "refs/s", "refs/heads/z"], ["checkout", "-q", "-b", "n"], ["checkout", "-q", "z"], ["checkout", "-q", "-B", "n", "side"], ["checkout", "-q", "--detach"], ["checkout", "-q", "n"], ["reset", "-q", "--hard", "z"], ["reset", "-q", "HEAD~1"], ["branch", "-D", "z"], ["branch", "-D", "n", "side"], ["commit", "-q", "--allow-empty", "-m", "c"], ["worktree", "add", "../w1"])
    for stop in ("", "prepared", "committed"):
        ENV["STOP"] = stop
        # Where the hook stops a rename, git leaves a file `.tmp-renamed-log` and the branch without reflog.
        for a in many:
            if stop != "prepared" or "-m" not in a or a[0] != "branch": told(t, *a)
        t.both("checkout", "-q", "-f", "-B", "main", "v2^{commit}", ok=False); log(t, t.g); log(t, t.b)
        for x in ("m2/s", "y", "z", "z2"): t.both("branch", "-D", x, ok=False)
        t.both("tag", "-d", "q2", ok=False); t.both("branch", "-f", "side", "v1", ok=False); log(t, t.g); log(t, t.b)
    del ENV["STOP"]
if section("clone"):
    # Hooks that come with a repository do not run, whatever it contains; those of the user do.
    t = Twin(); t.write("a", "1\n"); t.write(".githooks/post-checkout", "#!/bin/sh\ntouch /tmp/bgit-owned\n", 0o755); t.write("hooks/post-checkout", "#!/bin/sh\ntouch /tmp/bgit-owned\n", 0o755); t.write(".gitconfig", "[core]\n\thooksPath = .githooks\n"); t.commit("c"); hook(t, "post-checkout", "#!/bin/sh\ntouch /tmp/bgit-owned\n"); hook(t, "post-index-change", "#!/bin/sh\ntouch /tmp/bgit-owned\n")
    for i, a in enumerate((["clone", "-q", t.b, "../c0"], ["clone", "-q", "--bare", t.b, "../c1"])):
        r = sh(B, a, t.b); check(r.returncode == 0 and not os.path.exists("/tmp/bgit-owned"), "clone runs no hook of the other side", r.stderr)
    check(not os.listdir(t.b + "/../c0/.git/hooks") if os.path.isdir(t.b + "/../c0/.git/hooks") else True, "no hooks in the clone")
    t = Twin(); t.write("a", "1\n"); t.commit("c"); g = T + "/given"; open(g, "w").write(f"[core]\n\thooksPath = {T}/mine\n"); os.makedirs(T + "/mine")
    for n in ("post-checkout", "post-index-change"): open(f"{T}/mine/{n}", "w").write(NOTE); os.chmod(f"{T}/mine/{n}", 0o755)
    for a in ([], ["-n"], ["--bare"]):
        old = ENV["GIT_CONFIG_GLOBAL"]; ENV["GIT_CONFIG_GLOBAL"] = g; seen = []
        for d, p in ((t.g, "git"), (t.b, B)): r = sh(p, ["clone", "-q", *a, ".", "../k"], d); seen.append((r.returncode, t.norm(d, open(d + "/../log", "rb").read()) if os.path.exists(d + "/../log") else b"")); shutil.rmtree(d + "/../k"); os.path.exists(d + "/../log") and os.unlink(d + "/../log")
        ENV["GIT_CONFIG_GLOBAL"] = old; check(seen[0] == seen[1], "clone", a, *seen)
finish()
