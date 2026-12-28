#!/usr/bin/env python3
"""Runs the same commands with git and with bgit.refs on two copies of a repository and compares outputs and every file of refs, logs and packed-refs."""
import os, random, shutil, subprocess, sys

QUICK = "--quick" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = f"{ROOT}/bin/refs"
WORK = f"{ROOT}/work/refs"
ENV = {"PATH": os.environ["PATH"], "HOME": f"{WORK}/home", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C", "GIT_CEILING_DIRECTORIES": WORK,
       "GIT_AUTHOR_NAME": "A U Thor", "GIT_AUTHOR_EMAIL": "a@x", "GIT_COMMITTER_NAME": " C. O'Mitter, ", "GIT_COMMITTER_EMAIL": "c@<x>", "GIT_AUTHOR_DATE": "1700000000 +0100"}
passed, failed = {}, []
clock = 1700000000
Z = "0" * 40


def check(group, name, ok, why=""):
    if ok:
        passed[group] = passed.get(group, 0) + 1
    else:
        failed.append((group, name))
        print(f"FAIL {group}: {name}\n{why}"[:3000])
    return ok


def run(args, cwd, data=b"", env=None):
    e = dict(ENV, GIT_COMMITTER_DATE=f"{clock} -0330", **(env or {}))
    p = subprocess.run(args, cwd=cwd, env=e, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    return p.returncode, p.stdout, p.stderr


def git(d, *a, data=b"", ok=True):
    r = run(["git", *a], d, data)
    if ok and r[0]:
        sys.exit(f"git {a}: {r}")
    return r[1].decode("utf-8", "replace").strip()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode())


ID = {}


def template():
    d = f"{WORK}/template"
    os.makedirs(d)
    git(d, "init", "-q", "-b", "main", ".")
    tree = git(d, "mktree")
    p = []
    for i in range(5):
        c = git(d, "commit-tree", tree, *p, "-m", f"c{i}")
        p = ["-p", c]
        ID[f"c{i}"] = c
    ID["tree"] = tree
    ID["blob"] = git(d, "hash-object", "-w", "--stdin", data=b"x")
    for n, t in [("t1", "c1"), ("t2", "t1"), ("t3", "blob")]:
        git(d, "tag", "-a", "-m", n, n, ID[t])
        ID[n] = git(d, "rev-parse", f"refs/tags/{n}")
        git(d, "update-ref", "-d", f"refs/tags/{n}")
    ID["none"] = "1" * 40
    ID["0"] = Z
    ID[""] = ""
    git(d, "update-ref", "-m", "first", "refs/heads/main", ID["c0"])


def fresh(name):
    out = []
    for who in ("git", "bgit"):
        d = f"{WORK}/{name}/{who}"
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(f"{WORK}/template", d, symlinks=True)
        out.append(d)
    return out


def snap(d, dirs):
    g = f"{d}/.git"
    out = {}
    for base, ds, fs in os.walk(g):
        rel = os.path.relpath(base, g)
        if rel.split("/")[0] in ("objects", "hooks", "info", "branches"):
            ds[:] = []
            continue
        if dirs and not ds and not fs and rel.split("/")[0] in ("refs", "logs"):
            out[rel + "/"] = "empty"
        for f in fs:
            p = os.path.join(base, f)
            if f in ("index", "config", "description", "COMMIT_EDITMSG", "gitdir", "commondir"):
                continue
            out[os.path.normpath(os.path.join(rel, f))] = "-> " + os.readlink(p) if os.path.islink(p) else open(p, "rb").read()
    return out


def differ(a, b):
    return "".join(f"  {k}: git {a.get(k)} bgit {b.get(k)}\n" for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k))


def listing(d, sub="."):
    """What bgit reads must be what git reads, in the same repository."""
    c = os.path.join(d, sub)
    bad = []
    g = run(["git", "for-each-ref", "--format=%(refname)%00%(objectname)%00%(symref)"], c)
    b = run([BIN, "for-each-ref"], c)
    if (g[0] == 0) != (b[0] == 0) or (g[0] == 0 and g[1] != b[1]):
        bad.append((g, b))
    g = run(["git", "show-ref", "--head"], c)
    b = run([BIN, "show-ref", "--head"], c)
    # git gives up at the first broken ref here; bgit passes over it as `for-each-ref` does.
    if g[0] in (0, 1) and (b[0] not in (0, 1) or g[1] != b[1]):
        bad.append((g, b))
    for n in ("HEAD",):
        g = run(["git", "symbolic-ref", n], c)
        b = run([BIN, "symbolic-ref", n], c)
        if g[0] in (0, 1, 128) and ((g[0] == 0) != (b[0] == 0) or g[1] != b[1]):
            bad.append((g, b))
    return bad


def payload(lines):
    """`update a c1 c0`: names of objects become ids; `-` leaves the old value out."""
    out = b""
    for l in lines:
        if l == "no-deref":
            out += b"option no-deref\0"
            continue
        w = l.split(" ")
        ids = [ID.get(x, x) if x != "-" else "" for x in w[2:]]
        need = {"update": 2, "create": 1, "delete": 1, "verify": 1}[w[0]]
        ids += [""] * (need - len(ids))
        out += f"{w[0]} {w[1]}".encode() + b"\0" + b"".join(i.encode() + b"\0" for i in ids)
    return out


