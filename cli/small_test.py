"""Small commands for scripts: var, stripspace, column, interpret-trailers, name-rev, patch-id, hook, checkout-index, merge-index, diff-tree of commits and others, each with git
and with bgit. Run: python3 -I cli/small_test.py [--quick] [--no-build] [--only SECTION]. Uses the twins of worktree/test.py."""
import os, random, re, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(H + "/worktree/test.py").read(); exec(compile(src[:src.index("# ---- sections")].replace("/work/worktree/t\"", "/work/small/t\""), "twins", "exec"))
S = dict(state=False)
def history():
    t = standard(); t.both("merge", "-q", "-m", "merged", "side", ok=False); t.write("d/x", "both\n"); t.do(lambda d: shutil.rmtree(d + "/e") if os.path.isdir(d + "/e") else None); t.write("e", "file now\n"); t.both("add", "-A"); t.both("commit", "-q", "-m", "merged\n\nwith text"); t.both("mv", "a", "moved"); t.write("moved", "1\n2\n3\n4\n5\n"); t.both("commit", "-q", "-am", "moved"); return t
if section("stripspace"):
    t = Twin()
    for d in (b"  a  \n\n\nb   \n#c\n\n", b"", b"\n\n", b"x", b"# c\n#d\na", b"\ta\n\n\n\n b\n", b"a\r\nb \r\n"):
        for a in ([], ["-s"], ["-c"], ["-s", "-c"], ["--strip-comments"]): t("stripspace", *a, inp=d, **S)
    t.both("config", "core.commentChar", ";"); [t("stripspace", a, inp=b"; x\n# y\n", **S) for a in ("-s", "-c")]
if section("var"):
    t = Twin(); ENV["TERM"] = "dumb"  # without an editor of its own git takes the one it was built with
    for k in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT", "GIT_EDITOR", "GIT_SEQUENCE_EDITOR", "GIT_PAGER", "GIT_DEFAULT_BRANCH", "GIT_SHELL_PATH", "GIT_ATTR_SYSTEM", "GIT_ATTR_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_GLOBAL", "GIT_X", ""): t("var", k, **S)
    t("var", **S); t("var", "-l", **S); t("var", "-l", "GIT_PAGER", **S)
    for k, v in (("core.editor", "ed -x"), ("sequence.editor", "sed"), ("core.pager", "less -R"), ("init.defaultBranch", "trunk"), ("core.attributesFile", "~/at")): t.both("config", k, v)
    t("var", "-l", **S)
    for e in ({"VISUAL": "vis", "EDITOR": "edi", "TERM": "xterm"}, {"EDITOR": "edi", "TERM": "dumb"}, {"GIT_EDITOR": "ge", "PAGER": "pg"}, {"GIT_PAGER": "gp"}, {"GIT_ATTR_NOSYSTEM": "1"}):
        old = dict(ENV); ENV.update(e); t.do(lambda d: sh("git", ["config", "--unset", "core.editor"], d)); [t("var", k, **S) for k in ("GIT_EDITOR", "GIT_SEQUENCE_EDITOR", "GIT_PAGER", "GIT_ATTR_SYSTEM")]; ENV.clear(); ENV.update(old)
if section("column"):
    t = Twin(); A = b"a\nbb\nccc\ndddd\neeeee\nf\n"
    for d in (A, b"", b"one\n", b"aaaaaaaaaa\nb\nc\nd\n", b"\n\nx\n", "ä\nöö\nzz\n".encode(), b"".join(b"%d\n" % (3 ** i) for i in range(40))):
        for m in ("column", "row", "plain", "column,dense", "row,dense", "never", "always", "auto", "row nodense"):
            for w in ("10", "30", "80"): t("column", "--mode=" + m, "--width=" + w, inp=d, **S)
        t("column", "--mode=column", "--width=20", "--padding=3", "--indent=> ", inp=d, **S); t("column", "--mode=column", "--nl=|\n", inp=d, **S); t("column", inp=d, **S)
    t("column", "--mode=bogus", inp=A, **S); t.both("config", "column.ui", "row"); t.both("config", "column.branch", "always,column"); t("column", "--command=branch", "--width=20", inp=A, **S); t("column", "--command=tag", "--width=20", inp=A, **S); t("column", inp=A, **S)
