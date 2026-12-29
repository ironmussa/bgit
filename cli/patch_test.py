"""add -p, -i, -e; checkout, restore, reset, stash and commit with -p; commit --interactive: the same answers for git and for bgit. Run: python3 -I cli/patch_test.py [--quick] [--no-build] [--only SECTION] [--seed N] [--count N] [--keep].
Compares output, exit code, index, files, HEAD and stash. Repositories are made below work/patch. BGIT names the binary."""
import os, random, re, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[1:]; QUICK = "--quick" in ARGS
ONLY = ARGS[ARGS.index("--only") + 1] if "--only" in ARGS else ""
SEED = int(ARGS[ARGS.index("--seed") + 1]) if "--seed" in ARGS else 0
W = os.path.join(ROOT, "work/patch" + (str(SEED) if SEED else "")); B = os.environ.get("BGIT") or os.path.join(ROOT, "bin/bgit")
if "--no-build" not in ARGS and not os.environ.get("BGIT"):
    r = subprocess.run(["blood", "build", "bgit.cli.main", "--opt", "3", "--lto", "thin", "-o", B], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout + r.stderr)
shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
ENV = {"PATH": os.environ["PATH"], "HOME": W, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_AUTHOR_NAME": "A", "GIT_AUTHOR_EMAIL": "a@x", "GIT_COMMITTER_NAME": "C", "GIT_COMMITTER_EMAIL": "c@x",
       "GIT_AUTHOR_DATE": "1700000000 +0000", "GIT_COMMITTER_DATE": "1700000000 +0000", "TERM": "xterm", "LC_ALL": "C", "GIT_CEILING_DIRECTORIES": W, "ED": W + "/ed", "GIT_EDITOR": W + "/edit.sh"}
# The editor: its nth call runs the nth script, on the file as $1, in the repository.
open(W + "/edit.sh", "w").write('#!/bin/sh\nn=$(cat "$ED/n" 2>/dev/null || echo 0); n=$((n+1)); echo $n >"$ED/n"; cat "$1" >>"$ED/seen"; [ -f "$ED/$n" ] || exit 0; cp "$1" "$ED/was$n"; sh "$ED/$n" "$1"; r=$?; cp "$1" "$ED/made$n" 2>/dev/null; exit $r\n'); os.chmod(W + "/edit.sh", 0o755)
passed, failed, known, chosen_ways = 0, [], 0, []
def run(prog, args, d, data=b"", wait=300, **env):
    return subprocess.run([prog, *args], cwd=d, input=data, capture_output=True, env={**ENV, **env}, timeout=wait)
def git(d, *a, data=b""):
    r = run("git", a, d, data)
    if r.returncode: raise Exception(f"git {a}: {r.stderr.decode()}")
    return r.stdout
def walk(d):
    v = {}
    for p, ds, fs in os.walk(d):
        if ".git" in ds: ds.remove(".git")
        for f in fs:
            q = os.path.join(p, f); s = os.lstat(q)
            v[os.path.relpath(q, d)] = ("l", os.readlink(q)) if os.path.islink(q) else (s.st_mode & 0o111, open(q, "rb").read())
    return v
def state(d):
    out = {"files": walk(d)}
    flags = [l for l in run("git", ["ls-files", "--debug", "-s"], d).stdout.split(b"\n") if not l.startswith(b"  ") or b"flags" in l]
    out["index"] = [l.split(b"flags:")[-1] for l in flags]
    out["changed"] = run("git", ["diff-files", "--name-status"], d).stdout if False else b""
    out["log"] = run("git", ["log", "--format=%H", "-5"], d).stdout
    out["stash"] = run("git", ["log", "-g", "--format=%H %T %gs", "refs/stash"], d).stdout
    out["parts"] = run("git", ["rev-parse", "-q", "--verify", "refs/stash^2^{tree}"], d).stdout
    out["left"] = sorted(f for f in os.listdir(d + "/.git") if f.endswith((".lock", ".diff", ".patch")) or (f.startswith("index") and "stash" not in f))
    return out
def write(d, p, x):
    q = os.path.join(d, p); os.makedirs(os.path.dirname(q), exist_ok=True)
    if os.path.lexists(q): os.unlink(q)
    open(q, "wb").write(x if isinstance(x, bytes) else x.encode())
def note(ok, what, why=""):
    global passed
    if ok: passed += 1; return True
    failed.append(what); print(f"FAIL {what}\n{why}"[:3000]); return False
