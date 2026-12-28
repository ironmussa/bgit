#!/usr/bin/env python3
"""Random repositories, ignore files, attributes and edits, compared with git. usage: fuzz.py DIR SEED COUNT PROGRAM..."""
import os,sys,random,shutil,subprocess
D,seed,count=os.path.abspath(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); P=[os.path.abspath(p) for p in sys.argv[4:]]
bad=0; total=0; refused=0; import collections; seen=collections.Counter()
for k in range(seed,seed+count):
    R=random.Random(k); d=f"{D}/f{k}"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+"/h"); w=d+"/w"; os.makedirs(w)
    open(d+"/h/.gitconfig","w").write("[user]\nname=t\nemail=t@e\n[core]\nsafecrlf=false\n"+R.choice(["","[core]\nautocrlf=true\n","[core]\nautocrlf=input\n","[core]\ncheckStat=minimal\ntrustctime=false\n"])+R.choice(["","","[status]\nshowUntrackedFiles=all\n"]))
    env={"PATH":os.environ["PATH"],"HOME":d+"/h","LC_ALL":"C"}
    def git(*a,ok=False): return subprocess.run(["git",*a],cwd=w,env=env,capture_output=True)
    git("init","-q")
    A="aab.-[*\\!0\xe9 "
    def name(): return "".join(R.choice(A) for _ in range(R.randint(1,3))).encode("latin1") if R.random()<.5 else R.choice([b"a",b"b",b"ab",b"foo",b"bar",b"x.o",b"y.c",b"lib"])
    def path(): 
        while 1:
            p=b"/".join(name() for _ in range(R.choice([1,1,2,2,3,4])))
            if not any(c in (b".",b"..",b"") for c in p.split(b"/")): return p
    def data(): return R.choice([b"",b"1\n",b"2\n",b"a\nb\n",b"a\r\nb\r\n",b"a\r\nb\n",b"a\rb\r\n",b"\0a\r\n",os.urandom(3) if 0 else bytes(R.randrange(256) for _ in range(R.randint(1,300)))])
    def write(p):
        q=os.path.join(w.encode(),p)
        # never write through a symlink that leaves the worktree
        if not (os.path.realpath(os.path.dirname(q))+b"/").startswith(os.path.realpath(w.encode())+b"/"): return
        try:
            os.makedirs(os.path.dirname(q),exist_ok=True)
            if os.path.isdir(q) and not os.path.islink(q): return
            if R.random()<.1:
                if os.path.lexists(q): os.remove(q)
                os.symlink(R.choice([b"a",b"foo",b"..",b"x\xff"]),q); return
            if os.path.islink(q): os.remove(q)
            open(q,"wb").write(data())
            if R.random()<.15: os.chmod(q,0o755)
        except OSError: pass
    def pat():
        t=["*","**","?","[ab]","[!a]","a","b","foo","bar",".o","/","/","\\*","\\","[a-c]","x"," ","[","]","lib","**/","/**"]
        return ("!" if R.random()<.25 else "")+"".join(R.choice(t) for _ in range(R.randint(1,4)))+R.choice(["","","/"," "])
    def rules(attr=False):
        n=R.randint(0,4); o=[]
        for _ in range(n):
            p=pat()
            if attr: p=p.lstrip("!").replace(" ","") or "a"; p+=" "+" ".join(R.choice(["text","-text","!text","text=auto","eol=lf","eol=crlf","crlf","-crlf","binary","diff","text=input"]) for _ in range(R.randint(1,2)))
            o.append(p)
        return ("\n".join(o)+R.choice(["\n","","\r\n"])).encode("latin1")
    files=[path() for _ in range(R.randint(1,25))]
    def dotfiles():
        for f,a in ((b".gitignore",0),(b".gitattributes",1)):
            for _ in range(R.randint(0,2)):
                q=R.choice(files+[b"x"]); q=os.path.join(w.encode(),os.path.dirname(q),f)
                if os.path.realpath(os.path.dirname(q))==os.path.dirname(q) and os.path.isdir(os.path.dirname(q)) and not os.path.isdir(q) and not os.path.islink(q): open(q,"wb").write(rules(a))
        if R.random()<.3: open(w+"/.git/info/exclude","wb").write(rules())
        if R.random()<.2: open(w+"/.git/info/attributes","wb").write(rules(1))
    def edit(n):
        for _ in range(n):
            p=R.choice(files) if R.random()<.7 else path(); files.append(p); q=os.path.join(w.encode(),p); r=R.random()
            if not (os.path.realpath(os.path.dirname(q))+b"/").startswith(os.path.realpath(w.encode())+b"/"): continue
            if r<.55: write(p)
            elif r<.75 and os.path.lexists(q): (shutil.rmtree if os.path.isdir(q) and not os.path.islink(q) else os.remove)(q)
            elif r<.9 and os.path.lexists(q): os.utime(q,(R.choice([1,1600000000]),)*2,follow_symlinks=False)
            elif os.path.isfile(q) and not os.path.islink(q): os.chmod(q,R.choice([0o644,0o755]))
    for f in files[:]: write(f)
    if R.random()<.6: dotfiles()
    if R.random()<.9: git("add",*(["-A"] if R.random()<.5 else ["-f","."])); 
    if R.random()<.9: git("commit","-qm","c")
    if R.random()<.3: git("update-index","--index-version",R.choice("234"))
    if R.random()<.5:
        for r,ds,fs in os.walk(w.encode()):
            if b".git" in ds: ds.remove(b".git")
            for x in fs: os.utime(os.path.join(r,x),(1600000000,1600000000),follow_symlinks=False)
        git("update-index","-q","--refresh")
    edit(R.randint(0,10)); dotfiles()
    for _ in range(R.randint(0,3)):
        c=R.choice([("add","-A"),("add","-f","-N","."),("reset","-q"),("rm","-q","-r","--cached",".")]+[("add","--","%")]*4+[("rm","-q","-f","--cached","--","%")]*3)
        git(*[os.fsencode(x) if x!="%" else R.choice(files) for x in c]); edit(R.randint(0,5))
    env["GIT_LITERAL_PATHSPECS"]="0"
    g=git("--no-optional-locks","status","--porcelain=v1","-z","--no-renames"); total+=1; fail=False; seen.update(x[:2].decode() for x in g.stdout.split(b"\0") if x); seen['ignored']+=git('status','--porcelain','--ignored').stdout.count(b'!! ')
    if g.returncode: print("git fails",k,g.stderr); continue
    for p in P:
        r=subprocess.run([p,w,R.choice("12")],env=env,capture_output=True)
        # std in Blood cannot read a link whose own name is not UTF-8; it must say so.
        if r.returncode==1 and not r.stdout and b'a changed link whose name is not UTF-8' in r.stderr: refused+=1; continue
        if r.returncode or r.stdout!=g.stdout:
            fail=True; bad+=1; a,b=set(g.stdout.split(b"\0")),set(r.stdout.split(b"\0")); print(f"DIFF seed {k} {os.path.basename(p)} rc={r.returncode} {r.stderr[:200]} git {sorted(a-b)[:5]} ours {sorted(b-a)[:5]}")
    if not fail: shutil.rmtree(d)
print(total,"random repositories,",bad,"failures,",refused,"refusals of links with a non-UTF-8 name;",dict(seen.most_common())); sys.exit(bad>0)