if section("trailers"):
    t = Twin(); M = "subject line\n\nbody text\n\nSigned-off-by: A <a@x>\nAcked-by : B\n  cont\n"
    MS = [M, "only subject\n", "", "s\n\nfoo: 1\nnot a trailer line\nbar\nbaz: 2\nqux\n", "x\n---\npatch\n", M + "---\n a | 2\n", "s\n\nb\n\nSigned-off-by: X\nsome text\nSigned-off-by: Y\n\n# comment\n", "s\n\nReviewed-by: R\nReviewed-by: R2\nAcked-by: Q\n", "s\n\nempty:\nk: v\n", "no newline", "s\n\nBug #42\nk: v\n"]
    for m in MS:
        for a in ([], ["--trailer", "Reviewed-by: C", "--trailer", "ack=D"], ["--parse"], ["--only-trailers", "--trailer", "x:y"], ["--only-input", "--unfold", "--only-trailers"], ["--trailer", "Signed-off-by: A <a@x>"], ["--if-exists", "replace", "--trailer", "Signed-off-by: Z"], ["--where", "start", "--trailer", "n: Z"], ["--trim-empty", "--trailer", "n:"], ["--trailer", "n:"], ["--no-divider", "--trailer", "a:b"],
                  ["--where=before", "--trailer", "Reviewed-by: new"], ["--where=after", "--trailer", "Reviewed-by: new"], ["--if-exists=addIfDifferent", "--trailer", "reviewed-by: R"], ["--if-exists=add", "--trailer", "reviewed-by: R"], ["--if-exists=doNothing", "--trailer", "Reviewed-by: R9"], ["--if-missing=doNothing", "--trailer", "Zed: 1"], ["--where=start", "--if-exists=replace", "--trailer", "Reviewed-by: R9", "--no-where", "--no-if-exists", "--trailer", "Q: 1"], ["--unfold"], ["--trailer", "bad"], ["--trailer", ""], ["--trailer", "=x"], ["--trailer", "a b: c"], ["--trailer", "a", "--trailer", "a"]):
            t("interpret-trailers", *a, inp=m.encode(), **S)
    CONF = [("trailer.ack.key", "Acked-by"), ("trailer.ack.ifExists", "addIfDifferent"), ("trailer.fix.key", "Fix #"), ("trailer.separators", ":#"), ("trailer.sign.key", "Signed-off-by: "), ("trailer.sign.where", "start"), ("trailer.rev.key", "Reviewed-by"), ("trailer.rev.where", "after"), ("trailer.rev.ifmissing", "doNothing")]
    for k, v in CONF: t.both("config", k, v)
    for m in MS:
        for x in ("ack: B", "ack=B2", "ac: q", "fix: 42", "fix=7", "sign: me", "rev: me", "Reviewed-by: me", "other: x", "Bug=9"): t("interpret-trailers", "--trailer", x, inp=m.encode(), **S)
        t("interpret-trailers", "--parse", inp=m.encode(), **S)
    t.both("config", "trailer.where", "start"); t.both("config", "trailer.ifexists", "replace"); [t("interpret-trailers", "--trailer", x, inp=M.encode(), **S) for x in ("Acked-by: 1", "new: 2", "ack: 3")]
    t = Twin(); t.both("config", "trailer.see.key", "See-also: "); t.both("config", "trailer.see.cmd", "echo \"made of <$1>\"")
    for m in MS[:3]:
        for a in ([], ["--trailer", "see=a b"], ["--trailer", "see: x", "--trailer", "see: y"], ["--trailer", "o: 1"], ["--only-input"], ["--if-exists=replace", "--trailer", "see=z"]): t("interpret-trailers", *a, inp=m.encode(), **S)
    t.both("config", "--unset", "trailer.see.cmd"); t.both("config", "trailer.see.command", "echo got $ARG and $ARG")
    for a in ([], ["--trailer", "see=v"]): t("interpret-trailers", *a, inp=M.encode(), **S)
    t = Twin(); t.write("msg", M); t.write("msg2", "x\n"); t("interpret-trailers", "--in-place", "--trailer", "a: b", "msg", "msg2"); t("interpret-trailers", "--trailer", "a: b", "msg", "msg2"); t("interpret-trailers", "--in-place", **S); t("interpret-trailers", "nofile", **S)
