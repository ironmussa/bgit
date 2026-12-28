import glob, hashlib, os, random, shutil, struct, subprocess, sys, time, zlib
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = H + "/work/indexpack"
GIX = os.environ.get("GIX", "/home/claude/src/gitoxide/target/release/gix"); GITPACKS = os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git"
OURS = [f"{H}/bin/indexpack"]
shutil.rmtree(T, ignore_errors=True); os.makedirs(T); random.seed(11)
ENV = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_CEILING_DIRECTORIES": H, "RUST_BACKTRACE": "0",
       **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "a"), ("EMAIL", "a@example.com"), ("DATE", "1700000000 +0000"))}}
def run(*c, inp=None, env={}, cwd=T, ok=False):
    p = subprocess.run(c, input=inp, capture_output=True, cwd=cwd, env={**ENV, **env}, timeout=900)
    if ok and p.returncode: sys.exit(f"setup failed: {c}: {p.stderr.decode()}")
    return p
read = lambda f: open(f, "rb").read()
fails = []; runs = 0; cases = 0; tally = {}
def bad(*m): fails.append(m); print("FAIL", *m, flush=True)

def rows(x):
    n = struct.unpack(">I", x[1028:1032])[0]; return x[:1032], x[-40:-20], sorted((x[1032 + 20 * i:1052 + 20 * i], x[1032 + 20 * n + 4 * i:][:4], x[1032 + 24 * n + 4 * i:][:4]) for i in range(n))
def check(name, pack, want=None, threads=(1, 2), env={}, giargs=(), bundle=True, OURS=OURS):
    """Every program must agree with git or gix on the verdict, and with git (else gix) on every byte of the index."""
    global runs, cases
    cases += 1
    gi, gd = T + "/git.idx", T + "/gixout"
    for f in (gi, T + "/out.idx"):
        if os.path.exists(f): os.remove(f)
    shutil.rmtree(gd, ignore_errors=True)
    g = run("git", "index-pack", "--no-rev-index", *giargs, "-o", gi, pack); x = run(GIX, "--no-verbose", "free", "pack", "index", "create", "-p", pack, gd)
    v = {g.returncode == 0, x.returncode == 0}
    key = ("git ok" if g.returncode == 0 else "git rejects") + (", gix ok" if x.returncode == 0 else ", gix rejects"); tally[key] = tally.get(key, 0) + 1
    if want is not None and v != {want}: print("note:", name, key)
    if len(v) == 2: print("note: git and gix disagree on", name, "->", key, g.stderr.decode().strip()[:90], "|", x.stderr.decode().strip()[-90:].replace("\n", " "))
    # Git refuses a ref-delta whose base is in the pack twice; gix accepts it, with equal ids in its own order.
    loose = g.returncode != 0 and b"duplicate base" in g.stderr
    same = (lambda a, b: rows(a) == rows(b)) if loose else (lambda a, b: a == b)
    if loose: print("   (compared up to the order of equal ids:", name + ")")
    xi = glob.glob(gd + "/*.idx"); ref = read(gi) if g.returncode == 0 else read(xi[0]) if xi else None
    if xi and g.returncode == 0 and read(xi[0]) != ref and not giargs: print("note: git's and gix's idx differ on", name)
    for b in OURS:
        for t in threads:
            runs += 1
            r = run(b, "--idx", T + "/out.idx", pack, str(t), env=env); w = f"{name}: {b[-2:]} t{t}"
            if r.returncode not in (0, 1): bad(w, "crash", r.returncode, r.stderr[:200])
            elif r.returncode and not r.stderr.startswith(b"error: "): bad(w, "no clean error", r.stderr[:200])
            elif (r.returncode == 0) not in v: bad(w, "verdict", r.returncode, r.stderr[:200], key)
            elif r.returncode == 0:
                if not same(read(T + "/out.idx"), ref): bad(w, "idx differs")
                os.remove(T + "/out.idx")
            elif os.path.exists(T + "/out.idx"): bad(w, "left an idx after an error")
            if not bundle: continue
            od = T + "/ours/dir"; shutil.rmtree(T + "/ours", ignore_errors=True)
            runs += 1
            r2 = run(b, pack, od, str(t), env=env)
            if r2.returncode != r.returncode: bad(w, "the two modes disagree", r.returncode, r2.returncode, r2.stderr[:200])
            mine = sorted(os.listdir(od)) if os.path.isdir(od) else []
            if r2.returncode: 
                if mine: bad(w, "files left after an error", mine)
            elif x.returncode == 0 and not giargs:
                if mine != sorted(os.listdir(gd)): bad(w, "file names", mine, os.listdir(gd))
                if not loose and r2.stdout != x.stdout and (not xi or read(xi[0]) == ref): bad(w, "stdout", r2.stdout, x.stdout)
                for f in mine:
                    a, c = f"{od}/{f}", f"{gd}/{f}"
                    if os.path.exists(c):
                        if os.stat(a).st_mode != os.stat(c).st_mode: bad(w, "mode of", f)
                        if not same(read(a), ref) if f.endswith(".idx") else read(a) != read(c): bad(w, "content of", f)
    return g.returncode == 0

