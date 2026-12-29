"""for-each-ref, and the lists of branch and tag, verify-tag --format: git and bgit on the same repositories, compared by output and exit code.
Run: python3 -I cli/refs_test.py [--quick] [--no-build] [--only SECTION] [--seed N]. BGIT names another program."""
import atexit, os, random, re, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = H + "/work/refs-lists/t"; B = os.environ.get("BGIT", H + "/bin/bgit"); A = sys.argv[1:]
QUICK = "--quick" in A; ONLY = A[A.index("--only") + 1] if "--only" in A else None; SEED = int(A[A.index("--seed") + 1]) if "--seed" in A else None
if "--no-build" not in A and "BGIT" not in os.environ:
    p = subprocess.run(["blood", "build", "bgit.cli.main", "-o", B], cwd=H, capture_output=True, text=True)
    if p.returncode: sys.exit(p.stdout + p.stderr)
shutil.rmtree(T, ignore_errors=True); os.makedirs(T + "/gh", mode=0o700)
ENV = {"PATH": os.environ["PATH"], "HOME": T, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CEILING_DIRECTORIES": T, "GNUPGHOME": T + "/gh", "TZ": "UTC", "LC_ALL": "C", "GIT_TEST_DATE_NOW": "1750000000",
       **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "C O Mit"), ("EMAIL", "co@mit.org"), ("DATE", "1700000000 +0100"))}}
atexit.register(lambda: subprocess.run(["gpgconf", "--homedir", T + "/gh", "--kill", "all"], capture_output=True))
done = failed = refused = 0
def git(d, *a, inp=None, ok=True, env={}):
    p = subprocess.run(["git", *a], cwd=d, input=inp, capture_output=True, env={**ENV, **env}, stdin=subprocess.DEVNULL if inp is None else None)
    if ok and p.returncode: sys.exit(f"setup failed: git {a}: {p.stderr.decode()}")
    return p.stdout
def t(d, *a, inp=b"", env={}, tag=""):
    """One command with both programs."""
    global done, failed, refused
    x, y = (subprocess.run([p, *a], cwd=d, input=inp, capture_output=True, env={**ENV, **env}) for p in ("git", B)); done += 1
    if b"unsupported:" in y.stderr: refused += 1; print("   refused:", *a, y.stderr.decode()[:200].strip())
    if (x.returncode, x.stdout) == (y.returncode, y.stdout): return True
    # Of two mistakes in one command the programs may tell different ones; and for a tag of a tag `describe` shows another id (see cli/NOTES.md, "For others").
    if tag and x.returncode in (128, 129) and y.returncode in (128, 129) and not x.stdout + y.stdout: return True
    if tag and x.returncode == y.returncode and (z := re.compile(rb"-0-g[0-9a-f]+")).sub(b"", x.stdout) == z.sub(b"", y.stdout): return True
    failed += 1
    if failed < 400: print(f"FAIL {tag}{os.path.basename(d)}: {' '.join(a)!r}\n  git  {x.returncode} {x.stdout[:700]} {x.stderr[-200:]}\n  bgit {y.returncode} {y.stdout[:700]} {y.stderr[-200:]}")
def section(n): return ONLY in (None, n)
def each(d, *forms, refs=(), opts=()): [t(d, "for-each-ref", *opts, "--format=" + f, *refs) for f in forms]
def obj(d, kind, text): return git(d, "hash-object", "-t", kind, "-w", "--literally", "--stdin", inp=text if isinstance(text, bytes) else text.encode()).decode().strip()
EMPTY = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"  # git has it in every repository, written or not
SIG = "-----BEGIN PGP SIGNATURE-----\n\nabc\n-----END PGP SIGNATURE-----\n"
def init(name): d = f"{T}/{name}"; os.makedirs(d); git(d, "init", "-q", "-b", "main"); return d
KEY = False
def key():
    global KEY
    if not KEY: subprocess.run(["gpg", "--batch", "--quiet", "--passphrase", "", "--pinentry-mode", "loopback", "--quick-generate-key", "C O Mit <co@mit.org>", "ed25519", "sign", "never"], env=ENV, capture_output=True, check=True); subprocess.run(["gpg", "--check-trustdb"], env=ENV, capture_output=True); KEY = True

MESSAGES = ["one\n", "  odd subject.. x  \n\nSigned-off-by: Q <q@x>\n", "Subject one\nmore of it\n\nBody  here\n\nline 2\n\nSigned-off-by: A <a@x>\nAcked-by: B\n c\n", "", "\n\n", "a", "a \nb\t\n \nbody\n", "\n\n  lead\n\n\n\n body \n\n\n", "   \na\n", "a\r\nb\r\n\r\nbody\r\n", "a\r\n\nb", "a\n\r\nb\n", "\t\n\nq\n  \nz", "a\rb\r\nc\r\r\nd\n", "a\0b\n\nc", "x\n\nk: v\nk2: w\n\n", "caf\xe9 \u4e2d\u6587 wide\n\nb\n"]
PEOPLE = ["A U Thor <au@thor.com> 1700000350 +0200", "Z <> 6 -0000", "A <a> 5 +0100", "A <a>5 +0100", "  Sp  ace  <s@p@q> 77 +0230", "Foo", "Foo <a@b> ", "Foo<a@b>99 +0000", "<a> 5 +0", "A <a> <b> 5 +0", "A <a 5 +0", "A a> 5 +0", "A <a@b> x5 +0", "A <a@b> 5", "A <a@b> 99999999999999999999 +0", "", "Old Name <old@x> 1500000000 -0330", "A <a@b> 5 0100"]
NAMEFORMS = ["", ":short", ":lstrip=1", ":strip=2", ":rstrip=1", ":lstrip=-1", ":rstrip=-1", ":lstrip=7", ":rstrip=-9", ":lstrip=0"]
DATES = ["", ":short", ":iso", ":iso8601-strict", ":rfc2822", ":raw", ":unix", ":relative", ":human", ":local", ":short-local", ":format:%Y-%m-%d %H", ":default"]
TRAIL = ["", ":only", ":key=Acked-by", ":key=signed-off-by,valueonly", ":unfold", ":keyonly", ":separator=%x2c", ":only=no,unfold=yes", ":key=Acked-by,key_value_separator=="]
OBJ = ["objecttype", "objectsize", "objectsize:disk", "deltabase", "objectname", "objectname:short", "objectname:short=5", "objectname:short=40", "tree", "tree:short", "parent", "parent:short=6", "numparent", "object", "type", "tag", "subject", "subject:sanitize", "body",
       "contents", "contents:size", "contents:subject", "contents:body", "contents:signature", "contents:lines=1", "contents:lines=3", "contents:lines=0", "raw:size", "raw", "creator"] + ["trailers" + x for x in TRAIL] + ["contents:trailers" + x for x in TRAIL[:3]]
