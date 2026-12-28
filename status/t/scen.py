#!/usr/bin/env python3
"""Builds the scenario repositories below OUT (deleted first). usage: scen.py OUT"""
import os,sys,shutil,subprocess,random,socket
OUT=os.path.abspath(sys.argv[1]); shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
HOMES=OUT+"/.homes"; os.makedirs(HOMES)
S=[]
def scen(f): S.append(f); return f
class Repo:
    def __init__(s,name,init=True):
        s.name=name; s.p=os.path.join(OUT,name).encode(); os.makedirs(s.p); s.home=f"{HOMES}/{name}"; os.makedirs(s.home)
        open(s.home+"/.gitconfig","w").write("[user]\nname=t\nemail=t@example.com\n[init]\ndefaultBranch=main\n[protocol \"file\"]\nallow=always\n")
        s.env={"HOME":s.home,"PATH":os.environ["PATH"],"GIT_AUTHOR_DATE":"1700000000 +0000","GIT_COMMITTER_DATE":"1700000000 +0000","LC_ALL":"C"}
        if init: s.git("init","-q")
    def git(s,*a,cwd=None,ok=True,input=None):
        r=subprocess.run(["git",*a],cwd=cwd or s.p,env=s.env,input=input,capture_output=True)
        if ok and r.returncode: raise SystemExit(f"{s.name}: git {a}: {r.stderr.decode(errors='replace')}")
        return r.stdout
    def f(s,p): return os.path.join(s.p,p if isinstance(p,bytes) else p.encode())
    def w(s,p,d="x\n",mode=None):
        q=s.f(p); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,"wb").write(d if isinstance(d,bytes) else d.encode())
        if mode: os.chmod(q,mode)
    def rm(s,p): os.remove(s.f(p))
    def rmdir(s,p): shutil.rmtree(s.f(p))
    def old(s):
        """Moves every file into the past and refreshes, so that no entry is racy."""
        for r,ds,fs in os.walk(s.p):
            if b".git" in ds: ds.remove(b".git")
            for x in fs:
                q=os.path.join(r,x)
                os.utime(q,(1600000000,1600000000),follow_symlinks=False)
        s.git("update-index","-q","--refresh",ok=False)
    def commit(s,m="c"): s.git("add","-A"); s.git("commit","-q","--allow-empty","-m",m)
    def base(s):
        for p in ("a","b/c","b/d/e","b/d/f","g/h.txt","z"): s.w(p,p+"\n")
        s.w("run.sh","#!/bin/sh\n",0o755); os.symlink("a",s.f("link")); s.commit(); s.old()
def config(r,t): open(r.home+"/.gitconfig","a").write(t)

@scen
def empty_no_commit(r): pass
@scen
def no_commit_untracked(r): r.w("a"); r.w("d/x"); r.w("d/y")
@scen
def no_commit_staged(r): r.w("a"); r.w("d/x"); r.git("add","-A"); r.w("d/x","changed\n"); r.w("n")
@scen
def no_commit_intent(r): r.w("a"); r.git("add","-N","a"); r.w("b"); r.git("add","b")
@scen
def clean(r): r.base()
@scen
def clean_racy(r): r.base(); r.w("q"); r.commit()
@scen
def touched(r):
    r.base()
    for p in ("a","b/c","b/d/e","run.sh"): os.utime(r.f(p),(1650000000,1650000000))
    os.utime(r.f("link"),(1650000000,1650000000),follow_symlinks=False)
@scen
def touched_all_many(r):
    for i in range(300): r.w(f"d{i%7}/f{i}",os.urandom(i*37))
    r.commit(); r.old()
    for i in range(300): os.utime(r.f(f"d{i%7}/f{i}"),(1650000000,1650000000))
    r.w("d3/f10",os.urandom(370)); os.utime(r.f("d3/f10"),(1650000000,1650000000))
@scen
def modified_same_size(r): r.base(); r.w("a","b\n"); r.w("b/c","xxx\n")
@scen
def modified_racy_same_size(r):
    r.w("a","one\n"); r.commit(); st=os.stat(r.f("a")); r.w("a","two\n"); os.utime(r.f("a"),ns=(st.st_atime_ns,st.st_mtime_ns)); config(r,"[core]\ntrustctime=false\ncheckStat=minimal\n")