# ---- packs written by hand
def varint(kind, size):
    c = kind << 4 | size & 15; size >>= 4; o = b""
    while size: o += bytes([c | 128]); c = size & 127; size >>= 7
    return o + bytes([c])
def ofs(n):
    o = [n & 127]; n >>= 7
    while n: n -= 1; o.insert(0, 128 | n & 127); n >>= 7
    return bytes(o)
def leb(n):
    o = b""
    while n > 127: o += bytes([n & 127 | 128]); n >>= 7
    return o + bytes([n])
def oid(kind, d): return hashlib.sha1(b"%s %d\0" % ({1: b"commit", 2: b"tree", 3: b"blob", 4: b"tag"}[kind], len(d)) + d).digest()
def delta(base, add): # whole base, then `add`
    o = leb(len(base)) + leb(len(base) + len(add)); p = 0
    while p < len(base): n = min(0xffff, len(base) - p); o += b"\xbf" + struct.pack("<IH", p, n); p += n
    for i in range(0, len(add), 127): o += bytes([len(add[i:i + 127])]) + add[i:i + 127]
    return o
class Pack:
    def __init__(s, version=2): s.b = b""; s.n = 0; s.v = version; s.off = []
    def add(s, kind, d, ref=None, level=6, head=None, z=None):
        here = 12 + len(s.b); s.off.append(here); s.n += 1
        s.b += (head or varint(kind, len(d))) + (ofs(here - ref) if kind == 6 else ref if kind == 7 else b"") + (z or zlib.compress(d, level)); return here
    def done(s, n=None): b = b"PACK" + struct.pack(">II", s.v, s.n if n is None else n) + s.b; return b + hashlib.sha1(b).digest()
def save(name, b): p = f"{T}/{name}.pack"; open(p, "wb").write(b); return p
fix = lambda b: b[:-20] + hashlib.sha1(b[:-20]).digest()

MBLES = os.environ.get("SHA_MBLES", "/home/claude/spike/verify/sha-mbles-1.bin")
if os.path.exists(MBLES) and run(OURS[0], "--sha1", MBLES).returncode != 1: bad("collision not detected")
for k in (0, 1, 55, 56, 63, 64, 65, 100000):
    f = save("raw", os.urandom(k))
    for b in OURS:
        if run(b, "--sha1", f).stdout.decode().strip() != hashlib.sha1(read(f)).hexdigest(): bad("sha1", k, b)

print("== packs of real repositories", flush=True)
# QUICK=1 skips the 330 MB pack, which takes most of the time.
for g in (GITPACKS, "/home/claude/src/gitoxide/.git", "/home/claude/src/blood/.git")[bool(os.environ.get("QUICK")):]:
    for p in sorted(glob.glob(g + "/objects/pack/*.pack")):
        check(os.path.basename(p), p, True)
        for keep in ("0", "4000"): check(f"{os.path.basename(p)} keep {keep} MB", p, True, env={"INDEXPACK_KEEP_MB": keep}, bundle=False, threads=(2,), OURS=OURS)

print("== packs made by git", flush=True)
W = T + "/w"; run("git", "init", "-q", W, ok=True)
def commit(msg): run("git", "add", "-A", cwd=W, ok=True); run("git", "commit", "-q", "-m", msg, cwd=W, ok=True)
text = [("line %d %s\n" % (i, hashlib.md5(b"%d" % i).hexdigest())) for i in range(3000)]
open(W + "/empty", "w").close(); os.makedirs(W + "/dir/sub")
for r in range(25):
    text[random.randrange(3000)] = f"changed {r}\n"; open(W + "/big.txt", "w").write("".join(text)); open(W + f"/dir/sub/f{r}", "w").write("".join(text[r * 9:r * 9 + 40]))
    open(W + "/bin", "wb").write(random.randbytes(30000 + r)); commit(f"c{r}")