WHO = [w + x for w in ("author", "committer", "tagger") for x in ("", "name", "email", "email:trim", "email:localpart", "email:trim,localpart", "name:mailmap", "email:mailmap", "email:mailmap,trim", "email:localpart,mailmap")]
WHEN = [w + "date" + x for w in ("author", "committer", "tagger", "creator") for x in DATES]
REFS = [w + x for w in ("refname", "symref", "upstream", "push") for x in NAMEFORMS] + [w + x for w in ("upstream", "push") for x in (":track", ":trackshort", ":track,nobracket", ":nobracket", ":remotename", ":remoteref", ":nobracket,track")] + ["HEAD", "worktreepath"]
NUMBERS = ["objectsize", "objectsize:disk", "numparent", "contents:size", "raw:size"]
SORTS = ["refname", "refname:short", "objecttype", "objectname", "version:refname", "v:refname", "v:refname:short", "authordate", "committerdate", "taggerdate", "creatordate", "creatordate:format:%S", "committerdate:short", "subject", "contents", "raw", "authorname", "HEAD", "*objecttype", "*committerdate", "tag", "upstream", "symref", "version:tag", "body"] + NUMBERS

if section("fields"):
    d = init("odd"); c = git(d, "commit-tree", EMPTY, "-m", "base").decode().strip(); git(d, "update-ref", "refs/heads/main", c); names = 0
    git(d, "config", "mailmap.file", d + "/map"); open(d + "/map", "w").write("New Name <new@x> <old@x>\nOther <o@x> A U Thor <au@thor.com>\n<z@z> <a@b>\n")
    lines = []
    for i, m in enumerate(MESSAGES):
        w = PEOPLE[i % len(PEOPLE)]; v = PEOPLE[(3 * i + 1) % len(PEOPLE)]; m = m.encode()
        lines.append(("heads/c%d" % i, "commit", f"tree {EMPTY}\n".encode() + b"parent " + c.encode() + b"\n" * 1 + (b"parent " + c.encode() + b"\n") * (i % 3) + f"author {w}\ncommitter {v}\n".encode() + (b"encoding latin1\n" if i % 5 == 0 else b"") + b"\n" + m))
        lines.append(("tags/a%d" % i, "tag", f"object {c}\ntype commit\ntag a{i}\n".encode() + (f"tagger {w}\n".encode() if i % 4 else b"") + b"\n" + m + (SIG.encode() if i % 3 == 0 else b"")))
    for i, w in enumerate(PEOPLE): lines.append(("heads/p%d" % i, "commit", f"tree {EMPTY}\nauthor {w}\ncommitter {w}\n\nx\n".encode())); lines.append(("tags/p%d" % i, "tag", f"object {c}\ntype commit\ntag x\ntagger {w}\n\nx\n".encode()))
    for i, w in enumerate(x for x in PEOPLE if "<" in x and "> " in x and "@" in x.split(">")[0] and x.count("<") == 1): lines.append(("heads/g%d" % i, "commit", f"tree {EMPTY}\nauthor {w}\ncommitter {w}\n\nx\n".encode())); lines.append(("tags/g%d" % i, "tag", f"object {c}\ntype commit\ntag x\ntagger {w}\n\nx\n".encode()))
    lines.append(("tags/sigs", "tag", f"object {c}\ntype commit\ntag s\n\na\n\nb\n{SIG}more\n\nk: v\n{SIG}".encode())); lines.append(("tags/sig", "tag", f"object {c}\ntype commit\ntag s\n\n{SIG}".encode()))
    git(d, "update-ref", "--stdin", inp="".join(f"create refs/{n} {obj(d, k, x)}\n" for n, k, x in lines).encode())
    git(d, "tag", "blob", obj(d, "blob", "a\nblob\n")); git(d, "tag", "tree", EMPTY); git(d, "tag", "-a", "-m", "of a blob", "tblob", "blob"); git(d, "tag", "-a", "-m", "nested", "nest", "a1"); git(d, "tag", "-a", "-m", "again", "nest2", "nest"); git(d, "tag", "-a", "-m", "t", "ttree", "tree"); git(d, "symbolic-ref", "refs/heads/sym", "refs/heads/c3"); git(d, "symbolic-ref", "refs/heads/gone", "refs/heads/none")
    for pack in (False, True):
        if pack: git(d, "pack-refs", "--all"); git(d, "repack", "-adq")
        # From a line without its brackets git reads on into the next, so that addresses, and dates that are not at the end, are only asked of whole ones.
        whole = [x for x in WHO + WHEN if "email" in x or x.startswith("authordate") or x.endswith("name:mailmap")]
        each(d, *[f"%(refname)[%({s}{x})]" for x in OBJ + WHO + WHEN + REFS[:20] + ["HEAD", "worktreepath"] if x not in whole for s in ("", "*")]); each(d, *[f"%(refname)[%({s}{x})]" for x in whole for s in ("", "*")], refs=("refs/heads/g*", "refs/tags/g*"))
        for x in [y for y in SORTS if y != "authordate"]:
            for s in ("", "-"): t(d, "for-each-ref", f"--sort={s}{x}", "--format=%(refname)"); t(d, "for-each-ref", f"--sort={s}{x}", "--sort=objecttype", "--format=%(refname)", "--count=9")
            t(d, "for-each-ref", "--ignore-case", f"--sort={x}", "--format=%(refname)")
    t(d, "for-each-ref"); t(d, "tag", "-n3"); t(d, "tag", "-n"); t(d, "branch", "-v"); t(d, "branch", "-vv")
    for a in ("refname:foo", "refname:strip=x", "refname:strip=", "refname:strip", "refname:", "refname:short,strip=1", "refname:strip=+1", "refname:strip= 1", "refname:strip=0x1", "refname:lstrip=-0", "", "foo", "*", "*:", "objectname:short=3", "objectname:short=", "objectname:x", "objectname:short=07", "objectname:short=+8", "objectname:short=8x", "objectname:short=0", "objecttype:x", "objecttype:", "numparent:x", "objectsize:x", "objectsize:", "objectsize:disk,x", "parent:x", "parent:", "tree:x", "tag:x", "tag:", "type:", "type:x", "object:x",
              "tagger:", "tagger:x", "author:x", "author:", "creator:", "creator:x", "creatorname", "creatoremail", "authoremail:", "authoremail:x", "authoremail:trim,", "authorname:x", "authorname:", "authorname:mailmap,mailmap", "authordate:", "authordate:bogus", "authordate:auto:iso", "subject:x", "subject:", "body:x", "body:", "contents:", "contents:x", "contents:lines", "contents:lines=", "contents:lines=x", "contents:lines=-1", "contents:lines=+1", "contents:subject:sanitize", "contents:body:x", "contents:size:x", "trailers:", "trailers:x", "trailers:key", "trailers:only=bad", "contents:trailers:",
              "raw:x", "raw:", "HEAD:x", "HEAD:", "symref:x", "symref:", "worktreepath:x", "upstream:x", "upstream:track,x", "upstream:short,track", "upstream:track,short", "upstream:strip=2,nobracket", "upstream:", "push:", "color", "color:", "color:nope", "ahead-behind", "ahead-behind:", "ahead-behind:nope", "ahead-behind:blob", "ahead-behind:main:x", "describe:foo", "describe:", "describe:abbrev=x", "describe:abbrev=-1", "describe:abbrev", "describe:match", "describe:match=", "describe:tags=bad", "describe:tags,", "signature:x", "signature:", "deltabase:x", "deltabase:", "encoding", "then", "then:x", "else", "end", "if", "align:3", "align", "raw"):
        each(d, f"%({a})[", refs=("refs/heads/g0", "refs/tags/a2")); each(d, f"%({a})", refs=("refs/none",)); t(d, "for-each-ref", "--sort=" + a, "--format=%(refname)", "refs/heads/g*", "refs/tags/a*") if a != "raw" and not a.startswith("describe") else 0
    for a in ("--sort=-", "--sort=--refname", "--sort=%(refname)", "--no-sort", "--sort=-refname --no-sort", "--count=2", "--count=0", "--count=-1", "--count=x", "--count=3 --no-count", "--shell --perl", "--shell --no-shell", "--bogus", "--color=x", "--points-at", "--exclude=refs/tags", "--exclude=refs/heads/c* --exclude=refs/tags/", "--omit-empty --format=%(tag)", "--omit-empty --format=", "--format=", "-s --format=%(refname)", "-p --format=%(refname)"): t(d, "for-each-ref", *a.split())
    # A ref to an object that is not there is shown as long as nobody asks about the object.
    p = d + "/.git/refs/heads/"; [open(p + n, "w").write(x + "\n") for n, x in (("miss", "1" * 40), ("broken", "junk"), ("zero", "0" * 40), ("empty", ""), ("bad..name", c))]
    git(d, "update-ref", "refs/tags/hollow", obj(d, "tag", f"object {'2' * 40}\ntype commit\ntag h\ntagger F <a> 12 +0000\n\nm\n"))
    each(d, "%(refname)", "%(objectname)", "%(refname)%(objecttype)", "%(objectname:short)", "%(HEAD)", "%(subject)"); t(d, "for-each-ref", "--sort=objecttype", "--format=%(refname)"); t(d, "branch"); t(d, "tag"); t(d, "for-each-ref", "--count=1", "--format=%(refname)")
    [os.unlink(p + n) for n in ("miss", "broken", "zero", "empty", "bad..name")]
    each(d, "%(refname)%(*objectname)", "%(refname)%(*objecttype)", "%(refname)%(object)%(type)", refs=("refs/tags",)); t(d, "for-each-ref", "--points-at=" + "2" * 40); [t(d, "for-each-ref", a + "main", "refs/tags/[ah]*") for a in ("--contains=", "--merged=", "--no-merged=")]; git(d, "update-ref", "-d", "refs/tags/hollow")