@scen
def modified_size(r): r.base(); r.w("a","longer text\n"); r.w("z","")
@scen
def staged_and_unstaged(r): r.base(); r.w("a","1\n"); r.git("add","a"); r.w("a","22\n"); r.w("b/c","9"); r.git("add","b/c")
@scen
def staged_then_reverted(r): r.base(); r.w("a","1\n"); r.git("add","a"); r.w("a","a\n")
@scen
def staged_add_delete_mod(r): r.base(); r.w("new/deep/file"); r.w("a","1\n"); r.git("add","-A"); r.git("rm","-q","-r","b/d"); r.git("rm","-q","--cached","z")
@scen
def staged_new_then_deleted(r): r.base(); r.w("n"); r.git("add","n"); r.rm("n"); r.w("m"); r.git("add","m"); r.w("m","more\n")
@scen
def deleted(r): r.base(); r.rm("a"); r.rm("link"); r.rmdir("b/d")
@scen
def deleted_all(r):
    r.base()
    for p in ("a","z","run.sh","link"): r.rm(p)
    r.rmdir("b"); r.rmdir("g")
@scen
def modes(r): r.base(); os.chmod(r.f("a"),0o755); os.chmod(r.f("run.sh"),0o644); os.chmod(r.f("z"),0o664); r.git("update-index","--chmod=+x","b/c")
@scen
def filemode_off(r): r.base(); r.git("config","core.filemode","false"); os.chmod(r.f("a"),0o755); os.chmod(r.f("run.sh"),0o644); os.utime(r.f("run.sh"),(1650000000,1650000000))
@scen
def type_changes(r):
    r.base(); r.rm("a"); os.symlink("z",r.f("a")); r.rm("link"); r.w("link","a"); r.rm("z"); r.w("z/inner"); r.rmdir("g"); r.w("g","file"); r.rm("run.sh"); os.mkfifo(r.f("run.sh"))
@scen
def type_changes_staged(r): r.base(); r.rm("a"); os.symlink("z",r.f("a")); r.rm("link"); r.w("link","a"); r.rmdir("g"); r.w("g","file"); r.rm("z"); r.w("z/inner"); r.git("add","-A")
@scen
def type_changes_all(r): type_changes(r); r.rm("a"); nested(r,"a"); r.w("a/more"); r.git("config","status.showUntrackedFiles","all")
@scen
def dir_to_symlink(r): r.base(); shutil.move(r.f("b"),r.f("moved")); os.symlink("moved",r.f("b"))
@scen
def dir_to_symlink_deep(r): r.base(); shutil.move(r.f("b/d"),r.f("other")); os.symlink("../other",r.f("b/d")); r.w("other/extra")
@scen
def dir_to_symlink_loop(r): r.base(); r.rmdir("b"); os.symlink("b",r.f("b")); r.rmdir("g"); os.symlink("nowhere",r.f("g"))
@scen
def symlink_changes(r): r.base(); r.rm("link"); os.symlink("z",r.f("link")); os.symlink("nowhere",r.f("dangling")); os.symlink("b",r.f("todir"))
@scen
def symlink_same_size_touch(r): r.base(); r.rm("link"); os.symlink("a",r.f("link"))
@scen
def symlinks_off(r): r.base(); r.git("config","core.symlinks","false"); r.rm("link"); r.w("link","a")
def conflict(r,both=True):
    for i in range(1,8): r.w(f"f{i}",f"base {i}\n")
    r.w("d/k","base\n"); r.commit(); b=r.git("hash-object","-w","--stdin",input=b"B\n").strip().decode()
    c=r.git("hash-object","-w","--stdin",input=b"C\n").strip().decode(); L=""
    for i in range(1,8):
        L+=f"0 {'0'*40}\tf{i}\n"
        for s in range(3):
            if i>>s&1: L+=f"100644 {(b,c,b)[s]} {s+1}\tf{i}\n"
    r.git("update-index","--index-info",input=L.encode())