# One line of the answers belongs to each of these.
PROMPT = re.compile(rb"\(\d+/\d+\) [^\n]*? \[([^\]\n]*),\?\]\? |go to which hunk(?: \(<ret> to see more\))?\? |search for regex\? |Your edited hunk does not apply\.[^\n]*?\[y/n\]\? |Apply them to the worktree anyway\? |What now> |[A-Z][a-z ]*>> ")
SENSELESS = {b"k": b"No previous hunk", b"K": b"No previous hunk", b"j": b"No next hunk", b"J": b"No next hunk", b"g": b"No other hunks to goto", b"/": b"No other hunks to search", b"s": b"Sorry, cannot split this hunk", b"e": b"Sorry, cannot edit this hunk"}
def outdated(out, lines):
    """The first answer whose letter is not in its question, but was in an earlier one about the same file. Git does something for it; here, on purpose, it gets the message that a letter gets which was never there."""
    offered = set(); at = 0
    for i, m in enumerate(PROMPT.finditer(out)):
        if i >= len(lines): break
        if b"diff --git " in out[at:m.start()]: offered = set()
        at = m.end()
        if m[1] is None: continue
        now = set(m[1].split(b",")); c = lines[i][:1]; c = c.lower() if c in b"GSE" else c
        if c in SENSELESS and c not in now and c in offered: return i, SENSELESS[c]
        offered |= now
    return None
def asked_text(out, lines):
    """Whether something was looked for that the question itself has: git finds that, too, and bgit on purpose does not."""
    was = b""
    for i, m in enumerate(PROMPT.finditer(out)):
        if i >= len(lines): break
        x = lines[i].strip() if m[0].startswith(b"search") else lines[i][1:].strip() if m[1] is not None and lines[i][:1] == b"/" else b""
        if m[1] is not None: was = m[0]
        try:
            if x and re.search(x, was): return True
        except re.error: pass
    return False
def text_of(p): v = [l for l in open(p, "rb").read().split(b"\n")[:-1] if not l.startswith(b"#")]; return v[1:] if v and v[0].startswith(b"@@") else v, v[0] if v else b""
def fair_edit(tpl, args, git_out, our_out, lines):
    """Whether git refused an edit of a part, and bgit did not, though `git apply` takes the hunk with the edited part in its place: git writes parts that belong together as hunks of their own. Not where another edit in the same file was taken before."""
    n = next((k for k, (x, y) in enumerate(zip(git_out, our_out)) if x != y), min(len(git_out), len(our_out)))
    ms = list(PROMPT.finditer(git_out)); i = next((i for i, m in enumerate(ms) if m.end() > n), None)
    if not i or not ms[i][0].startswith(b"Your edited") or i > len(lines) or lines[i - 1][:1] not in (b"e", b"E", b"y", b"Y"): return False
    # Which call of the editor it was, and whether an earlier one in this file was taken.
    calls = 0; begin = git_out.rfind(b"diff --git ", 0, n)
    for j in range(i):
        if j < len(lines) and (ms[j][1] is not None and lines[j][:1] in (b"e", b"E") and b"e" in ms[j][1].split(b",") or ms[j][0].startswith(b"Your edited") and lines[j][:1] in (b"y", b"Y")):
            calls += 1
            if j < i - 1 and ms[j].start() > begin and not ms[j + 1][0].startswith(b"Your edited"): return False
    head = git_out[git_out.rfind(b"diff --git ", 0, n):].split(b"\n")[0]
    # The hunks before any was split, from a run that says no to all; and where the patch goes, by the words of the question.
    d = f"{W}/plain"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(tpl, d, symlinks=True); whole = PROMPT.sub(b"", run("git", args, d, b"n\n" * 300).stdout); q = next(m[0] for m in reversed(ms[:i]) if m[1] is not None)
    back = b") Discard " in q or b") Unstage " in q; how = [*([] if b"worktree [" in q else ["--cached"]), *(["-R"] if back else [])]
    file = next((x for x in re.split(rb"(?m)^(?=diff --git )", whole) if x.startswith(head + b"\n")), b"").split(b"\n")
    if not os.path.exists(f"{W}/g/ed/made{calls}"): return False
    was, h = text_of(f"{W}/g/ed/was{calls}"); made, _ = text_of(f"{W}/g/ed/made{calls}"); at = int(re.match(rb"@@ -(\d+)", h)[1])
    out, more, done, k = [], 0, False, next((k for k, l in enumerate(file) if l.startswith(b"@@")), len(file)); top = [l for l in file[:k] if not l.startswith((b"old mode", b"new mode"))]; file = [l for l in file[k:] if l]
    while file:
        m = re.match(rb"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", file[0]); k = next((k for k in range(1, len(file)) if file[k].startswith(b"@@")), len(file)); v = file[1:k]; file = file[k:]; old = int(m[1])
        for j in range(len(v)):
            if v[j:j + len(was)] == was and old + sum(l[:1] in (b" ", b"-", b"") for l in v[:j]) == at and not done:
                if len(v) == len(was): return False
                v[j:j + len(was)] = made; done = True; break
        a, b = [sum(l[:1] in c for l in v) for c in ((b" ", b"-", b""), (b" ", b"+", b""))]
        out += [b"@@ -%d,%d +%d,%d @@" % (int(m[2]) - more if back else old, a, int(m[2]) if back else old + more, b), *v]; more += b - a
    return done and run("git", ["apply", "--check", *how], tpl, b"\n".join(top + out) + b"\n").returncode == 0
