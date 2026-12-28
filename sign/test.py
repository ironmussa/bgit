"""Signatures: the same commands with git and with bgit, with real keys of gpg, gpgsm and ssh-keygen, and with stand-ins that say anything.
Run: python3 -I sign/test.py [--quick] [--no-build] [--only SECTION]. BGIT names another program. Uses the twins of worktree/test.py.
For the twins the clock of gpg and gpgsm stands still, so that signatures of both sides are the same to the byte; the section "cross" uses it as it is."""
import atexit, os, random, re, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(H + "/worktree/test.py").read(); exec(compile(src[:src.index("# ---- sections")].replace("/work/worktree", "/work/sign"), "twins", "exec"))
G = T + "/gh"; PUB = T + "/pub"; NONE = T + "/none"; S = T + "/bin"; K = G + "/ssh"; ALLOWED = T + "/allowed"
ENV["GNUPGHOME"] = G; ENV["TZ"] = "UTC"
for r in ("AUTHOR", "COMMITTER"): ENV[f"GIT_{r}_NAME"] = "Alice"; ENV[f"GIT_{r}_EMAIL"] = "alice@example.com"
def run(*a, home=G, inp=None, ok=True):
    p = subprocess.run(a, input=inp, capture_output=True, env={**ENV, "GNUPGHOME": home}, stdin=subprocess.DEVNULL if inp is None else None)
    if ok and p.returncode: sys.exit(f"setup failed: {a}: {p.stderr.decode()}")
    return p.stdout
def stop():
    for h in (G, PUB, NONE): subprocess.run(["gpgconf", "--homedir", h, "--kill", "all"], capture_output=True)
atexit.register(stop)
def program(name, text):
    p = f"{S}/{name}"; open(p, "w").write("#!/bin/sh\n" + text); os.chmod(p, 0o755); return p
for d in (G, PUB, NONE, S, K): os.makedirs(d, exist_ok=True); os.chmod(d, 0o700)
open(G + "/gpgsm.conf", "w").write("disable-crl-checks\n"); open(PUB + "/gpgsm.conf", "w").write("disable-crl-checks\n")
for w, kind in (("Alice <alice@example.com>", "ed25519"), ("Bob B <bob@example.com>", "ed25519"), ("Xavier X <x509@example.com>", "rsa2048"), ("Gone G <gone@example.com>", "ed25519")):
    run("gpg", "--batch", "--quiet", "--passphrase", "", "--pinentry-mode", "loopback", "--quick-generate-key", w, kind, "sign", "2030-01-01" if w[0] == "G" else "never")
run("gpg", "--batch", "--quiet", "--import", home=PUB, inp=run("gpg", "--export", "alice@example.com", "bob@example.com"))
grip = [l.split(b":")[9].decode() for l in run("gpg", "--with-colons", "--with-keygrip", "--list-secret-keys", "x509@example.com").split(b"\n") if l.startswith(b"grp")][0]
crt = run("gpgsm", "--batch", "--generate-key", inp=f"Key-Type: RSA\nKey-Grip: {grip}\nKey-Usage: sign\nSerial: random\nName-DN: CN=Xavier X,O=Test\nName-Email: x509@example.com\n".encode())
for h in (G, PUB): run("gpgsm", "--batch", "--import", home=h, inp=crt)
fpr = [l.split(b":")[9].decode() for l in run("gpgsm", "--with-colons", "--list-keys").split(b"\n") if l.startswith(b"fpr")][0]
open(G + "/trustlist.txt", "w").write(f"{fpr} S relax\n"); run("gpgconf", "--reload", "gpg-agent")
for n in "ab": run("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", n + " ssh", "-f", f"{K}/{n}")
pub = {n: " ".join(open(f"{K}/{n}.pub").read().split()[:2]) for n in "ab"}
open(ALLOWED, "w").write(f'alice@example.com namespaces="git" {pub["a"]}\n')
for h in (G, PUB, NONE): run("gpg", "--list-keys", home=h); run("gpgsm", "--list-keys", home=h, ok=False)  # makes the files it wants
GPG = program("gpg", 'exec gpg --faked-system-time 20280102T030405! "$@"\n'); SM = program("gpgsm", '''case " $* " in *" -bsau "*) ;; *) exec gpgsm --faked-system-time 20280102T030405 "$@";; esac
d=$(mktemp -d); cat > $d/i  # this clock goes on while it signs: once more if the second was over
for i in 1 2 3 4 5 6 7 8 9; do gpgsm --faked-system-time 20280102T030405 "$@" < $d/i > $d/o 2> $d/e; c=$?; grep -q "SIG_CREATED.*T030405" $d/e || grep -q INV_ $d/e && break; done
cat $d/o; cat $d/e >&2; rm -r $d; exit $c
'''); LATE = program("late", 'exec gpg --faked-system-time 20310102T030405! "$@"\n')
STILL = ("-c", "gpg.program=" + GPG, "-c", "gpg.x509.program=" + SM)
# git dies of SIGPIPE if a program does not wait for its input; then once more.
plain_sh = sh
def sh(prog, a, cwd, inp=None, timeout=60):
    for _ in range(20):
        p = plain_sh(prog, a, cwd, inp, timeout)
        if prog != "git" or p.returncode != -13: break
    return p
class Pair(Twin):
    def norm(self, d, x): return re.sub(rb"(?<![\w/])(?:/[\w.]+){1,20}/\.(git_\w+_tmp\w+|bgit_sign_\d+_\d+/\w+)(\.sig)?", rb"<TMP>\2", super().norm(d, x))
    def __call__(self, *a, home=None, tag="", env={}, **k):
        old = dict(ENV); ENV.update(env); ENV["GNUPGHOME"] = home or G; k.setdefault("err", True); k.setdefault("inp", b"")
        good = super().__call__(*STILL, *a, tag=tag or ("" if not home else os.path.basename(home) + ": "), **k)
        if b"unsupported:" in self.last[1].stderr: check(False, *a, "unsupported", self.last[1].stderr)
        ENV.clear(); ENV.update(old); return good
    def key(self, fmt="openpgp", key="alice@example.com"): self.both("config", "gpg.format", fmt); self.both("config", "user.signingkey", key)
    def raw(self, rev): return sh("git", ["cat-file", "commit", rev], self.g).stdout
    def put(self, d, kind="commit"):
        for r in (self.g, self.b): i = sh("git", ["hash-object", "-t", kind, "-w", "--literally", "--stdin"], r, d).stdout.decode().strip()
        return i
