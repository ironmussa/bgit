#!/usr/bin/env python3
"""Compares programs with git, byte for byte, on every repository of a directory; and gix by set of paths.
usage: cmp.py REPOS PROGRAM... ; env GIX=1 also runs gix, V=1 shows differences in full."""
import os,sys,subprocess,hashlib
R=os.path.abspath(sys.argv[1]); P=[os.path.abspath(p) for p in sys.argv[2:]]
GIX=os.environ.get("GIX_PATH", "/home/claude/src/gitoxide/target/release/gix")
def snap(p):
    h=hashlib.sha1()
    for r,ds,fs in os.walk(p):
        ds.sort(); s=os.lstat(r); h.update(repr((r,s.st_mtime_ns)).encode(errors="surrogateescape"))
        for f in sorted(fs): s=os.lstat(os.path.join(r,f)); h.update(repr((f,s.st_mtime_ns,s.st_size,s.st_ino)).encode(errors="surrogateescape"))
    return h.digest()
def lines(b): return sorted(b.split(b"\0"))
bad=0; runs=0; gd=[]; known={"filter_configured"}
names=sorted(n for n in os.listdir(R) if not n.startswith("."))
for n in names:
    d=os.path.join(R,n); home=f"{R}/.homes/{n.replace('linked_worktree_side','linked_worktree')}"
    env={"PATH":os.environ["PATH"],"HOME":home if os.path.isdir(home) else os.environ["HOME"],"LC_ALL":"C"}
    g=subprocess.run(["git","--no-optional-locks","status","--porcelain=v1","-z","--no-renames"],cwd=d,env=env,capture_output=True)
    if g.returncode: print("GIT FAILS",n,g.stderr[:200]); bad+=1; continue
    before=snap(d)
    for p in P:
        for t in ("1","2","5"):
            r=subprocess.run([p,d,t],env=env,capture_output=True); runs+=1
            if r.returncode or r.stdout!=g.stdout:
                bad+=1; print(f"DIFF {n} {os.path.basename(p)} t={t} rc={r.returncode} {r.stderr[:300]!r}"); a,b=set(lines(g.stdout)),set(lines(r.stdout)); k=None if os.environ.get("V") else 6
                print("   git only:",sorted(a-b)[:k]); print("   ours only:",sorted(b-a)[:k])
                if a==b: print("   order differs")
    if snap(d)!=before: bad+=1; print("REPOSITORY CHANGED",n)
    if os.environ.get("GIX"):
        x=subprocess.run([GIX,"-c","status.renames=false","--no-verbose","status","--no-write"],cwd=d,env=env,capture_output=True)
        # gix prints raw names, one per line; compare as text so that names with newlines still work
        want=sorted(set(l[3:] for l in g.stdout.split(b"\0") if l)); out=b"\n"+x.stdout; got=[]
        import re
        got=sorted(set(m[1] for m in re.finditer(rb"(?:^|(?<=\n))(?: [A-Z?]  |  [A-Z?] | ?[A-Z]{1,2} {1,2})(.*?)(?=\n(?: [A-Z?]  |  [A-Z?] | ?[A-Z]{2} |$)|\n?\Z)",x.stdout,re.S)))
        if x.returncode or got!=want: gd.append((n,x.returncode,sorted(set(want)-set(got)),sorted(set(got)-set(want)),x.stderr[-200:]))
for n,rc,a,b,e in gd: print(f"gix differs: {n} rc={rc} git only {a[:8]} gix only {b[:8]} {e!r}")
print(f"{len(names)} repositories, {runs} runs, {bad} failures"+(f", gix differs on {len(gd)}" if os.environ.get("GIX") else "")); sys.exit(bad>0)