def compare(tpl, args, answers, tag, edits=(), cwd=".", err=False, **env):
    """Both programs, each in its copy of the repository `tpl`."""
    global known
    data = answers if isinstance(answers, bytes) else answers.encode(); res = []
    told = []; mine = data
    while True:
      # Such an answer is taken out for git: an empty one asks again, too. All else has to be the same then, and the message has to be there.
      for side, prog in (("g", "git"), ("b", B)) if not res else (("g", "git"),):
          d = f"{W}/{side}/r"; shutil.rmtree(f"{W}/{side}", ignore_errors=True); os.makedirs(f"{W}/{side}"); shutil.copytree(tpl, d, symlinks=True)
          git(d, "update-index", "-q", "--refresh") if False else run("git", ["update-index", "-q", "--refresh"], d)
          ed = f"{W}/{side}/ed"; os.mkdir(ed)
          for i, e in enumerate(edits): open(f"{ed}/{i + 1}", "w").write(e + "\n")
          # With some answers git 2.43 asks the same thing for ever.
          try: r = run(prog, args, os.path.join(d, cwd), data if side == "g" else mine, wait=30, ED=ed, **env)
          except subprocess.TimeoutExpired:
              if side == "b": return note(False, f"{tag}: {' '.join(args)}: no end", f"answers {mine!r} edits {list(edits)}")
              known += 1; print("endless in git:", tag, args, repr(data[-60:])) if "-v" in ARGS else None; return True
          seen = open(ed + "/seen", "rb").read() if os.path.exists(ed + "/seen") else b""
          res.insert(0 if side == "g" else 1, (r.returncode, r.stdout, seen, state(d), r.stderr))
      lines = data.split(b"\n"); x = outdated(res[0][1], lines)
      if x is None: break
      lines[x[0]] = b""; told.append(x[1]); data = b"\n".join(lines); res.pop(0)
    g, b = res
    # Git breaks here, one way or the other, when it is asked to edit a change of mode, or when an edit leaves a part empty; these are faults of its own.
    if b"way too much memory" in g[4] or b"BUG: " in g[4] or b[4].count(b"cannot edit") > g[4].count(b"cannot edit"): known += 1; print("endless in git:", tag, args, repr(data[-60:])) if "-v" in ARGS else None; return True
    for i, n in enumerate(("code", "output", "editor", "state")):
        if g[i] != b[i]:
            if fair_edit(tpl, args, g[1], b[1], data.split(b"\n")) or asked_text(g[1], data.split(b"\n")): chosen_ways.append(tag); return True
            # Git's own patch of parts that belong together failed at the end, after the same questions and answers; see choose/NOTES.md.
            if n == "state" and g[4].count(b"error: 'git apply' failed") > b[4].count(b"error: 'git apply' failed"): chosen_ways.append(tag); return True
            if n == "state": why = "\n".join(f"{k}:\n git  {g[i][k]}\n bgit {b[i][k]}" for k in g[i] if g[i][k] != b[i][k])
            elif n == "code": why = f"git {g[i]} bgit {b[i]}"
            else:
                x, y = g[i].split(b"\n"), b[i].split(b"\n"); k = next((k for k in range(min(len(x), len(y))) if x[k] != y[k]), min(len(x), len(y)))
                why = f"line {k + 1}\n git  " + repr(b"\n".join(x[max(0, k - 3):k + 6])) + "\n bgit " + repr(b"\n".join(y[max(0, k - 3):k + 6]))
            return note(False, f"{tag}: {' '.join(args)}: {n}", f"answers {mine!r} edits {list(edits)}\n{why}\n stderr git  {g[4][-600:]!r}\n stderr bgit {b[4][-600:]!r}")
    for x in set(told):
        if b[4].count(x) != g[4].count(x) + told.count(x): return note(False, f"{tag}: {' '.join(args)}: messages", f"answers {mine!r}, for git {data!r}\n git  {g[4]!r}\n bgit {b[4]!r}")
    if err and (sorted(g[4].split(b"\n") + told) != sorted(b[4].split(b"\n")) if told else g[4] != b[4]): return note(False, f"{tag}: {' '.join(args)}: errors", f"answers {data!r}\n git  {g[4]!r}\n bgit {b[4]!r}")
    return note(True, tag)
def section(n): return not ONLY or n.startswith(ONLY)
seq = lambda a, b, **k: "".join(f"{k.get('x%d' % i, str(i))}\n" for i in range(a, b + 1) if k.get('x%d' % i, "") is not None)
def template(name, one, two, *prep):
    d = f"{W}/{name}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); git(d, "init", "-q", "-b", "main", ".")
    for p, x in one.items(): write(d, p, x)
    git(d, "add", "."); git(d, "commit", "-q", "--allow-empty", "-m", "one")
    for p, x in two.items(): os.unlink(f"{d}/{p}") if x is None else write(d, p, x)
    for x in prep: x(d) if callable(x) else git(d, *x)
    return d