F = "--format=%H%n%G?|%GS|%GK|%GF|%GP|%GT|%n[%GG]"
def looks(t, *revs, home=None, set_=(), more=True):
    """Everything that tells about signatures, for these commits."""
    for r in revs:
        t(*set_, "log", "-1", F, r, home=home, state=False); t(*set_, "verify-commit", r, home=home, state=False)
        if more: t(*set_, "verify-commit", "--raw", r, home=home, state=False); t(*set_, "verify-commit", "-v", r, home=home, state=False); t(*set_, "show", "-s", "--show-signature", r, home=home, state=False)
SSH = ("-c", "gpg.ssh.allowedSignersFile=" + ALLOWED)
if section("commit"):
    t = Pair(); q = ("commit", "-q", "--allow-empty"); t(*q, "-m", "plain"); t(*q, "-S", "-m", "of the committer"); t.key()
    for a in (["-S"], ["-Sbob@example.com"], ["--gpg-sign"], ["--gpg-sign=bob@example.com"], ["--gpg-sign="], ["-S", "--no-gpg-sign"], ["--no-gpg-sign", "-S"], ["-Sbob@example.com", "-S"], ["-Snobody"], ["-S", "--amend"], ["--amend"], ["-S", "--amend", "--no-edit"]): t(*q, *a, "-m", "m " + " ".join(a)); t("log", "-1", F, state=False)
    for c in ("true", "false", "nope"):
        for a in ([], ["--no-gpg-sign"], ["-S"]): t("-c", "commit.gpgSign=" + c, *q, *a, "-m", "set", err=c != "nope")
    t.write("a", "1\n"); t.both("add", "a"); t("commit", "-S", "-m", "with a file"); t.write("a", "2\n"); t("commit", "-Snobody", "-am", "fails"); t("commit", "-Sbob@example.com", "-am", "with a file"); t.write("a", "3\n"); t("commit", "-S", "-m", "a path", "a")
    t("-c", "i18n.commitEncoding=ISO-8859-1", *q, "-S", "-m", "latin"); t("cat-file", "commit", "HEAD", state=False); t("log", "-1", "--format=%G? %s", state=False)
    t("-c", "user.signingkey=", *q, "-S", "-m", "x"); t("-c", "user.signingkey", *q, "-S", "-m", "x", err=False); t("-c", "gpg.format=foo", *q, "-S", "-m", "x", err=False)
    t.key("x509", "x509@example.com"); t(*q, "-S", "-m", "x509"); t(*q, "-Snobody", "-m", "x509")
    t.key("ssh", K + "/a"); t(*q, "-S", "-m", "ssh"); t(*q, "-S" + K + "/b.pub", "-m", "ssh"); t(*q, "-S/no/such", "-m", "ssh"); t(*q, "-Skey::" + pub["a"], "-m", "no agent"); t(*q, "-S~/x", "-m", "no such")
    looks(t, *[f"HEAD~{i}" for i in range(0, 12, 1 if not QUICK else 3)], set_=SSH)
    tree = t.both("rev-parse", "HEAD^{tree}"); t.key()
    for a in (["-S"], ["-Sbob@example.com"], ["--gpg-sign=bob@example.com"], ["-S", "--no-gpg-sign"], ["--no-gpg-sign", "-S"], []): t("-c", "commit.gpgsign=true", "commit-tree", *a, "-m", "tree", tree)
    t("-c", "gpg.program=false", "commit-tree", "-S", "-m", "x", tree)
if section("verify"):
    t = Pair(); q = ("commit", "-q", "--allow-empty"); t.both(*q, "-m", "plain"); t.key(); t.both(*STILL, *q, "-S", "-m", "good"); t.both(*STILL, *q, "-Sbob@example.com", "-m", "bob"); t.both(*STILL, *q, "-Sgone@example.com", "-m", "gone"); t.key("x509", "x509@example.com"); t.both(*STILL, *q, "-S", "-m", "x5")
    good, x5 = t.raw("HEAD~3"), t.raw("HEAD")
    bad = [t.put(good.replace(b"\ngood\n", b"\nevil\n")), t.put(good.replace(b"\n i", b"\n j", 1)), t.put(good.replace(b"gpgsig -----BEGIN PGP", b"gpgsig -----BEGIN ODD")), t.put(good.replace(b"-----END PGP SIGNATURE-----", b"-----END")), t.put(x5.replace(b"\nx5\n", b"\nx6\n")), t.put(x5.replace(b"\n MI", b"\n MJ"))]
    for h in (G, PUB, NONE): looks(t, "HEAD", "HEAD~1", "HEAD~2", "HEAD~3", "HEAD~4", *bad, home=h, more=h == G or not QUICK)
    for lv in ("undefined", "never", "marginal", "fully", "ultimate", "ULTIMATE", "Marginal"):
        for h in (G, PUB): looks(t, "HEAD", "HEAD~3", bad[0], home=h, set_=("-c", "gpg.minTrustLevel=" + lv), more=False)
    t("-c", "gpg.minTrustLevel=high", "verify-commit", "HEAD", err=False); t("-c", "gpg.format=foo", "log", "-1", "--oneline")
    run(LATE, "--batch", "--quiet", "--check-trustdb", ok=False); looks(t, "HEAD~1", set_=("-c", "gpg.program=" + LATE))
    for a in ([], ["nope"], ["HEAD^{tree}"], ["HEAD~4", "HEAD~3"], ["HEAD~3", "nope", "HEAD~1"], ["--raw", "-v", "HEAD~3"], ["-v", "--no-verbose", "HEAD~3"], ["--what", "HEAD"]): t("verify-commit", *a, err=a not in ([], ["--what", "HEAD"]), out=bool(a), state=False)
    for a in (["log", "--show-signature"], ["log", "--show-signature", "--graph"], ["log", "--show-signature", "--oneline"], ["log", "--show-signature", "--oneline", "--graph"], ["log", "--show-signature", "--format=%s"], ["log", "--show-signature", "--format=format:%s"], ["log", "--show-signature", "--format=%s %G?", "-z"], ["log", "--show-signature", "--color=always"], ["log", "--show-signature", "--color=always", "--graph"], ["log", "--show-signature", "--pretty=raw"], ["log", "--show-signature", "--log-size"], ["log", "--show-signature", "--no-show-signature"], ["-c", "log.showSignature=true", "log"], ["-c", "log.showSignature=true", "show"], ["-c", "log.showSignature=true", "log", "--no-show-signature"], ["log", "-g", "--show-signature"], ["log", "-g", "--show-signature", "--oneline"], ["log", "-3", "--format=%<(20,trunc)%GS|%>(20)%G?|%+GS|%-GS|% GT"], ["-c", "color.diff.frag=red", "-c", "color.diff.whitespace=blue", "log", "--color=always", "--show-signature"], ["shortlog", "--format=%G? %GS %s", "HEAD"], ["shortlog", "-s", "--group=format:%GS", "HEAD"], ["log", "--format=%GX%G%G?"], ["show", "--show-signature", "HEAD~3", "HEAD~2"], ["show", "--show-signature", "--color=always", bad[0], bad[1]]): t(*a, state=False)
    # Headers of odd shape.
    head = b"tree %s\nauthor A <a@b> 1 +0000\ncommitter A <a@b> 1 +0000\n" % t.both("rev-parse", "HEAD^{tree}").encode(); P = b"-----BEGIN PGP SIGNATURE-----"
    show = ("-c", "gpg.program=" + program("show", 'echo "data<" >&2; cat -A >&2; echo ">signature<" >&2; cat -A "$4" >&2; echo ">" >&2\n'))
    for d in (b"gpgsig %s\n one\ngpgsig-sha256 %s\n two\nx y\n\nmsg\n" % (P, P), b"gpgsig-sha256 %s\n two\n\nmsg\n" % P, b"gpgsig %s\n one\ngpgsig %s\n two\n\nmsg\n gpgsig x\n" % (P, P), b"gpgsig %s\n one" % P, b"gpgsig %s\n \n one\n \n\n" % P, b"mergetag x\n %s\n one\n\nm" % P, b"encoding ISO-8859-1\ngpgsig %s\n one\n\nm\xe4\n" % P): i = t.put(head + d); t(*show, "verify-commit", "-v", i, state=False); t(*show, "log", "-1", "--format=%G?%GG", i, state=False)