if section("name-rev"):
    t = history(); t.both("update-ref", "refs/remotes/o/main", "HEAD~1"); t.both("tag", "blob", "HEAD:moved")
    for a in ("HEAD", "HEAD HEAD~1 HEAD~2 HEAD^ side~1", "--name-only HEAD~3", "--tags HEAD~2 HEAD v1 v2 side", "--refs=s* side~1 HEAD~4", "--refs=refs/heads/* v1 HEAD~2", "--refs=heads/m* HEAD~3 v1", "--exclude=m* HEAD v1 side", "--exclude=refs/tags/* v1 side~1", "--always --tags HEAD", "--always --no-undefined --tags HEAD", "--no-undefined --tags HEAD", "nope HEAD", "", "--name-only --tags v1 v1~1", "v2 v1^{tree} HEAD:moved", "--all HEAD", "--refs=v1 --refs=side HEAD~2 side"): t("name-rev", *a.split(), **S)
    for a in ("--all", "--all --name-only"):  # the order is that of a hash table in git, and with --tags it is not all
        t("name-rev", *a.split(), out=False, **S); check(sorted(t.last[0].stdout.split(b"\n")) == sorted(t.last[1].stdout.split(b"\n")), a, t.last)
    ids = t.both("rev-parse", "HEAD~1", "v1", "HEAD:moved").split(); text = f"see {ids[0]} and {ids[1][:39]} {ids[1]}. x{ids[1]} {ids[1]}a {ids[2]} {'0' * 40}\n".encode()
    for a in ([], ["--name-only"], ["--tags"], ["--tags", "--name-only"]): t("name-rev", *a, "--annotate-stdin", inp=text, **S)
    t("submodule", "status", **S)
    # Random histories with many merges and refs, where the order in which the ways are tried decides between them.
    import random
    for seed in range(12 if QUICK else 150):
        r = random.Random(seed); n = r.choice([6, 14, 30, 60]); t = Twin(); x = []; date = 1700000000; back = r.choice([3, 6, 15]); at = []; old = max(0, n - 20)
        for i in range(n):
            date += r.choice([0, 1, 10]); at.append(date); ps = r.sample(range(max(0, i - back), i), min(i, back, r.choice([1, 1, 1, 2, 2, 3])))
            x.append(f"commit refs/x/{i}\nmark :{i + 1}\ncommitter a <a> {date} +0000\ndata {len(str(i))}\n{i}\n" + "".join(f"{'merge' if k else 'from'} :{p + 1}\n" for k, p in enumerate(ps)) + "\n")
        for k in range(r.choice([1, 2, 4, 8])):
            c = r.randrange(old, n); name = f"t{r.randint(0, 99)}-{k}"
            x.append(f"tag {name}\nfrom :{c + 1}\ntagger a <a> {date - r.choice([-9, 0, 3, 30])} +0000\ndata 1\nx\n" if r.random() < .5 else f"reset refs/tags/{name}\nfrom :{c + 1}\n\n")
        for k in range(r.choice([0, 1, 4])): x.append(f"reset refs/{r.choice(['heads', 'remotes/o', 'foo'])}/h{r.randint(0, 99)}-{k}\nfrom :{r.randrange(old, n) + 1}\n\n")
        t.both("fast-import", "--quiet", "--export-marks=marks", inp="".join(x).encode()); ids = [l.split()[1] for l in open(t.g + "/marks")]
        t.both("update-ref", "--stdin", inp="".join(f"delete refs/x/{i}\n" for i in range(n)).encode())
        for a in ([], ["--tags"], ["--refs=h*"], ["--exclude=t1*"], ["--refs=refs/heads/*", "--refs=t*"]): t("name-rev", "--name-only", *a, *ids, **S, tag=f"seed {seed}: ")
    t = history(); t.both("tag", "v1x", "HEAD~2"); t.both("update-ref", "refs/heads/v1x", "HEAD~3"); t.both("tag", "-a", "-m", "x", "zz", "HEAD~2"); t.both("tag", "-a", "-m", "x", "aa", "zz"); t.both("update-ref", "refs/remotes/o/HEAD", "HEAD~1")
    for a in ("--refs=v*", "--refs=tags/*", "--refs=refs/*", "--refs=*", "--refs=heads/*", "--refs=refs/heads/*", "--refs=o/*", "--refs=v1x --refs=refs/tags/*", "--exclude=tags/*", "--refs=aa", "--tags --refs=refs/tags/v*"): t("name-rev", *a.split(), "HEAD", "HEAD~1", "HEAD~2", "HEAD~3", "aa", "zz", **S)