def step(op):
    """The arguments for both programs, and the input."""
    kind, *rest = op
    if kind == "u":
        lines, *opts = rest
        opts = list(opts)
        return ["git", "update-ref", *opts, "--stdin", "-z"], [BIN, "update-ref", *opts, "--stdin", "-z"], payload(lines)
    if kind == "s":
        return ["git", "symbolic-ref", *rest], [BIN, "symbolic-ref", *rest], b""
    if kind == "pack":
        return ["git", "pack-refs", "--all", *rest], [BIN, "pack-refs", *rest], b""
    if kind == "sh":
        return ["sh", "-c", rest[0]], ["sh", "-c", rest[0]], b""


def drop_bogus(dirs):
    """git 2.43 logs a change to the null id for HEAD, and for other symbolic refs, when their branch is only verified. bgit does not."""
    a, b = (snap(d, False) for d in dirs)
    for k, x in a.items():
        y = b.get(k, b"")
        if k.startswith("logs/") and x != y and x.startswith(y) and x[len(y):].count(b"\n") == 1 and x[len(y) + 41:len(y) + 81] == Z.encode():
            write(f"{dirs[0]}/.git/{k}", y) if k in b else os.unlink(f"{dirs[0]}/.git/{k}")


def both(group, name, dirs, op, empty=True, sub="."):
    global clock
    clock += 1
    ga, ba, data = step(op)
    g = run(ga, os.path.join(dirs[0], sub), data)
    old = snap(dirs[1], True) if op[0] != "sh" else {}
    b = run(ba, os.path.join(dirs[1], sub), data)
    if b[0] == 128:
        new = snap(dirs[1], True)
        check(group, f"{name} {op} changes nothing", all(old.get(k) == v or (v == "empty" and k.count("/") < 4 and k.split("/")[-3:-2] == ["refs"]) for k, v in new.items()) and all(k in new or v == "empty" for k, v in old.items()), differ(old, new))
    if op[0] == "u" and any(l.startswith("verify") for l in op[1]):
        drop_bogus(dirs)
    d = differ(snap(dirs[0], empty and g[0] == 0), snap(dirs[1], empty and g[0] == 0))
    ok = (g[0] == 0) == (b[0] == 0) and not d and b[0] in (0, 1, 128)
    return check(group, f"{name} {op}", ok, f"git {g}\nbgit {b}\n{d}")