if section("status"):
    # What the program may say, and what is made of it.
    t = Pair(); t.key(); t.both(*STILL, "commit", "-q", "--allow-empty", "-S", "-m", "x"); t.both("checkout", "-q", "-b", "side"); t.both(*STILL, "commit", "-q", "--allow-empty", "-S", "-m", "y"); t.both("checkout", "-q", "main"); t.both("commit", "-q", "--allow-empty", "-m", "z")
    W = "[GNUPG:] "; N = W + "NEWSIG\n"; TR = W + "TRUST_FULLY 0 pgp\n"; V = W + "VALIDSIG FFFF 2020 1 0 4 0 22 10 00 PPPP\n"; GOOD = W + "GOODSIG AAAA Name <n@x>\n"
    lines = [GOOD, GOOD + TR, N + GOOD + TR, N + GOOD, N + GOOD + V + TR, "x\n" + GOOD + TR, N + GOOD + TR + GOOD, N + GOOD + TR + W + "BADSIG BBBB O\n", N + W + "BADSIG BBBB O\n" + GOOD + TR, N + W + "ERRSIG AAAA 1\n" + GOOD + TR, N + W + "EXPSIG AAAA N\n" + V + TR, N + W + "EXPKEYSIG AAAA N\n" + V + TR, N + W + "REVKEYSIG AAAA N\n" + V + TR, N + W + "ERRSIG AAAA 22 10 00 17 9 FP\n", N + W + "BADSIG AAAA N\n" + V + TR, N + V + TR, N + W + "GOODSIG AAAA\n" + TR, N + W + "GOODSIG\n" + TR, N + W + "GOODSIGX AAAA N\n" + TR, N + "x" + GOOD + TR, N + GOOD + TR[:-1], N + W + "GOODSIG AAAA N", N + GOOD + W + "TRUST_NEVER\n", N + GOOD + W + "TRUST_UNDEFINED 0\n", N + GOOD + W + "TRUST_MARGINAL\n", N + GOOD + W + "TRUST_ULTIMATE\n", N + GOOD + W + "TRUST_BOGUS\n", N + GOOD + W + "TRUST_FULLYX\n", N + GOOD + TR + W + "TRUST_NEVER\n", N + GOOD.replace("\n", "\r\n") + TR.replace("\n", "\r\n"), N + W + " GOODSIG AAAA N\n" + TR, N + W + "GOODSIG  AAAA N\n" + TR, N + GOOD + W + "VALIDSIG FFFF\n" + TR, N + GOOD + W + "VALIDSIG FFFF a b c d e f g h \n" + TR, "", N, "\n\n\n"]
    r = random.Random(5); parts = [N, GOOD, TR, V, W + "BADSIG BBBB O\n", W + "EXPKEYSIG AAAA N\n", W + "ERRSIG AAAA 1\n", W + "TRUST_NEVER\n", W + "TRUST_UNDEFINED\n", "noise\n", W + "NOTATION_NAME x\n", W + "GOODSIG A B\n"]
    for _ in range(20 if QUICK else 150): lines.append("".join(r.choice(parts) for _ in range(r.randrange(1, 6))))
    fake = ("-c", "gpg.program=" + program("fake", f'cat > /dev/null; printf "%s" "$FAKE"; echo "fake says" >&2; exit $CODE\n'))
    def odd(x):
        """Status texts where bgit refuses what git takes: a good verdict without key or signer, a cut line VALIDSIG, and of several trusts the lowest counts, not the last."""
        rows = [l[9:].split(" ") for l in x.split("\n") if l.startswith(W)]; levels = ["TRUST_UNDEFINED", "TRUST_NEVER", "TRUST_MARGINAL", "TRUST_FULLY", "TRUST_ULTIMATE"]
        trust = [levels.index(r[0]) for r in rows if r[0] in levels]
        if any(r[0] == "GOODSIG" and (len(r) < 3 or "" in r[1:3]) or r[0] == "VALIDSIG" and (len(r) < 10 or "" in r) for r in rows): return "damaged"
        return "trust" if trust and min(trust) != trust[-1] else ""
    for i, x in enumerate(lines):
        if odd(x):
            # Nothing to compare with git here: it must not be good.
            old = dict(ENV); ENV.update({"FAKE": x, "CODE": "0", "GNUPGHOME": G}); head = sh("git", ["rev-parse", "HEAD"], t.b).stdout; a = [*STILL, *fake]
            p = sh(B, [*a, "log", "-1", "--format=%G?", "HEAD~"], t.b); check(p.returncode == 0 and p.stdout in (b"E\n", b"U\n", b"B\n", b"N\n", b"Y\n") and (odd(x) == "trust" or p.stdout == b"E\n"), "odd", repr(x), p.stdout, p.stderr)
            if odd(x) == "damaged": check(sh(B, [*a, "verify-commit", "HEAD~"], t.b).returncode == 1, "odd: verify-commit", repr(x))
            p = sh(B, [*a, "merge", "--verify-signatures", "side"], t.b); check(p.returncode == 128 and sh("git", ["rev-parse", "HEAD"], t.b).stdout == head, "odd: merge", repr(x), p.stdout, p.stderr)
            ENV.clear(); ENV.update(old); continue
        for code in ("0", "2") if not QUICK or i < 8 else ("0",):
            for a in (["log", "-1", "--format=%G?|%GS|%GK|%GF|%GP|%GT|%GG"], ["verify-commit", "HEAD~"], ["show", "-s", "--color=always", "--show-signature", "HEAD~"], *([["merge", "--verify-signatures", "side"]] if code == "0" else [])):
                t(*fake, *a, *(["HEAD~"] if a[0] == "log" else []), env={"FAKE": x, "CODE": code}, tag=repr(x) + code + ": ", state=False)
                if a[0] == "merge": t.both("reset", "-q", "--hard", "HEAD~" if t.both("log", "-1", "--format=%s") != "z" else "HEAD")
    # And when it signs.
    for err in ("", W + "SIG_CREATED D\n", W + "BEGIN_SIGNING\n" + W + "SIG_CREATED D\n", "x" + W + "SIG_CREATED D\n", W + "SIG_CREATED\n", "no\n", "no"):
        for out in ("a\n", "a\r\nb\r\n\r\n", "a\n\nb\n", "a\rb\r\n", "\n", ""):
            for code in ("0", "1"): t("-c", "gpg.program=" + program("fsign", 'cat > /dev/null; printf "%s" "$ERR" >&2; printf "%s" "$OUT"; exit $CODE\n'), "commit", "-q", "--allow-empty", "-S", "-m", "x", env={"ERR": err, "OUT": out, "CODE": code}, tag=repr((err, out, code)))