if section("blocks"):
    d = init("blocks"); git(d, "commit", "-q", "--allow-empty", "-m", "it's \"q\" $x\n\nb!\\\t[z]{}"); [git(d, "branch", b) for b in ("it's!x", "a-long-name-here", "w\u00e4\u4e2d", "B")]; git(d, "tag", "-a", "-m", "t\nu\n", "v1")
    S = "%(refname:short)"; F = ["[%(" + a + ")" + S + "%(end)]" for a in ("align:20", "align:20,right", "align:right,20", "align:middle,21", "align:width=20,position=right", "align:position=middle,width=20", "align:2", "align:0", "align:-3", "align:left", "align:20,foo", "align:20,30", "align:20,left,right", "align:width=x", "align:+5", "align: 5", "align:5, right", "align:0x9", "align:")]
    F += ["%(align:10)a", "a%(end)", "%(if)%(then)", "%(if)%(HEAD)%(then)Y%(else)N%(end)", "%(if)%(then)Y%(else)N%(end)", "%(if)  x %(then)Y%(end)", "%(if)%09%0a%(then)Y%(else)n%(end)", "%(if:equals=main)" + S + "%(then)Y%(else)N%(end)", "%(if:notequals=main)" + S + "%(then)Y%(else)N%(end)", "%(if:equals=)%(then)Y%(else)N%(end)", "%(if:equals)x%(then)Y%(end)", "%(if:)x%(then)Y%(end)", "%(if:foo=1)x%(then)Y%(end)", "%(if)x%(else)y%(end)", "%(if)x%(end)", "%(if)x%(then)a%(then)b%(end)",
          "%(if)x%(then)a%(else)b%(else)c%(end)", "%(if)x%(then)a%(else)b%(then)c%(end)", "%(align:9)%(then)%(end)", "%(align:9)%(else)%(end)", "%(if)%(align:5)%(end)%(then)Y%(else)N%(end)", "%(align:30)%(if)x%(then)%(align:10,right)abc%(end)|%(end)%(end)Z", "%(if)%(if)%(then)a%(end)%(then)b%(else)c%(end)|", "%(if)%(HEAD)%(then)%(if)%(tag)%(then)1%(else)2%(end)%(else)%(if)x%(then)3%(else)4%(end)%(end)", "%%|%41|%4|%zz%|%", "%(refname", "x%(", "%(align:9)%(color:red)abc%(end)|", "%(color:red)" + S + "%(color:reset)|", "%(color:bold blue)" + S, "%(color:red)%(color:normal)|", "%(color:red)%(color:reset bold)|", "%(if)%(then)%(color:red)%(end)", "%(raw)", "%(contents) %(subject)", "n=%(refname) %(align:20)a'" + S + "%(end) %(if)x%(then)it's \\ $x %(contents)%(end) lit%(align:9)%(align:12)q%(end)%(end) %(HEAD)", "%(align:1)%0c%0b%07%08|~`#;%20%(end)"]
    for o in ([], ["--shell"], ["--perl"], ["--python"], ["--tcl"], ["--color"], ["--color=auto"], ["--color", "--shell"], ["--color=never", "--shell"]): each(d, *F, opts=o)
    for a in (["branch"], ["branch", "--color"], ["tag"], ["tag", "--color"], ["-c", "color.ui=always", "tag"], ["-c", "color.branch=always", "branch"], ["branch", "--omit-empty"], ["tag", "--omit-empty"], ["branch", "--column=always,dense"], ["tag", "--column"]): [t(d, *a, "--format=" + f) for f in F[19:]]