if section("patch-id"):
    t = history(); log = sh("git", ["log", "-p"], t.g).stdout; fp = sh("git", ["format-patch", "--stdout", "--root", "HEAD"], t.g).stdout; two = sh("git", ["diff-tree", "-p", "--stdin", "--root"], t.g, b"".join(x + b"\n" for x in sh("git", ["rev-list", "HEAD"], t.g).stdout.split())).stdout
    for d in (log, fp, two, sh("git", ["diff", "-M", "HEAD~3", "HEAD"], t.g).stdout, sh("git", ["diff", "--no-prefix", "HEAD~3"], t.g).stdout, b"", b"no patch\n"):
        for a in ([], ["--stable"], ["--unstable"], ["--verbatim"]): t("patch-id", *a, inp=d, **S)
    t.both("config", "patchid.stable", "true"); t("patch-id", inp=log, **S); t.both("config", "patchid.verbatim", "true"); t("patch-id", inp=log, **S); t("patch-id", "--unstable", inp=log, **S)
if section("others"):
    t = history(); t("get-tar-commit-id", inp=sh("git", ["archive", "HEAD"], t.g).stdout, **S); t("get-tar-commit-id", inp=sh("git", ["archive", "HEAD^{tree}"], t.g).stdout, **S); t("get-tar-commit-id", inp=b"short", **S); t("get-tar-commit-id", inp=b"\0" * 2048, **S)
    t.both("repack", "-adq"); pk = t.g + "/.git/objects/pack/"; ix = [open(pk + f, "rb").read() for f in os.listdir(pk) if f.endswith(".idx")][0]; t("show-index", inp=ix, **S); t("show-index", inp=b"junk", **S)
    pack = [pk + f for f in os.listdir(pk) if f.endswith(".pack")][0]; sh("git", ["index-pack", "--index-version=1", "-o", T + "/one.idx", pack], T); t("show-index", inp=open(T + "/one.idx", "rb").read(), **S)
    def hook(d): p = d + "/.git/hooks/pre-x"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write("#!/bin/sh\necho out \"$@\" >&2; cat >&2; echo \"dir=$GIT_DIR\" >&2; exit 3\n"); os.chmod(p, 0o755); open(d + "/in", "w").write("text\n")
    t.do(hook)
    for a in ("run pre-x", "run pre-x -- a b", "run nope", "run --ignore-missing nope", "run --to-stdin=in pre-x", "run", "", "bogus", "run pre-x a"): t("hook", *a.split(), err=a.startswith("run pre-x") and not a.endswith(" a"), **S)
    t.do(lambda d: (sh("git", ["config", "--add", "x.r", d], d), sh("git", ["config", "--add", "x.r", d + "/d"], d)))
    for a in ("--config=x.r rev-parse HEAD", "--config=x.r -- log -1 --oneline", "--config=none.r rev-parse HEAD", "rev-parse HEAD", "--config=x.r rev-parse --verify nope"): t("for-each-repo", *a.split(), **S)
    for a in ("run --task=pack-refs", "run --task=nope", "", "run --auto", "run --task=commit-graph --quiet"): t("maintenance", *a.split())
    for a in ("--branch @{-1}", "--branch @", "--branch HEAD", "--branch refs/heads/x", "--branch -x", "--normalize //a///b", "--print /a/b", "a", "--branch @{-9}", "--branch side", "--branch a..b", "--branch @{-1}x", "--allow-onelevel a", "--refspec-pattern a/*", "--refspec-pattern a/*/*", "a/b.lock"): t("check-ref-format", *a.split(), **S)