H = "refs/heads/"
T = "refs/tags/"
UN = lambda *l: ("u", list(l), "-m", "why  not\n\tnow ")
SCENARIOS = {
    "create": [UN(f"create {H}a c1")],
    "create without message": [("u", [f"create {H}a c1"])],
    "create existing": [UN(f"create {H}main c1")],
    "create nested": [UN(f"create {H}a/b/c c1", f"create {H}a/b/d c2")],
    "update": [UN(f"update {H}main c1"), UN(f"update {H}main c2 c1"), UN(f"update {H}main c3 c1")],
    "update to the same": [UN(f"update {H}main c0"), UN("update HEAD c0"), UN(f"update {H}main c0 c0")],
    "update other to the same": [UN(f"create {H}a c1"), UN(f"update {H}a c1")],
    "update must not exist": [UN(f"update {H}main c1 0"), UN(f"update {H}new c1 0")],
    "update missing with old": [UN(f"update {H}new c1 c0")],
    "update to nothing deletes": [UN(f"create {H}a c1"), UN(f"update {H}a 0 c1")],
    "delete": [UN(f"create {H}a c1"), UN(f"delete {H}a")],
    "delete with old": [UN(f"create {H}a c1"), UN(f"delete {H}a c2"), UN(f"delete {H}a c1")],
    "delete missing": [UN(f"delete {H}none")],
    "delete missing with old": [UN(f"delete {H}none c1")],
    "delete nested leaves no folder": [UN(f"create {H}a/b/c c1"), UN(f"delete {H}a/b/c")],
    "delete nested leaves the other": [UN(f"create {H}a/b/c c1", f"create {H}a/d c1"), UN(f"delete {H}a/b/c")],
    "delete the current branch": [UN(f"delete {H}main c0")],
    "delete through HEAD": [UN("delete HEAD")],
    "write through HEAD": [UN("update HEAD c1 c0")],
    "write HEAD and its branch": [UN("update HEAD c1", f"update {H}main c2")],
    "write HEAD and its branch, other order": [UN(f"update {H}main c2", "update HEAD c1")],
    "write through unborn HEAD": [("s", "HEAD", f"{H}new/born"), UN("create HEAD c1"), UN("update HEAD c2 c1")],
    "detach": [("u", ["no-deref", "update HEAD c1 c0"], "-m", "detach"), UN("update HEAD c2"), UN(f"update {H}main c3")],
    "delete detached HEAD": [("u", ["no-deref", "update HEAD c1"], "-m", "x"), ("s", "HEAD", f"{H}main")],
    "no-deref option": [("u", ["update HEAD c1"], "--no-deref", "-m", "x")],
    "verify": [UN(f"verify {H}main c0"), UN(f"verify {H}main c1"), UN(f"verify {H}none"), UN(f"verify {H}none 0"), UN(f"verify {H}main 0")],
    "verify and update": [UN(f"verify {H}main c0", f"create {H}a c1"), UN(f"verify {H}main c3", f"create {H}b c1")],
    "all or none": [UN(f"create {H}a c1", f"create {H}b c1", f"create {H}main c1")],
    "same ref twice": [UN(f"create {H}a c1", f"create {H}a c1")],
    "bad object": [UN(f"create {H}a none")],
    "tag on a branch": [UN(f"create {H}a t1")],
    "blob on a branch": [UN(f"update {H}main blob")],
    "blob on a tag": [UN(f"create {T}a blob", f"create {T}b tree", f"create {T}t1 t1")],
    "file in the way": [UN(f"create {H}a c1"), UN(f"create {H}a/b c1")],
    "folder in the way": [UN(f"create {H}a/b c1"), UN(f"create {H}a c1")],
    "packed file in the way": [UN(f"create {H}a c1"), ("pack",), UN(f"create {H}a/b c1")],
    "packed folder in the way": [UN(f"create {H}a/b c1"), ("pack",), UN(f"create {H}a c1")],
    "file and folder at once": [UN(f"create {H}a c1", f"create {H}a/b c1")],
    "folder and file at once": [UN(f"create {H}a/b c1", f"create {H}a c1")],
    "delete file and create folder": [UN(f"create {H}a c1"), UN(f"delete {H}a", f"create {H}a/b c1")],
    "delete folder and create file": [UN(f"create {H}a/b c1"), UN(f"delete {H}a/b", f"create {H}a c1")],
    "file after folder": [UN(f"create {H}a/b c1"), UN(f"delete {H}a/b"), UN(f"create {H}a c1"), UN(f"delete {H}a"), UN(f"create {H}a/b/c c1")],
    "empty folders in the way": [("sh", f"mkdir -p .git/{H}a/b/c .git/logs/{H}a/x"), UN(f"create {H}a c1")],
    "log folder in the way": [("sh", f"mkdir -p .git/logs/{H}a; echo x > .git/logs/{H}a/x"), UN(f"create {H}a c1", f"create {H}z c1")],
    "log file in the way": [("sh", f"echo x > .git/logs/{H}a"), UN(f"create {H}a/b c1", f"create {H}z c1")],
    "locked": [("sh", f"touch .git/{H}a.lock"), UN(f"create {H}z c1", f"create {H}a c1")],
    "locked HEAD": [("sh", "touch .git/HEAD.lock"), UN(f"update {H}main c1")],
    "locked packed-refs": [("sh", "touch .git/packed-refs.lock"), UN(f"update {H}main c1"), UN(f"create {H}z c1", f"delete {H}main")],
    "bad names": [UN(f"create {H}a..b c1"), UN(f"create {H}.a c1"), UN(f"create {H}a.lock c1"), UN("create nothing c1"), UN("create FOO_HEAD c1"), UN(f"create {H}a b")],
    "bad old names": [UN(f"delete {H}a..b")],
    "pack": [UN(f"create {H}a c1", f"create {T}t1 t1", f"create {T}t2 t2", f"create {T}t3 t3", f"create {T}b blob", "create refs/remotes/o/m c2"), ("pack",), ("pack",)],
    "pack nothing": [UN(f"delete {H}main"), ("pack",)],
    "pack without prune": [UN(f"create {H}a c1"), ("pack", "--no-prune"), UN(f"update {H}a c2"), ("pack",)],
    "pack skips own refs": [UN("create refs/bisect/bad c1", "create refs/worktree/x c1", "create refs/rewritten/y c1", "create refs/zz/a/b c2", "create refs/stash c1"), ("pack",)],
    "pack skips symbolic and broken": [("s", f"{H}sym", f"{H}main"), ("sh", f"echo bad > .git/{H}bad; echo {'1' * 40} > .git/{H}gone; : > .git/{H}empty"), ("pack",)],
    "update a packed ref": [("pack",), UN(f"update {H}main c1 c0"), UN(f"update {H}main c2 c0"), ("pack",)],
    "update a packed ref to the same": [UN(f"create {H}a/b c1"), ("pack",), UN(f"update {H}a/b c1")],
    "delete a packed ref": [UN(f"create {H}a c1", f"create {T}t1 t1", f"create {T}t2 t2"), ("pack",), UN(f"delete {T}t1"), UN(f"delete {H}a c1")],
    "delete a ref packed and loose": [UN(f"create {H}a c1"), ("pack",), UN(f"update {H}a c2"), UN(f"delete {H}a c1"), UN(f"delete {H}a c2")],
    "delete the last packed ref": [("pack",), UN(f"delete {H}main")],
    "delete a nested packed ref": [UN(f"create {H}a/b/c c1"), ("pack",), UN(f"delete {H}a/b/c")],
    "old packed-refs": [("sh", f"printf '%s refs/tags/z\\n%s refs/heads/k\\n%s refs/tags/t1\\n' {{c1}} {{c2}} {{t1}} > .git/packed-refs"), UN(f"delete {T}z")],
    "half peeled packed-refs": [("sh", f"printf '# pack-refs with: peeled \\n%s refs/foo/t\\n%s refs/tags/t1\\n^%s\\n%s refs/tags/z\\n' {{t1}} {{t1}} {{c1}} {{c2}} > .git/packed-refs"), UN(f"delete {T}z")],
    "symbolic ref": [("s", "HEAD", f"{H}b"), ("s", "-m", "to main", "HEAD", f"{H}main"), ("s", "-m", "to nothing", "HEAD", f"{H}none"), ("s", "-m", "back", "HEAD", f"{H}main")],
    "symbolic branch": [("s", "-m", "x", f"{H}sym", f"{H}main"), UN(f"update {H}sym c1 c0"), UN(f"delete {H}sym"), ("s", "-d", f"{H}sym")],
    "symbolic remote": [UN("create refs/remotes/o/main c1"), ("s", "refs/remotes/o/HEAD", "refs/remotes/o/main"), ("pack",), ("s", "-d", "refs/remotes/o/HEAD")],
    "symbolic over a branch": [UN(f"create {H}a c1"), ("s", "-m", "m", f"{H}a", f"{H}main"), ("u", ["no-deref", f"update {H}a c2"], "-m", "y")],
    "symbolic folder conflict": [("s", f"{H}main/x", f"{H}main"), ("s", H[:-1], f"{H}main")],
    "symbolic bad targets": [("s", "HEAD", "foo"), ("s", "HEAD", f"{H}a..b"), ("s", f"{H}q", "FOO"), ("s", "-d", "HEAD"), ("s", "-d", f"{H}main")],
    "chain through HEAD": [("s", f"{H}s1", f"{H}s2"), ("s", f"{H}s2", f"{H}main"), ("s", "HEAD", f"{H}s1"), UN("update HEAD c1"), UN(f"update {H}s1 c2"), UN(f"update {H}s2 c3"), UN(f"update {H}main c4")],
    "chain and its end": [("s", f"{H}s1", f"{H}main"), UN(f"update {H}s1 c1", f"update {H}main c1")],
    "long chain": [*[("s", f"{H}k{i + 1}", f"{H}{'main' if not i else 'k%d' % i}") for i in range(8)], UN(f"update {H}k8 c1 c0"), UN(f"update {H}k5 c2 c0"), UN(f"delete {H}k6 c1")],
    "symbolic to the same without deref": [("s", f"{H}s1", f"{H}main"), ("u", ["no-deref", f"update {H}s1 c0"], "-m", "y")],
    "delete an unborn branch": [("s", "HEAD", f"{H}un"), UN("delete HEAD"), ("s", f"{H}s1", f"{H}no"), UN(f"delete {H}s1"), ("u", ["no-deref", f"create {H}s1 c1"], "-m", "y")],
    "junk in the way": [("sh", f"mkdir -p .git/{H}a/b; touch .git/{H}a/b/.x"), UN(f"create {H}a c1"), UN(f"create {H}a/c c1")],
    "delete and create around a folder": [UN(f"delete {H}none/x", f"create {H}none c1"), UN(f"verify {H}main/x 0"), UN(f"delete {H}main/x")],
    "loop": [("s", f"{H}s1", f"{H}s2"), ("s", f"{H}s2", f"{H}s1"), UN(f"update {H}s1 c1")],
    "delete a symbolic ref without deref": [("s", f"{H}s1", f"{H}main"), ("u", ["no-deref", f"delete {H}s1 c0"], "-m", "x")],
    "no-deref with old": [("s", f"{H}s1", f"{H}main"), ("u", ["no-deref", f"update {H}s1 c1 c2"]), ("u", ["no-deref", f"update {H}s1 c1 c0"])],
    "logs off": [("sh", "git config core.logAllRefUpdates false"), UN(f"create {H}a c1", f"update {H}main c1"), ("u", [f"create {T}a c1"], "--create-reflog", "-m", "x"), UN(f"update {T}a c2")],
    "logs always": [("sh", "git config core.logAllRefUpdates always"), UN(f"create {T}a c1", "create refs/x/y c1"), UN(f"delete {T}a")],
    "logs of a bare repository": [("sh", "git config core.bare true; git config --unset core.logAllRefUpdates"), UN(f"create {H}a c1", f"update {H}main c1")],
    "logs only some": [UN(f"create {T}a c1", "create refs/remotes/o/a c1", "create refs/notes/commits c1", "create refs/x/a c1", "create refs/stash c1")],
    "message": [("u", [f"create {H}a c1"], "-m", " \n\t a\nb  c \r\n"), ("u", [f"create {H}b c1"], "-m", " ")],
    "broken ref": [("sh", f"echo junk > .git/{H}bad; printf '%sx' {{c1}} > .git/{H}bad2; printf 'ref:   refs/heads/main  \\n\\n' > .git/{H}odd; printf '%s and more' {{c1}} > .git/{H}more"), UN(f"update {H}bad c1"), UN(f"delete {H}bad"), UN(f"delete {H}more c1"), UN(f"update {H}odd c1")],
    "upper case id": [("sh", f"printf '%s\\n' {{c1}} | tr a-f A-F > .git/{H}up; printf '%s refs/heads/up2\\n' {{c2}} | tr a-f A-F | tr EH eh | sed 's/.*/&/' > /dev/null"), UN(f"update {H}up c2 c1")],
    "link as symbolic ref": [("sh", "ln -sf refs/heads/main .git/HEAD"), UN("update HEAD c1"), ("s", "HEAD", f"{H}x")],
    "many": [UN(*[f"create {H}n{i % 10}/b{i} c{i % 5}" for i in range(120)]), ("pack",), UN(*[f"delete {H}n{i % 10}/b{i}" for i in range(0, 120, 2)]), UN(*[f"update {H}n{i % 10}/b{i} c0" for i in range(1, 120, 2)])],
    "names between": [UN(f"create {H}a-b c1", f"create {H}a.b c1", f"create {H}a/b c1", f"create {H}a0 c1", f"create {H}ab c2"), ("pack",), UN(f"update {H}a.b c2", f"create {H}a/a c1"), ("pack",)],
    "bytes": [UN(f"create {H}caf\u00e9/\u65e5 c1"), ("pack",), UN(f"delete {H}caf\u00e9/\u65e5")],
}


