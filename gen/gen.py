"""Emits the 8-lane collision-detecting SHA-1 for Blood and Rust from one description.
The filter rules come from sha1dc 0.1.5 (MIT OR Apache-2.0), scalar.rs."""
import re,glob,os
D=glob.glob(os.path.expanduser("~/.cargo/registry/src/*/sha1dc-0.1.5"))[0]
src=open(D+"/src/ubc_check/scalar.rs").read(); U=open(D+"/src/ubc_check.rs").read()
bit={m[1]:int(m[2]) for m in re.finditer(r"const (DV_\w+_BIT): u32 = 1 << (\d+)",U)}
pre=src[src.index("fn prefix"):src.index("static TAIL_CHECKS")]
rules=[]
for st in re.findall(r"mask &=(.*?);",pre,re.S):
    ws=re.findall(r"w\[(\d+)\](?: >> (\d+))?",st); assert len(ws)==2,st
    bits=0
    for b in re.findall(r"DV_\w+_BIT",st): bits|=1<<bit[b]
    rules.append((int(ws[0][0]),int(ws[0][1] or 0),int(ws[1][0]),int(ws[1][1] or 0),0 if ".wrapping_sub(1)" in st else 1,bits))
tail=[tuple(map(int,m)) for m in re.findall(r"\((\d+), (\d+), (\d+), (\d+), (\d+)\)",src[src.index("static TAIL_CHECKS"):src.index("static TAIL_SPANS")])]
spans=[tuple(map(int,m)) for m in re.findall(r"\((\d+), (\d+)\)",src[src.index("static TAIL_SPANS"):])]
import json,sys
N=int(sys.argv[1]) if len(sys.argv)>1 else 128
rules=[tuple(x) for x in json.load(open("rules.json"))[:N]]
assert len(tail)==151 and len(spans)==32; print(len(rules),"prefix rules")
rl=lambda x,n:((x<<n)|(x>>(32-n)))&0xffffffff if n else x
def seed(n): return [int(x,16) for x in re.findall(r"0x[0-9a-f]{8}",U[U.index(f"const {n}: "):].split("];")[0])]
def ex(s):
    w=s[:]
    for t in range(16,96): w.append(rl(w[t-3]^w[t-8]^w[t-14]^w[t-16],1))
    return w
B={"I":(ex(seed("TYPE_I_SEED")),52),"II":(ex(seed("TYPE_II_SEED")),56)}
dvs=re.findall(r"\(DvType::(I+), (\d+), (\d+), RecompressFrom::Step(\d+)\)",U); assert len(dvs)==32
dm=[rl(B[f][0][i+B[f][1]-int(k)],int(b)) for f,k,b,_ in dvs for i in range(80)]
s58=sum(1<<i for i,d in enumerate(dvs) if d[3]=="58")
K=[0x5A827999,0x6ED9EBA1,0x8F1BBCDC,0xCA62C1D6]
def core(L):
    """L: 'b' or 'r'."""
    o=[]; b=L=="b"
    rot=(lambda x,n:f"rl({x}, {n})") if b else (lambda x,n:f"rl::<{n},{32-n}>({x})")
    X=(lambda *a:" ^ ".join(a)) if b else (lambda a,*r:a if not r else f"xor({a}, {X(*r)})")
    A=(lambda x,y:f"({x} + {y})") if b else (lambda x,y:f"add({x}, {y})")
    AND=(lambda x,y:f"({x} & {y})") if b else (lambda x,y:f"and({x}, {y})")
    OR=(lambda x,y:f"({x} | {y})") if b else (lambda x,y:f"or({x}, {y})")
    shr=(lambda x,n:x if n==0 else f"({x} >> sp({n}))") if b else (lambda x,n:x if n==0 else f"shr::<{n}>({x})")
    end="" if b else ";"
    n=lambda t:"abcde"[(-t)%5:]+"abcde"[:(-t)%5]
    for t in range(80):
        if t>=16: o.append(f"let w{t} = {rot(X(*(f'w{t-k}' for k in (3,8,14,16))),1)}{end}")
        for s in (58,65):
            if t==s: o+= [f"let s{s}{i} = {v}{end}" for i,v in enumerate(n(t))]
        a,B_,c,d,e=n(t); p=t//20
        f=[X(d,AND(B_,"("+X(c,d)+")" if b else X(c,d))),X(B_,c,d),OR(AND(B_,c),AND(d,OR(B_,c))),X(B_,c,d)][p]
        if b: f="("+f+")"
        o.append(f"{e} = {A(e,A(A(rot(a,5),f),A(f'k{p}',f'w{t}')))}{end}"); o.append(f"{B_} = {rot(B_,30)}{end}")
    o.append(f"let m = sp(0xffffffff){end}" if b else "let mut m = sp(!0);")
    for i,a_,j,b_,want,bits in rules:
        # bring both bits to the higher shift's position, then broadcast bit 0
        lo=min(a_,b_); x=X(shr(f"w{i}",a_-lo),shr(f"w{j}",b_-lo)); x=f"({x})" if b else x
        x=AND(shr(x,lo),"one")
        # want==0: alive when equal -> x-1 all ones; want==1: alive when different -> 0-x
        keep=(f"({x} - one)" if want==0 else f"(sp(0) - {x})") if b else (f"sub({x}, one)" if want==0 else f"sub(sp(0), {x})")
        o.append(f"m = {AND('m',OR(keep,f'sp({hex(~bits&0xffffffff)})'))}{end}")
    return o