run("git", "tag", "-a", "-m", "a tag", "v1", cwd=W, ok=True)
def gitpack(name, *a, revs="HEAD\nv1\n"): p = save(name, run("git", "pack-objects", "-q", "--stdout", *a, inp=revs.encode(), cwd=W, ok=True).stdout); return p
small = gitpack("ofs", "--revs", "--delta-base-offset", "--depth=50"); refp = gitpack("ref", "--revs", "--depth=50", "--window=20")
check("ofs-delta", small, True); check("ref-delta", refp, True)
check("ref-delta keep 0", refp, True, env={"INDEXPACK_KEEP_MB": "0"}); check("ofs-delta keep 0", small, True, env={"INDEXPACK_KEEP_MB": "0"})
check("undeltified", gitpack("plain", "--revs", "--window=0"), True); check("stored zlib", gitpack("stored", "--revs", "--compression=0"), True)
check("thin", gitpack("thin", "--revs", "--thin", "--delta-base-offset", revs="HEAD\n^HEAD~3\n"), False); check("thin, ref", gitpack("thin2", "--revs", "--thin", revs="HEAD\n^HEAD~3\n"), False)
for o in ("HEAD:empty", "v1", "HEAD", "HEAD^{tree}", "HEAD:big.txt"):
    i = run("git", "rev-parse", o, cwd=W, ok=True).stdout.decode(); check("single " + o, gitpack("single", revs=i), True)
z = gitpack("zero", revs=""); check("zero objects", z, True)
for l in (0, 12, 100, 5000, 10**6): # the 64-bit table, without needing a huge pack
    check(f"64-bit offsets above {l}", small, True, env={"INDEXPACK_OFF32_LIMIT": str(l)}, giargs=(f"--index-version=2,{l}",), bundle=False)
gref = save("gitref", run("git", "--git-dir", GITPACKS, "pack-objects", "-q", "--stdout", "--revs", inp=b"HEAD\n^HEAD~3000\n", ok=True).stdout); check("ref-deltas of git.git", gref, True)
print(f"   ({struct.unpack('>I', read(gref)[8:12])[0]} objects)")

print("== packs made by hand", flush=True)
R = random.randbytes; base = R(5000)
def make(f, v=2): p = Pack(v); f(p); return p
def dup(p):
    for i in range(3): p.add(3, base); p.add(1, b"x%d" % i)
    p.add(6, delta(base, b"abc"), p.off[0]); p.add(6, delta(base, b"abc"), p.off[2]); p.add(7, delta(base, b"q"), oid(3, base)); p.add(3, base + b"abc"); p.add(7, delta(base + b"abc", b"r"), oid(3, base + b"abc"))
def dupbase(p): # two deltas build the same object, on which ref-deltas wait
    p.add(7, delta(base + b"abc", b"r"), oid(3, base + b"abc")); p.add(3, base); p.add(3, base + b"0")
    for i in (1, 1, 1): p.add(6, delta(base, b"abc"), p.off[i])
    p.add(7, delta(base + b"abc", b"s"), oid(3, base + b"abc"))
def chain(back, n=400, by=7):
    def f(p):
        ds = [base]; k = [oid(3, base)]
        for i in range(n): ds.append(ds[-1] + b"%d" % i if i % 7 else base[i + 1:]); k.append(oid(3, ds[-1]))
        items = [(3, base, None)] + [(by, delta(ds[i], ds[i + 1][len(ds[i]):]) if i % 7 else leb(len(ds[i])) + leb(len(ds[i + 1])) + b"".join(bytes([len(ds[i + 1][j:j + 127])]) + ds[i + 1][j:j + 127] for j in range(0, len(ds[i + 1]), 127)), k[i]) for i in range(n)]
        for kind, d, r in (items[::-1] if back else items): p.add(kind, d, r)
    return f
def plaindup(p): # no ref-delta, so that git accepts it
    for i in range(40): p.add(3, base); p.add(6, delta(base, b"abc"), p.off[0]); p.add(3, base + b"abc"); p.add(1, b"x%d" % (i % 3))