@scen
def unmerged_all_stages(r): conflict(r); r.rm("f3"); r.w("u")
@scen
def unmerged_real_merge(r):
    r.base(); r.git("checkout","-q","-b","side"); r.w("a","side\n"); r.w("b/c","s\n"); r.git("rm","-q","z"); r.w("both","s\n"); r.commit(); r.git("checkout","-q","main")
    r.w("a","main\n"); r.w("z","edit\n"); r.w("both","m\n"); r.commit(); r.git("merge","-q","side",ok=False)
@scen
def unmerged_file_dir(r):
    r.base(); r.git("checkout","-q","-b","side"); r.rm("a"); r.w("a/in"); r.commit(); r.git("checkout","-q","main"); r.w("a","main\n"); r.commit(); r.git("merge","-q","side",ok=False)
@scen
def intent_to_add(r): r.base(); r.w("n1"); r.w("n2"); r.w("d/n3"); r.git("add","-N","n1","n2","d/n3"); r.rm("n2"); r.git("rm","-q","--cached","a"); r.git("add","-N","a"); r.git("rm","-q","--cached","z"); r.git("add","-N","z"); r.rm("z")
@scen
def assume_and_skip(r):
    r.base(); r.git("update-index","--assume-unchanged","a","b/c"); r.git("update-index","--skip-worktree","z","b/d/e"); r.w("a","chg\n"); r.rm("b/c"); r.w("z","chg\n"); r.rm("b/d/e")
@scen
def sparse_checkout(r):
    r.base(); r.git("sparse-checkout","set","--no-cone","/a","/b/"); r.w("g/h.txt","present\n"); r.w("g/new")
@scen
def index_v3(r): r.base(); r.w("n"); r.git("add","-N","n"); r.git("update-index","--skip-worktree","z"); r.w("a","q\n")
@scen
def index_v4(r):
    for i in range(400): r.w(f"dir{i//40}/sub{i%3}/some-long-name-{i:04}.txt",f"{i}\n")
    r.w("dir10"); r.w("dir1-x/y"); r.commit(); r.old(); r.git("update-index","--index-version","4"); r.w("dir3/sub1/some-long-name-0121.txt","chg\n"); r.rm("dir3/sub2/some-long-name-0122.txt"); r.w("dir4/new"); r.w("n"); r.git("add","-N","n")
@scen
def index_v4_conflicts(r): r.git("config","index.version","4"); conflict(r); r.git("update-index","--index-version","4")
@scen
def long_paths(r):
    for v in (4000,): pass
    d="/".join("d%02d"%i+"x"*180 for i in range(20)); q=os.getcwdb(); os.chdir(r.p)
    for c in d.split("/"): os.mkdir(c); os.chdir(c)
    open("leaf","w").write("1\n"); os.chdir(r.p); r.git("add","-A"); r.git("commit","-qm","c"); open(d+"/leaf","w").write("22\n"); open(d+"/new","w").write("22\n"); os.chdir(q)
@scen
def odd_names(r):
    N=[b"nl\nname",b"tab\tx",b"sp ace",b'quo"te',b"back\\slash",b"\xff\xfe",b"caf\xc3\xa9",b"d\xff/in\n",b"d\xff/\x01",b"-dash",b"#hash",b"!bang",b"[br]",b"star*",b"e\xcc\x81"]
    for n in N: r.w(n,n)
    os.symlink(b"t\xff",r.f(b"l\xfe")); r.commit(); r.old()
    for n in N[::2]: r.w(n,b"new "+n)
    for n in N: r.w(n+b"-u",b"u"); r.w(b"ud\xff"+n[:1].replace(b"/",b"_")+b"/x",b"u")
    r.w(b"new\n\xff",b"1"); r.git("add",b"new\n\xff"); r.git("rm","-q","--cached",b"tab\tx")
@scen
def odd_symlink_touched(r):
    os.symlink(b"target\xff",r.f(b"valid")); os.symlink("x",r.f("dir-l")); r.w("a"); r.commit(); r.old(); os.utime(r.f("valid"),(1650000000,1650000000),follow_symlinks=False)