def fill(op):
    if op[0] != "sh":
        return op
    s = op[1]
    for k, v in ID.items():
        if k:
            s = s.replace("{" + k + "}", v)
    return ("sh", s)


def scenarios():
    for name, ops in SCENARIOS.items():
        dirs = fresh("s")
        failing = False
        for op in ops:
            op = fill(op)
            if not both("scenarios", name, dirs, op, empty=not failing and name not in EMPTY_DIFFERS):
                break
            r = snap(dirs[1], False)
            failing = failing or any(k.endswith(".lock") for k in r)
            bad = listing(dirs[1])
            check("listing", f"{name} {op}", not bad, "\n".join(map(str, bad)))


# git leaves an empty folder where it made a lock file and wrote nothing.
EMPTY_DIFFERS = {"update a packed ref to the same", "many"}

DAMAGED = [b"", b"\n", b"# pack-refs with: peeled fully-peeled sorted \n", b"# pack-refs with:\n", b"# other\n", b"junk\n", b"{c1} refs/heads/a", b"{c1} refs/heads/a\n", b"{c1}  refs/heads/a\n", b"{c1}\trefs/heads/a\n", b"{c1}\n",
           b"^{c1}\n", b"{c1} refs/heads/a\n^{c0}\n^{c0}\n", b"{t1} refs/tags/a\n^{c1}x\n", b"{t1} refs/tags/a\n^{c1}\n", b"{c1} refs/heads/a..b\n{c1} refs/heads/c\n", b"{c1} ../../x\n", b"{c1} refs/../../x\n", b"{c1} refs/heads/z\n{c2} refs/heads/a\n",
           b"# pack-refs with: sorted \n{c1} refs/heads/a\n{c2} refs/heads/b\n{c3} refs/heads/c\n", b"0" * 40 + b" refs/heads/a\n", b"{none} refs/heads/a\n", b"{c1} refs/heads/a\r\n", b"{c1} refs/heads/a\n\n{c1} refs/heads/b\n", b"{c1} HEAD\n{c1} refs/heads/b\n"]