VERSIONS = ["v1.0", "v1.0-rc1", "v1.0-rc2", "v1.0-rc10", "v1.0-pre1", "v1.10", "v1.9", "v01", "v001", "v1", "v00", "v0", "v000", "v010", "v09", "v9", "V1", "v1.0-bfs", "v1.1-rc1", "v1.1", "a", "a0", "a1b", "a01b", "a10b", "a00", "a001", "a0b", "a00b", "1", "01", "10", "2", "1.0.1", "1.0", "1.0-", "1.0-rc", "1.0-rc-rc", "1.0.0", "1.0-rcpre", "1.0-prerc"]
if section("versions"):
    d = init("versions"); git(d, "commit", "-q", "--allow-empty", "-m", "x"); [git(d, "tag", v) for v in VERSIONS]
    r = random.Random(1 if SEED is None else SEED)
    more = {"".join(r.choice(["0", "0", "1", "2", "9", "a", ".", "-rc", "-", "-pre", "b"]) for _ in range(r.randint(2, 7))) for _ in range(60 if QUICK else 250)}
    more = sorted("n" + v for v in more if not v.endswith(".") and ".." not in v)
    # Where names without a suffix come before others the rules of git contradict each other (1.1 < 1.10 < 1.1-rc < 1.9 < 1.10), and the result is an accident.
    for c in ([], ["-rc"], ["-rc", "", "-bfs"], ["-pre", "-rc"], ["-rc", "-pre"], ["-", "-rc"], ["-rc", "-rc1"], ["rc", "-rc"]):
        k = [y for x in c for y in ("-c", "versionsort.suffix=" + x)]
        for a in ("--sort=v:refname", "--sort=-version:refname", "--sort=v:refname -i", "--sort=v:refname:strip=2"): t(d, *k, "tag", *a.split())
    # Wild names contradict each other often, so that only two at a time have one right order.
    git(d, "update-ref", "--stdin", inp="".join(f"create refs/tags/{v} HEAD\n" for v in more).encode())
    for _ in range(150 if QUICK else 1500):
        c = r.choice([[], ["-rc"], ["-pre", "-rc"], ["-rc", "-rc1"], ["-", "-rc"], ["rc", "-rc"], ["-rc", "", "-pre"], ["", "-rc"], ["0", "1"], ["b", "-rc", "."]]); t(d, *[y for x in c for y in ("-c", "versionsort.suffix=" + x)], "tag", "-l", "--sort=v:refname", *r.sample(more, 2))
    git(d, "update-ref", "--stdin", inp="".join(f"delete refs/tags/{v}\n" for v in more).encode())
    t(d, "-c", "versionsort.prereleaseSuffix=-rc", "tag", "--sort=v:refname"); t(d, "-c", "versionsort.prereleaseSuffix=-rc", "-c", "versionsort.suffix=-pre", "tag", "--sort=v:refname"); t(d, "-c", "tag.sort=v:refname", "tag")