if section("programs"):
    t = Pair(); t.key(); t.both(*STILL, "commit", "-q", "--allow-empty", "-S", "-m", "x"); t.write("notexec", "x"); t.both(*STILL, "tag", "-s", "-m", "x", "v")
    big = program("big", 'echo "[GNUPG:] NEWSIG"; head -c 300000 /dev/zero | tr "\\0" x >&2; head -c 300000 /dev/zero | tr "\\0" "\\n"; cat > /dev/null\n')
    for p in ("nope", "./nope", "/no/such", "/etc", "/etc/passwd", "gpg --batch", "~/gpg", "false", "true", "../r/notexec", big, program("deaf", "exec <&-; exit 3\n"), program("dies", "kill -9 $$\n")):
        s = ("-c", "gpg.program=" + p)
        for a in (["verify-commit", "HEAD"], ["log", "-1", F], ["show", "-s", "--show-signature"], ["commit", "-q", "--allow-empty", "-S", "-m", "y"], ["tag", "-s", "-m", "y", "w"], ["verify-tag", "v"], ["commit-tree", "-S", "-m", "x", "HEAD^{tree}"]): t(*s, *a, state=a[0] in ("commit", "tag"))
    for s in (["gpg.openpgp.program=false", "gpg.program=" + GPG], ["gpg.program=false", "gpg.openpgp.program=" + GPG], ["gpg.format=x509"], ["gpg.x509.program=false"]): t(*[y for x in s for y in ("-c", x)], "verify-commit", "HEAD", state=False)