if section("checkout-index"):
    def world(): t = standard(); t.write("a", "dirty\n"); t.do(lambda d: (os.unlink(d + "/b"), shutil.rmtree(d + "/d"))); return t
    for a in ("a", "b", "-f a", "-q a", "b d/x a", "nope", "nope b", "-a", "-a -f", "-a -f -u", "-u b", "-n b", "-n -f a", "--prefix=out/ -a", "--prefix=pre- a b", "--stage=2 a", "-a b", "--prefix=d/ b", "-q nope b", "-f link run.sh"): t = world(); t("checkout-index", *a.split())
    t = world(); t("checkout-index", "--stdin", "-f", inp=b"a\n\"b\"\nd/x\n"); t = world(); t("checkout-index", "--stdin", "-z", inp=b"b\0d/x\0"); t = world(); t("checkout-index", "x", "../b", cwd="e/f")
    t = world()
    for a in (["--temp", "a", "d/x"], ["--temp", "-a"]):
        out = [sh(p, ["checkout-index", *a], d).stdout for p, d in (("git", t.g), (B, t.b))]; x, y = [[(l.split(b"\t")[1], open(d + "/" + l.split(b"\t")[0].decode(), "rb").read()) for l in o.splitlines()] for o, d in zip(out, (t.g, t.b))]; check(x == y and x, a, x, y)
    t = standard(); t.both("merge", "side", ok=False); [t("checkout-index", *a.split(), **S) for a in ("-f d/x", "-f --stage=2 d/x", "-f --stage=3 d/x", "-f --stage=1 d/x", "-f --stage=1 a")]; t.same("stages")
if section("merge-index"):
    def world():
        t = Twin(); t.commit("base", f="1\n2\n3\n4\n5\n6\n7\n8\n9\n", g="x\n", dele="d\n", k__q="q\n", dir__gone="g\n", mode="m\n"); t.both("checkout", "-qb", "o"); t.write("f", "1\n2\n3\n4\n5\n6\n7\n8\n"); t.write("new", "o\n"); t.write("sub/new", "o\n"); t.both("rm", "-q", "dele", "dir/gone"); t.write("g", "O\n"); t.write("two", "same\n"); t.write("both", "theirs\n"); t.commit("o")
        t.both("checkout", "-q", "main"); t.write("f", "0\n1\n2\n3\n4\n5\n6\n7\n8\n9\n"); t.write("g", "M\n"); t.write("two", "same\n"); t.write("both", "ours\n"); t.commit("m"); t.both("hash-object", "-w", "--stdin", inp=b""); return t
    def conflict(t, *paths):
        """The three sides as `git read-tree -m` would leave them."""
        for d in (t.g, t.b):
            line = b""
            for p in paths:
                line += b"0 " + b"0" * 40 + b"\t" + p.encode() + b"\n"
                for i, r in enumerate((sh("git", ["merge-base", "main", "o"], d).stdout.decode().strip(), "main", "o")):
                    x = sh("git", ["ls-tree", "-r", r, "--", p], d).stdout.split()
                    if x: line += x[0] + b" " + x[2] + b" %d\t" % (i + 1) + p.encode() + b"\n"
            sh("git", ["update-index", "--index-info"], d, line)
    for ps in (["f"], ["dele"], ["dir/gone"], ["new"], ["sub/new"], ["two"], ["f", "dele", "dir/gone", "new", "sub/new", "two"]): t = world(); conflict(t, *ps); t("merge-index", "git-merge-one-file", "-a")
    for ps in (["g"], ["both"], ["f", "g", "new"]):
        t = world(); conflict(t, *ps); x = sh("git", ["merge-index", "-o", "-q", "git-merge-one-file", "-a"], t.g); y = sh(B, ["merge-index", "-o", "-q", "git-merge-one-file", "-a"], t.b); check((x.returncode, x.stdout) == (y.returncode, y.stdout), ps, x, y); clean = lambda s: {k: re.sub(rb"(<<<<<<<|>>>>>>>)[^\n]*", rb"\1", v[2]) if v[0] == "f" else v for k, v in s["files"].items()}
        x, y = t.state(t.g), t.state(t.b); check(x["index"] == y["index"] and clean(x) == clean(y), ps, x["index"], y["index"], clean(x), clean(y))
    t = world(); conflict(t, "f", "g", "dele", "new")
    for a in ("echo -a", "echo f", "echo -- g f", "echo k/q", "echo nope", "-o -q false -a", "-q false g", "-o true -a", "false g", "", "echo", "echo -x", "-q nosuchprogram g"): t("merge-index", *a.split(), **S)
    t("merge-one-file"); t("merge-one-file", "a", "b")