@scen
def sorting(r):
    for p in ("a.b","a/b","a-b","a0","A","a/c/d","ab","a/c.x","a/c-x/y"): r.w(p,p)
    r.commit()
    for p in ("a.b","a/b","a-b","a0","A","a/c/d","ab","a/c.x","a/c-x/y"): r.w(p,p+"2")
    for p in ("a/c0","a!","a/c-","a.d/f","a~","B/x","a/zz/1"): r.w(p)
@scen
def untracked_dirs(r):
    r.base(); r.w("u/a"); r.w("u/b/c"); r.w("b/new"); r.w("b/nd/x"); r.w("b/d/nf"); os.makedirs(r.f("empty/deeper/still")); os.makedirs(r.f("b/empty")); os.makedirs(r.f("only/fifo")); os.mkfifo(r.f("only/fifo/p")); os.mkfifo(r.f("fifo"))
    os.makedirs(r.f("lnk")); os.symlink("x",r.f("lnk/l"))
@scen
def untracked_all(r): untracked_dirs(r); r.w(".gitignore","ig/\n*.o\n"); r.w("ig/x"); r.w("u/z.o"); r.git("config","status.showUntrackedFiles","all"); nested(r,"rep"); nested(r,"u/rep2")
@scen
def untracked_no(r): r.base(); r.w("u/a"); r.w("n"); r.w("a","qq\n"); r.git("config","status.showUntrackedFiles","no")
@scen
def ignore_basic(r):
    r.base(); r.w(".gitignore","# comment\n\n*.o\n/top\nbuild/\n!keep.o\ndoc/*.txt\n\\#lit\n\\!bang\ntrail   \nesc\\ \n  lead\n"); 
    for p in ("x.o","keep.o","top","g/top","build/x","g/build/y","build2/build","doc/a.txt","doc/s/a.txt","#lit","!bang","trail","esc ","  lead","b/x.o","b/keep.o","newd/x.o","newd2/keep.o","newd3/q/w.o"): r.w(p)
@scen
def ignore_nested(r):
    r.base(); r.w(".gitignore","*.log\nsecret\n"); r.w("b/.gitignore","!special.log\n/only\nd/hid\n"); r.w("b/d/.gitignore","*\n!.gitignore\n!yes\n"); 
    for p in ("x.log","special.log","b/x.log","b/special.log","b/only","b/d/only","b/d/hid","b/d/yes","b/d/no","secret/x","b/secret","b/n/only","b/n/special.log","unt/.gitignore","unt/a.log","unt2/v","unt3/deep/a.tmp"): r.w(p)
    r.w("unt/.gitignore","*\n"); r.w("unt2/.gitignore","v\n"); r.w("unt3/deep/.gitignore","*.tmp\n.gitignore\n")
@scen
def ignore_negation(r):
    r.base(); r.w(".gitignore","/*\n!/foo\n/foo/*\n!/foo/bar\n"); 
    for p in ("one","foo/x","foo/bar/y","foo/baz/z","b/new"): r.w(p)
@scen
def ignore_starstar(r):
    r.base(); r.w(".gitignore","**/logs\nfoo/**/bar\nabc/**\n**/deep/x*\na**b\nq/**/\n**.zip\n"); 
    for p in ("logs/a","b/logs","k/logs/z","foo/bar","foo/a/bar","foo/a/b/bar/x","foo/baz","abc/x/y","abcd","m/deep/xyz","m/deep/yx","axxb","a/x","q/r/s","q/t","w/v.zip","v.zip"): 
        if p!="a/x": r.w(p)
@scen
def ignore_classes(r):
    r.base(); r.w(".gitignore",b"[a-c]1\n[!a-c]2\n[^x]3\n[[:digit:]]q\n[]-]w\nz?\n[[:upper:][:space:]]k\n\\*lit\nx[\n[a-\\]]m\n*[0-9]?end\n\xff*\nbad[[:nope:]]\n"); 
    for p in (b"a1",b"d1",b"a2",b"d2",b"x3",b"y3",b"5q",b"aq",b"-w",b"]w",b"zz",b"zzz",b"Ak",b" k",b"ak",b"*lit",b"xlit",b"x[",b"]m",b"^m",b"a5xend",b"axend",b"\xffz",b"n\xff",b"badn"): r.w(p)