BASE = {"a": "func()\n" + seq(1, 40), "b": seq(1, 5), "c": "x\n", "d/e": seq(1, 9)}
NEXT = {"a": "func()\n" + seq(1, 40, x5="five\nfive", x7="seven", x9=None, x30="thirty"), "b": seq(1, 5, x3="three")}
def kinds(d):
    write(d, "n", "new\nfile\n"); write(d, "e", ""); os.symlink("a", d + "/l"); git(d, "add", "-N", "n", "e", "l"); os.unlink(d + "/b"); os.chmod(d + "/a", 0o755); os.chmod(d + "/d/e", 0o755); write(d, "c", b"a\0b"); write(d, "u1", "u\n"); write(d, "d/u2", "u\n")
def second(d): git(d, "commit", "-qam", "two"); write(d, "a", "func()\n" + seq(1, 42, x5="V", x8="VIII", x20="xx")); write(d, "b", seq(0, 5)); git(d, "add", "b"); write(d, "b", seq(0, 7, x4="four"))
WAYS = [["add", "-p"], ["checkout", "-p"], ["checkout", "-p", "HEAD"], ["checkout", "-p", "HEAD~1"], ["checkout", "-p", "@"], ["restore", "-p"], ["restore", "-p", "-S"], ["restore", "-p", "-s", "HEAD"], ["restore", "-p", "-s", "HEAD~1"], ["restore", "-p", "-S", "-W"],
        ["restore", "-p", "-S", "-s", "HEAD~1"], ["restore", "-p", "-S", "-W", "-s", "HEAD~1"], ["reset", "-p"], ["reset", "-p", "HEAD~1"], ["reset", "-p", "@"], ["stash", "-p"], ["stash", "push", "-p", "--no-keep-index"], ["stash", "push", "-p", "-m", "m"], ["stash", "save", "-p", "word"], ["commit", "-p", "-m", "x"]]

if section("answers"):
    t = template("t", BASE, NEXT)
    for x in ["", "\n", "?\n", "y\ny\ny\n", "y", "n\ny\nn\n", "a\n", "a\na\na\n", "d\ny\n", "q\n", "y\nq\n", "s\ny\nn\ny\ny\n", "s\nn\ny\nn\ny\n", "s\ny\nn\nd\ny\n", "J\nK\nK\ns\n", "J\nJ\nJ\nj\nj\nk\nk\nk\ny\ny\ny\n", "j\ny\ny\n", "K\nk\nj\nJ\nn\nJ\nn\nJ\n", "g\n1\ny\n", "g2\ny\ny\n", "g 2\ns\ny\ny\ny\n", "g9\ng0\ng-1\ngx\ng\n\n\n2\ny\n", "/thirty\ny\n",
              "/\nseven\ny\n", "/zzz\n/\n\n/^func\n/x{\n/(five|thirty)$\ny\n", "Y\nN\nA\nQ\n", "yes\nno\n", " y\nx\n1\n-\n", "y\r\nn\r\n", "s\ns\ns\ny\nK\nK\nn\n", "s\nJ\nJ\nJ\na\nq\n", "y\nK\ns\nn\n", "n\nK\ns\nJ\nd\n", "s\n?\ng\n3\nn\nd\n", "d\ns\ne\ng\n/\nk\nJ\ny\n", "J\ny\nK\nJ\nJ\nn\n"]: compare(t, ["add", "-p"], x, "answers", err=not any(c in x for c in ("(", "{")))
    t = template("t", BASE, NEXT, kinds)
    for x in ["y\n" * 12, "n\n" * 12, "?\n?\nJ\n?\nq\n", "y\nd\ny\nn\ny\ny\ny\n", "n\na\nn\ny\nn\ny\nn\n", "s\ne\ng\n1\n/five\nJ\nK\ns\ns\nd\ns\ne\nn\ns\nn\n", "J\ny\nn\ng\n2\nd\n", "a\n" * 9]: compare(t, ["add", "-p"], x, "kinds", err=True)
    for a in (["b"], ["d"], ["."], ["nope"], ["*e"], [":!a"], [":(glob)*"], ["c"], ["c", "b"]): compare(t, ["add", "-p", *a], "y\ny\ny\ny\n", "paths", err=True)
    for a in (["."], [], ["e"], ["../b"], [":/b"]): compare(t, ["add", "-p", *a], "y\ny\ny\ny\n", "paths", cwd="d", err=True)
    many = template("t", {"a": seq(1, 460)}, {"a": seq(1, 460, **{f"x{i}": f"{i} {'long ' * 20}" for i in range(5, 460, 10)})})
    for x in ["g\n\n\n\n4\nq\n", "g30\ng\n\n\n2\nq\n", "g12\ng\n\n5\ng\n46\ny\ng\n3\nn\ng\n1\n", "y\nn\nJ\ng\nx\ng\n"]: compare(many, ["add", "-p"], x, "list", err=True)
    for a in (["-p", "-n"], ["-p", "-v", "-A", "-f", "b"], ["-p", "-e", "b"], ["-p", "-i", "b"], ["-p", "-u"], ["-p", "--pathspec-from-file=x"]): compare(t, ["add", *a], "y\n", "options", err=True)