if section("diff-tree"):
    t = history(); t.both("config", "diff.renames", "true")
    for x in ("HEAD", "HEAD~1", "HEAD~2", "v1", "v1~1", "v2", "side"):
        for a in ("", "-r", "-p", "--root", "--root -r", "-m -r", "-c", "--cc", "-c -p", "--no-commit-id --name-only -r", "-r --name-status -M", "--stat", "--root --stat --no-commit-id", "-v", "-v -r --root", "--pretty=oneline", "--pretty=%s -r", "--pretty=%h -s", "-s", "--always", "--always -s", "-r -z", "-r --abbrev", "-r --abbrev=7 --name-status", "-t", "--oneline -p", "--numstat --shortstat", "--summary --root", "--exit-code", "-m -p --no-commit-id", "-M -r --raw -p"): t("diff-tree", *a.split(), x, **S)
        t("diff-tree", "-r", x, "--", "d", **S); t("diff-tree", x, "d/x", "a", **S); t("diff-tree", "--root", "-r", x, "d", "nofile", **S)
    for a in ("v1 HEAD", "-r v1 HEAD", "-p v1 HEAD -- a moved", "-r -M v1 HEAD", "-r v1..HEAD", "--merge-base side main~1 -r", "-r v1 HEAD d", "-r v1^{tree} HEAD^{tree}", "--exit-code v1 v1", "--exit-code -r v1 HEAD", "--quiet v1 HEAD", "nope", "v1 nope", "", "-r --stat v1 HEAD -- nofile", "HEAD:d side:d", "-t -r v1 HEAD", "--name-only v1 HEAD -- d/"): t("diff-tree", *a.split(), **S)
    ids = t.both("rev-list", "HEAD"); trees = t.both("rev-parse", "v1^{tree}", "HEAD^{tree}").split()
    for a in ("", "-r --root", "-p --root", "-m -r", "--cc", "-r --pretty=oneline", "-v -r", "--no-commit-id -r --root", "-s --pretty=%s", "--stat --root", "-r -- d", "-z -r"): t("diff-tree", "--stdin", *a.split(), inp=(ids + "\njunk\n\n" + " ".join(trees) + "\n").encode(), **S)
    for a in ("", "--oneline", "-1", "-p", "--stat -2", "side", "-m", "-c", "--cc", "--root", "-- d", "--name-only", "HEAD~1..", "-r --oneline -n2", "--pretty=%s", "--no-merges", "-s"): t("whatchanged", *a.split(), **S)
if section("diff"):
    t = history()
    for a in ("v1 HEAD -- a", "v1 HEAD -- d e", "v1 HEAD d", "v1..HEAD -- moved a", "v1...side", "side...main", "main...side -- d", "--stat v1 HEAD -- d", "--name-status -M v1 HEAD -- a moved", "--name-status v1 HEAD -- moved", "v1 HEAD -- nofile", "v1 HEAD nofile", "--quiet v1 HEAD -- b", "--exit-code v1 HEAD -- d", "v1 HEAD -- :(exclude)d", "HEAD~1 HEAD -- *.c", "--merge-base side main", "...side", "side...", "--cached --stat -- d"): t("diff", *a.split(), **S)
    for a in ("v1 HEAD -- x", "v1 HEAD -- ../a", "v1...HEAD x"): t("diff", *a.split(), cwd="d", **S)
if section("ls-remote"):
    t = history(); t.both("remote", "add", "origin", "."); t.both("config", "remote.other.url", "nowhere")
    for a in ("", "origin", ".", "--heads .", "--tags .", "-t -h .", "--refs .", "--refs . m*", ". main v1", ". heads/main", "--exit-code . nope", "--exit-code . main", "--symref .", "--symref . HEAD", "--get-url", "--get-url origin", "--get-url other", "--get-url ./x", "-q .", "--sort=-refname .", "--sort=refname --tags .", "--sort=version:refname .", "nowhere", "--upload-pack=git-upload-pack .", "--heads --tags . v*", "-q"): t("ls-remote", *a.split(), **S)