if section("ssh"):
    t = Pair(); q = ("commit", "-q", "--allow-empty"); t.both(*q, "-m", "plain"); t.both("config", "gpg.format", "ssh")
    cmds = ["false", "echo hello", "/no/pe", "echo key::ssh-ed25519 foo", f"cat {K}/a.pub", f"printf 'x\\n{pub['a']}\\n'", "echo", "exit 3", f"echo 'key::{pub['b']}'"]
    t(*q, "-S", "-m", "no key", err=False)
    for c in cmds: t("-c", "gpg.ssh.defaultKeyCommand=" + c, *q, "-S", "-m", "asked", err=c not in ("exit 3",) and "printf" not in c)
    a = dict(x.split(";")[0].split("=", 1) for x in run("ssh-agent", "-s").decode().split("\n") if "=" in x)
    try:
        ENV.update(a); run("ssh-add", "-q", K + "/a")
        for c in cmds: t("-c", "gpg.ssh.defaultKeyCommand=" + c, *q, "-S", "-m", "asked", err=c not in ("exit 3",) and "printf" not in c)
        for k in (pub["a"], "key::" + pub["a"], "key::" + pub["b"], K + "/a.pub"): t(*q, "-S" + k, "-m", "agent"); t("-c", "user.signingkey=" + k, *q, "-S", "-m", "agent")
    finally:
        os.kill(int(a["SSH_AGENT_PID"]), 15)
        for k in a: ENV.pop(k, None)
    for p in ("/no/x", "nope", "false", "true", program("old", "echo 'usage: ssh-keygen' >&2; exit 1\n"), program("old2", "printf 'x\\nusage: y\\n' >&2; exit 1\n")): t("-c", "gpg.ssh.program=" + p, *q, "-S" + K + "/a", "-m", "x")
    os.makedirs(T + "/.ssh", exist_ok=True); run("cp", K + "/a", T + "/.ssh/id"); t("-c", "user.signingkey=~/.ssh/id", *q, "-S", "-m", "home"); t(*q, "-S~/.ssh/id", "-m", "home")
    t(*q, "-S" + K + "/b", "-m", "bob"); t(*q, "-S" + K + "/a", "-m", "alice"); good = t.raw("HEAD")
    bad = [t.put(good.replace(b"\nalice\n", b"\nevil\n")), t.put(good.replace(b"\n U1NI", b"\n U1NJ").replace(b"U1NIU0lH", b"U1NIU0lJ")), t.put(good.replace(b"END SSH", b"END")), t.put(good.replace(b"committer Alice <alice@example.com> 17", b"committer Alice <alice@example.com> 16"))]
    def f(n, x): open(f"{T}/{n}", "w").write(x); return ("-c", f"gpg.ssh.allowedSignersFile={T}/{n}")
    lists = [(), SSH, ("-c", "gpg.ssh.allowedSignersFile=/no/file"), ("-c", "gpg.ssh.allowedSignersFile=" + T), f("two", f"alice@example.com,al2 {pub['a']}\nzed {pub['a']}\n*@example.com {pub['b']}\n"), f("other", f'zed namespaces="x" {pub["a"]}\nal2 {pub["a"]}\n'), f("old", f'alice@example.com valid-before="20200101" {pub["a"]}\n'), f("new", f'alice@example.com valid-after="20200101",valid-before="20300101" {pub["a"]}\n'), f("junk", "junk\n"), f("empty", ""), f("spaces", f'"a b with c" {pub["a"]}\n')]
    revoked = [("-c", f"gpg.ssh.revocationFile={T}/{n}") for n in ("rev", "revb", "nothing", "empty")]; open(T + "/rev", "w").write(pub["a"] + "\n"); open(T + "/revb", "w").write(pub["b"] + "\n")
    for s in lists: looks(t, "HEAD", "HEAD~1", *bad, set_=s, more=not QUICK or s == SSH)
    for s in revoked: looks(t, "HEAD", "HEAD~1", set_=SSH + s)
    for z in ("EST5", "IST-5:30"): t(*SSH, "-c", "gpg.ssh.program=" + program("spy", 'echo "$@" | sed "s/[^ ]*tmp[^ ]*/TMP/g;s/[^ ]*bgit_sign[^ ]*/TMP/g" >&2; exec ssh-keygen "$@"\n'), "verify-commit", "HEAD", env={"TZ": z}, state=False)
    for lv in ("never", "fully", "ultimate"): t(*SSH, "-c", "gpg.minTrustLevel=" + lv, "verify-commit", "HEAD", state=False)
    fake = ("-c", "gpg.ssh.program=" + program("fssh", 'cat > /dev/null; echo "err $2" >&2\ncase "$2" in find-principals) printf "%b" "$FP"; exit $FC;; verify) shift 7; [ "$1" = "$GP" ] && { printf "%b" "$MSG"; exit 0; }; echo "not $1"; exit 1;; *) printf "%b" "$MSG"; exit 0;; esac\n'))
    L = 'Good "git" signature '
    for fp, fc, gp, msg in (("a\\nb\\n", 0, "b", L + "for b with X key SHA"), ("a,b\\n", 0, "b", L + "for b with X key SHA"), ("a b\\n", 0, "a b", L + "for a b with X key SHA\\n"), ("\\n", 0, "x", L + "for x with X key S\\n"), ("b\\r\\n", 0, "b", L + "for b with X key S\\n"), ("a\\nb", 0, "c", ""), ("", 0, "", L + "with X key SHA\\nmore\\n"), ("b\\n", 1, "b", L + "with X key SHA\\n"), ("b\\n", 0, "b", L + "for z\\n"), ("b\\n", 0, "b", "x\\n" + L + "for z with K key F\\n"), ("b\\n", 0, "b", ""), ("b\\n", 0, "b", L + "for a with b c with X key S\\n"), ("b\\n", 0, "b", L + "for b with X key S")):
        looks(t, "HEAD", set_=SSH + fake, more=False) if not ENV.update(FP=fp, FC=str(fc), GP=gp, MSG=msg) else None
if section("tag"):
    t = Pair(); t.both("commit", "-q", "--allow-empty", "-m", "one"); t("tag", "-s", "-m", "of the committer", "v0"); t.key(); n = 0
    for a in (["-s"], ["-u", "bob@example.com"], ["-ubob@example.com"], ["-s", "-u", "bob@example.com"], ["-s", "--no-sign"], ["--no-sign", "-s"], ["-u", "bob@example.com", "--no-sign"], ["-a", "-s"], ["-a"], [], ["--no-sign"], ["-u", ""], ["-u", "nobody"], ["--local-user=bob@example.com"]):
        for s in ((), ("-c", "tag.gpgSign=true"), ("-c", "tag.forceSignAnnotated=true"), ("-c", "tag.gpgSign=false", "-c", "tag.forceSignAnnotated=true")):
            if QUICK and s and n % 3: n += 1; continue
            n += 1; t(*s, "tag", *a, "-m", "text", f"t{n}")
            if not a or a == ["--no-sign"]: t(*s, "tag", *a, f"l{n}", err=True, env={"GIT_EDITOR": "true"})
    t.write("m", "no end"); t.write("m2", "x\n-----BEGIN PGP SIGNATURE-----\nfoo\n")
    for a in (["-F", "m"], ["--cleanup=verbatim", "-F", "m"], ["-F", "m2"], ["--cleanup=verbatim", "-m", "# x\n\n\n"]): n += 1; t("tag", "-s", *a, f"t{n}"); t("verify-tag", f"t{n}", state=False); t("show", "-s", f"t{n}", state=False)
    t("tag", "light"); t("tag", "-a", "-m", "p", "plain"); t("tag", "-s", "-m", "of a tag", "nested", "v0"); t.key("ssh", K + "/a"); t("tag", "-s", "-m", "s", "ssh"); t.key("x509", "x509@example.com"); t("tag", "-s", "-m", "x", "x5"); t.key()
    t("tag", "-f", "-s", "-m", "again", "v0"); t("tag", "-f", "-a", "v0", env={"GIT_EDITOR": "cat"}); t("tag", "-f", "-s", "v0", env={"GIT_EDITOR": "echo more >>"}); t("-c", "gpg.program=false", "tag", "-s", "gone", env={"GIT_EDITOR": "echo text >"}); t("-c", "gpg.program=false", "tag", "-s", "-m", "x", "gone")
    d = sh("git", ["cat-file", "tag", "v0"], t.g).stdout
    for i, x in enumerate((d.replace(b"\nmore\n", b"\nless\n"), d.replace(b"\ni", b"\nj", 1), d.replace(b"tag v0", b"tag v9"), d + b"trail\n", d + b"-----BEGIN PGP SIGNATURE-----\nx\n", d.replace(b"\n\n", b"\ngpgsig -----BEGIN PGP SIGNATURE-----\n q\n\n", 1), d.replace(b"-----BEGIN PGP", b" -----BEGIN PGP"))): t.both("update-ref", f"refs/tags/bad{i}", t.put(x, "tag"))
    names = ["v0", "t1", "t2", "light", "plain", "nested", "nope", "ssh", "x5"] + [f"bad{i}" for i in range(7)]
    for h in (G, PUB, NONE):
        for x in names:
            for a in (["tag", "-v"], ["verify-tag"], ["verify-tag", "-v"], ["verify-tag", "--raw"]):
                if h == G or not QUICK: t(*SSH, *a, x, home=h, state=False)
    for a in (["verify-tag"], ["tag", "-v"], ["verify-tag", "v0", "t1"], ["verify-tag", "nope", "v0"], ["tag", "-v", "plain", "v0"], ["verify-tag", t.both("rev-parse", "v0")], ["tag", "-v", t.both("rev-parse", "v0")], ["verify-commit", "v0"], ["verify-tag", "v0^{}"], ["tag", "-s"], ["tag", "-s", "-l"], ["tag", "-s", "-d", "v0"], ["-c", "gpg.minTrustLevel=ultimate", "tag", "-v", "v0"], ["show", "--show-signature", "v0"], ["-c", "tag.gpgSign=true", "tag"], ["-c", "tag.gpgSign=true", "tag", "-l", "v*"]): t(*a, state=False, err=a not in (["verify-tag"], ["tag", "-s"], ["tag", "-s", "-l"], ["tag", "-s", "-d", "v0"]), out=a not in (["verify-tag"],))
