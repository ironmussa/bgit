"""git push and bgit push on two copies of the same pair of repositories. NET_BIN names another program, such as bgit itself. Usage: push_test.py [--quick] [--no-build] [WORD in names]"""
import os, random, re, shutil, subprocess, sys, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); N = os.environ.get("NET_BIN", H + "/bin/net"); T = H + "/work/net/p"; QUICK = "--quick" in sys.argv; ONLY = [a for a in sys.argv[1:] if a[0] != "-"]
for k in [k for k in os.environ if k.startswith("GIT_")]: del os.environ[k]
ENV = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CEILING_DIRECTORIES": T, "LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0", "no_proxy": "*", "HOME": T, "XDG_CONFIG_HOME": T + "/xdg",
       **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@example.com"), ("DATE", "1700000000 +0000"))}}
passed = failed = 0
def check(ok, *m):
    global passed, failed
    if ok: passed += 1
    else: failed += 1; print("FAIL", *[str(x)[:900] for x in m], sep="\n   ", flush=True)
    return ok
def run(*c, cwd=T, inp=None, env={}, ok=False):
    p = subprocess.run(c, cwd=cwd, input=inp, capture_output=True, env={k: v for k, v in {**ENV, **env}.items() if c[0] != N or k != "GIT_CEILING_DIRECTORIES"}, timeout=120)
    if ok and p.returncode: sys.exit(f"setup {c}: {p.stderr}")
    return p
def git(d, *a, **k): return run("git", "-C", d, *a, ok=True, **k).stdout.decode().strip()
def commit(d, name, text="x"):
    open(f"{d}/{name}", "a").write(text + "\n"); git(d, "add", "-A"); git(d, "commit", "-qm", f"{name} {text}")
def template():
    d = T + "/template"; os.makedirs(d); run("git", "init", "-q", "--bare", "-b", "main", d + "/srv.git", ok=True); c = d + "/cli"; run("git", "init", "-q", "-b", "main", c, ok=True)
    for i in range(6): commit(c, f"f{i % 3}", "line %d " % i * 50)
    git(c, "tag", "-am", "one", "v1"); git(c, "tag", "light"); git(c, "tag", "blob", "HEAD:f0")
    git(c, "branch", "topic", "HEAD~1"); git(c, "branch", "old", "HEAD~3"); git(c, "update-ref", "refs/notes/n", "HEAD~2")
    git(c, "remote", "add", "origin", "../srv.git"); git(c, "push", "-q", "origin", "main", "topic", "old", "v1"); git(c, "branch", "-q", "-u", "origin/main", "main")
    # Ahead, behind and apart.
    commit(c, "f1", "new"); git(c, "checkout", "-q", "topic"); commit(c, "t", "new"); git(c, "checkout", "-qb", "fresh"); commit(c, "u"); git(c, "tag", "-am", "two", "v2")
    git(c, "checkout", "-q", "old"); git(c, "reset", "-q", "--hard", "HEAD~1"); commit(c, "old", "apart"); git(c, "checkout", "-q", "main")
    o = d + "/other"; run("git", "clone", "-q", d + "/srv.git", o, ok=True); git(o, "checkout", "-qb", "theirs"); commit(o, "theirs"); git(o, "push", "-q", "origin", "theirs"); git(o, "checkout", "-q", "topic"); commit(o, "ahead"); git(o, "push", "-q", "origin", "topic", "topic:unknown")
    shutil.rmtree(o)
def files(d, keep):
    out = {}
    for r, _, fs in os.walk(d):
        for n in fs:
            k = os.path.relpath(os.path.join(r, n), d)
            if keep(k): out[k] = open(os.path.join(r, n), "rb").read()
    return out
def state(d):
    s = git(d + "/srv.git", "for-each-ref"), git(d + "/cli", "for-each-ref"), files(d + "/cli/.git", lambda k: k == "config" or k.startswith("logs/"))
    return s, run("git", "-C", d + "/srv.git", "fsck", "--strict", "--connectivity-only").returncode, [k for k in files(d + "/cli/.git", lambda k: "tmp" in k or k.endswith(".lock"))]
def clean(b, who): return re.sub(rb"/work/net/p/(git|bgit)/", b"/X/", b).decode("utf-8", "replace")
def short(x, y):
    if not isinstance(x, tuple): return x
    lines = lambda v: [l for r in v[0][:2] for l in r.split("\n")] + [f"{k}: {t}" for k, t in v[0][2].items()] + [str(v[1:])]
    return [l for l in lines(x) if l not in lines(y)]
