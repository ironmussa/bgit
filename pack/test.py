#!/usr/bin/env python3
"""Packs written by bgit.pack, read and checked by git."""
import os, random, shutil, subprocess, sys
QUICK = "--quick" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BIN = f"{ROOT}/bin/pack"; WORK = f"{ROOT}/work/pack/t"
for k in [k for k in os.environ if k.startswith("GIT_")]: del os.environ[k]
ENV = dict(os.environ, HOME=WORK, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", LC_ALL="C", GIT_AUTHOR_NAME="a", GIT_AUTHOR_EMAIL="a@x", GIT_COMMITTER_NAME="a", GIT_COMMITTER_EMAIL="a@x", GIT_CEILING_DIRECTORIES=WORK)
passed, failed, clock = 0, 0, 1700000000
rnd = random.Random(4)


def check(ok, *why):
    global passed, failed
    if ok: passed += 1
    else: failed += 1; print("FAIL", *[str(w)[:500] for w in why], flush=True)
    return ok


def run(*c, cwd=WORK, inp=b"", ok=False):
    global clock
    clock += 60
    p = subprocess.run(c, cwd=cwd, input=inp, capture_output=True, env=dict(ENV, GIT_AUTHOR_DATE=f"{clock} +0000", GIT_COMMITTER_DATE=f"{clock} +0000"), timeout=600)
    if ok and p.returncode: sys.exit(f"setup: {c} {p.stderr}")
    return p


def git(d, *a, inp=b""): return run("git", "-C", d, *a, inp=inp, ok=True).stdout.decode().strip()


def objects(d, revs): return {l.split()[0] for l in git(d, "rev-list", "--objects", *revs).splitlines()}


def look(name, d, pack, want, thin_in=None, depth=50, whole=False):
    """git must read the pack, find these objects and no long chains. Gives the number of deltas."""
    q = f"{WORK}/look"; shutil.rmtree(q, ignore_errors=True); os.makedirs(q)
    if thin_in is None:
        open(q + "/p.pack", "wb").write(pack); p = run("git", "index-pack", *(["--strict"] if whole else []), q + "/p.pack")
    else:
        run("git", "init", "-q", "--bare", q + "/r", ok=True); run("git", "-C", d, "push", "-q", q + "/r", *[f"{h}:refs/heads/h{i}" for i, h in enumerate(thin_in)], ok=True)
        p = run("git", "-C", q + "/r", "index-pack", "--fix-thin", "--strict", "--stdin", inp=pack)
    if not check(p.returncode == 0, name, p.stderr): return 0
    if thin_in is not None:
        n = int.from_bytes(pack[8:12], "big")
        return check(n == len(want), name, "objects", n, len(want)) and all(check(run("git", "-C", q + "/r", "cat-file", "-e", i).returncode == 0, name, i) for i in list(want)[:40])
    v = run("git", "verify-pack", "-v", q + "/p.idx").stdout.decode().splitlines()
    rows = [l.split() for l in v if len(l) > 40 and l[40] == " "]
    check({r[0] for r in rows} == want and len(rows) == len(want), name, "objects", len(rows), len(want))
    chains = [int(r[5]) for r in rows if len(r) > 5]
    check(max(chains, default=0) <= depth, name, "depth", max(chains, default=0))
    return len(chains)


def pack(d, revs, *o): return run(BIN, "--revs", "--stdout", *o, cwd=d, inp="".join(r + "\n" for r in revs).encode())


def make(name, commits):
    d = f"{WORK}/{name}"; run("git", "init", "-q", "-b", "main", d, ok=True); git(d, "config", "gc.auto", "0")
    os.makedirs(d + "/dir/sub"); text = {}
    for i in range(commits):
        for _ in range(rnd.randrange(1, 4)):
            f = rnd.choice(["a.c", "b.txt", "dir/x y.c", "dir/sub/deep", "dir/sub/other", "big"]); t = text.setdefault(f, [str(rnd.random()) for _ in range(400 if f == "big" else 60)])
            for _ in range(rnd.randrange(1, 6)): t[rnd.randrange(len(t))] = str(rnd.random())
            open(f"{d}/{f}", "w").write("\n".join(t))
        if i % 7 == 3: open(f"{d}/bin{i}", "wb").write(rnd.randbytes(rnd.choice([0, 1, 49, 50, 5000, 70000])))
        git(d, "add", "-A"); git(d, "commit", "-qm", f"c{i}")
        if i % 9 == 5: git(d, "tag", "-am", "t", f"v{i}")
        if i == commits // 2: git(d, "branch", "old"); git(d, "checkout", "-qb", "side", "HEAD~3")
        if i == commits // 2 + 3: git(d, "checkout", "-q", "main"); git(d, "merge", "-q", "-X", "ours", "-m", "m", "side")
    git(d, "tag", "-am", "tt", "vv", git(d, "tag").split()[0]); git(d, "tag", "blob", "HEAD:a.c")
    return d


def main():
    shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
    for x in ("pack", "indexpack"):
        if "--no-build" not in sys.argv and subprocess.run(["blood", "build", f"bgit.{x}.main", "-o", f"{ROOT}/bin/{x}"], cwd=ROOT, stdout=subprocess.DEVNULL).returncode: sys.exit("build failed")
    d = make("r", 25 if QUICK else 80)
    everything = git(d, "for-each-ref", "--format=%(refname)").split()
    for stage in ("loose", "packed", "two packs", "loose, one pack and long chains"):
        if stage == "packed": git(d, "repack", "-adq")
        if stage == "two packs":
            for i in range(6): open(d + "/a.c", "a").write(f"\nmore {i}"); git(d, "commit", "-qam", "m")
            git(d, "repack", "-dq"); git(d, "commit", "-q", "--allow-empty", "-m", "loose")
        if stage.endswith("chains"): git(d, "repack", "-adfq", "--depth=200", "--window=30")
        full = objects(d, everything)
        for o in ([], ["--delta-base-offset"], ["--no-reuse-delta"], ["--no-reuse-object", "--delta-base-offset"], ["--depth=3"], ["--window=0"], ["--depth=0"], ["--compression=0"], ["--threads=1", "--window=50", "--no-reuse-delta"], ["--depth=1", "--no-reuse-delta", "--delta-base-offset"]):
            p = pack(d, everything, *o); depth = int(next((x[8:] for x in o if x.startswith("--depth")), 50))
            if not check(p.returncode == 0, stage, o, p.stderr): continue
            n = look(f"{stage} {o}", d, p.stdout, full, depth=depth, whole=True)
            check((n > 20) == (depth > 0 and not (o == ["--window=0"] and stage == "loose")), stage, o, "deltas", n)
            if o == ["--no-reuse-delta"]:
                g = run("git", "pack-objects", "--revs", "--stdout", "-q", "--no-reuse-delta", cwd=d, inp="\n".join(everything).encode()).stdout
                check(len(p.stdout) < len(g) * 1.1, stage, "size", len(p.stdout), len(g))
        for revs in (["main", "^old"], ["main", "^main~1"], ["side", "^main"], ["main", "^side", "^old"], ["vv", "^main~3"], ["main", "^main"], ["blob"], ["blob", "^main~5"], ["main~5^{tree}"], ["main", "--not", "side"], ["old..main"]):
            want = objects(d, revs); small = pack(d, revs, "--delta-base-offset")
            if check(small.returncode == 0, stage, revs, small.stderr): look(f"{stage} {revs}", d, small.stdout, want)
            thin = pack(d, revs, "--thin", "--delta-base-offset"); have = [git(d, "rev-parse", r[1:]) for r in revs if r[0] == "^"]
            if check(thin.returncode == 0 and len(thin.stdout) <= len(small.stdout) + 200, stage, revs, "thin", thin.stderr, len(thin.stdout), len(small.stdout)) and have: look(f"{stage} thin {revs}", d, thin.stdout, want, thin_in=have)
        ids = rnd.sample(sorted(full), 30)
        p = run(BIN, "--stdout", cwd=d, inp="".join(f"{i} some path\n" for i in ids + ids[:3]).encode()); look(f"{stage} list", d, p.stdout, set(ids))
        os.makedirs(WORK + "/out", exist_ok=True)
        p = run(BIN, "--revs", WORK + "/out/pack", cwd=d, inp="\n".join(everything).encode()); name = f"{WORK}/out/pack-{p.stdout.decode().strip()}"
        if check(p.returncode == 0 and os.path.exists(name + ".pack"), stage, "save", p):
            mine = open(name + ".idx", "rb").read(); run("git", "index-pack", "-o", WORK + "/out/again.idx", name + ".pack", ok=True)
            check(mine == open(WORK + "/out/again.idx", "rb").read(), stage, "the index is git's"); check(os.stat(name + ".pack").st_mode & 0o777 == 0o444 and not [x for x in os.listdir(WORK + "/out") if "tmp" in x], stage, "mode and litter"); os.unlink(WORK + "/out/again.idx")
    # Bad input and damage.
    for inp, o in ((b"junk\n", ["--stdout"]), (b"1" * 40 + b"\n", ["--stdout"]), (b"nothing\n", ["--revs", "--stdout"]), (b"", []), (b"", ["--stdout", "x"]), (b"", ["--what", "--stdout"])):
        p = run(BIN, *o, cwd=d, inp=inp); check(p.returncode == 128 and p.stderr and not p.stdout, "bad input", inp, o, p)
    p = run(BIN, "--stdout", cwd=d); look("empty", d, p.stdout, set())
    k = [f for f in os.listdir(d + "/.git/objects/pack") if f.endswith(".pack")][0]; k = d + "/.git/objects/pack/" + k; good = open(k, "rb").read(); os.chmod(k, 0o644); wrong = 0
    for i in range(20 if QUICK else 120):
        b = bytearray(good); b[rnd.randrange(12, len(b) - 20)] ^= 1 << rnd.randrange(8); open(k, "wb").write(b); p = pack(d, everything); wrong += p.returncode == 128
        check(p.returncode in (0, 128) and (p.returncode or look("damage", d, p.stdout, full) >= 0), "damage", p.returncode, p.stderr)
    check(wrong >= (18 if QUICK else 110), "damage is found", wrong); open(k, "wb").write(good)
    # A pack that is indexed while it grows gives the same index, or the same refusal, as a whole one; and it knows when nothing is missing.
    IX = f"{ROOT}/bin/indexpack"; x = WORK + "/grow"; os.makedirs(x)
    def grow(name, data, step, closed=None):
        open(x + "/p", "wb").write(data)
        for f in ("a", "b"):
            if os.path.exists(f"{x}/{f}"): os.unlink(f"{x}/{f}")
        g, w = run(IX, "--grow", x + "/a", x + "/p", str(step)), run(IX, "--idx", x + "/b", x + "/p")
        same = g.returncode == w.returncode and (w.returncode or open(x + "/a", "rb").read() == open(x + "/b", "rb").read())
        check(same and g.returncode in (0, 1) and (closed is None or g.stdout == (b"closed\n" if closed else b"open\n")), "growing", name, step, g, w)
    whole = pack(d, everything, "--delta-base-offset").stdout; part = pack(d, ["main", "^main~4"]).stdout; refd = run("git", "pack-objects", "--revs", "--stdout", "-q", cwd=d, inp="\n".join(everything).encode()).stdout
    for step in (1000, 7777, 100000, 1 << 30): grow("whole", whole, step, True); grow("ref-deltas", refd, step, True); grow("part", part, step, False)
    if not QUICK: grow("byte by byte", part, 1, False)
    for i in range(20 if QUICK else 200):
        b = bytearray(rnd.choice([whole, refd, part])); k = rnd.randrange(len(b)); b[k] ^= 1 << rnd.randrange(8)
        if i % 4 == 0: del b[k:]
        grow("damaged", bytes(b), rnd.choice([3000, 20000, 90000]))
    if not QUICK:
        big = os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git"; want = objects(big, ["HEAD~1500..HEAD"]); p = pack(big, ["HEAD~1500..HEAD"], "--delta-base-offset", "--no-reuse-delta"); q = f"{WORK}/big.pack"; open(q, "wb").write(p.stdout)
        r = run("git", "index-pack", q); check(r.returncode == 0 and int.from_bytes(p.stdout[8:12], "big") == len(want), "git.git", r.stderr[:300])
    print("passed", passed, "failed", failed); sys.exit(failed > 0)


main()