def history(d, r, n, extra=True):
    """A random history with branches, tags of all kinds, remote refs and settings."""
    x = []; date = 1700000000; skew = r.random() < .3
    for i in range(n):
        date += r.choice([0, 1, 60, 86400]); ps = r.sample(range(max(0, i - 6), i), min(i, 6, r.choice([1, 1, 1, 2, 2, 3]))) if i and r.random() < .95 else []
        when = date - (r.choice([0, 0, 500000]) if skew else 0); m = r.choice(MESSAGES[:3] + ["m%d\n" % i])
        x.append(f"commit refs/x/{i}\nmark :{i + 1}\nauthor {r.choice(['Ann', 'bob', 'Cy'])} <{r.choice('abc')}@x> {when - r.randint(0, 99)} {r.choice(['+0000', '-0330', '+0200'])}\ncommitter C <c@x> {when} +0100\ndata {len(m)}\n{m}\n" + "".join(f"{'merge' if k else 'from'} :{p + 1}\n" for k, p in enumerate(ps)) + f"M 100644 inline f{i % 5}\ndata {len(str(i)) + 1}\n{i}\n\n")
    git(d, "fast-import", "--quiet", "--export-marks=.git/marks", inp="".join(x).encode()); byn = {int(l.split()[0][1:]): l.split()[1] for l in open(d + "/.git/marks")}; ids = [byn[i + 1] for i in range(n)]
    new = {}; used = set()
    def name(kind):
        for _ in range(50):
            v = kind + r.choice(["main", "Topic", "topic", "a", "B", "b", "fix/one", "fix/two", "v1.0", "v1.10", "v1.9", "v1.0-rc1", "x%d" % r.randint(0, 30), "HEAD2", "Z"])
            if v not in used and not any(u.startswith(v + "/") or v.startswith(u + "/") for u in used): used.add(v); return v
    late = ids[max(0, n - 12):] + ids[:2]
    new["refs/heads/main"] = r.choice(late); used.add("refs/heads/main")
    for _ in range(r.randint(1, 7)):
        if b := name("refs/heads/"): new[b] = r.choice(late)
    for _ in range(r.randint(0, 5)):
        if b := name("refs/remotes/" + r.choice(["o", "up"]) + "/"): new[b] = r.choice(late)
    if r.random() < .3: new["refs/stash"] = r.choice(late)
    blob = obj(d, "blob", "text\n" * r.randint(1, 9)); objs = [(i, "commit") for i in late] + [(blob, "blob"), (git(d, "rev-parse", ids[-1] + "^{tree}").decode().strip(), "tree")]
    for k in range(r.randint(0, 9)):
        if not (g := name("refs/tags/")): continue
        i, kind = r.choice(objs)
        if r.random() < .7: i = obj(d, "tag", f"object {i}\ntype {kind}\ntag {g[10:]}\n" + (f"tagger T{k} <t@x> {date + r.choice([-9, 0, 3, 30, -90000])} -0100\n" if r.random() < .9 else "") + "\n" + r.choice(MESSAGES[:3]) + r.choice(["", "", SIG])); objs.append((i, "tag"))
        new[g] = i
    new["refs/keep"] = ids[-1]
    git(d, "update-ref", "--stdin", inp=("".join(f"delete refs/x/{i}\n" for i in range(n)) + "".join(f"update {k} {v}\n" for k, v in new.items())).encode()); git(d, "reset", "-q", "--hard")
    conf = [("remote.third.url", "/x")]  # with only one, git takes it for `origin` until it meets a branch with another
    for o in ("o", "up"):
        if r.random() < .8: conf += [(f"remote.{o}.url", "/x"), (f"remote.{o}.fetch", f"+refs/heads/*:refs/remotes/{o}/*")]
        if r.random() < .15: conf.append((f"remote.{o}.push", r.choice(["refs/heads/*:refs/heads/*", "refs/heads/*:refs/heads/x/*", "refs/heads/main:refs/heads/topic", ":", "HEAD"])))
    for b in [k[11:] for k in new if k.startswith("refs/heads/")]:
        if r.random() < .7: conf.append((f"branch.{b}.remote", r.choice(["o", "up", "."])))
        if r.random() < .7: conf.append((f"branch.{b}.merge", "refs/heads/" + r.choice([b, b, "main", "topic", "none"])))
        if r.random() < .1: conf.append((f"branch.{b}.pushRemote", r.choice(["o", "up"])))
    if r.random() < .5: conf.append(("push.default", r.choice(["current", "upstream", "simple", "nothing", "matching"])))
    if r.random() < .15: conf.append(("remote.pushDefault", r.choice(["o", "up"])))
    if r.random() < .3: conf.append(("core.warnAmbiguousRefs", "false"))
    if r.random() < .2: conf.append(("core.abbrev", r.choice(["9", "no", "5"])))
    open(d + "/.git/config", "a").write("".join(f'[{k.split(".", 1)[0]}{" " + chr(34) + k.split(".", 1)[1].rsplit(".", 1)[0] + chr(34) if k.count(".") > 1 else ""}]\n\t{k.rsplit(".", 1)[1]} = {v}\n' for k, v in conf))
    if [k for k in new if k.startswith("refs/remotes/o/")] and r.random() < .6: git(d, "symbolic-ref", "refs/remotes/o/HEAD", r.choice([k for k in new if k.startswith("refs/remotes/o/")]))
    if r.random() < .3: git(d, "symbolic-ref", "refs/heads/sym", "refs/heads/main")
    if r.random() < .5: git(d, "pack-refs", "--all"); git(d, "branch", "-f", "late", ids[-1])
    if r.random() < .5: git(d, "repack", "-adq")
    if r.random() < .3: git(d, "commit-graph", "write", "--reachable")
    if extra and r.random() < .3: git(d, "checkout", "-q", "--detach", *([r.choice([ids[-1], new["refs/heads/main"]])] if r.random() < .5 else []))
    if extra and r.random() < .3: shutil.rmtree(d + ".w", ignore_errors=True); git(d, "worktree", "add", "-q", "-B", "tree", d + ".w", ids[-1])
    return list(new), ids