# What git says, word for word; commands that lead there, then the one that fails.
MESSAGES = [
    ([], [f"update HEAD c1", f"update {H}main c2"]), ([], [f"update {H}main c2", "update HEAD c1"]), ([("s", f"{H}s1", f"{H}main")], [f"update {H}s1 c1", "update HEAD c2"]), ([("s", f"{H}s1", f"{H}main")], ["update HEAD c2", f"update {H}s1 c1"]),
    ([], ["no-deref", "update HEAD c1", f"update {H}main c2"]), ([("s", f"{H}s1", f"{H}s2"), ("s", f"{H}s2", f"{H}s1")], [f"update {H}s1 c1"]),
    ([], [f"create {H}a c1", f"create {H}a/b c1"]), ([], [f"create {H}a/b c1", f"create {H}a c1"]), ([], [f"create {H}k-x c1", f"create {H}k c1", f"create {H}k/b c1"]), ([UN(f"create {H}a/c c1", f"create {H}a/b c1")], [f"create {H}a c1"]),
    ([UN(f"create {H}a/b c1"), ("pack",)], [f"create {H}a c1"]), ([UN(f"create {H}a c1"), ("pack",)], [f"create {H}a/b/c c1"]), ([], [f"create {H}main/x c1"]),
    ([], [f"update {H}none c1 c2"]), ([], [f"update {H}main c1 c2"]), ([], [f"create {H}main c1"]), ([], ["update HEAD c1 c2"]), ([("s", f"{H}s", f"{H}gone")], [f"update {H}s c1 c2"]), ([("s", f"{H}s", f"{H}gone")], ["no-deref", f"update {H}s c1 c2"]),
    ([("sh", f"echo bad > .git/{H}bad")], [f"update {H}bad c1"]), ([], [f"create {H}q none"]), ([], [f"create {H}q tree"]), ([], ["no-deref", "update HEAD t1"]),
]


def messages():
    for ops, lines in MESSAGES:
        dirs = fresh("m")
        for op in ops:
            both("messages", "setup", dirs, fill(op), empty=False)
        g, b = [run([*p, "update-ref", "--stdin", "-z"], d, payload(lines))[2] for p, d in zip((["git"], [BIN]), dirs)]
        check("messages", f"{ops} {lines}", g.startswith(b"fatal: ") and g[7:] == b[6:], f"{g}\n{b}")


def expand(b):
    for k, v in ID.items():
        if k:
            b = b.replace(b"{" + k.encode() + b"}", v.encode())
    return b