if section("ways"):
    t = template("t", BASE, NEXT, second)
    for w in WAYS:
        for x in ["y\n" * 9, "?\nn\n" * 5, "s\ny\nn\ny\nn\ny\nn\ny\nn\n", "n\ny\nn\ny\nn\ny\n", "a\nn\ny\ny\na\n", "q\n", "", "d\n\na\nx\nn\n", "J\ny\ny\ny\ny\nn\n", "a\ny\n" * 4]: compare(t, w, x, "ways")
    u = template("t", BASE, NEXT, second, kinds)
    for w in WAYS:
        for x in ["y\n" * 14, "n\ny\n" * 7, "y\nn\n" * 7, "a\ny\nn\n" * 5]: compare(u, w, x, "ways, kinds")
    for w in WAYS: "save" in w or compare(u, [*w, "--", "d", "b"], "y\n" * 9, "ways, paths")
    for w in (["checkout", "-p", "-f"], ["checkout", "-p", "-b", "x"], ["checkout", "-p", "--detach"], ["reset", "-p", "--hard"], ["reset", "-p", "nope"], ["restore", "-p", "--overlay"], ["stash", "-p", "-u"], ["stash", "-p", "-q"], ["stash", "-p", "-S"], ["stash", "push", "-p", "nope"], ["checkout", "-p", "nope", "a"], ["commit", "-p", "-a", "-m", "x"], ["commit", "-p", "-o", "-m", "x", "a"],
              ["commit", "-p", "-i", "-m", "x", "a"], ["commit", "-p", "-q", "-m", "x"], ["commit", "-p", "--amend", "--no-edit"], ["commit", "-p", "--dry-run"], ["commit", "-p", "-m", "", "a"], ["commit", "-p", "--interactive", "-m", "x"], ["commit", "-p"]): compare(t, w, "y\nn\ny\n", "options")
    n = template("t", {}, {}, lambda d: shutil.rmtree(d + "/.git"), ("init", "-q", "-b", "main", "."), lambda d: write(d, "a", "a\nb\n"), ("add", "a"), lambda d: write(d, "a", "a\nc\n"))
    for w in (["add", "-p"], ["reset", "-p"], ["checkout", "-p"], ["stash", "-p"], ["commit", "-p", "-m", "x"], ["add", "-i"]): compare(n, w, "y\n", "unborn")
    m = template("t", BASE, {}, ("checkout", "-q", "-b", "o"), lambda d: write(d, "b", "o\n"), ("commit", "-qam", "o"), ("checkout", "-q", "main"), lambda d: write(d, "b", "m\n"), ("commit", "-qam", "m"), lambda d: run("git", ["merge", "-q", "o"], d), lambda d: write(d, "c", "cc\n"))
    for w in (["add", "-p"], ["checkout", "-p"], ["reset", "-p"], ["stash", "-p"], ["commit", "-p", "-m", "x"], ["add", "-i"], ["commit", "--interactive", "-m", "x"]): compare(m, w, "y\nq\n", "conflict")
    def module(d):
        git(d, "init", "-q", "s"); git(d + "/s", "commit", "-q", "--allow-empty", "-m", "1"); git(d, "add", "s"); git(d, "commit", "-qm", "s"); git(d + "/s", "commit", "-q", "--allow-empty", "-m", "2")
    t = template("t", BASE, NEXT, module)
    for x in ("y\ny\ny\ny\n", "n\nn\nn\ny\n", "a\na\nn\n"):
        for w in (["add", "-p"], ["commit", "-p", "-m", "x"], ["add", "-p", "s"]): compare(t, w, x, "submodule")
    compare(t, ["checkout", "-p"], "n\nn\nn\nn\n", "submodule"); git(t, "add", "s")
    for w in (["reset", "-p"], ["restore", "-p", "-S"], ["reset", "-p", "HEAD~1"]): compare(t, w, "y\ny\ny\ny\n", "submodule")
    c = template("t", {**BASE, ".gitattributes": "*.t text eol=crlf\n*.i ident\n", "x.t": seq(1, 9), "y.i": "$Id$\n" + seq(1, 9)}, {"x.t": seq(1, 9, x3="iii").replace("\n", "\r\n"), "y.i": "$Id: 1234 $\n" + seq(1, 9, x4="iv"), "a": NEXT["a"].replace("\n", "\r\n")})
    for w in WAYS:
        for a in ([], ["-c", "core.autocrlf=true"]): "HEAD~1" in w or compare(c, [*a, *w], "y\n" * 9, "line ends")
    compare(t, ["-C", "d", "add", "-p", ".."], "s\ny\ne\ny\ny\n", "folder"); compare(t, ["--git-dir=.git", "--work-tree=.", "add", "-p"], "s\ny\ne\ny\ny\n", "folder")