def branches(t):
    """main, and side branches that are signed or not, each with a file of its own."""
    t.key(); t.commit("base", a="1\n", q="1\n")
    for n, k in (("plain", None), ("signed", ""), ("bobs", "bob@example.com")):
        t.both("checkout", "-q", "-b", n, "main"); t.write(n, "1\n"); t.both("add", "."); t.both(*STILL, "commit", "-q", *(["-S" + k] if k is not None else []), "-m", n)
    t.both(*STILL, "tag", "-s", "-m", "the tag\n\nwith more", "vs", "signed"); t.both(*STILL, "tag", "-u", "bob@example.com", "-m", "bob's", "vb", "bobs"); t.both("tag", "-a", "-m", "plain tag", "vp", "plain")
    t.both("config", "gpg.format", "ssh"); t.both(*STILL, "-c", "user.signingkey=" + K + "/a", "tag", "-s", "-m", "by ssh", "vssh", "signed"); t.both("config", "gpg.format", "openpgp")
    d = sh("git", ["cat-file", "tag", "vs"], t.g).stdout; t.both("update-ref", "refs/tags/evil", t.put(d.replace(b"with more", b"with less").replace(b"tag vs", b"tag evil"), "tag"))
    t.both("checkout", "-q", "main"); t.commit("next", z="1\n")
MSG = ["show", "-s", "--show-signature", "HEAD"]
def back(t, to="start"):
    for a in (["merge", "--abort"], ["cherry-pick", "--abort"], ["revert", "--abort"], ["rebase", "--abort"], ["am", "--abort"]): t.both(*a, ok=False)
    t.both("checkout", "-q", "-f", "main"); t.both("reset", "-q", "--hard", to); t.both("update-ref", "-d", "ORIG_HEAD", ok=False)
if section("merge"):
    t = Pair(); branches(t); t.both("branch", "start"); V = "--verify-signatures"
    for h in (G, PUB, NONE):
        for a in (["signed"], ["plain"], ["bobs", "signed"], ["signed", "plain"], ["vs"], ["evil"], ["signed~1"], ["nope"]):
            for s in ((), ("-c", "gpg.minTrustLevel=undefined"), ("-c", "gpg.minTrustLevel=ultimate")):
                if QUICK and s and a != ["signed"]: continue
                t(*s, "merge", V, *a, home=h); back(t)
    bad = t.put(t.raw("signed").replace(b"\nsigned\n", b"\nevil\n")); t("merge", V, bad); back(t)
    for a in (["-c", "merge.verifySignatures=true", "merge", "plain"], ["-c", "merge.verifySignatures=true", "merge", "--no-verify-signatures", "plain"], ["-c", "merge.verifySignatures=true", "merge", "signed"], ["merge", "-q", V, "signed"], ["merge", V, "--squash", "signed"], ["merge", V, "--no-commit", "signed"], ["-c", "gpg.program=false", "merge", V, "signed"]): t(*a); back(t)
    t.both("reset", "-q", "--hard", "start~1"); t("merge", V, "signed"); back(t); t.both("reset", "-q", "--hard", "start~1"); t("merge", V, "plain"); back(t)
    t.both("checkout", "-q", "--orphan", "fresh"); t.both("rm", "-rfq", "."); t("merge", V, "plain"); t("merge", V, "signed"); t.both("checkout", "-q", "-f", "main"); t.both("branch", "-D", "fresh")
    for a in (["-S", "plain"], ["-Sbob@example.com", "plain"], ["--gpg-sign", "--no-ff", "signed"], ["-S", "--no-gpg-sign", "plain"], ["-Snobody", "plain"], ["-S", "bobs", "plain"], ["vs"], ["-S", "vs"], ["-m", "msg", "vs"], ["vs", "vb"], ["vp", "vb"], ["vp"], ["evil"], ["vssh"], ["--log", "vs"], ["--squash", "vs"], ["-S", "vs", "vb"], ["-s", "ours", "vs"]):
        t(*SSH, "merge", *a); t(*SSH, *MSG, state=False); t("log", "-1", "--format=%G? %GS", state=False); back(t)
    for s in (["commit.gpgSign=true"], ["gpg.program=false"], ["gpg.program=/no/x"], ["gpg.program=nope", "commit.gpgSign=true"]): t(*[y for x in s for y in ("-c", x)], "merge", "vs"); t(*MSG, state=False); back(t)
    t("merge", "vssh"); t(*MSG, state=False); back(t); t("merge", "vs", home=NONE); t(*MSG, home=NONE, state=False); back(t)
    # Concluded by hand, with and without a signature.
    for a in ([], ["-S"], ["-c", "commit.gpgSign=true"]):
        s, o = (a, []) if a[:1] == ["-c"] else ([], a)
        t("merge", "--no-commit", "vs", "--no-ff"); t(*s, "commit", *o, "--no-edit"); t(*MSG, state=False); t("commit", "--amend", "-q", "-m", "again"); t(*MSG, state=False); back(t)
        t("merge", "--no-commit", *o, "--no-ff", "vs"); t(*s, "merge", "--continue", env={"GIT_EDITOR": "true"}); t(*MSG, state=False); back(t)
        t("merge", "--no-commit", "vs", "vb"); t(*s, "commit", *o, "--no-edit"); back(t)
    t("fmt-merge-msg", inp=f"{t.both('rev-parse', 'vs')}\t\ttag 'vs' of there\n".encode(), state=False)
    # Headers that lie about what was merged.
    t.both(*STILL, "merge", "-q", "vs"); raw = t.raw("HEAD"); P = b"mergetag object "; own = raw[raw.index(P) + len(P):][:40]
    for x in (raw.replace(P + own, P + b"1" * 40), raw.replace(P + own, P + t.both("rev-parse", "HEAD~1").encode()), raw.replace(b"mergetag object", b"mergetag objekt"), raw.replace(b"\n tag vs\n", b"\n tag\n"), raw.replace(b"\n tag vs\n", b"\n tag v s\n"), raw.replace(b" the tag", b" another"), re.sub(rb"\n -----BEGIN PGP(.|\n)*?END PGP.*", b"", raw, count=1)):
        i = t.put(x)
        for a in (MSG[:-1], ["log", "-1", "--graph", "--oneline", "--show-signature", "--color=always"]): t(*a, i, state=False)
    back(t)