def damaged():
    for i, x in enumerate(DAMAGED):
        dirs = fresh("d")
        for d in dirs:
            write(f"{d}/.git/packed-refs", expand(x))
        bad = listing(dirs[1])
        check("damaged", f"packed-refs {x!r}", not bad, "\n".join(map(str, bad)))
    r = random.Random(5)
    base = expand(b"# pack-refs with: peeled fully-peeled sorted \n{c1} refs/heads/a\n{c2} refs/heads/b\n{t1} refs/tags/t1\n^{c1}\n")
    for i in range(20 if QUICK else 150):
        d = bytearray(base)
        for _ in range(r.randrange(1, 4)):
            k = r.randrange(len(d))
            m = r.randrange(3)
            if m == 0:
                d[k] = r.choice(b"\0 \n^#/.xF\xff")
            elif m == 1:
                del d[k:k + r.randrange(1, 50)]
            else:
                d[k:k] = r.choice([b"\n", b" ", b"^", b"0", b"refs/"])
        dirs[0:] = [dirs[1], dirs[1]]
        write(f"{dirs[1]}/.git/packed-refs", bytes(d))
        for a in (["for-each-ref"], ["show-ref"], ["pack-refs"], ["update-ref", "--stdin", "-z"]):
            before = snap(dirs[1], False)
            b = run([BIN, *a], dirs[1], payload([f"delete {T}t1"]) if a[0] == "update-ref" else b"")
            check("damaged", f"no crash {bytes(d)!r} {a}", b[0] in (0, 1, 128) and (b[0] != 128 or snap(dirs[1], False) == before), str(b))
            write(f"{dirs[1]}/.git/packed-refs", bytes(d))
    # Loose files.
    d = dirs[1]
    os.unlink(f"{d}/.git/packed-refs")
    for x in [b"", b"\n", b"ref:", b"ref: ", b"ref: \n", b"ref: ../../etc/passwd\n", b"ref: refs/heads/a..b\n", b"ref: refs/heads/none\n", b"ref: refs/heads/x\n", b"ref:refs/heads/main", b"ref: refs/heads/main extra\n", b"{c1}", b"{c1}\n\n", b"{c1} x", b"{c1}x", b" {c1}", b"0" * 40, b"{none}\n", b"\xff" * 50,
              b"ref: HEAD\n", b"ref: main-worktree/HEAD\n"]:
        write(f"{d}/.git/{H}x", expand(x))
        bad = listing(d)
        check("damaged", f"loose {x!r}", not bad, "\n".join(map(str, bad)))
    os.unlink(f"{d}/.git/{H}x")
    write(f"{d}/.git/{H}a..b", ID["c1"])
    write(f"{d}/.git/{H}.hidden", ID["c1"])
    write(f"{d}/.git/{H}y.lock", ID["c1"])
    os.symlink("nowhere", f"{d}/.git/{H}dangling")
    os.symlink("main", f"{d}/.git/{H}filelink")
    os.symlink("refs/heads/main", f"{d}/.git/{H}symlink")
    os.symlink("../heads", f"{d}/.git/refs/dirlink")
    os.unlink(f"{d}/.git/{H}y.lock")
    bad = listing(d)
    check("damaged", "odd files", not bad, "\n".join(map(str, bad)))
    for x in [b"ref: refs/heads/a..b", b"junk", b"", b"ref: refs/heads/none"]:
        write(f"{d}/.git/HEAD", x)
        g, b = run(["git", "symbolic-ref", "HEAD"], d), run([BIN, "symbolic-ref", "HEAD"], d)
        check("damaged", f"HEAD {x!r}", (g[0] == 0) == (b[0] == 0) and g[1] == b[1] and b[0] in (0, 1, 128), f"{g}\n{b}")


def names():
    bits = ["refs", "/", "/", "//", "a", "b.", ".", "..", "@", "{", "@{", "*", "~", "^", ":", "?", "[", "\\", " ", ".lock", "lock", "\x01", "\x7f", "\u00e9", "HEAD", "-"]
    r = random.Random(1)
    every = ["@", "a", "a/", "/a", "a//b", "refs/heads/*", "refs/*/*", "a/@", "@/a", "", "a/b.lock/c", "a/b.lockx", "refs/heads/a*b"] + ["".join(r.choice(bits) for _ in range(r.randrange(1, 7))) for _ in range(60 if QUICK else 500)]
    for n in every:
        for f in [[], ["--allow-onelevel"], ["--refspec-pattern"], ["--normalize", "--allow-onelevel"]]:
            if n.startswith("-") or n == "":
                continue
            g, b = run(["git", "check-ref-format", *f, n], "/"), run([BIN, "check-ref-format", *f, n], "/")
            check("names", f"{n!r} {f}", (g[0] == 0) == (b[0] == 0) and g[1] == b[1], f"{g}\n{b}")


def reflogs():
    dirs = fresh("l")
    d = dirs[1]
    for i in range(30):
        both("reflogs", "write", dirs, ("u", [f"update {H}main c{i % 5}"], "-m", f"m {i}\t{'x' * (i * 7)}"))
    p = f"{d}/.git/logs/{H}main"
    good = open(p, "rb").read()
    line = f"{ID['c1']} {ID['c2']} N <m@x> 1700000000 +0100"

    def same(name):
        g = run(["git", "log", "-g", "--date=raw", "--format=%H%x00%gn <%ge>%x00%gd%x00%gs", H + "main"], d)
        b = run([BIN, "reflog", H + "main"], d)
        rows = [x.split(b"\0") for x in g[1].split(b"\n") if x]
        want = [[x[0], x[1].strip(), x[2].split(b"{")[1][:-1], x[3]] for x in rows]
        got = []
        for x in b[1].split(b"\n")[:-1]:
            f = x.split(b"\0")
            t, z = f[2].split(b" ")
            got.append([f[0], f[1], b"%s %+05d" % (t, int(z)), f[3].rstrip()])
        check("reflogs", name, b[0] == 0 and want == got, f"{want[:3]}\n{got[:3]}\n{b[2]} {len(want)} {len(got)}")
        fw = run([BIN, "reflog", H + "main", "--forward"], d)
        check("reflogs", name + " forward", fw[1].split(b"\n")[:-1][::-1] == b[1].split(b"\n")[:-1])

    same("plain")
    for x in ["junk", "", line, line + "\t", line + "\tmessage", line.replace("+0100", "-1130") + "\tx\ty", line.replace("+0100", "0100"), line.replace("+0100", "+01"), line.replace("1700000000", ""), line.replace("1700000000", "0"), line.replace(">", ""), line.replace(" N ", " "), line[1:], line.replace(" ", "\t", 1)]:
        write(p, good + x.encode() + b"\n" + good[:400].split(b"\n")[0] + b"\n")
        same(f"line {x!r}")
    b = run([BIN, "reflog", H + "none"], d)
    check("reflogs", "missing", b[0] == 1)
    write(p, good[:-30])
    b = run([BIN, "reflog", H + "main"], d)
    check("reflogs", "cut", b[0] == 0 and b[1].count(b"\n") == good.count(b"\n") - 1, str(b))