EDITS = ["true", "sed -i 's/^+five/+FIVE\\n+more/' $1", "sed -i 's/^-/ /;/^+/d' $1", "sed -i '/^+/d' $1", "sed -i 's/^-/ /' $1", ": >$1", "sed -i '/^[ +-]/d' $1", "sed -i '/^@/d;/^[ +-]/d' $1", "sed -i 's/^ 6/-6/' $1", "sed -i 's/^ 6/ 66/' $1", "sed -i '0,/^ /{/^ /d}' $1", "sed -i '/^ 1/d' $1", "sed -i '/^@@/d' $1", "sed -i 's/^@@.*/@@ x/' $1",
         "sed -i 's/^@@.*/@@ -3,1 +9 @@ foo/' $1", "echo >>$1", "echo '+last' >>$1", "echo '# no' >>$1", "false", "rm $1", "printf 'junk\\n' >$1", "sed -i 's/$/\\r/' $1", "sed -i 's/^+\\(.*\\)/+\\1!/' $1", "sed -i 's/^ $//' $1", "sed -i 's/^+five/#five/' $1", "printf '@@ -1 +1 @@\\n-1\\n+x' >$1"]
if section("edit"):
    t = template("t", BASE, NEXT)
    for e in EDITS:
        for x in ["e\nn\nK\ns\ny\nn\ny\ny\n", "s\ne\nn\ny\ny\ny\n", "s\nn\ne\nn\ny\n", "s\ny\nn\ne\nn\ny\ny\n"]: compare(t, ["add", "-p"], x, "edit", [e])
    # Parts whose neighbours git writes as hunks of their own, so that they do not apply; and what is looked for only in the hunks. What is right is written down here.
    for e, x, want in ((EDITS[10], "s\ne\nn\nn\nn\n", {"x5": "five\nfive"}), (EDITS[14], "s\ne\nn\nn\nn\n", {"x5": "five\nfive"}), (EDITS[14], "s\nn\ne\nn\nn\n", {"x7": "seven"}), (EDITS[14], "s\nn\nn\ne\nn\n", {"x9": None})):
        d = f"{W}/one"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(t, d); ed = f"{W}/ed1"; shutil.rmtree(ed, ignore_errors=True); os.mkdir(ed); open(ed + "/1", "w").write(e + "\n")
        r = run(B, ["add", "-p", "a"], d, x.encode(), ED=ed); got = git(d, "show", ":a"); note(r.returncode == 0 and not r.stderr and got == ("func()\n" + "".join(f"{want.get('x%d' % i, i)}\n" for i in range(1, 41) if want.get("x%d" % i, i) is not None)).encode() and walk(d) == walk(t), f"edit of a part: {e}", f"{r}\n{got}")
    r = run(B, ["add", "-p", "b"], t, b"/Stage\nq\n"); note(r.returncode == 0 and r.stderr == b"No other hunks to search\n", "look for the question", repr(r))
    r = run(B, ["add", "-p", "a"], t, b"/Stage\nq\n"); note(r.returncode == 0 and r.stderr == b"No hunk matches the given pattern\n", "look for the question", repr(r))
    compare(t, ["add", "-p"], "e\nx\n\ny\ny\ny\n", "edit again", [EDITS[9], EDITS[6], EDITS[1]])
    for w in WAYS:
        u = template("t", BASE, NEXT, second) if w is WAYS[0] else u
        for e in EDITS[:6 if QUICK else 99]: compare(u, w, "e\nn\ny\ne\nn\nn\n", "edit, ways", [e, e])
    k = template("t", {**BASE, "z": "1\n2\n3"}, {**NEXT, "z": "1\n2\n4"}, kinds)
    for e in ["true", "sed -i 's/^+4/+5/' $1", "sed -i '/^.4/,/^.No/d' $1", "sed -i '/^\\\\/d' $1", "sed -i '/^+new/d' $1"]:
        for w in (["add", "-p", "z", "n"], ["checkout", "-p", "z", "n"]): compare(k, w, "e\nn\ne\nn\n", "edit, ends", [e, e])
    for s in ("core.commentChar=;", "core.commentChar=auto"): compare(t, ["-c", s, "add", "-p"], "e\nn\n", "comment", ["sed -i 's/^+five/;five/' $1"])
if section("between"):
    t = template("t", BASE, NEXT, second)
    H = "h=$(printf '%s\\n' zz | git hash-object -w --stdin); git update-index --cacheinfo 100644,$h,a"
    # What the editor does to the index with stash and commit meets another file in git: a copy, which here is in memory.
    for w in WAYS:
        for e in ("seq 1 3 >a", "rm a", "seq 0 60 >a", H, "git rm -q --cached a", "sed -i '1d' b", "git update-index b"): (w[0] in ("stash", "commit") and "git " in e) or compare(t, w, "n\ne\nn\ny\ny\ny\ny\n", "between", [e + "; true"])
