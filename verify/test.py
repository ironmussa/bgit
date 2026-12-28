import subprocess,random,shutil,glob,os,hashlib,struct
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=glob.glob("/home/claude/bench/small/*.idx")[0][:-4]; d=open(S+".pack","rb").read(); x=open(S+".idx","rb").read(); G=os.environ.get("GIX", "/home/claude/src/gitoxide/target/release/gix")
T=H+"/work/verify"; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); random.seed(7)
prog={"gix":lambda p:[G,"--no-verbose","free","pack","verify",p+".idx"],"blood":lambda p:[H+"/bin/verify",p],"blood2":lambda p:[H+"/bin/verify",p,"2"]}
def go(name,D,X):
    p=f"{T}/pack-x"; open(p+".pack","wb").write(D); open(p+".idx","wb").write(X); r={}
    for k,c in prog.items():
        q=subprocess.run(c(p),capture_output=True,text=True,timeout=120); r[k]=(q.returncode,q.stderr.strip().split("\n")[0][:60])
    return r
fix=lambda b:b[:-20]+hashlib.sha1(b[:-20]).digest()
n=struct.unpack(">I",x[8+1020:1032])[0]
cases={"intact":(d,x)}
for i in range(30):
    b=bytearray(d); b[random.randrange(12,len(d)-20)]^=1<<random.randrange(8); cases[f"pack bit {i}"]=(bytes(b),x)
    # with a consistent pack checksum, so only per-object checks can notice
    D=fix(bytes(b)); X=fix(x[:-40]+D[-20:]+x[-20:]); cases[f"pack bit, checksum fixed {i}"]=(D,X)
b=bytearray(d); b[-1]^=1; cases["pack trailer"]=(bytes(b),x)
b=bytearray(x); b[-1]^=1; cases["idx trailer"]=(d,bytes(b))
for i in range(10):
    b=bytearray(x); b[random.randrange(8,len(x)-20)]^=1<<random.randrange(8); cases[f"idx bit {i}"]=(d,bytes(b)); cases[f"idx bit, checksum fixed {i}"]=(d,fix(bytes(b)))
b=bytearray(x); b[1032+20*n+5]^=1; cases["crc entry"]=(d,fix(bytes(b)))
b=bytearray(x); b[1032+20*5+19]^=1; cases["object id"]=(d,fix(bytes(b)))
bad={k:0 for k in prog}; msgs={}
for name,(D,X) in cases.items():
    r=go(name,D,X)
    for k,(rc,m) in r.items():
        if (rc!=0)!=(name!="intact"): bad[k]+=1; print("MISS",name,k,rc,m)
        if k=="blood": m=m.split("{")[0]; msgs[m]=msgs.get(m,0)+1
print(len(cases),"cases; wrong verdicts:",bad); print(msgs)

raise SystemExit(any(bad.values()))