@scen
def ignore_dironly_symlink(r): r.base(); r.w(".gitignore","t/\nu\n"); os.symlink("b",r.f("t")); os.symlink("b",r.f("u")); r.w("s/t/x"); r.w("s2/t")
@scen
def ignore_tracked_inside(r): r.base(); r.w("ig/tracked"); r.w("ig/sub/t"); r.git("add","-A"); r.git("commit","-qm","c"); r.w(".gitignore","ig/\ng\n"); r.w("ig/tracked","chg\n"); r.w("ig/new"); r.w("ig/sub/new"); r.w("g/new")
@scen
def ignore_exclude_file(r):
    r.base(); r.w(".git/info/exclude","local\n*.ex\n"); r.w(".gitignore","!b.ex\n"); 
    for p in ("local","a.ex","b.ex","b/local/x","n"): r.w(p)
@scen
def ignore_global_default(r):
    r.base(); os.makedirs(r.home+"/.config/git"); open(r.home+"/.config/git/ignore","w").write("*.glob\nboth\n"); r.w(".git/info/exclude","!both\n"); 
    for p in ("a.glob","both","n"): r.w(p)
@scen
def ignore_global_configured(r): r.base(); config(r,"[core]\nexcludesFile = ~/my ignore\n"); open(r.home+"/my ignore","w").write("*.glob\n"); r.w("a.glob"); r.w("n")
@scen
def ignore_crlf_bom(r): r.base(); r.w(".gitignore",b"\xef\xbb\xbffirst\r\nsecond\r\nthird \r\nlast"); [r.w(p) for p in ("first","second","third","last","last2")]
@scen
def ignore_symlinked_file(r): r.base(); r.w("rules","*.x\n"); os.symlink("rules",r.f(".gitignore")); r.w("a.x"); r.w("b/.gitignore","*.y\n"); r.w("b/k.y")
@scen
def ignore_only_ignored_dir(r): r.base(); r.w(".gitignore","*.o\n"); r.w("m/a.o"); r.w("m/n/b.o"); r.w("p/a.o"); r.w("p/n/c")
def nested(r,d,commit=True):
    q=r.f(d); os.makedirs(q,exist_ok=True); r.git("init","-q",cwd=q)
    if commit: open(q+b"/f","w").write("1\n"); r.git("add","f",cwd=q); r.git("commit","-qm","n",cwd=q)
@scen
def nested_repos(r):
    r.base(); nested(r,"n1"); nested(r,"b/n2",False); nested(r,"par/n3"); nested(r,"igd"); r.w(".gitignore","igd\n*.x\n"); r.w("fake/.git","not a gitfile\n"); r.w("fake/x"); r.w("fake2/.git/x"); r.w("fake3/.git","junk"); r.w("only/.git/HEAD"); nested(r,"b/d/n4"); r.w("n1/more")
@scen
def nested_gitfile(r): r.base(); nested(r,"real"); os.makedirs(r.f("wt")); r.w("wt/.git","gitdir: ../real/.git\n"); r.w("wt2/.git","gitdir: /nonexistent\n"); r.w("wt2/f")
@scen
def nested_in_place_of_file(r): r.base(); r.rm("a"); nested(r,"a"); r.rm("z"); nested(r,"z",False)
def sub(r,name="sub"):
    q=OUT+"/."+r.name+"-src"
    if not os.path.exists(q): os.makedirs(q); r.git("init","-q",cwd=q); open(q+"/f","w").write("1\n"); open(q+"/k","w").write("1\n"); r.git("add","-A",cwd=q); r.git("commit","-qm","s",cwd=q)
    r.git("submodule","-q","add",q,name)
