#!/usr/bin/env python3
"""What the programs must refuse, and what a damaged index must not do. usage: refuse.py DIR PROGRAM..."""
import os,sys,shutil,subprocess,hashlib,random
D=os.path.abspath(sys.argv[1]); P=[os.path.abspath(p) for p in sys.argv[2:]]; shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
GIX=os.environ.get("GIX", "/home/claude/src/gitoxide/target/release/gix"); bad=0; n=0
def repo(name,conf="",files={"a":b"1\n"},init=()):
    w=f"{D}/{name}/w"; h=f"{D}/{name}/h"; os.makedirs(w); os.makedirs(h); open(h+"/.gitconfig","w").write("[user]\nname=t\nemail=t@e\n"+conf); env={"PATH":os.environ["PATH"],"HOME":h}
    git=lambda *a:subprocess.run(["git",*a],cwd=w,env=env,capture_output=True)
    git("init","-q",*init)
    for f,d in files.items(): open(os.path.join(w.encode(),f if isinstance(f,bytes) else f.encode()),"wb").write(d)
    git("add","-A"); git("commit","-qm","c")
    for f in os.listdir(w.encode()):
        if f!=b".git": os.utime(os.path.join(w.encode(),f),(1600000000,)*2,follow_symlinks=False)
    git("update-index","-q","--refresh"); return w,env,git
def touch(w,f): os.utime(os.path.join(w.encode(),f.encode() if isinstance(f,str) else f),(1650000000,)*2,follow_symlinks=False)
def expect(name,w,env,word,progs=P):
    global bad,n
    for p in progs:
        for t in "12":
            r=subprocess.run([p,w,t],env=env,capture_output=True); n+=1
            if r.returncode!=1 or r.stdout or word.encode() not in r.stderr: bad+=1; print("FAIL",name,os.path.basename(p),r.returncode,r.stdout[:80],r.stderr[:200])
def equal(name,w,env):
    global bad,n
    git=subprocess.run(["git","--no-optional-locks","status","--porcelain","-z","--no-renames"],cwd=w,env=env,capture_output=True)
    for p in P:
        for t in "12":
            r=subprocess.run([p,w,t],env=env,capture_output=True); n+=1
            if r.returncode or r.stdout!=git.stdout: bad+=1; print("FAIL",name,r,git.stdout)
w,e,g=repo("filter","[filter \"up\"]\nclean=tr a-z A-Z\n",{".gitattributes":b"*.u filter=up\n","x.u":b"AB\n"}); touch(w,"x.u"); equal("filter",w,e); open(w+"/x.u","a").write("more\n"); equal("filter changed",w,e)
w,e,g=repo("encoding","",{".gitattributes":b"*.u working-tree-encoding=UTF-16LE\n","x.u":b"A\0B\0"}); touch(w,"x.u"); equal("encoding",w,e); open(w+"/x.u","a").write("more\n"); equal("encoding changed",w,e)
w,e,g=repo("ident","",{".gitattributes":b"*.u ident\n","x.u":b"$Id$\n"}); touch(w,"x.u"); equal("ident",w,e); open(w+"/x.u","a").write("more\n"); equal("ident changed",w,e)
w,e,g=repo("split"); g("update-index","--split-index"); expect("split",w,e,"split index")
w,e,g=repo("sparse","",{}); [os.makedirs(w+"/"+d) for d in ("p","q")]; open(w+"/p/a","w").write("1"); open(w+"/q/a","w").write("1"); g("add","-A"); g("commit","-qm","c"); g("sparse-checkout","set","--cone","--sparse-index","p"); expect("sparse",w,e,"sparse index")
w,e,g=repo("sha256","",init=("--object-format=sha256",)); expect("sha256",w,e,"objectFormat")
for cond,left in (("gitdir:**/includeif/",0),("gitdir:/x/",1)):  # followed as git does
    w,e,g=repo("includeif","[includeIf \"%s\"]\npath=inc\n"%cond); open(e["HOME"]+"/inc","w").write("[status]\nshowUntrackedFiles=no\n"); open(w+"/new","w").write("x")
    want=g("status","--porcelain","-z").stdout; assert (want==b"")==(left==0)
    for p in P:
        r=subprocess.run([p,w,"1"],env=e,capture_output=True); n+=1
        if r.returncode or r.stdout!=want: bad+=1; print("FAIL includeIf",cond,r)
    shutil.rmtree(os.path.dirname(w))
