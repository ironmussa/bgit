#!/usr/bin/env python3
"""Two large worktrees. usage: mkbig.py synth DIR | edit SRC DST SEED"""
import os,sys,random,shutil,subprocess
if sys.argv[1]=="synth":
    d=sys.argv[2]; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); R=random.Random(1); E=dict(os.environ,GIT_AUTHOR_DATE="1700000000 +0000",GIT_COMMITTER_DATE="1700000000 +0000")
    def git(*a): subprocess.run(["git","-c","commit.gpgsign=false",*a],cwd=d,env=E,check=True)
    git("init","-q"); git("config","gc.auto","0"); n=0; words="alpha beta gamma delta core util net http parse index store view model test bench docs src lib app main".split()
    dirs=[""]
    while len(dirs)<4000:
        p=R.choice(dirs[-1500:]) if R.random()<.8 else R.choice(dirs)
        if p.count("/")>9: continue
        q=(p+"/" if p else "")+R.choice(words)+str(R.randint(0,99))
        if q in dirs[-3000:]: continue
        dirs.append(q)
    dirs=sorted(set(dirs))
    for q in dirs:
        if q: os.makedirs(f"{d}/{q}",exist_ok=True)
    seen=set()
    while n<50000:
        q=R.choice(dirs); f=(q+"/" if q else "")+R.choice(words)+"_"+R.choice(words)+str(R.randint(0,9999))+R.choice([".rs",".c",".h",".md",".txt",".json"])
        if f in seen: continue
        seen.add(f); open(f"{d}/{f}","w").write(f"{f} {n}\n"*R.randint(1,8)); n+=1
    open(d+"/.gitignore","w").write("target/\n*.o\n*.tmp\n!keep.tmp\n/out\n"); 
    git("add","-A"); git("commit","-qm","synthetic"); git("gc","-q")
    for r,ds,fs in os.walk(d):
        if ".git" in ds: ds.remove(".git")
        for f in fs: os.utime(os.path.join(r,f),(1700000000,1700000000))
    git("update-index","-q","--refresh")
else:
    s,d,seed=sys.argv[2:5]; shutil.rmtree(d,ignore_errors=True); subprocess.run(["cp","-a",s,d],check=True); R=random.Random(int(seed))
    fs=subprocess.run(["git","ls-files","-z"],cwd=d,capture_output=True).stdout.decode("utf8","surrogateescape").split("\0")[:-1]; fs=[f for f in fs if os.path.isfile(f"{d}/{f}") and not os.path.islink(f"{d}/{f}")]
    for k in range(200):
        f=R.choice(fs); p=f"{d}/{f}"; a=R.randrange(9)
        if not os.path.lexists(p) or os.path.islink(p) or not os.path.isfile(p): continue
        if a==0: os.remove(p)
        elif a==1: open(p,"a").write("more\n")
        elif a==2:
            b=bytearray(open(p,"rb").read()); 
            if b: b[R.randrange(len(b))]^=1; open(p,"wb").write(b)
        elif a==3: os.utime(p,(R.randint(1,10**9),)*2)
        elif a==4: os.chmod(p,os.stat(p).st_mode^0o111)
        elif a==5: open(p,"a").write("staged\n"); subprocess.run(["git","add","--",f],cwd=d)
        elif a==6: subprocess.run(["git","rm","-q","-f","--cached","--",f],cwd=d)
        elif a==7: q=os.path.dirname(p)+R.choice([f"/new{k}",f"/newdir{k}/a/b",f"/x{k}.o",f"/target{k}/z.o"]); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,"w").write("n\n")
        else: os.remove(p); os.symlink("elsewhere",p)
