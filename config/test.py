#!/usr/bin/env python3
"""Compares bgit.config with git: listing, typed values, includes, and the bytes of files after each change."""
import os, random, shutil, subprocess, sys

QUICK = "--quick" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = f"{ROOT}/bin/config"
WORK = f"{ROOT}/work/config"
ENV = {"PATH": os.environ["PATH"], "HOME": f"{WORK}/home", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C"}
passed, failed = {}, []


def check(group, name, ok, why=""):
    if ok:
        passed[group] = passed.get(group, 0) + 1
    else:
        failed.append((group, name))
        print(f"FAIL {group}: {name}\n{why}"[:3000])


def run(args, cwd, env=None):
    e = dict(ENV, **(env or {}))
    e = {k: v for k, v in e.items() if v is not None}
    p = subprocess.run(args, cwd=cwd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
    return p.returncode, p.stdout, p.stderr


def norm(out, cwd):
    f = out.split(b"\0")
    for i in range(1, len(f), 3):
        if f[i].startswith(b"file:"):
            f[i] = b"file:" + os.path.normpath(os.path.join(cwd.encode(), f[i][5:]))
    return f


def same_list(group, name, cwd, env=None, top=None):
    g = run(["git", "config", "--list", "-z", "--show-scope", "--show-origin"], cwd, env)
    b = run([BIN, "list"], cwd, env)
    ok = b[0] in (0, 128) and (g[0] == 0) == (b[0] == 0) and (g[0] != 0 or norm(g[1], top or cwd) == norm(b[1], cwd))
    check(group, name, ok, f"git {g}\nbgit {b}")
    return g[0] == 0


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode())


def repo(name):
    d = f"{WORK}/{name}"
    shutil.rmtree(d, ignore_errors=True)
    run(["git", "init", "-q", "-b", "main", d], WORK)
    return d


LEX = [b"", b"\n", b"[a]", b"[a]b=c", b"[a]\nb=c", b"[a]\nb", b"[a]\nb ", b"[a]\nb ; no", b"[a]\nb = ; no", b"[a]\nb = x ; y", b'[a]\nb = "x ; y" # z',
    b"[a]\n\tb = x  y\tz  \n", b'[a]\nb = " x " \n', b'[a]\nb = x" "\n', b'[a]\nb = "x\n', b"[a]\nb = x\\\n  y\n", b"[a]\nb = x\\\r\n  y\r\n", b"[a]\r\nb = x\r\n", b"[a]\nb = x\ry\n",
    b"[a]\nb = x\r", b"[a]\nb = \\t\\n\\b\\\\\\\"\n", b"[a]\nb = \\q\n", b"[a]\nb = x\\", b"[A]\nB-1 = C\n", b"[a]\n1b = c\n", b"[a]\n-b = c\n", b"[a]\nb_c = d\n", b'[a "B c"]\nd = e\n',
    b'[a "B\\"c\\\\d\\e"]\nd = e\n', b'[a "b\n"]\nd = e\n', b'[a "b"]d=e', b'[a "b" ]\nd=e\n', b"[a.B.c]\nd = e\n", b'[a.B "C"]\nd = e\n', b"[a]b]\n", b"[]\na=b\n", b"[ a]\nb=c\n", b"[a ]\nb=c\n",
    b"[a", b'[a "b', b"b = c\n", b"\xef\xbb\xbf[a]\nb=c\n", b"\xef\xbb[a]\nb=c\n", b"\xef\xbb\xbf\xef\xbb\xbf[a]\n", b"  # x\n ; y\n[a] # z\nb=1#2\n", b"[a]\nb = c = d\n", b"[a]\nb\n= c\n",
    b"[a]\nb = \xff\xfe\n", b"[a]\nb = \"a\"b\"c\"\n", b"[a]\nb = a\x00b\n", b"[a]\n\x0bb = c\n", b"[a]\nb\t=\tc\n", b'[a ""]\nb=c\n', b"[a.]\nb=c\n", b"[.a]\nb=c\n", b"[a][b]c=d\n", b'[a\t"b"]\nc=d\n', b"[a]\n\n\nb = \n",
    b"[a]\nb = \"\"\n", b"[a]\nb = x \"\" \n", b"[a]\nb = \\\n\n", b"[a]\nb = x # y \\\n c = d\n", b"[a]\nb = \"x\\\ny\"\n", b"[include]\npath\n", b"[include]\npath = /none/x\n"]


def lexing():
    f = f"{WORK}/lex/file"
    os.makedirs(f"{WORK}/lex", exist_ok=True)
    good = 0
    for i, d in enumerate(LEX):
        write(f, d)
        good += same_list("lexing", repr(d), "/", {"GIT_CONFIG_GLOBAL": f})
    r = random.Random(7)
    bits = [b"[a]", b"[b \"c\"]", b"[a.b]", b"[", b"]", b"\"", b"\\", b"\n", b"\n", b"\n", b"\r\n", b" ", b"\t", b"=", b" = ", b"x", b"key", b"K", b"#", b";", b"\\n", b"1", b"-", b".", b"\r", b"\xff", b"\\\n"]
    for i in range(150 if QUICK else 1500):
        d = b"".join(r.choice(bits) for _ in range(r.randrange(1, 14)))
        if i % 2:
            d = b"[s]\nk = " + d.replace(b"\n", b"\\\n") + b"\n[t]\nz = 1\n"
        write(f, d)
        good += same_list("random files", repr(d), "/", {"GIT_CONFIG_GLOBAL": f})
    check("lexing", "enough good files", good > (60 if QUICK else 300), str(good))


def typed():
    d = repo("typed")
    vals = ["true", "yes", "ON", "1", "0", "-1", "2k", "no", "Off", "FALSE", "", "maybe", "0x10", "010", "08", "1g", "1G", "3m", "1t", "1kb", " 5", "5 ", "+7", "-3k", "9223372036854775807", "9223372036854775808",
            "9007199254740991k", "9007199254740992k", "-9223372036854775807", "99999999999999999999999", "2147483647", "2147483648", "2g", "0x", "0xg", "k", "-", "1.5", "~/x", "~", "~root/y", "~nobodyhere/y", "/abs", "rel/~"]
    with open(f"{d}/.git/config", "ab") as f:
        f.write(b"[t]\n\tnovalue\n")
        for i, v in enumerate(vals):
            f.write(f'\tk{i} = "{v}"\n'.encode())
    for i, v in [("novalue", None)] + [(f"k{i}", v) for i, v in enumerate(vals)]:
        for t in ["bool", "int", "path"]:
            g = run(["git", "config", "-z", f"--type={t}", "--get", f"t.{i}"], d)
            b = run([BIN, t, f"t.{i}"], d)
            check("typed", f"{t} {v!r}", (g[0] == 0) == (b[0] == 0) and g[1] == b[1], f"{g}\n{b}")
    for n in ["T.K1", "t.none", "core.bare", "nosection", "a.", ".b", "a.b_c", "a.1b", "a.b c.d", "a.b\nc.d"]:
        g = run(["git", "config", "-z", "--get", n], d)
        b = run([BIN, "get", n], d)
        check("typed", f"get {n!r}", (g[0] == 0) == (b[0] == 0) and g[1] == b[1], f"{g}\n{b}")
    write(f"{d}/.git/config", b'[m]\na=1\n[M "x"]\na=2\n[m]\na\nA=3\n[m "X"]\na=5\n')
    for n in ["m.a", "m.x.a", "m.X.a", "M.x.A"]:
        for c, k in [("get", "--get"), ("get-all", "--get-all")]:
            g, b = run(["git", "config", "-z", k, n], d), run([BIN, c, n], d)
            check("typed", f"{c} {n}", g[:2] == b[:2], f"{g}\n{b}")


def environment():
    d = repo("env")
    cases = [{"GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": "A.b.C", "GIT_CONFIG_VALUE_0": "x", "GIT_CONFIG_KEY_1": "core.bare", "GIT_CONFIG_VALUE_1": ""},
             {"GIT_CONFIG_COUNT": "1"}, {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "a.b"}, {"GIT_CONFIG_COUNT": "x"}, {"GIT_CONFIG_COUNT": ""}, {"GIT_CONFIG_COUNT": "0"},
             {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "bad", "GIT_CONFIG_VALUE_0": "x"}, {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "", "GIT_CONFIG_VALUE_0": "x"},
             {"GIT_CONFIG_PARAMETERS": "'a.b'='c d' 'e.f'= 'g.h=i=j' 'k.l'"}, {"GIT_CONFIG_PARAMETERS": "'a.b'='it'\\''s'\\!''"}, {"GIT_CONFIG_PARAMETERS": "'a.b"}, {"GIT_CONFIG_PARAMETERS": "a.b=c"},
             {"GIT_CONFIG_PARAMETERS": "'a.b'='c'x"}, {"GIT_CONFIG_PARAMETERS": "'include.path'='rel'"}, {"GIT_CONFIG_PARAMETERS": f"'include.path'='{WORK}/env/inc'"},
             {"GIT_CONFIG_PARAMETERS": "'a.b'='1'", "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "a.b", "GIT_CONFIG_VALUE_0": "2"},
             {"GIT_CONFIG_NOSYSTEM": None, "GIT_CONFIG_SYSTEM": f"{WORK}/env/sys"}, {"GIT_CONFIG_NOSYSTEM": "0", "GIT_CONFIG_SYSTEM": f"{WORK}/env/sys"}, {"GIT_CONFIG_SYSTEM": f"{WORK}/env/sys"},
             {"GIT_CONFIG_NOSYSTEM": "what"}, {"GIT_CONFIG_GLOBAL": None}, {"GIT_CONFIG_GLOBAL": None, "XDG_CONFIG_HOME": f"{WORK}/xdg"}, {"GIT_CONFIG_GLOBAL": None, "XDG_CONFIG_HOME": ""},
             {"GIT_CONFIG_GLOBAL": ""}, {"GIT_CONFIG_GLOBAL": None, "HOME": None}, {"GIT_CONFIG_GLOBAL": f"{WORK}/none"}, {"GIT_CONFIG_GLOBAL": None, "HOME": "/none"}]
    write(f"{d}/inc", "[inc]\nx=1\n")
    write(f"{d}/sys", "[sys]\nx=1\n[include]\npath=inc\n")
    write(f"{WORK}/home/.gitconfig", "[home]\nx=1\n[include]\npath=~/more\n")
    write(f"{WORK}/home/more", "[more]\nx=1\n")
    write(f"{WORK}/home/.config/git/config", "[xdghome]\nx=1\n")
    write(f"{WORK}/xdg/git/config", "[xdg]\nx=1\n")
    for c in cases:
        same_list("environment", str(c), d, c)
    same_list("environment", "outside a repository", "/", {"GIT_CONFIG_GLOBAL": None})
    run(["git", "commit", "-q", "--allow-empty", "-m", "x"], d, {f"GIT_{a}_{b}": "x" for a in ["AUTHOR", "COMMITTER"] for b in ["NAME", "EMAIL"]})
    w = f"{WORK}/env-wt"
    shutil.rmtree(w, ignore_errors=True)
    run(["git", "worktree", "add", "-q", w], d)
    run(["git", "config", "extensions.worktreeConfig", "true"], d)
    run(["git", "config", "--worktree", "w.main", "1"], d)
    run(["git", "config", "--worktree", "w.linked", "1"], w)
    os.makedirs(f"{d}/sub", exist_ok=True)
    for p in [d, w, f"{d}/sub", f"{d}/.git"]:
        same_list("environment", f"worktree config {p}", p, top=d if p.endswith("sub") else None)
    write(f"{d}/.git/config", b"[core]\nrepositoryformatversion=0\n[extensions]\nworktreeconfig=false\n")
    same_list("environment", "worktree config off", w)


def includes():
    d = repo("Inc")
    cfg = f"{d}/.git/config"
    base = open(cfg, "rb").read()
    write(f"{WORK}/home/inc", "[home]\ninc=1\n")
    write(f"{d}/.git/one", "[one]\na=1\n[include]\npath=dir/two\n[one]\nb=1\n")
    write(f"{d}/.git/dir/two", "[two]\na=1\n[include]\npath=../three\n")
    write(f"{d}/.git/three", "[three]\na=1\n")
    write(f"{d}/.git/bad", "[three\n")
    write(f"{d}/.git/loop", "[loop]\na=1\n[include]\npath=loop\n")
    write(f"{d}/.git/url", '[remote "z"]\nurl=foo://z\n')
    write(f"{d}/.git/viaurl", "[include]\npath=url\n")
    for i in range(12):
        write(f"{d}/.git/deep{i}", f"[deep]\nx={i}\n[include]\npath=deep{i+1}\n")
    os.makedirs(f"{WORK}/links", exist_ok=True)
    if not os.path.lexists(f"{WORK}/links/inc"):
        os.symlink(d, f"{WORK}/links/inc")
    for p in ["one", "./one", f"{d}/.git/one", "~/inc", "none", "bad", "loop", "deep0", "deep2", "deep1", "dir", "", "~nobodyhere/x", "%(prefix)/x"]:
        write(cfg, base + f'[include]\npath = "{p}"\n[after]\nx=1\n'.encode())
        if p == "%(prefix)/x":
            b = run([BIN, "list"], d)
            check("includes", p, b[0] == 128 and b"unsupported:" in b[2], str(b))
        else:
            same_list("includes", f"path {p}", d)
    conds = [f"gitdir:{d}/", f"gitdir:{d}/.git", f"gitdir:{d}", "gitdir:Inc/", "gitdir:Inc/.git", "gitdir:inc/", "gitdir/i:inc/", "gitdir/i:INC/.GIT", "gitdir:**/Inc/**", "gitdir:I*/", "gitdir:./", "gitdir:./.git", "gitdir:../", "gitdir:/",
             "gitdir:~/", "gitdir:", f"gitdir:{WORK}/links/inc/", f"gitdir:{WORK}/*/.git", f"gitdir:{WORK}/[H-J]nc/.git", f"gitdir/i:{WORK.upper()}/inc/", "gitdir:./**", "onbranch:main", "onbranch:mai?", "onbranch:m*", "onbranch:x/", "onbranch:topic/", "onbranch:**/a",
             "onbranch:topic/*", "onbranch:", "onbranch:MAIN", "hasconfig:remote.*.url:foo://a", "hasconfig:remote.*.url:foo://**", "hasconfig:remote.*.url:foo:*", "hasconfig:remote.*.url:*", "hasconfig:remote.*.url:none", "hasconfig:remote.x.url:foo://a",
             "hasconfig:other", "nonsense", "gitdir", ""]
    remote = b'[remote "o"]\nurl = foo://a\n'
    for branch in ["main", "topic/a"]:
        run(["git", "symbolic-ref", "HEAD", f"refs/heads/{branch}"], d)
        for q in conds:
            for when in [0, 1]:
                x = f'[includeIf "{q}"]\npath = one\n'.encode()
                write(cfg, base + (remote + x if when else x + remote))
                same_list("includes", f"{q} on {branch} {when}", d)
                if when and not QUICK:
                    same_list("includes", f"{q} through a link", f"{WORK}/links/inc", {"PWD": f"{WORK}/links/inc"})
    run(["git", "symbolic-ref", "HEAD", "refs/heads/main"], d)
    for q in ["hasconfig:remote.*.url:foo://a", "hasconfig:remote.*.url:none", "gitdir:Inc/"]:
        for f in ["url", "viaurl"]:
            for more in [b"", b'[includeIf "hasconfig:remote.*.url:x"]\npath=one\n']:
                write(cfg, base + remote + f'[includeIf "{q}"]\npath = {f}\n'.encode() + more)
                same_list("includes", f"url in {f} by {q} {len(more)}", d)
    write(cfg, base + b'[includeIf "gitdir:Inc/"]\npath\n')
    same_list("includes", "includeIf without value", d)


def globs():
    """Random patterns through `onbranch:` and `gitdir/i:`."""
    d = repo("glob")
    cfg = f"{d}/.git/config"
    base = open(cfg, "rb").read()
    write(f"{d}/.git/one", "[one]\na=1\n")
    r = random.Random(11)
    bits = ["a", "b", "A", "/", "*", "**", "?", "[ab]", "[!a]", "[a-c]", "[[:upper:]]", "[]a]", "[^-a]", "\\\\*", "[[:foo:]]", "[a", "x", "**/", "/**"]
    for i in range(100 if QUICK else 1200):
        branch = "/".join("".join(r.choice("abAx") for _ in range(r.randrange(1, 4))) for _ in range(r.randrange(1, 4)))
        write(f"{d}/.git/HEAD", f"ref: refs/heads/{branch}\n")
        pats = ["".join(r.choice(bits) for _ in range(r.randrange(1, 6))) for _ in range(6)]
        write(cfg, base + "".join(f'[includeIf "onbranch:{p}"]\npath=one\n' for p in pats).encode())
        same_list("patterns", f"{branch} {pats}", d)


TEXTS = [b"", b"[a]\n\tb = 1\n", b"[a]\n\tb = 1", b"[a]", b"[a]\nb=1\nb=2\n[c]\nd=3\n", b"# top\n[a]\n\t# about b\n\tb = 1 ; why\n\tc = 2\n\n[d]\n\te = 1\n", b"[a] b = 1\n", b"[a] b = 1 \n c = 2\n", b"[a]\nb=1\n[x]\ny=1\n[a]\nb=2\n",
    b'[a "S"]\n\tb = 1\n[a "s"]\n\tb = 2\n[a.S]\n\tb = 3\n', b"[a]\r\n\tb = 1\r\n\tc = 2\r\n", b"\xef\xbb\xbf[a]\nb = 1\n", b"[a]\n\n\n[c]\nd=1\n", b"[a]\nb = x\\\ny\nc=1\n", b"[A]\nB = 1\n[a]\nC = 1\n", b"[a]\nb=1\n# end\n", b"[a]\nb=1\n[a]\n[a]\n[z]\nq=1\n",
    b"[z]q=1\n[a]b=1\n[y]q=1\n", b"\n\n[a]\nb=1\n\n\n", b"[a]b=1", b"[a]\nb\n", b"; x\n", b"   ", b"[a]\nb=1\n[bad", b"[z]\nq=1\n\t[a]\n\tb = 1\n\t[y]\nq=1\n", b"[a]\n\tb = 1\n\t; note\n[a]\n\tb = 2\n"]
VALUES = ["1", "", " x", "x ", "a;b", "a#b", 'q"q', "b\\s", "n\nl", "t\tb", "\ttab", "é", "-x", "a\rb", "a\r", "2"]


def both(group, name, text, cmds):
    """The same change to two copies."""
    g, b = f"{WORK}/w/git", f"{WORK}/w/bgit"
    for f in (g, b):
        if text is None:
            if os.path.exists(f):
                os.unlink(f)
        else:
            write(f, text)
    for gc, bc in cmds:
        if "section" in bc[0] and not os.path.exists(b):
            continue  # git leaves an empty file behind; bgit does not.
        x = run(["git", "config", "-f", g] + gc, f"{WORK}/w")
        if x[0] < 0:
            # git 2.43 crashes comparing a key without value.
            if os.path.exists(g + ".lock"):
                os.unlink(g + ".lock")
            return
        y = run([BIN, "-f", b] + bc, f"{WORK}/w")
        rd = lambda f: open(f, "rb").read() if os.path.exists(f) else None
        ok = (x[0] == 0) == (y[0] == 0) and rd(g) == rd(b) and not os.path.exists(b + ".lock")
        if x[0] == 5 or y[0] == 5:
            ok = ok and x[0] == y[0]
        check(group, f"{name} {bc}", ok, f"start {text}\ngit {x}\n  {rd(g)}\nbgit {y}\n  {rd(b)}")
        if not ok:
            return


def forms(n, v, old):
    return [([n, v], ["set", n, v]), (["--add", n, v], ["add", n, v]), (["--replace-all", n, v], ["replace-all", n, v]), (["--unset", n], ["unset", n]), (["--unset-all", n], ["unset-all", n]),
            (["--fixed-value", "--replace-all", n, v, old], ["replace-all", n, v, old]), (["--fixed-value", "--unset-all", n, old], ["unset-all", n, old]), (["--fixed-value", "--unset", n, old], ["unset", n, old])]


def writing():
    os.makedirs(f"{WORK}/w", exist_ok=True)
    for t in TEXTS + [None]:
        for n in ["a.b", "a.c", "A.B", "a.S.b", "a.s.b", "new.k", 'new.S "u\\b.k', "c.d"][: 4 if QUICK else None]:
            for f in forms(n, "9", "1"):
                both("writing", repr(t), t, [f])
        for o, w in [("a", "z.New"), ("a.S", "a"), ("a.s", None), ("a", None), ("c", 'q."\\'), ("none", "b"), ("a", "b_d"), ("a", ""), ("z", None)]:
            # git renames and removes sections also in a file that it cannot read; bgit refuses such a file, as every other command does.
            f = f"{WORK}/w/readable"
            write(f, t or b"")
            if t is not None and run(["git", "config", "-f", f, "--list"], WORK)[0]:
                x = run([BIN, "-f", f, "remove-section", o], WORK)
                check("writing", f"refused {t!r}", x[0] != 0 and open(f, "rb").read() == t, str(x))
            elif t is not None:
                both("writing", repr(t), t, [(["--rename-section", o, w], ["rename-section", o, w]) if w is not None else (["--remove-section", o], ["remove-section", o])])
    for v in VALUES:
        both("writing", repr(v), b"[a]\n\tb = 1\n", [(["a.b", v], ["set", "a.b", v]), (["--add", "a.b", v], ["add", "a.b", v]), (["--fixed-value", "--unset-all", "a.b", v], ["unset-all", "a.b", v])])
    r = random.Random(3)
    for i in range(25 if QUICK else 250):
        cmds = []
        for _ in range(12):
            n = r.choice(["a.b", "a.c", "a.S.b", "a.s.b", "d.e", "D.E", "d.f.g"])
            v = r.choice(VALUES)
            cmds.append(r.choice(forms(n, v, r.choice(VALUES))) if r.random() < 0.85 else r.choice([(["--remove-section", "a"], ["remove-section", "a"]), (["--rename-section", "d", "a"], ["rename-section", "d", "a"]), (["--rename-section", "a.S", "d"], ["rename-section", "a.S", "d"])]))
        both("random changes", f"run {i}", r.choice(TEXTS[:-3] + [None]), cmds)
    # What is around the file.
    f = f"{WORK}/w/mode"
    write(f, "[a]\nb=1\n")
    for m in (0o600, 0o664, 0o640):
        os.chmod(f, m)
        run([BIN, "-f", f, "set", "a.b", "2"], WORK)
        check("writing", f"mode {m:o}", os.stat(f).st_mode & 0o7777 == m and b"2" in open(f, "rb").read())
    ln = f"{WORK}/w/link"
    if not os.path.lexists(ln):
        os.symlink("mode", ln)
    run([BIN, "-f", ln, "set", "a.b", "3"], WORK)
    check("writing", "through a link", os.path.islink(ln) and b"3" in open(f, "rb").read())
    write(f + ".lock", "")
    x = run([BIN, "-f", f, "set", "a.b", "4"], WORK)
    check("writing", "locked", x[0] == 128 and b"4" not in open(f, "rb").read() and os.path.exists(f + ".lock"))
    os.unlink(f + ".lock")
    ps = [subprocess.Popen(f"i=0; while [ $i -lt 40 ]; do {BIN} -f {f} add p.k{k} $i 2>/dev/null && i=$((i+1)); done", shell=True, env=ENV) for k in range(2)]
    [p.wait(60) for p in ps]
    x = [run(["git", "config", "-f", f, "--get-all", f"p.k{k}"], WORK)[1].split() for k in range(2)]
    check("writing", "two writers", all(v == [str(i).encode() for i in range(40)] for v in x), str(x))


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(f"{WORK}/home")
    p = subprocess.run(["blood", "build", "bgit.config.main", "-o", BIN], cwd=ROOT)
    if p.returncode:
        sys.exit("build failed")
    for f in (lexing, typed, environment, includes, globs, writing):
        f()
    print("passed", sum(passed.values()), passed)
    print("failed", len(failed))
    sys.exit(1 if failed else 0)


main()