ALL = OBJ + WHO + WHEN + REFS + ["*" + x for x in OBJ + WHO + WHEN[:13]] + ["*refname", "*symref:short"]
def form(r):
    def atom(): return f"%({r.choice(r.choice([REFS, REFS, ALL, ['refname:short', 'HEAD', 'describe', 'describe:tags', 'ahead-behind:main', 'color:green', 'color:reset', 'subject']]))})"
    def part(n):
        k = r.random()
        if n and k < .15: return f"%(align:{r.randint(1, 30)},{r.choice(['left', 'right', 'middle'])})" + parts(n - 1) + "%(end)"
        if n and k < .3: return f"%(if{r.choice(['', '', ':equals=main', ':notequals=commit'])})" + parts(n - 1) + "%(then)" + parts(n - 1) + ("%(else)" + parts(n - 1) if r.random() < .6 else "") + "%(end)"
        return atom() if k < .8 else r.choice(["|", " ", "x'y", "%%", "%09", "[]"])
    def parts(n): return "".join(part(n) for _ in range(r.randint(1, 3)))
    return parts(2) + "|" + parts(2)
def filters(r, names, ids, words=False):
    v = []
    for _ in range(r.choice([0, 0, 1, 1, 2])): v.append(f"--{r.choice(['contains', 'no-contains', 'merged', 'no-merged', 'points-at'])}={r.choice(names + ids[-15:] + ['HEAD', 'main~1'])}")
    return v
if section("random"):
    for seed in ([SEED] if SEED is not None else range(14 if QUICK else 150)):
        r = random.Random(seed); d = init(f"r{seed}"); names, ids = history(d, r, r.choice([3, 8, 20, 40])); tag = f"seed {seed}: "
        sorts = lambda: [f"--sort={r.choice(['', '-'])}{r.choice(SORTS + ['ahead-behind:main', 'describe', 'creatordate', 'committerdate', 'worktreepath', 'push'])}" for _ in range(r.choice([0, 1, 1, 2, 3]))]
        looks = lambda: [x for x in ("--ignore-case", "--omit-empty", "--color") if r.random() < .15]
        for _ in range(12 if QUICK else 25):
            pats = r.choice([[], [], [], ["refs/heads"], ["refs/tags"], ["refs/heads", "refs/remotes/o"], ["refs/tags/v*"], ["refs/*/m*", "refs/tags/"], ["refs/heads/fix"], ["refs/remotes/*/*"], ["refs/HEADS/M*"], [r.choice(names)]])
            t(d, "for-each-ref", *sorts(), *looks(), *filters(r, names, ids), *r.choice([[], [], ["--exclude=refs/heads/m*"], ["--exclude=refs/tags", "--exclude=refs/remotes/up/"]]), *r.choice([[], [], ["--count=%d" % r.randint(0, 4)], ["--shell"], ["--perl"], ["--python"], ["--tcl"]]), "--format=" + form(r), *pats, tag=tag)
        t(d, "for-each-ref", "--stdin", inp=b"refs/tags\nrefs/heads/m*\r\n", tag=tag); t(d, "for-each-ref", "--stdin", tag=tag)
        for _ in range(8 if QUICK else 18):
            how = r.choice([[], [], ["-a"], ["-r"], ["-l", "[mt]*"], ["-l", "*", "-a"], ["-i", "-l", "M*"], ["-l", "fix/*", "main"]]); show = r.choice([["--format=" + form(r)], [], ["-v"], ["-vv"], ["-v", "--abbrev=" + r.choice(["0", "2", "12", "40"])], ["-v", "--no-abbrev"], ["--column"], ["--column=row,dense"], ["--column=plain"]])
            t(d, "branch", *how, *show, *sorts(), *looks(), *filters(r, names, ids), tag=tag, env={"COLUMNS": r.choice(["80", "30", "60"])})
        for _ in range(8 if QUICK else 18):
            how = r.choice([[], [], ["-l", "v*"], ["-l", "[a-c]*", "x*"], ["-i", "-l", "T*"], ["-l", "*o*"]]); show = r.choice([["--format=" + form(r)], [], ["-n"], ["-n4"], ["-n0"], ["--column"], ["--column=row"], ["--column=dense,column"]])
            t(d, "tag", *how, *show, *sorts(), *looks(), *filters(r, names, ids), tag=tag, env={"COLUMNS": r.choice(["80", "30", "20"])})
        for c in ("branch.sort=-committerdate", "branch.sort=objecttype", "tag.sort=-creatordate", "tag.sort=v:refname", "column.ui=always", "column.branch=row", "column.tag=dense,always", "color.ui=always", "color.branch=always"):
            w = "tag" if c.startswith(("tag", "column.tag")) else "branch"; t(d, "-c", c, w, tag=tag); t(d, "-c", c, w, "--sort=-refname", tag=tag); t(d, "-c", c, w, "--no-sort", tag=tag); t(d, "-c", c, w, "-v" if w == "branch" else "-n", tag=tag)
        t(d, "branch", "-avv", "--color", tag=tag); t(d, "branch", "--color", "--column", "-a", tag=tag); t(d, "for-each-ref", tag=tag)
        if "KEEP" not in os.environ: shutil.rmtree(d); shutil.rmtree(d + ".w", ignore_errors=True)