def cycle(p): p.add(3, base); p.add(7, delta(b"aaaa", b"b"), oid(3, b"aaaab" * 2)); p.add(7, delta(b"aaaa", b"c"), b"\x11" * 20)
def many(p):
    for i in range(70000): p.add(3, b"%d" % i, level=1)
def mixed(p): # ref-deltas on ofs-deltas on ref-deltas, before and after their bases
    d1, d2, d3 = base + b"1", base + b"1" + b"2", base + b"1" + b"2" + b"3"
    p.add(7, delta(d2, b"3"), oid(3, d2)); p.add(3, base); x = p.add(7, delta(base, b"1"), oid(3, base)); p.add(6, delta(d1, b"2"), x); p.add(7, delta(d3, b"4"), oid(3, d3)); p.add(7, delta(d3, b"5"), oid(3, d3)); p.add(6, delta(d1, b"Z"), x)
for name, f, want in (("duplicates", dup, True), ("duplicate delta results as bases", dupbase, True), ("plain duplicates", plaindup, True), ("ref chain", chain(False), True), ("ref chain backwards", chain(True), True), ("unresolvable", cycle, False), ("70000 blobs", many, True), ("mixed deltas", mixed, True)):
    check(name, save("hand", make(f).done()), want)
check("version 3", save("v3", make(mixed, 3).done()), True); check("version 4", save("v4", make(mixed, 4).done()), False)
def one(name, want, *a, **k):
    p = Pack(); p.add(3, base); p.add(*a, **k) if a else k["f"](p); check(name, save("one", p.done()), want)
b0 = 12
one("empty blob", True, 3, b""); one("empty tree", True, 2, b""); one("delta to empty", None, 6, leb(5000) + leb(0), b0)
one("copy past the base", False, 6, leb(5000) + leb(10) + b"\xb3\xff\x13\x0a\x00", b0); one("reserved command", False, 6, leb(5000) + leb(3) + b"\x00abc", b0); one("wrong base size", False, 6, leb(4999) + leb(4) + b"\x04abcd", b0)
one("short result", False, 6, leb(5000) + leb(9) + b"\x04abcd", b0); one("long result", False, 6, leb(5000) + leb(2) + b"\x04abcd", b0); one("truncated command", False, 6, leb(5000) + leb(4) + b"\x04abc", b0); one("empty delta", False, 6, b"", b0)
one("claims 1 TB result", False, 6, leb(5000) + leb(1 << 40) + b"\x04abcd", b0); one("claims 1.9 GB result", False, 6, leb(5000) + leb(1900000000) + b"\x04abcd", b0); one("copy size 0 is 64 KiB", False, 6, leb(5000) + leb(0x10000) + b"\x80", b0)
one("base inside an entry", False, 6, delta(base, b"abc"), b0 + 3); one("base before the pack", False, 6, delta(base, b"abc"), 5); one("delta on itself", False, f=lambda p: p.add(6, delta(base, b"a"), 12 + len(p.b)))
one("kind 0", False, 0, b"abc"); one("kind 5", False, 5, b"abc"); one("header claims too much", False, 3, b"abc", head=varint(3, 4)); one("header claims too little", False, 3, b"abcd", head=varint(3, 3)); one("header claims 1 EB", False, 3, b"abc", head=varint(3, 1 << 60)); one("header claims 300 MB", False, 3, bytes(290000000), head=varint(3, 300000000), level=9)
one("long size header", None, 3, b"abc", head=b"\xb3\x80\x80\x00"); one("size header overflow", None, 3, b"abc", head=b"\xb3" + b"\x80" * 12 + b"\x00")
zz = bytearray(zlib.compress(b"hello world")); zz[-1] ^= 1; one("bad adler", False, 3, b"hello world", z=bytes(zz)); one("not zlib", False, 3, b"hello world", z=b"\x78\x9d" + zlib.compress(b"hello world")[2:]); one("ends mid-stream", False, 3, b"hello world", z=zlib.compress(b"hello world")[:-3])
w = zlib.compressobj(9, 8, 9); one("512-byte window", True, 3, b"hello world" * 99, z=w.compress(b"hello world" * 99) + w.flush())
far = R(20000) * 2; f = bytearray(zlib.compress(far)); f[0] = 0x18; f[1] = (31 - (0x1800 | f[1] & 0xe0) % 31) % 31 | f[1] & 0xe0; one("matches beyond the declared window", None, 3, far, z=bytes(f))
p = make(mixed); check("count too high", save("cnt", p.done(p.n + 1)), False); check("count too low", save("cnt", p.done(p.n - 1)), False); check("count huge", save("cnt", p.done(0xfffffffe)), False); check("count zero with data", save("cnt", p.done(0)), False)
check("junk after the trailer", save("junk", p.done() + b"junk"), None); check("junk before the trailer", save("junk", fix(p.done()[:-20] + b"junk" + bytes(20))), False)
for name, b in (("empty file", b""), ("5 bytes", b"PACK\0"), ("header only", p.done()[:12]), ("31 bytes", p.done()[:31]), ("text", b"hello " * 99), ("zero objects, bad trailer", read(z)[:-1] + b"\0")): check(name, save("bad", b), False)
# Wrong guesses of the second worker: blobs that hold whole packs, uncompressed, with entries that are valid or almost.
def nested(q, tail=b""):
    def f(p):
        for i in range(6): p.add(3, b"%d" % i + q * 9, level=0); p.add(1, b"c%d" % i); p.add(6, delta(b"%d" % i + q * 9, b"z"), p.off[-2])
    return f