def push(name, *args, before="", srv="", env={}, text=True, url=None):
    if ONLY and not any(o in name for o in ONLY): return
    res = []
    for who in ("git", "bgit"):
        d = f"{T}/{who}"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(T + "/template", d, symlinks=True)
        if before: run("sh", "-ec", before, cwd=d + "/cli", ok=True)
        if srv: run("sh", "-ec", srv, cwd=d + "/srv.git", ok=True)
        a = [x.replace("{T}", d) for x in args]
        p = run(*(["git", "push"] if who == "git" else [N, "push"]), *a, cwd=d + "/cli", env=env)
        err = clean(p.stderr, who)
        if "--atomic" in a: err = err.replace("fatal: the remote end hung up unexpectedly\n", "")  # the server says that when git leaves
        if who == "bgit" and p.returncode == 128: err = "\n".join("fatal" + l[5:] if l.startswith("error: ") else l for l in err.split("\n"))
        if not text or p.returncode == 128: err = ""
        res.append((p.returncode, clean(p.stdout, who), re.sub(r"hint:[^\n]*\n|\x1b\[K", "", err) if not text else err, state(d), p.stderr))
    g, b = res
    if g[0] == 129: b = (129 if b[0] == 128 else b[0], *b[1:2], g[2], *b[3:])  # git shows its usage
    if "No refs in common" in g[2]: g = (*g[:2], g[2].replace("fatal: the remote end hung up unexpectedly\n", ""), *g[3:])
    check(g[:4] == b[:4], name + " " + " ".join(args), *[f"{w}\n     git  {short(x, y)!r}\n     bgit {short(y, x)!r}" for w, x, y in zip(("exit", "stdout", "stderr", "state"), g, b) if x != y], b[4])
    return b