if section("commands"):
    d = init("commands"); names, ids = history(d, random.Random(5), 20, extra=False); git(d, "checkout", "-q", "main"); git(d, "tag", "-f", "-a", "-m", "x", "one", ids[0]); git(d, "tag", "-f", "long-name-of-a-tag", ids[1])
    for a in ("branch --contains", "branch --contains main", "branch --contains main m*", "branch -l --contains main m*", "branch --merged main --sort=-refname m*", "branch --merged", "branch --no-merged", "branch --points-at", "branch --points-at main", "branch --points-at nope", "branch --contains nope", "branch --merged nope", "branch --contains main^{tree}", "branch --merged main^{tree}", "branch -v --column", "branch --column=bogus", "branch --color=bogus", "-c column.ui=bogus branch", "-c color.branch.local=nope branch", "-c color.branch.plain=nope branch", "-c branch.sort=bogus branch", "-c branch.sort=bogus branch --sort=refname", "-c branch.sort=-refname -c branch.sort=objecttype branch",
              "-c color.branch=never -c color.ui=always branch", "-c color.branch=always branch --no-color", "branch --no-color --color=always", "branch --color --no-color", "-c color.branch=always -c color.branch.current=blue -c color.branch.local=red -c color.branch.remote=green -c color.branch.upstream=yellow -c color.branch.worktree=cyan -c color.branch.reset=reset branch -avv", "-c core.abbrev=12 branch -v", "-c core.abbrev=no branch -v", "branch --sort=bogus", "branch --format=%(foo)", "branch --format=%(refname", "branch --format=%(then)", "branch -a -r", "branch -r -a", "branch --column --column=dense", "branch --column=never", "branch --no-column --column", "branch --list --all", "branch --show-current",
              "tag --contains", "tag --contains main", "tag --contains main l*", "tag --merged", "tag --no-merged main~3", "tag --points-at", "tag --points-at one", "tag --points-at nope", "tag --contains nope", "tag --merged nope", "tag -n --column", "tag -nx", "tag -n 3", "tag -n2 -l l*", "tag -n -d one", "tag -l -d one", "tag --format=%(refname", "tag --sort=bogus", "-c tag.sort=bogus tag", "-c tag.sort=bogus tag --sort=refname", "-c column.tag=bogus tag -n", "-c tag.sort=-refname tag --sort=taggerdate", "-c tag.sort=-refname tag --no-sort", "tag -v --format=%(refname) one", "tag -v --format=%(foo) one", "tag -v nope", "tag --column=row", "-c column.ui=always tag", "-c column.ui=always tag -n", "-c column.tag=always tag", "tag -l -- l*",
              "for-each-ref --merged", "for-each-ref refs/heads --contains", "for-each-ref --contains main refs/heads", "for-each-ref --points-at main", "for-each-ref --no-merged main", "for-each-ref --merged main^{tree}", "for-each-ref --stdin x", "for-each-ref --ignore-case refs/heads/M* REFS/tags"): t(d, *a.split())
    if git(d, "branch", "--list", "main"):  # HEAD without a branch, in all its forms
        def heads(d): t(d, "branch"); t(d, "branch", "-v"); t(d, "branch", "--color", "--column"); t(d, "branch", "--sort=-refname", "-a"); t(d, "branch", "-r"); t(d, "branch", "-l", "m*"); t(d, "branch", "--contains", "main~1"); t(d, "branch", "--points-at=HEAD"); [t(d, "branch", "--format=" + f) for f in ("%(refname)|%(refname:short)|%(objectname:short)|%(HEAD)|%(refname:strip=2)|%(symref)|%(upstream)|%(worktreepath)|%(refname:rstrip=1)", "%(*refname)", "%(push)%(upstream:track)%(subject)")]; t(d, "for-each-ref", "--format=%(refname) %(HEAD) %(worktreepath)", "refs/heads")
        heads(d)
        for x in ("main", "one", ids[-3], "main~1"): git(d, "checkout", "-q", "--detach", x); heads(d)
        git(d, "commit", "-q", "--allow-empty", "-m", "on"); heads(d); git(d, "tag", "here"); heads(d); shutil.move(d + "/.git/logs", d + "/.git/l"); heads(d); shutil.rmtree(d + "/.git/logs", ignore_errors=True); shutil.move(d + "/.git/l", d + "/.git/logs"); git(d, "checkout", "-q", "main")
        git(d, "worktree", "add", "-q", "--detach", d + ".w"); heads(d); heads(d + ".w"); git(d + ".w", "checkout", "-q", "-b", "elsewhere"); heads(d); heads(d + ".w"); git(d, "worktree", "remove", d + ".w")
        git(d, "checkout", "-q", "-b", "r2"); open(d + "/f0", "w").write("one\n"); git(d, "add", "f0"); git(d, "commit", "-qm", "1"); git(d, "checkout", "-q", "main"); open(d + "/f0", "w").write("two\n"); git(d, "add", "f0"); git(d, "commit", "-qm", "2"); git(d, "checkout", "-q", "r2")
        for a in (["rebase", "heads/main"], ["rebase", "--apply", "heads/main"], ["rebase", "-i", "heads/main"]): git(d, *a, ok=False, env={"GIT_SEQUENCE_EDITOR": "true"}); heads(d); git(d, "rebase", "--abort")
        git(d, "checkout", "-q", "--detach"); git(d, "rebase", "heads/main", ok=False); heads(d); git(d, "rebase", "--abort"); git(d, "checkout", "-q", "r2"); git(d, "bisect", "start"); heads(d); git(d, "checkout", "-q", "--detach"); heads(d); git(d, "bisect", "reset"); git(d, "checkout", "-q", "--detach"); git(d, "bisect", "start"); heads(d); git(d, "bisect", "reset"); git(d, "checkout", "-q", "main")
        git(d, "checkout", "-q", "--orphan", "new"); heads(d); [t(d, *a.split()) for a in ("branch --contains", "branch --merged", "for-each-ref --contains", "for-each-ref --merged", "tag --points-at")]
    e = init("none"); [t(e, *a.split()) for a in ("branch", "branch -a -v", "tag", "for-each-ref", "tag -n", "branch --merged", "branch --sort=bogus", "branch --format=%(foo)", "tag --column", "branch --column")]
    e = f"{T}/bare.git"; git(T, "clone", "-q", "--bare", d, e); [t(e, *a.split()) for a in ("branch", "branch -avv", "tag -n", "for-each-ref --format=%(refname)%(HEAD)%(worktreepath)")]
    e = init("only"); git(e, "commit", "-q", "--allow-empty", "-m", "x"); git(e, "config", "remote.solo.fetch", "refs/heads/*:refs/remotes/solo/*"); t(e, "-c", "push.default=current", "for-each-ref", "--format=%(push)|%(push:remotename)")
    for c in ("remote.solo.mirror=true", "remote.solo.push=main:foo", "remote.solo.push=refs/heads/ma*:refs/heads/x*", "remote.solo.push=refs/heads/main", "push.default=bogus", "remote.pushDefault=other", "branch.main.pushRemote=solo", "push.default=nothing"): t(e, "-c", c, "for-each-ref", "--format=%(push)|%(push:remotename)|%(push:remoteref)|%(push:track)|%(push:trackshort)")