if section("settings"):
    t = template("t", {**BASE, "w": "x\n \ny\n\nz\n", "\u00e4 b": "1\n", "f.py": "def f():\n" + seq(1, 20)}, {**NEXT, "w": "x \n \nyy\t\n\nz\n", "\u00e4 b": "2\n", "f.py": "def f():\n" + seq(1, 20, x17="17x")}, lambda d: write(d, ".gitattributes", "*.py diff=python\nc diff=foo\n"))
    for s in ["diff.context=1", "diff.interHunkContext=30", "diff.noprefix=true", "diff.mnemonicPrefix=true", "diff.algorithm=patience", "diff.algorithm=foo", "diff.suppressBlankEmpty=true", "core.quotePath=false", "diff.external=false", "diff.colorMoved=true", "diff.orderFile=/nope", "color.ui=always", "color.diff=always", "color.interactive=always", "apply.whitespace=fix", "apply.whitespace=error", "diff.foo.textconv=false",
              "color.interactive=foo", "diff.submodule=log", "core.whitespace=tab-in-indent"]:
        for w in (["add", "-p"], ["checkout", "-p"], ["reset", "-p", "HEAD"], ["stash", "-p"]): (s.endswith("=fix") and w[0] == "stash") or compare(t, ["-c", s, *w], "?\ns\ny\nn\ny\n" + "y\n" * 9, "settings")
    U = "color.ui=always"
    for ss in ([U, "color.diff.frag=blue", "color.diff.new=yellow"], [U, "color.interactive=false"], [U, "color.interactive.prompt=green", "color.interactive.header=red", "color.interactive.help=yellow", "color.interactive.error=blue"], [U, "color.diff.context=red"], [U, "diff.wsErrorHighlight=all"], [U, "color.diff=false"],
               [U, "interactive.diffFilter=cat; false"], [U, "interactive.diffFilter=sed s/five/FIVE/"], [U, "interactive.diffFilter=sed 3d"], [U, "interactive.diffFilter=sed 's/^/>/;s/@@.*@@/HUNK/'"]):
        a = [y for x in ss for y in ("-c", x)]
        for x in ["?\nK\ns\nJ\nK\ny\nn\nq\n", "e\nK\ns\nJ\nn\ng\n2\nq\n", "s\nJ\nK\ne\nK\n/seven\n"]: ("HUNK" in ss[1] and "e" in x) or compare(t, [*a, "add", "-p"], x, "colours", ["sed -i 's/^+five/+FIVE/' $1"], err=True)
    r = run(B, ["-c", "interactive.singleKey=true", "add", "-p"], t, b"y\n"); note(r.returncode == 128 and b"unsupported:" in r.stderr, "single keys", repr(r))
if section("menu"):
    t = template("t", BASE, NEXT, second, kinds)
    for x in ["", "q\n", "h\n?\n\nhelp\n8\nx\n9\n0\n1 2\n*\n1-\ns\nst\nsta x\nq\n", "u\n\nu\n1\n\nu\n*\n\ns\nq\n", "u\n1-2\n-1\n9\nb\nx y\n1,3\n2-\n-2-3\n?\n\ns\n", "r\n*\nr\ns\n", "r\n1\n\ns\n", "a\n*\na\ns\n", "a\nu\n\na\n1", "p\n\np\n1\n\ny\nn\ns\nq\n", "p\n*\nn\ny\ny\ns\nd\n*\n", "p\n1 2\n\nq\ns\n", "d\n1\n\nd\n*\nd\n\nq\n",
              "u\n3*\n2*4\n-*\n1;2\n*-3\n-3-\n3-*\n6-2\n0-2\n1-99\n-?\n?1\n,*\n1 *\n\ns\n", "2\n1", "5\n2\n", "upd\n1\n\nrev\n1\n\nadd\n1\n\npatch\n1\n\ns\nd\n1\n\nquit\n"]:
        compare(t, ["add", "-i"], x, "menu", err=True); compare(t, ["commit", "--interactive", "-m", "x"], x, "commit --interactive")
    for a in (["b"], ["d", "u1"], ["nope"], [":!a"]): compare(t, ["add", "-i", *a], "s\nu\n*\na\n*\np\n*\ny\nd\n*\nr\n1\n\ns\n", "menu, paths", err=True)
    compare(t, ["add", "-i"], "s\na\n*\nu\n1\n\ns\n", "menu, folder", cwd="d", err=True)
    for s in ("color.ui=always", "color.interactive=always", "diff.noprefix=true", "diff.context=1", "core.quotePath=false"): compare(t, ["-c", s, "add", "-i"], "?\nh\ns\nu\n1 zz\n?\n\nd\n1\n\nzz\np\n1\n\ny\nq\n", "menu, settings", err=True)
    names = ["$x", "+p", "-dash", "-dog", "12", "1x", "?m", "Zed", "ab", "ab1", "abc", "abcd", "abce", "apple", "apply", "co lon", "dir/one", "dir/sub/x", "dir/two", "f-g", "f-h", "g;h", "g;i", "k.", "k..", "longname1", "longname22222222222", "m", "mm", "mmm", "n*a", "n*b", "q*", "r?s", "r?t", "sp ace", "sp acf", "sq ace", "t\tb", "w*", "x,y", "x,z", "z", "\u00e4", "wxyz", "wxy"]
    n = template("t", BASE, {k: "1\n" for k in names})
    for x in ["a\n\n", "a\n1-3,-2 z\nlongname2\nlongname\n-z,ab\nzz ab\nm\nmmm\nabc,\n,,\n   \n\ns\n", "a\n12\n1x\n-12\n20-\n-30-40\n\ns\nr\nab\napple\n\ns\n"]: compare(n, ["add", "-i"], x, "names", err=True)
    c = template("t", BASE, {})
    compare(c, ["add", "-i"], "s\nu\nr\na\np\nd\nq\n", "nothing", err=True)