def arr(v,f=hex,per=8): return "".join("\n    "+" ".join(f(x)+"," for x in v[i:i+per]) for i in range(0,len(v),per))+"\n"
ind=lambda L,n:"\n".join(" "*n+x for x in L)
open("sha_core.b.txt","w").write(ind(core("b"),8)); open("sha_core.r.txt","w").write(ind(core("r"),12))
stb="\n".join(f"            std.simd.u32x8.store_slice(w{t}, mut q.w, {t*8})" for t in range(80)); st_r="            let ws = ["+", ".join(f"w{t}" for t in range(80))+"];"
T=dict(tail=[ (i|a<<8|j<<16|b_<<24) for i,a,j,b_,c in tail],want=[c for *_,c in tail],start=[s for s,_ in spans],count=[c for _,c in spans],dm=dm)
b=open("sha.tmpl.blood").read(); r=""
for k,v in T.items(): 
    f=hex if k in("dm","tail") else str
    b=b.replace(f"@@{k}@@",arr(v,f)); r=r.replace(f"@@{k}@@",arr(v,f))
b=b.replace("@@store@@",stb); r=r.replace("@@store@@",st_r)
b=b.replace("@@core@@",open("sha_core.b.txt").read()).replace("@@s58@@",hex(s58)); r=r.replace("@@core@@",open("sha_core.r.txt").read()).replace("@@s58@@",hex(s58))

# --- one stream: the schedule and the filter run on eight consecutive blocks, the rounds one block at a time ---
def sched(L):
    full=core(L); keep=[]
    m=[i for i,x in enumerate(full) if x.startswith("let m = ") or x.startswith("let mut m = ")][0]
    for x in full[:m]:
        if re.match(r"let w\d+ = ",x): keep.append(x)
    return keep+full[m:]
def rounds(L,cap):
    b=L=="b"; end="" if b else ";"; o=[]; n=lambda t:"abcde"[(-t)%5:]+"abcde"[:(-t)%5]
    W=(lambda t:f"w[{t*8} + l]") if b else (lambda t:f"w[{t*8} + l]")
    for t in range(80):
        a,B_,c,d,e=n(t); p=t//20
        for s,at in ((58,0),(65,40)):
            if cap and t==s: o+=[f"s[{at+i*8} + l] = {v}{end}" for i,v in enumerate(n(t))]
        f=[f"({d} ^ ({B_} & ({c} ^ {d})))",f"({B_} ^ {c} ^ {d})",f"(({B_} & {c}) | ({d} & ({B_} | {c})))",f"({B_} ^ {c} ^ {d})"][p]
        if b: o.append(f"{e} = {e} + {W(t)} + {f} + {a}.rotate_left(5)"); o.append(f"{B_} = {B_}.rotate_left(30)")
        else: o.append(f"{e} = {e}.wrapping_add({W(t)}).wrapping_add({f}).wrapping_add({a}.rotate_left(5));"); o.append(f"{B_} = {B_}.rotate_left(30);")
    return o
sb=open("stream.tmpl.blood").read(); sr=""
for k,cap in (("plain",0),("keep",1)):
    sb=sb.replace(f"@@{k}@@",ind(rounds("b",cap),4)); sr=sr.replace(f"@@{k}@@",ind(rounds("r",cap),4))
sb=sb.replace("@@sched@@",ind(sched("b"),8)).replace("@@store@@","\n".join(f"        std.simd.u32x8.store_slice(w{t} + k{t//20}, mut q.w, {t*8})" for t in range(80)))
sr=sr.replace("@@sched@@",ind(sched("r"),8)).replace("@@store@@","\n".join(f"        put(&mut q.w, {t}, add(w{t}, k{t//20}));" for t in range(80)))
b=b.replace("namespace verify","namespace bgit")+"\n"+sb; r=r+"\n"+sr
open("../core/sha.blood","w").write(b); 
os.remove("sha_core.b.txt"); os.remove("sha_core.r.txt")