if section("sequence"):
    t = Pair(); t.both("config", "advice.detachedHead", "false"); t.key(); t.commit("base", q="1\n"); t.both("branch", "start"); t.commit("c1", c1="1\n"); t.commit("c2", q="2\n"); t.commit("c3", c3="1\n"); t.both("branch", "far"); t.both("reset", "-q", "--hard", "start"); t.commit("mine", q="x\n"); t.both("branch", "-f", "start")
    ED = {"GIT_EDITOR": "true"}; ALL = ["log", "-8", "--format=%G? %GS %s"]
    def opts(d): p = d + "/.git/sequencer/opts"; return open(p).read() if os.path.exists(p) else None
    def fix(n="q", x="both\n"): t.write(n, x); t.both("add", n)
    def seen(name):
        t(*ALL, state=False); check(opts(t.g) == opts(t.b), name, "options", opts(t.g), opts(t.b))
        for x in ("gpg_sign_opt", "author-script", "done", "git-rebase-todo"): u, v = [open(f"{d}/.git/rebase-merge/{x}").read() if os.path.exists(f"{d}/.git/rebase-merge/{x}") else None for d in (t.g, t.b)]; check(u == v, name, x, u, v)
    conf = ("-c", "commit.gpgSign=true"); ways = [((), ["-S"]), ((), ["-Sbob@example.com"]), (conf, []), (conf, ["--no-gpg-sign"]), (conf, ["-Sbob@example.com"]), ((), [])]
    for s, o in ways:
        for a in (["cherry-pick", *o, "far"], ["cherry-pick", *o, "-x", "-s", "far", "far~2"], ["cherry-pick", *o, "-e", "far"], ["cherry-pick", "--ff", *o, "far"], ["cherry-pick", "-n", *o, "far"], ["revert", *o, "--no-edit", "HEAD"], ["revert", *o, "HEAD"]): t(*s, *a, env=ED); seen(a); back(t)
        for c in ((), conf):
            t(*s, "cherry-pick", *o, "-x", "-X", "patience", "--strategy=ort", "--allow-empty", "start..far"); seen("pick " + str(o)); fix(); t(*c, "cherry-pick", "--continue", env=ED); seen("picked " + str(o)); back(t)
            for b in (["rebase", *o, "far"], ["rebase", "-i", *o, "far~3"], ["rebase", "-f", *o, "start~1"]):
                t(*s, *b, env=ED, err=False); seen(b)
                if os.path.exists(t.g + "/.git/rebase-merge"): fix(); t(*c, "rebase", "--continue", env=ED, err=False); seen("continue " + str(b))
                back(t)
    t("cherry-pick", "-S", "far~1"); t("cherry-pick", "--skip"); back(t)
    # The first ones are where they should be: are they made anew?
    t.both("reset", "-q", "--hard", "far"); t.both("branch", "-f", "start"); base = "far~3"
    for a in (["rebase", "-S", base], ["-c", "commit.gpgsign=true", "rebase", base], ["rebase", "-i", "-S", base], ["rebase", "-S", "--force-rebase", base], ["rebase", "-S", "--root"], ["rebase", "-S", "-x", "true", base], ["rebase", "--signoff", "-S", base], ["rebase", "-S", "--onto", base, "far~2"]): t(*a, env=ED, err=False); seen(a); back(t)
    for o in (["-S"], []):
        for script in ("s/^pick/reword/", "s/^pick/edit/", "2s/^pick/squash/", "2,3s/^pick/fixup/", "2d", "1s/^pick/break\\npick/"):
            t("rebase", "-i", *o, base, env={**ED, "GIT_SEQUENCE_EDITOR": f"sed -i '{script}'"}, err=False); seen(script)
            for _ in range(4):
                if not os.path.exists(t.g + "/.git/rebase-merge"): break
                t("rebase", "--continue", env=ED, err=False); seen("on " + script)
            back(t)
    for a in (["cherry-pick", "-S", "start~1~1"], ["rebase", "-f", "-S", base], ["revert", "-S", "--no-edit", "HEAD"], ["revert", "-S", "--edit", "HEAD"], ["rebase", "-i", "-S", "-x", "true", base]):
        for p in ("false", "/no/x"): t("-c", "gpg.program=" + p, *a, env=ED, err=False); seen(a); back(t)
    t.both("checkout", "-q", "-b", "m", base); t.commit("on m", mm="1\n"); t.both("tag", "-a", "-m", "t", "vm0"); t.both(*STILL, "tag", "-s", "-m", "t", "vm"); t.both("checkout", "-q", "main"); t.both(*STILL, "merge", "-q", "vm"); t.commit("after", af="1\n"); t.both("branch", "-f", "start")
    for a in (["rebase", "-r", "-S", "-f", base], ["rebase", "-r", "-f", base], ["revert", "-S", "-m", "1", "--no-edit", "HEAD~1"], ["cherry-pick", "-S", "-m", "1", "HEAD~1"]): t(*a, env=ED, err=False); seen(a); t(*MSG[:-1], "HEAD~1", state=False); back(t)
    t.write("q", "stashed\n"); t(*conf, "stash"); t("log", "-1", "--format=%G?", "stash", state=False)