def worktrees():
    dirs = fresh("w")
    for d in dirs:
        git(d, "worktree", "add", "-q", "-b", "side", "wt", ID["c1"])
        git(d, "update-ref", "refs/bisect/bad", ID["c2"])
        git(f"{d}/wt", "update-ref", "refs/bisect/good", ID["c3"])
        git(f"{d}/wt", "update-ref", "refs/worktree/a/b", ID["c3"])
        for f in ["wt/.git", ".git/worktrees/wt/gitdir"]:
            t = open(f"{d}/{f}").read()
            write(f"{d}/{f}", t)
    ops = [(".", UN(f"update {H}side c2")), ("wt", UN(f"update {H}side c3")), ("wt", UN("update HEAD c4")), ("wt", UN("create refs/bisect/bad c1", f"create {H}x c1", "create refs/rewritten/q c1")), ("wt", ("pack",)), (".", ("pack",)),
           ("wt", UN("delete refs/bisect/bad", "delete refs/worktree/a/b")), ("wt", UN(f"delete {H}side")), ("wt", ("s", "HEAD", f"{H}main")), (".", UN("update worktrees/wt/refs/bisect/good c1")), ("wt", UN("update main-worktree/refs/bisect/bad c4")),
           ("wt", ("u", ["no-deref", "update HEAD c2"], "-m", "z")), (".", UN("create FOO_HEAD c1")), ("wt", UN("create FOO_HEAD c2")), (".", UN("create foo c1")), ("wt", UN("update foo c2 c1"))]
    for sub, op in ops:
        if not both("worktrees", sub, dirs, op, sub=sub):
            break
        for s in (".", "wt"):
            bad = listing(dirs[1], s)
            check("worktrees", f"list in {s} after {op}", not bad, "\n".join(map(str, bad)))


def sequences():
    pool = [H + x for x in ["a", "a/b", "a/b/c", "b", "b/a", "main", "s", "a-x"]] + [T + "t", T + "t/u", "refs/remotes/o/a", "HEAD"]
    for seed in range(8 if QUICK else 60):
        r = random.Random(seed)
        dirs = fresh("r")
        for n in range(25):
            k = r.random()
            if k < 0.72:
                lines = []
                for _ in range(r.choice([1, 1, 1, 2, 3])):
                    name = r.choice(pool)
                    new = f"c{r.randrange(5)}" if not name.startswith(T) else r.choice(["t1", "t2", "c1", "blob"])
                    old = r.choice(["-", "-", "-", "0", "c0", "c1", "c2"])
                    if r.random() < 0.2:
                        lines.append("no-deref")
                    lines.append(r.choice([f"update {name} {new} {old}", f"update {name} {new} {old}", f"create {name} {new}", f"delete {name} {'-' if old == '0' else old}", f"delete {name}", f"verify {name} {old}"]))
                op = ("u", lines, "-m", f"step {n}")
            elif k < 0.85:
                op = ("pack",)
            else:
                op = ("s", "-m", "sym", r.choice(["HEAD", "HEAD", H + "s", H + "a"]), r.choice(pool[:8]))
                if op[3] == op[4]:
                    continue
            if not both("sequences", f"seed {seed} step {n}", dirs, op, empty=False):
                break
            if not os.path.exists(f"{dirs[1]}/.git/HEAD"):
                break  # Both let a detached HEAD be deleted, and then it is no repository.
            bad = listing(dirs[1])
            if not check("sequences", f"seed {seed} step {n} listing {op}", not bad, "\n".join(map(str, bad))):
                break