@scen
def submodule_clean(r): r.base(); sub(r); r.commit(); r.w("n")
@scen
def submodule_staged(r): r.base(); sub(r)
@scen
def submodule_modified(r): r.base(); sub(r,"s1"); sub(r,"s2"); sub(r,"d/s3"); sub(r,"s4"); r.commit(); r.w("s1/f","22\n"); r.w("s2/new"); r.git("commit","-q","--allow-empty","-m","x",cwd=r.f("d/s3")); r.w("s4/k","3"); r.git("add","k",cwd=r.f("s4"))
@scen
def submodule_ignore(r):
    r.base()
    for n in ("none","untracked","dirty","all"): sub(r,"i-"+n); r.git("config","-f",".gitmodules",f"submodule.i-{n}.ignore",n); sub(r,"j-"+n); r.git("config","-f",".gitmodules",f"submodule.j-{n}.ignore",n)
    r.commit()
    for n in ("none","untracked","dirty","all"): r.w(f"i-{n}/new"); r.w(f"j-{n}/f","mod\n")
@scen
def submodule_missing(r): r.base(); sub(r,"s1"); sub(r,"s2"); sub(r,"s3"); sub(r,"s4"); r.commit(); r.rmdir("s1"); r.rmdir("s2"); os.makedirs(r.f("s2")); r.rmdir("s3"); r.w("s3","file"); r.rmdir("s4"); os.makedirs(r.f("s4")); r.w("s4/x")
@scen
def submodule_nested(r):
    r.base(); sub(r,"s"); q=r.f("s"); r.git("submodule","-q","add",OUT+"/."+r.name+"-src","inner",cwd=q); r.git("commit","-qam","i",cwd=q); r.commit(); r.w("s/inner/new")
@scen
def eol_text(r):
    r.w(".gitattributes","*.txt text\n*.lf text eol=lf\n*.crlf text eol=crlf\n*.auto text=auto\n*.bin -text\n*.b binary\n*.old crlf=input\n"); 
    for e in ("txt","lf","crlf","auto","bin","b","old","none"): r.w(f"f.{e}","one\ntwo\n"); r.w(f"g.{e}","one\r\ntwo\r\n"); r.w(f"h.{e}",b"\0a\r\nb\n"); r.w(f"m.{e}",b"a\rb\r\nc\n")
    r.commit(); r.old()
    for p in os.listdir(r.p):
        if p!=b".git": os.utime(r.f(p),(1650000000,1650000000))
@scen
def eol_converted_same_size(r):
    r.w(".gitattributes","* text=auto\nd/*.t text\n[attr]mac text eol=crlf\n*.m mac\n"); r.w("a","x\ny\n"); r.w("d/a.t","x\ny\n"); r.w("e.m","x\ny\n"); r.w("lf","ab\ncd\n"); r.commit(); r.old()
    # smudged size: content decides. CRLF in the worktree, LF in the index.
    for p in ("a","d/a.t","e.m"): r.w(p,"x\r\ny\r\n")
    r.git("add","-A"); r.old()
    for p in ("a","d/a.t","e.m","lf"): os.utime(r.f(p),(1650000000,1650000000))
@scen
def autocrlf_true(r):
    r.w("lf","a\nb\n"); r.w("crlf","a\r\nb\r\n"); r.w("bin",b"\0\r\n"); r.commit(); r.git("config","core.autocrlf","true"); r.w("n","q\r\nr\r\n"); r.git("add","n"); r.old()
    for p in ("lf","crlf","bin","n"): os.utime(r.f(p),(1650000000,1650000000))
@scen
def attr_layers(r):
    r.w(".gitattributes","*.t text\nsub/** -text\n\"quo ted.t\" -text\n"); r.w("sub/.gitattributes","x.t text\n*.u text=auto\n"); r.w("info.t","a\r\nb\n"); 
    for p in ("a.t","sub/x.t","sub/y.t","sub/z.u","quo ted.t"): r.w(p,"a\r\nb\n")
    r.git("config","core.safecrlf","false"); r.commit(); r.w(".git/info/attributes","info.t -text\n"); r.old(); r.rm("sub/.gitattributes")
    for p in ("a.t","sub/x.t","sub/y.t","sub/z.u","info.t","quo ted.t"): os.utime(r.f(p),(1650000000,1650000000))