w,e,g=repo("icase","[core]\nignorecase=true\n"); g("config","core.ignorecase","true"); equal("ignorecase",w,e); open(w+"/A","a").write("more\n"); equal("ignorecase changed",w,e)
w,e,g=repo("config"); open(e["HOME"]+"/.gitconfig","a").write("[core\n"); expect("config",w,e,"bad config")
w,e,g=repo("replace"); g("replace","--edit","--raw","HEAD"); open(w+"/a","w").write("2\n"); g("commit","-qam","d"); g("replace","HEAD","HEAD~1"); expect("replace",w,e,"replacement objects"); g("pack-refs","--all"); expect("replace packed",w,e,"replacement objects")
expect("nothing",D,e,"not a git worktree")
w,e,g=repo("checksum"); i=w+"/.git/index"; d=bytearray(open(i,"rb").read()); d[-1]^=1; open(i,"wb").write(d); expect("checksum",w,e,"checksum"); r=subprocess.run([GIX,"--no-verbose","status","--no-write"],cwd=w,env=e,capture_output=True); n+=1
if r.returncode==0 or b"checksum" not in r.stderr.lower(): bad+=1; print("gix accepts a bad checksum",r)
d[-20:]=b"\0"*20; open(i,"wb").write(d)
for p in P:
    r=subprocess.run([p,w,"1"],env=e,capture_output=True); n+=1
    if r.returncode or r.stdout: bad+=1; print("null checksum refused",p,r)
# A link whose name is not UTF-8: the Blood std cannot read it, so Blood refuses when it would have to.
w,e,g=repo("link"); os.symlink("t",w.encode()+b"/l\xff"); g("add","-A"); g("commit","-qm","l"); touch(w,b"l\xff")
expect("link",w,e,"not UTF-8")
# Damaged indexes, with the checksum made right again: any answer or an error, never a crash.
R=random.Random(7); codes={}
for v in "234":
    w,e,g=repo("damage"+v,"",{f"f{i}":b"%d\n"%i for i in range(12)}); [os.makedirs(f"{w}/d{i}/e") for i in range(4)]; [open(f"{w}/d{i}/e/x{j}","w").write("1") for i in range(4) for j in range(3)]; g("add","-A"); g("commit","-qm","c")
    if v=="3": g("update-index","--skip-worktree","f1")
    if v=="4": g("update-index","--index-version","4")
    i=w+"/.git/index"; orig=open(i,"rb").read()
    for k in range(400):
        d=bytearray(orig[:-20])
        for _ in range(R.randint(1,4)):
            a=R.randrange(3)
            if a==0: d[R.randrange(len(d))]=R.randrange(256)
            elif a==1 and len(d)>50: del d[R.randrange(12,len(d)):][:R.randint(1,40)]
            else: q=R.randrange(len(d)); d[q]^=1<<R.randrange(8)
        open(i,"wb").write(bytes(d)+hashlib.sha1(d).digest()); res=set()
        for p in P:
            r=subprocess.run([p,w,"1"],env=e,capture_output=True,timeout=60); n+=1; codes[r.returncode]=codes.get(r.returncode,0)+1; res.add((r.returncode,r.stdout))
            if r.returncode not in (0,1): bad+=1; print("CRASH",v,k,os.path.basename(p),r.returncode,r.stderr[-300:]); open(f"{D}/crash-{v}-{k}","wb").write(bytes(d))
        if len(res)>1: bad+=1; print("programs disagree",v,k,[ (c,o[:80]) for c,o in res])
print(n,"runs,",bad,"failures; exit codes on damaged indexes:",codes); sys.exit(bad>0)