def races():
    """Writers at once: every success stays, no file is damaged, no lock is left."""
    d = fresh("c")[1]
    n = 25 if QUICK else 80
    ids = [ID[f"c{i}"] for i in range(5)]

    def until(text, prog, more, err):
        """Tries again while the ref is locked, but not for ever."""
        return f"t=0; until printf '{text}' | {prog} update-ref {more} --stdin -z 2>>{err}; do t=$((t+1)); [ $t -gt 50 ] && echo gave up >> gave-up && break; done"

    def writer(name, prog):
        return "\n".join([f"cd {d}"] + [until(f"update {H}{name}{i % 7}\\000{ids[i % 5]}\\000\\000", prog, f"-m m{i}", f"err-{name}") for i in range(n)])

    def shared(prog, who):
        """Only one of two may win each step of a counter kept by expected old values."""
        return "\n".join([f"cd {d}"] + [f"printf 'update {H}race\\000{ids[(i + 1) % 5]}\\000{ids[i % 5]}\\000' | {prog} update-ref -m {who}{i} --stdin -z 2>/dev/null && echo {i} >> won-{who}" for i in range(n)])

    def packer(prog):
        return f"cd {d}; for i in $(seq {n // 3}); do {prog} pack-refs {'--all' if prog == 'git' else ''} 2>/dev/null; done; :"

    def deleter(prog, same):
        one = lambda i: until(f"create {H}del/x\\000{ids[1 if same else i % 5]}\\000", prog, "", "err-del") + "\n" + until(f"delete {H}del/x\\000{ids[1 if same else i % 5]}\\000", prog, "", "err-del")
        # With git as the packer the same id twice in a row can lose the ref: git deletes the loose file of the second one.
        return "\n".join([f"cd {d}"] + [one(i) for i in range(n // 2)])

    git(d, "update-ref", H + "race", ids[0])
    for round, jobs in enumerate([[writer("p", BIN), writer("q", BIN), packer(BIN), deleter(BIN, True)], [writer("p", BIN), writer("q", "git"), packer("git"), deleter(BIN, False)], [shared(BIN, "one"), shared(BIN, "two"), packer(BIN)], [shared(BIN, "one"), shared("git", "two"), packer(BIN)]]):
        for f in ("won-one", "won-two", "gave-up"):
            if os.path.exists(f"{d}/{f}"):
                os.unlink(f"{d}/{f}")
        git(d, "update-ref", H + "race", ids[0])
        base = len(open(f"{d}/.git/logs/{H}race").readlines())
        ps = [subprocess.Popen(["sh", "-c", j], env=dict(ENV, GIT_COMMITTER_DATE=f"{clock} +0000"), stderr=subprocess.PIPE) for j in jobs]
        err = [p.communicate(timeout=300)[1] for p in ps]
        s = snap(d, False)
        refs = dict((x.split()[1], x.split()[0]) for x in git(d, "for-each-ref", "--format=%(objectname) %(refname)").splitlines())
        ok = not any(k.endswith((".lock", ".new")) for k in s) and not os.path.exists(f"{d}/gave-up")
        if round < 2:
            for w in "pq":
                for k in range(7):
                    last = max(i for i in range(n) if i % 7 == k)
                    ok = ok and refs.get(f"{H}{w}{k}") == ids[last % 5]
            ok = ok and f"{H}del/x" not in refs
        else:
            won = [open(f"{d}/won-{w}").read().split() if os.path.exists(f"{d}/won-{w}") else [] for w in ("one", "two")]
            steps = sorted(int(x) for w in won for x in w)
            log = open(f"{d}/.git/logs/{H}race").read().splitlines()[base:]
            chain = all(a.split()[1] == b.split()[0] for a, b in zip(log, log[1:]))
            ok = ok and len(log) == len(steps) and chain and (not log or refs[H + "race"] == log[-1].split()[1])
        check("races", f"round {round}", ok, f"{sorted(s)}\n{refs}\n{err}")
        if round < 2:
            text = "".join(open(f"{d}/err-{x}").read() for x in ("p", "q", "del") if os.path.exists(f"{d}/err-{x}"))
            strange = [l for l in text.splitlines() if l.startswith("refs:") and "locked by another process" not in l and "cannot create" not in l]
            check("races", f"round {round} errors", not strange, "\n".join(strange[:5]))


def refusals():
    d = fresh("x")[1]
    for name, cfg, cmd in [("reftable", [("core.repositoryformatversion", "1"), ("extensions.refStorage", "reftable")], ["show-ref"]), ("sha256", [("core.repositoryformatversion", "1"), ("extensions.objectFormat", "sha256")], ["show-ref"]),
                           ("extension", [("core.repositoryformatversion", "1"), ("extensions.what", "x")], ["show-ref"]), ("shared", [("core.sharedRepository", "group")], ["pack-refs"]), ("links", [("core.preferSymlinkRefs", "true")], ["pack-refs"])]:
        d = fresh("x")[1]
        with open(f"{d}/.git/config", "a") as f:
            for k, v in cfg:
                f.write(f"[{k.split('.')[0]}]\n\t{k.split('.')[1]} = {v}\n")
        b = run([BIN, *cmd], d)
        check("refusals", name, b[0] == 128 and b"unsupported:" in b[2], str(b))
    d = fresh("x")[1]
    write(f"{d}/.git/hooks/reference-transaction", "#!/bin/sh\nexit 1\n")
    os.chmod(f"{d}/.git/hooks/reference-transaction", 0o755)
    b = run([BIN, "pack-refs"], d)
    check("refusals", "hook", b[0] == 128 and b"unsupported:" in b[2], str(b))


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(f"{WORK}/home")
    for i in range(5):
        p = subprocess.run(["blood", "build", "bgit.refs.main", "--db", ROOT + "/work/db", "-o", BIN], cwd=ROOT)
        if p.returncode == 0:
            break
        subprocess.run(["sleep", "10"])
    else:
        sys.exit("build failed")
    template()
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    for f in (scenarios, messages, damaged, names, reflogs, worktrees, sequences, races, refusals):
        if not only or f.__name__ in only:
            f()
    print("passed", sum(passed.values()), passed)
    print("failed", len(failed))
    sys.exit(1 if failed else 0)


main()