if section("am"):
    t = Pair(); branches(t); t.both("branch", "start"); t.both("format-patch", "-q", "-o", "../m", "signed~1..signed"); t.both("format-patch", "-q", "--start-number", "2", "-o", "../m", "bobs~1..bobs"); m = ["../m/0001-signed.patch", "../m/0002-bobs.patch"]
    ALL = ["log", "-3", "--format=%G? %GS %s"]
    for s, o in (((), ["-S"]), ((), ["-Sbob@example.com"]), ((), ["--gpg-sign"]), (("-c", "commit.gpgSign=true"), []), (("-c", "commit.gpgSign=true"), ["--no-gpg-sign"]), ((), ["-Snobody"]), (("-c", "gpg.program=false"), ["-S"])):
        t(*s, "am", *o, *m); t(*ALL, state=False); back(t); t.commit("in the way", signed="9\n"); t(*s, "am", *o, *m); t.write("signed", "8\n"); t.both("add", "."); t(*s, "am", "--continue", *o); t(*ALL, state=False); back(t)
if section("pull"):
    t = Pair(); branches(t); t.both("branch", "start"); t.both("config", "pull.rebase", "false")
    for a in (["--verify-signatures", ".", "signed"], ["--verify-signatures", ".", "plain"], ["-S", ".", "plain"], ["-Sbob@example.com", "--no-ff", ".", "signed"], [".", "tag", "vs"], [".", "tag", "vssh"], ["-S", "--rebase", ".", "plain"], ["--rebase", "--verify-signatures", ".", "plain"], ["-S", "--no-gpg-sign", ".", "plain"]):
        t(*SSH, "pull", *a, err=False); t(*SSH, *MSG, state=False); t("log", "-2", "--format=%G? %GS", state=False); back(t)
if section("cross"):
    # With the clock as it is: ours for git, git's for us, and no changed byte passes.
    r = random.Random(7); rows = [("openpgp", "alice@example.com"), ("openpgp", "bob@example.com"), ("x509", "x509@example.com"), ("ssh", K + "/a")]
    d = T + "/cross"; os.makedirs(d); sh("git", ["init", "-q", "-b", "main"], d); sh("git", ["config", "gpg.ssh.allowedSignersFile", ALLOWED], d); sh("git", ["commit", "-q", "--allow-empty", "-m", "base"], d)
    grade = lambda p, i: (lambda x: (x.stdout, sh(p, ["verify-commit", i], d).returncode))(sh(p, ["log", "-1", "--format=%G?|%GS|%GK|%GF|%GT", i], d))
    for fmt, key in rows:
        for by, other in ((B, "git"), ("git", B)):
            c = ["-c", "gpg.format=" + fmt, "-c", "user.signingkey=" + key]; x = sh(by, [*c, "commit", "-q", "--allow-empty", "-S", "-m", f"{fmt} by {by}"], d, b""); check(x.returncode == 0, fmt, by, x.stderr)
            raw = sh("git", ["cat-file", "commit", "HEAD"], d).stdout; u, v = grade("git", "HEAD"), grade(B, "HEAD"); check(u == v and u[0].startswith(b"G") and u[1] == 0, fmt, key, by, u, v)
            check([l.split(b" ")[0] for l in raw.split(b"\n")[:5]] == [b"tree", b"parent", b"author", b"committer", b"gpgsig"], "headers", raw); check(sh("git", ["hash-object", "-t", "commit", "--stdin"], d, raw).returncode == 0, "git's checks")
            x = sh(by, [*c, "tag", "-f", "-s", "-m", "m", "v"], d, b""); check(x.returncode == 0, "tag", x.stderr); check(sh(other, ["verify-tag", "v"], d).returncode == 0, "verify-tag", fmt, by)
            for n in range(6 if QUICK else 60):
                z = bytearray(raw); i = r.randrange(48 if n % 2 else raw.index(b"gpgsig"), len(z)); z[i] ^= 1 << r.randrange(7)
                if 10 in (z[i], raw[i]) or bytes(z).count(b"\0"): continue
                i = sh("git", ["hash-object", "-t", "commit", "-w", "--literally", "--stdin"], d, bytes(z)).stdout.decode().strip(); u, v = grade("git", i), grade(B, i)
                # Letters that carry nothing (the last bits before `=`, the comment lines) may change without harm; git is the judge.
                # A commit whose other headers are damaged is refused by our `log`, which git shows all the same.
                torn = bytes(z).split(b"gpgsig")[0] != raw.split(b"gpgsig")[0] and v[0] == b"" and v[1] != 0 and u[1] != 0
                check(u == v or torn, "changed", fmt, by, bytes(z), u, v)
                if bytes(z).split(b"gpgsig")[0] != raw.split(b"gpgsig")[0]: check(v[1] != 0 and not v[0].startswith((b"G", b"U")), "a changed commit passes", bytes(z), v)
    # The small program of the package.
    if os.path.exists(H + "/work/sign/sign") or "--no-build" not in sys.argv:
        L = H + "/work/sign/sign"
        if "--no-build" not in sys.argv: p = subprocess.run(["blood", "build", "bgit.sign.main", "--db", H + "/work/sign/db", "-o", L], cwd=H, capture_output=True); check(p.returncode == 0, "build", p.stderr[-2000:])
        u = sh("git", ["cat-file", "commit", "main~8"], d).stdout; open(d + "/c", "wb").write(u); x = sh(L, ["sign-commit", "c", "bob@example.com"], d); check(x.returncode == 0 and b"\ngpgsig " in x.stdout, x); open(d + "/s", "wb").write(x.stdout); y = sh(L, ["check-commit", "s"], d); check(y.returncode == 0 and y.stdout.startswith(b"G ultimate"), y); check(sh(L, ["check-commit", "c"], d).returncode == 1, "unsigned")
check(not [x for x in os.listdir(T + "/tmp") if "bgit" in x], "files left", os.listdir(T + "/tmp"))
print(" ".join(f"{k}:{v}" for k, v in group.items())); print(f"sign{' (quick)' if QUICK else ''}: {checks - fails} passed, {fails} failed"); sys.exit(1 if fails else 0)