@scen
def ident_unused(r): r.w(".gitattributes","*.x ident\n"); r.w("a.x","1 $Idea$\n"); r.commit(); r.old(); os.utime(r.f("a.x"),(1650000000,1650000000))
@scen
def filter_unconfigured(r): r.w(".gitattributes","*.x filter=nope\n"); r.w("a.x","1\n"); r.commit(); r.old(); os.utime(r.f("a.x"),(1650000000,1650000000))
@scen
def detached_packed(r): r.base(); r.w("a","2\n"); r.commit("two"); r.git("gc","-q"); r.git("checkout","-q","--detach","HEAD~1"); r.w("b/c","m\n"); r.git("add","b/c"); r.git("read-tree","HEAD"); r.w("n")
@scen
def packed_refs_diff(r):
    for i in range(60): r.w(f"p{i%5}/q{i%3}/f{i}",f"{i}\n"*20)
    r.commit()
    for i in range(0,60,7): r.w(f"p{i%5}/q{i%3}/f{i}",f"{i}\n"*20+"more\n"); r.git("commit","-qam",f"c{i}")
    r.git("gc","-q","--prune=now"); r.git("reset","-q","--soft","HEAD~4"); r.git("rm","-q","--cached","-r","p2"); r.w("p1/q0/x/y"); r.git("add","p1")
@scen
def no_tree_extension(r): r.base(); r.git("read-tree","HEAD"); r.w("a","5\n"); r.git("update-index","a"); r.git("-c","index.version=2","update-index","--force-write-index",ok=False)
@scen
def linked_worktree(r): r.base(); r.git("worktree","add","-q",OUT+"/linked_worktree_side","-b","side"); q=OUT+"/linked_worktree_side"; open(q+"/a","w").write("9\n"); open(q+"/new","w").write("9\n"); r.w("other"); r.w(".git/info/exclude","excl\n"); open(q+"/excl","w").write("")
@scen
def alternates(r):
    q=OUT+"/.alt"; os.makedirs(q); r.git("init","-q",cwd=q); open(q+"/a","w").write("1\n"); r.git("add","a",cwd=q); r.git("commit","-qm","q",cwd=q); shutil.rmtree(r.p); r.git("clone","-q","-s",q,r.p,cwd=OUT); r.w("b"); r.git("add","b"); r.git("rm","-q","--cached","a")
@scen
def big_flat_dir(r):
    for i in range(3000): r.w(f"flat/f{i}",f"{i}\n")
    r.commit(); r.old()
    for i in range(0,3000,97): r.w(f"flat/f{i}","changed\n")
    for i in range(5,3000,301): r.rm(f"flat/f{i}")
    r.rm("flat/f7"); r.w("flat/f7/x"); r.rm("flat/f8"); os.symlink("x",r.f("flat/f8")); r.w("flat/new")
@scen
def socket_and_empty_file(r): r.base(); r.w("e",""); r.commit(); r.w("e2",""); s=socket.socket(socket.AF_UNIX); q=os.getcwd(); os.chdir(r.p); s.bind("sock"); os.chdir(q); s.close()
@scen
def emptied_file_racy(r): r.w("a","1\n"); r.commit(); r.w("a","")
@scen
def big_files(r):
    random.seed(5); d=random.randbytes(9<<20); r.w("big",d); r.w("big2",d[:-1]+b"\r"); r.w("mid",d[:3<<20]); r.commit(); r.old(); r.w("big2",d); 
    for p in ("big","big2","mid"): os.utime(r.f(p),(1650000000,1650000000))
@scen
def index_missing(r): r.base(); r.rm(".git/index")
@scen
def config_include(r): r.base(); r.git("config","include.path","more"); r.w(".git/more","[core] ; c\n\tfileMode = \"no\" # x\n"); os.chmod(r.f("a"),0o755)
@scen
def commit_without_change(r): r.base(); r.git("commit","-q","--allow-empty","-m","e"); r.w("b/d/e","n\n"); r.git("add","b/d/e")
@scen
def gitdir_names(r): r.base(); r.w("b/.gitignore2"); r.w("b/.github/x"); r.w(".git2"); r.w("x.git/y")

def main():
    for f in S:
        r=Repo(f.__name__); f(r)
    print(len(S),"scenarios")
main()