if section("grep"):
    t = Twin(); t.do(lambda d: open(d + "/bin", "wb").write(b"foo\0bin\n")); t.commit("one", a="foo bar\nBar foo\nxfoox\n\nlast foo", b="nothing\n", d__x="foo d\nfoo again foo\n", d__e__deep="foo\n1\n2\n3\nfoo\n5\nfoo\n8\n9\n10\n11\nfoo\n", c="fo.o\na(b)c\n[x]\n$end\na+b\n"); t.write("b", "nothing\nfoo wt\n"); t.write("un", "foo new\n"); t.do(lambda d: os.symlink("a", d + "/lnk")); t.both("add", "lnk"); t.both("tag", "v1")
    for a in ("foo", "-n foo", "-l foo", "-L foo", "-L bar", "-c foo", "-i bar", "-w foo", "-v foo", "-h foo", "-o foo", "-on foo d", "--column -n foo", "-q foo", "nope", "-q nope", "foo HEAD", "-n foo HEAD -- d", "foo v1 HEAD~0 -- a", "--cached foo", "--untracked foo", "-I foo", "-a foo", "-C1 last", "-A1 -n Bar", "-B2 foo d/e", "-1 5", "-C2 -n foo", "-A1 foo", "--heading -n foo", "--break foo", "--heading --break -C1 foo", "-e foo --and -e bar", "-e last -e again", "--not -e foo", "-e foo --and ( -e last --or -e again )", "-e foo --and --not -e bar", "-z -l foo", "-z -n foo", "-z -c foo",
              "-E fo{2}|last", "fo\\{2\\}", "-F fo.o", "fo.o", "-F a(b)c", "a(b)c", "-E a(b)c", "\\$end", "-F $end", "-F a+b", "a+b", "^foo", "foo$", ""  # git finds ^$ also behind the last line end
             , "\\(bad", "-E (bad", "[x", "[[]x", "-m1 foo", "-m2 -c foo", "-m0 foo", "--max-depth 0 foo", "--max-depth 1 foo", "--max-depth 0 foo d", "--no-recursive foo", "--all-match -e foo -e again", "--all-match -e foo -e nope", "-c foo HEAD", "-l foo HEAD", "-L foo HEAD", "-lv foo", "-cv foo", "-ov foo", "-wo foo", "-wi FOO", "-iw bar", "-w fo", "foo -- a b", "foo a b", "foo nofile", "foo -- nofile", "foo nofile --", "-e foo -- :(exclude)d", "foo *.x", "foo HEAD:d", "foo HEAD:a", "-e", "-e foo --and", "-e foo )", "( -e foo", "--color=never foo", "-in BAR", "--name-only foo", "--files-without-match foo", "--null -l foo", "--full-name foo", "-h -n foo", "-H foo", "-c -h foo", "-l -c foo"):
        t("grep", *a.split(" ") if a else [], **S)
    t("grep", "foo bar", **S); t("grep", "a\nlast", **S); t("grep", "-e", "", **S); t("grep", "-c", "", **S); t("grep", "--threads=2", "foo", **S); t.write("pats", "again\nbar\n"); t("grep", "-f", "pats", **S)
    for a in ("foo", "--full-name foo", "foo -- ..", "--max-depth 0 foo ..", "-c foo HEAD", "foo HEAD", "-l foo ../a", "--untracked foo"): t("grep", *a.split(), cwd="d", **S)
    t.write(".gitattributes", "a binary\nbin diff\n"); [t("grep", *a.split(), **S) for a in ("foo", "-I foo", "-a foo")]
    for k, v in (("grep.lineNumber", "true"), ("grep.column", "true"), ("grep.fullName", "true"), ("grep.patternType", "extended")): t.both("config", k, v); t("grep", "a+|foo", cwd="d", **S); t("grep", "--no-line-number", "--no-column", "a+|foo", cwd="d", **S)
    t = Twin(); t.commit("x", a="x\n"); t.write("a", "changed foo\n"); t.both("rm", "-q", "--cached", "a"); t("grep", "foo", **S); t("grep", "--cached", "foo", **S); t.write("u/v", "foo\n"); t("grep", "--untracked", "foo", **S)
finish()