inner = make(many).done()[:400000]; check("packs inside blobs", save("nest", make(nested(inner)).done()), True); check("packs inside blobs, small", save("nest", make(nested(read(small)[:300000])).done()), True)
bomb = Pack()
for i in range(300): bomb.add(3, bytes(3000000), level=9)
check("fake entries and bombs inside a blob", save("nest", make(nested(bomb.done())).done()), True, bundle=False)
check("1 GB of zeros", save("zeros", make(lambda p: p.add(3, bytes(10**9), level=9)).done()), True, bundle=False)

print("== damaged packs", flush=True)
def damage(name, src, n):
    d = read(src)
    for i in range(n):
        b = bytearray(d); at = random.randrange(0 if i % 5 == 0 else 12, len(d) - 20) if i % 7 else random.choice([0, 5, 7, 8, 11, 12, 13]); b[at] ^= 1 << random.randrange(8)
        check(f"{name}: bit flip at {at}", save("d", bytes(b)), False); check(f"{name}: bit flip at {at}, trailer fixed", save("d", fix(bytes(b))), None)
        k = random.randrange(1, len(d)); check(f"{name}: cut to {k}", save("d", d[:k]), False)
        check(f"{name}: cut to {k}, trailer fixed", save("d", d[:k] + hashlib.sha1(d[:k]).digest()), False)
        b = bytearray(d); k = random.randrange(12, len(d) - 60); b[k:k + 20] = R(20); check(f"{name}: 20 random bytes at {k}, trailer fixed", save("d", fix(bytes(b))), None)
    b = bytearray(d); b[-1] ^= 1; check(name + ": trailer", save("d", bytes(b)), False)
hand = save("mixed", make(mixed).done()); ch = save("chain", make(chain(True, 40)).done())
damage("ofs", small, 12); damage("ref", refp, 12); damage("mixed", hand, 20); damage("chain", ch, 20); damage("git.git part", gref, 4); damage("empty", z, 0)
f = read(small)
for at in random.sample(range(12, 400), 60): b = bytearray(f); b[at] ^= 1 << random.randrange(8); check(f"early bit {at}, trailer fixed", save("d", fix(bytes(b))), None, bundle=False)

if os.environ.get("BIG"):
    print("== a pack over 2 GiB", flush=True)
    B = T + "/big"; run("git", "init", "-q", "--bare", B, ok=True); ids = []
    for i in range(46): ids.append(run("git", "hash-object", "-w", "--stdin", inp=os.urandom(50_000_000) + b"%d" % i, cwd=B, ok=True).stdout)
    ids += [run("git", "hash-object", "-w", "--stdin", inp=b"small %d" % i, cwd=B, ok=True).stdout for i in range(20)]
    open(T + "/huge.pack", "wb").write(run("git", "pack-objects", "-q", "--stdout", "--window=0", "--compression=0", inp=b"".join(ids), cwd=B, ok=True).stdout); shutil.rmtree(B); del ids
    print("  ", os.path.getsize(T + "/huge.pack"), "bytes"); check("over 2 GiB", T + "/huge.pack", True, bundle=False)
print(f"{cases} packs, {runs} runs, {len(fails)} failures; reference verdicts: {tally}")
shutil.rmtree(T, ignore_errors=True)
sys.exit(bool(fails))