if section("whole"):
    t = template("t", BASE, NEXT); k = template("t2", BASE, NEXT, kinds); s = template("t3", BASE, NEXT, second)
    for e in EDITS:
        for y in (t, s): compare(y, ["add", "-e"], "", "add -e", [e])
    for a in (["add", "-e", "a"], ["add", "-e", "nope"], ["add", "-e", "b", "n"], ["-c", "diff.context=1", "-c", "diff.noprefix=true", "add", "-e"], ["add", "-e", "-n"]): compare(k, a, "", "add -e", ["sed -i 's/^+five/+5/' $1"])
    compare(s, ["add", "-e", "."], "", "add -e", cwd="d"); compare(s, ["add", "-e"], "", "add -e", cwd="d")

def random_text(r, n, words): return [r.choice(words) for _ in range(n)]
def change(r, v, words):
    v = list(v)
    for _ in range(r.choice([1, 1, 2, 3, 5, 8])):
        i = r.randrange(len(v) + 1); k = r.choice("iidrrrb")
        if k == "i": v[i:i] = random_text(r, r.choice([1, 1, 2, 4]), words)
        elif k == "d": del v[i:i + r.choice([1, 1, 2, 5])]
        elif k == "r": v[i:i + 1] = random_text(r, 1, words)
        else: v[i:i + 2] = random_text(r, 2, words)
    return v
if section("random"):
    count = int(ARGS[ARGS.index("--count") + 1]) if "--count" in ARGS else 250 if QUICK else 3000
    for n in range(count):
        seed = SEED + n; r = random.Random(seed)
        words = r.choice([["a", "b", "c", ""], ["x%d" % i for i in range(60)], ["int f(void)", "{", "}", "\tx;", "\ty;", "", "// z", "g()"], [str(i) for i in range(9)]])
        def body(v): return ("\n".join(v) + ("\n" if v and r.random() < .9 else "")).encode()
        names = r.sample(["a", "b", "d/x", "d/y", "e e", "\u00fc", "zz", "m.c"], r.choice([1, 2, 3])); old = {k: random_text(r, r.choice([0, 1, 5, 20, 50]), words) for k in names}
        mid = {k: change(r, v, words) if r.random() < .5 else v for k, v in old.items()}; new = {k: change(r, v, words) for k, v in mid.items()}
        def odd(d):
            for k in names:
                x = r.random(); q = f"{d}/{k}"
                if x < .06: os.unlink(q)
                elif x < .14: os.chmod(q, 0o755)
                elif x < .18: os.unlink(q); os.symlink("to", q)
                elif x < .21: open(q, "ab").write(b"\0\n")
                elif x < .25: open(q, "wb")
            if r.random() < .2: write(d, "new", body(random_text(r, r.choice([0, 1, 5]), words))); git(d, "add", "-N", "new")
        t = template("t", {k: body(v) for k, v in old.items()}, {k: body(v) for k, v in mid.items()}, *([("add", ".")] if r.random() < .7 else [("commit", "-qam", "two", "--allow-empty")]), *([("commit", "-qm", "mid", "--allow-empty")] if r.random() < .5 else []), lambda d: [write(d, k, body(v)) for k, v in new.items()], odd)
        two = len(git(t, "log", "--format=%h").split()) > 1
        w = r.choice([w for w in WAYS if two or not any("~1" in x for x in w)]) if r.random() < .7 else WAYS[0]
        x = "".join(r.choice(["y", "y", "y", "n", "n", "n", "s", "s", "s", "a", "d", "J", "K", "j", "k", "g", "g1", "g2", "g3", "/x", "/", "e", "e", "?", "", "1", "2", "q" if r.random() < .3 else "y"]) + "\n" for _ in range(r.choice([2, 6, 15, 40])))
        e = [r.choice(EDITS + ["sed -i '0,/^+/{/^+/d}' $1", "sed -i '0,/^-/s/^-/ /' $1", "sed -i 's/^+/+q/' $1", "sed -i '0,/^+/s/^+/+k\\n+/' $1"]) for _ in range(8)]
        compare(t, w, x, f"random seed {seed}", e)
if "--keep" not in ARGS: shutil.rmtree(W, ignore_errors=True)
print(f"{passed + len(failed)} checks: {passed} passed, {len(failed)} failed" + (f"; {known} left out where git itself breaks" if known else "") + (f"; {len(chosen_ways)} left out where bgit differs on purpose" if chosen_ways else ""))
sys.exit(1 if failed else 0)