if section("signed"):
    key(); d = init("signed"); git(d, "commit", "-q", "--allow-empty", "-m", "plain"); git(d, "commit", "-q", "-S", "--allow-empty", "-m", "signed"); git(d, "branch", "old", "HEAD~1"); git(d, "tag", "-s", "-m", "s\n\nbody\n\nk: v", "s1"); git(d, "tag", "-a", "-m", "a", "a1"); git(d, "tag", "light"); git(d, "tag", "-s", "-m", "of a tag", "s2", "s1")
    raw = git(d, "cat-file", "commit", "HEAD"); git(d, "update-ref", "refs/heads/bad", obj(d, "commit", raw.replace(b"\nsigned\n", b"\nforged\n"))); raw = git(d, "cat-file", "tag", "s1"); git(d, "update-ref", "refs/tags/bad", obj(d, "tag", raw.replace(b"\nbody\n", b"\nBody\n")))
    each(d, *[f"%(refname)[%({s}signature{x})]" for x in ("", ":grade", ":signer", ":key", ":fingerprint", ":primarykeyfingerprint", ":trustlevel") for s in ("", "*")]); t(d, "for-each-ref", "--sort=signature:grade", "--format=%(refname)"); each(d, "%(contents:signature)", "%(contents:body)", "%(trailers)")
    for a in (["s1"], ["a1"], ["s1", "a1", "s2"], ["nope", "s1"], ["bad"], ["light"]):
        for f in ("%(refname)|%(refname:short)|%(refname:strip=1)|%(tag)|%(objecttype)|%(contents)", "%(color:red)%(HEAD)%(upstream)%(*objecttype)", "", "%(foo)", "%(refname", "%(then)", "%(if)%(tag)%(then)y%(end)"): t(d, "tag", "-v", "--format=" + f, *a); t(d, "verify-tag", "--format=" + f, *a); t(d, "verify-tag", "-v", "--raw", "--format=" + f, *a)
    t(d, "verify-tag", "--format=%(refname)|%(tag)", git(d, "rev-parse", "s1").decode().strip()); t(d, "verify-tag", "--format=%(refname)", "refs/tags/s1")

if section("describe"):
    d = init("describe"); names, ids = history(d, random.Random(9), 30, extra=False); git(d, "tag", "-f", "-a", "-m", "x", "ann", ids[9]); git(d, "tag", "-f", "li", ids[12])
    each(d, *["%(refname)[%(" + s + "describe" + x + ")]" for x in ("", ":tags", ":abbrev=4", ":abbrev=0", ":match=a*", ":exclude=a*,tags", ":tags=no", ":tags,abbrev=9,match=li*,match=an*", ":match=v*,exclude=*rc*", ":match=none") for s in ("", "*")]); t(d, "for-each-ref", "--sort=-describe:tags", "--format=%(refname)")
    each(d, "%(ahead-behind:main)|%(ahead-behind:ann)", "%(*ahead-behind:main~2)", "%(ahead-behind:nope)")
print(f"{done - failed} passed, {failed} failed, {refused} refused by bgit" + (" (quick)" if QUICK else "")); sys.exit(failed > 0)