def main():
    shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
    if "--no-build" not in sys.argv and subprocess.run(["blood", "build", "bgit.net.main", "-o", N], cwd=H, stdout=subprocess.DEVNULL).returncode: sys.exit("build failed")
    template(); O = "origin"
    push("simple"); push("same", before="git push -q"); push("named", O, "main"); push("new branch", O, "fresh"); push("to another name", O, "fresh:refs/heads/x/y"); push("guess a name", O, "fresh:zz"); push("full names", O, "refs/heads/fresh:refs/foo/bar")
    push("HEAD", O, "HEAD"); push("HEAD to", O, "HEAD:new"); push("HEAD detached", O, "HEAD", before="git checkout -q --detach"); push("HEAD detached to", O, "HEAD:refs/heads/new", before="git checkout -q --detach"); push("HEAD detached guess", O, "HEAD:new", before="git checkout -q --detach"); push("detached", before="git checkout -q --detach")
    push("expression", O, "main~2:refs/heads/e"); push("expression without target", O, "main~2"); push("expression to a short name", O, "main~2:e"); push("id", O, "main^{commit}:refs/heads/e"); push("tree to a branch", O, "main^{tree}:refs/heads/e"); push("blob", O, "main:f0:refs/tags/blobby"); push("blob tag", O, "blob")
    push("behind", O, "topic"); push("behind and good", O, "topic", "main", "fresh"); push("diverged", O, "old"); push("force one", O, "+old", "main"); push("force option", "-f", O, "old"); push("force unknown", "--force", O, "topic"); push("two bad", O, "topic", "old"); push("rejected current", O, "topic", before="git checkout -q topic"); push("current behind", O, "old", before="git checkout -q old")
    push("fetched but behind", O, "topic", before="git fetch -q"); push("fetched, current", O, "topic", before="git fetch -q; git checkout -q topic")
    push("delete", O, ":old"); push("delete option", "--delete", O, "old", "topic"); push("delete -d", "-d", O, "old"); push("delete missing", O, ":nope"); push("delete missing in full", O, ":refs/heads/nope"); push("delete a tag", "-d", O, "v1"); push("delete with colon", "-d", O, "a:b"); push("delete nothing", "-d", O); push("delete and push", O, ":old", "fresh")
    push("matching", O, ":"); push("force matching", O, "+:"); push("matching among", O, ":", "fresh"); push("all", "--all", O); push("all forced", "--all", "-f"); push("all and refs", "--all", O, "main"); push("branches", "--branches", O)
    push("glob", O, "refs/heads/*"); push("glob elsewhere", O, "refs/heads/*:refs/copies/*"); push("glob forced", O, "+refs/heads/*:refs/heads/*"); push("negative", O, "refs/heads/*:refs/x/*", "^refs/heads/old"); push("only negative", O, "^refs/heads/old"); push("bad pattern", O, "refs/heads/*:refs/x")
    push("tags", "--tags"); push("tags to", "--tags", O); push("tags and more", "--tags", O, "fresh"); push("tag", O, "tag", "light"); push("tag moved", O, "v1", before="git tag -f -am again v1 HEAD~1"); push("tag moved forced", "-f", O, "v1", before="git tag -f -am again v1 HEAD~1"); push("follow tags", "--follow-tags", O, "fresh"); push("follow tags setting", O, "fresh", before="git config push.followTags true"); push("no follow tags", "--no-follow-tags", O, "fresh", before="git config push.followTags true"); push("follow tags none", "--follow-tags", O, "main")
    push("mirror", "--mirror", O); push("mirror dry", "--mirror", "-n", O); push("mirror setting", before="git config remote.origin.mirror true"); push("mirror and refs", "--mirror", O, "main"); push("prune", "--prune", O, "refs/heads/*"); push("prune mapped", "--prune", O, "refs/heads/*:refs/heads/*", "-f"); push("prune names", "--prune", O, "main")
    for o in ([], ["--porcelain"], ["-n"], ["-v"], ["-q"], ["-n", "--porcelain", "-v"], ["-u"], ["-nu"], ["-fu"], ["-uq"]):
        push("options", *o, O, "main", "topic", "fresh", "v1", ":old"); push("options good", *o, O, "fresh", "main"); push("options same", *o, O, "v1")
    push("atomic", "--atomic", O, "main", "topic", "fresh"); push("atomic good", "--atomic", O, "main", "fresh"); push("atomic porcelain", "--atomic", "--porcelain", O, "main", "topic"); push("atomic off there", "--atomic", O, "main", srv="git config receive.advertiseAtomic false"); push("atomic refused there", "--atomic", O, "main", "fresh", srv="printf '#!/bin/sh\\ntest $1 != refs/heads/fresh' > hooks/update; chmod +x hooks/update")
    for v in ("simple", "current", "upstream", "tracking", "matching", "nothing"):
        s = f"git config push.default {v}; "
        push("default " + v, before=s); push(f"default {v} on fresh", before=s + "git checkout -q fresh"); push(f"default {v} other upstream", before=s + "git checkout -q -b mine -t origin/topic"); push(f"default {v} elsewhere", "../other.git", before=s + "git init -q --bare ../other.git"); push(f"default {v} push -u", "-u", before=s + "git checkout -q fresh"); push(f"default {v} word", O, "mine", before=s + "git branch -q mine -t origin/old")
        push(f"default {v} auto", before=s + "git config push.autoSetupRemote true; git checkout -q fresh"); push(f"default {v} two upstreams", before=s + "git config --add branch.main.merge refs/heads/x"); push(f"default {v} detached", before=s + "git checkout -q --detach")
    push("push specs", before="git config remote.origin.push refs/heads/main:refs/heads/in/main; git config --add remote.origin.push '+refs/heads/o*:refs/heads/in/o*'"); push("push spec for a word", O, "old", "main", before="git config remote.origin.push '+refs/heads/*:refs/heads/in/*'")
    push("pushurl", before="git init -q --bare ../a.git; git init -q --bare ../b.git; git config remote.origin.pushurl ../a.git; git config --add remote.origin.pushurl ../b.git"); push("pushInsteadOf", before="git config url.../srv.pushInsteadOf nowhere:; git config remote.origin.url nowhere:.git"); push("insteadOf", "x:.git", "main", before="git config url.../srv.insteadOf x:"); push("pushRemote", before="git remote add two ../two.git; git init -q --bare ../two.git; git config branch.main.pushRemote two"); push("pushDefault", before="git remote add two ../two.git; git init -q --bare ../two.git; git config remote.pushDefault two")
    push("no remote", before="git remote remove origin"); push("missing remote", "nope"); push("missing path", "../nope.git", "main"); push("by url", "../srv.git", "fresh"); push("by file url", "file://{T}/srv.git", "main", "topic"); push("empty server", "../e.git", "main", before="git init -q --bare ../e.git"); push("empty server, matching", "../e.git", ":", before="git init -q --bare ../e.git"); push("empty server, mirror", "--mirror", "../e.git", before="git init -q --bare ../e.git")
    L = "--force-with-lease"
    push("lease", L, O, "old"); push("lease stale", L, O, "topic"); push("lease one", L + "=old", O, "old", "topic"); push("lease value", L + "=topic:origin/topic", O, "topic"); push("lease right", L + "=old:origin/old", O, "old", "topic"); push("lease absent", L + "=fresh:", O, "fresh"); push("lease absent but there", L + "=old:", O, "old"); push("lease new", L, O, "fresh"); push("lease no", L, "--no-force-with-lease", O, "old"); push("lease delete", L, O, ":topic"); push("lease delete good", L, O, ":old"); push("lease and force", L, "-f", O, "topic"); push("lease bad value", L + "=old:nope", O, "old"); push("lease same", L, O, "v1")
    hook = lambda n, t: f"printf '#!/bin/sh\\n{t}' > hooks/{n}; chmod +x hooks/{n}; "
    push("hook refuses", O, "main", "fresh", srv=hook("pre-receive", "echo no way; echo; echo two >&2; exit 1")); push("hook refuses one", O, "main", "fresh", "topic", srv=hook("update", "echo about $1; test $1 != refs/heads/fresh")); push("hook talks", O, "main", srv=hook("post-receive", "cat; printf unfinished")); push("hook options", "-o", "a=b", "--push-option=c d", O, "main", srv="git config receive.advertisePushOptions true; " + hook("pre-receive", "echo $GIT_PUSH_OPTION_COUNT $GIT_PUSH_OPTION_0 $GIT_PUSH_OPTION_1"))
    push("options setting", O, "main", before="git config push.pushOption x", srv="git config receive.advertisePushOptions true; " + hook("pre-receive", "echo $GIT_PUSH_OPTION_0")); push("options not there", "-o", "x", O, "main", srv="git config receive.advertisePushOptions false"); push("options bad", "-o", "a\nb", O, "main", srv="git config receive.advertisePushOptions true")
    push("deny delete", O, ":old", srv="git config receive.denyDeletes true"); push("deny non-ff", "-f", O, "old", srv="git config receive.denyNonFastForwards true"); push("deny current", "../w", "main:cur", before="git init -q -b cur ../w; git -C ../w commit -q --allow-empty -m x"); push("deny current delete", "../w", ":cur", before="git init -q -b cur ../w; git -C ../w commit -q --allow-empty -m x"); push("no ofs", O, "main", srv="git config repack.useDeltaBaseOffset false"); push("fsck there", O, "main", srv="git config receive.fsckObjects true"); push("unpack fails", O, "main", srv="git config receive.maxInputSize 10", text=False)
    push("name conflict there", O, "main:refs/heads/main/x"); push("name conflicts", O, "main:refs/heads/q", "main:refs/heads/q/x"); push("same target twice", O, "main:q", "fresh:q"); push("source twice", O, "main:q", "main:r"); push("ambiguous source", O, "both", before="git tag both main~1; git branch both"); push("ambiguous target", O, "main:both", srv="git update-ref refs/heads/both refs/heads/main; git update-ref refs/tags/both refs/heads/main"); push("nothing there", O, "nope"); push("two not there", O, "nope", "nada", "main"); push("empty word", O, ""); push("bad words", O, "a..b"); push("bad target", O, "main:a..b"); push("remote names", O, "origin/topic:refs/heads/k", before="git fetch -q"); push("weak names", O, "n", before="git update-ref refs/foo/n main"); push("odd names", O, "refs/heads/*", before="git branch 'a$b'; git branch \"caf\u00e9\"; git branch 'x;y'")
    push("proc-receive", O, "main:refs/for/main", srv="git config receive.procReceiveRefs refs/for; " + "cat > hooks/proc-receive <<'X'\n#!/usr/bin/env python3\nimport sys\ni=sys.stdin.buffer;o=sys.stdout.buffer\ndef rd():\n    n=int(i.read(4),16)\n    return i.read(n-4) if n>4 else None\ndef wr(s): o.write(b'%04x'%(len(s)+4)+s);o.flush()\nwhile rd(): pass\nwr(b'version=1\\0push-options atomic');o.write(b'0000');o.flush()\nc=[]\nwhile True:\n    x=rd()\n    if not x: break\n    c.append(x.split())\nfor a,b,r in c:\n    wr(b'ok '+r); wr(b'option refname refs/pull/7/head'); wr(b'option new-oid '+b)\no.write(b'0000');o.flush()\nX\nchmod +x hooks/proc-receive")
    push("gone objects", O, "main", srv="git gc -q --prune=now"); push("shared objects", O, "fresh", srv="git init -q --bare ../alt.git; git push -q ../alt.git refs/heads/theirs; echo ../../alt.git/objects > objects/info/alternates"); push("packed here", O, "main", "fresh", "v2", before="git repack -adq"); push("bad option", "--what"); push("signed", "--porcelain", "--dry-run", O, "main", "topic")
    push("no thin", "--no-thin", O, "main"); push("receive-pack", "--receive-pack=git-receive-pack", O, "main"); push("receive-pack missing", "--receive-pack=git-nothing", O, "main"); push("receive-pack setting", O, "main", before="git config remote.origin.receivepack 'git-receive-pack'")
    ssh = T + "/ssh"; open(ssh, "w").write("#!/bin/sh\n[ \"$1\" = -G ] && exit 0\nwhile [ $# -gt 1 ]; do shift; done\nexec sh -c \"$1\"\n"); os.chmod(ssh, 0o755)
    push("ssh", "me@host:{T}/srv.git", "main", "topic", env={"GIT_SSH_COMMAND": ssh}); push("ssh url", "ssh://me@host:22{T}/srv.git", "fresh", ":old", env={"GIT_SSH_COMMAND": ssh})
    # Many objects through the pipe, and many refs.
    b = T + "/bulk"; run("git", "init", "-q", "-b", "main", b, ok=True)
    for i in range(8): open(f"{b}/r{i}", "wb").write(random.Random(i).randbytes(900000))
    commit(b, "x"); s = T + "/bulk.git"; run("git", "init", "-q", "--bare", s, ok=True); h = git(b, "rev-parse", "HEAD")
    run("git", "-C", b, "update-ref", "--stdin", inp="".join(f"create refs/heads/n{i % 40}/b{i} {h}\n" for i in range(3000)).encode(), ok=True)
    p = run(N, "push", s, "refs/heads/*", cwd=b); check(p.returncode == 0 and git(s, "for-each-ref") == git(b, "for-each-ref") and run("git", "-C", s, "fsck").returncode == 0, "bulk", p.stderr[-300:])
    # Hooks and settings that are refused rather than ignored.
    for before, word in (("printf '#!/bin/sh\\n' > .git/hooks/pre-push; chmod +x .git/hooks/pre-push", b"pre-push"), ("git config push.recurseSubmodules check", b"recurse"), ("git config push.gpgSign true", b"signed")):
        d = T + "/bgit"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(T + "/template", d); run("sh", "-ec", before, cwd=d + "/cli", ok=True); p = run(N, "push", cwd=d + "/cli"); check(p.returncode == 128 and b"unsupported:" in p.stderr and word in p.stderr, "refused", p.stderr)
    # Servers that break off or lie.
    rnd = random.Random(8); fake = T + "/fake"; d = T + "/bgit"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(T + "/template", d); before = state(d)[0][1]
    for i in range(0 if "NET_BIN" in os.environ else 20 if QUICK else 120):
        k = rnd.choice(["cut", "flip"]); n = rnd.randrange(0, 900)
        open(fake, "w").write(f"#!/usr/bin/env python3\nimport subprocess,sys,os,threading\np=subprocess.Popen(['git','receive-pack',sys.argv[1]],stdin=subprocess.PIPE,stdout=subprocess.PIPE)\ndef f():\n    while True:\n        x=os.read(0,65536)\n        if not x: break\n        try: p.stdin.write(x);p.stdin.flush()\n        except OSError: break\n    try: p.stdin.close()\n    except OSError: pass\nt=threading.Thread(target=f,daemon=True);t.start()\nseen=0\nwhile True:\n    x=bytearray(os.read(p.stdout.fileno(),65536))\n    if not x: break\n    if seen<={n}<seen+len(x):\n        if '{k}'=='cut': os.write(1,bytes(x[:{n}-seen]));os._exit(0)\n        x[{n}-seen]^={1 << rnd.randrange(8)}\n    seen+=len(x);os.write(1,bytes(x))\n"); os.chmod(fake, 0o755)
        t0 = time.time(); p = run(N, "--idle-ms", "1500", "push", "--receive-pack=" + fake, d + "/srv.git", "main", "fresh", cwd=d + "/cli"); check(p.returncode in (0, 1, 128) and time.time() - t0 < 30 and (p.returncode == 0 or p.stderr), "broken server", k, n, p.returncode, p.stderr)
    check(git(d + "/cli", "for-each-ref", "refs/heads") == "\n".join(l for l in before.split("\n") if "refs/heads/" in l), "local branches stay")
    print("passed", passed, "failed", failed); sys.exit(failed > 0)
main()
