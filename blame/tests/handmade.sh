#!/bin/bash
# handmade.sh DIR: small repositories for single cases, each in its own folder.
set -e; mkdir -p "$1"; cd "$1"; root=$PWD; t=1700000000
new() { cd "$root"; rm -rf "$1"; git init -q -b master "$1"; cd "$1"; git config gc.auto 0; git config commit.gpgsign false; t=1700000000; }
ci() { t=$((t+${STEP:-60})); git add -A; GIT_AUTHOR_DATE="$t +0000" GIT_COMMITTER_DATE="$t +0000" git commit -q --allow-empty -m "${1:-x}"; }
mg() { t=$((t+${STEP:-60})); GIT_AUTHOR_DATE="$t +0000" GIT_COMMITTER_DATE="$t +0000" git merge -q --no-ff -m merge "$@" >/dev/null 2>&1; }
s() { seq "$1" "$2" | sed "s/^/${3:-line} /"; }

new single; s 1 9 >a; printf 'no newline' >b; : >empty; printf '\n' >nl; ci
new deleted-readded; s 1 30 >a; s 1 5 >b; ci; sed -i 3,5d a; ci; git rm -q a; ci; s 1 20 other >a; ci; s 1 30 >>a; ci; sed -i 25s/$/x/ a; ci
new conflict; s 1 40 >a; ci; git checkout -q -b side; sed -i '10,14s/$/ side/; 30s/$/ S/' a; ci; sed -i 2d a; ci; git checkout -q master; sed -i '12,16s/$/ main/; 35s/$/ M/' a; ci
  mg side || true; sed -i '/^[<=>]/d' a; ci merge; sed -i 1i\\top a; ci
new evil; s 1 40 >a; ci; git checkout -q -b side; sed -i '10s/$/ side/' a; ci; git checkout -q master; sed -i '30s/$/ main/' a; ci
  mg --no-commit side || true; sed -i '20s/$/ evil/; 10s/side/changed/' a; echo new >only-in-merge; ci merge; sed -i 5d a; ci
new octopus; s 1 60 >a; ci; for i in 1 2 3; do git checkout -q -b o$i master; sed -i "$((i*15))s/$/ o$i/" a; ci; done; git checkout -q master; echo x >b; ci; mg o1 o2 o3; sed -i 1d a; ci
new rename-edit; s 1 50 >a; s 1 50 other >b; ci; mkdir d; git mv a d/x; sed -i '7,9s/$/ e/' d/x; ci; git mv d/x "d/with space"; sed -i 20d "d/with space"; sed -i 3d b; ci; git mv "d/with space" a; ci; sed -i '40s/$/ last/' a; ci
new rename-both-sides; s 1 50 >f; ci; git checkout -q -b side; git mv f g; sed -i 5s/$/s/ g; ci; git checkout -q master; git mv f h; sed -i 45s/$/m/ h; ci
  mg -s ours side || true; cat g h 2>/dev/null >both || true; git checkout -q side -- g; cat g h >joined; git rm -q --cached h g 2>/dev/null; rm -f h g both; ci merge; sed -i 60d joined; ci
new rename-merge-paths; s 1 60 >f; ci; git checkout -q -b side; sed -i '50,55s/$/ side/' f; ci; sed -i 10s/$/q/ f; ci; git checkout -q master; git mv f g; sed -i '5,8s/$/ main/' g; ci; mg side || true; git add -A; git diff --cached --quiet || ci merge; sed -i 30d g; ci
new candidates; for i in 1 2 3 4 5 6; do { s 1 60; s 1 $((i*3)) "v$i"; } >old$i; done; s 1 50 q >keep; ci
  mkdir n; for i in 1 2 3 4; do { s 1 60; s 1 $((i*3+1)) "v$i"; echo end; } >n/new$i; done; cp old5 n/same; git rm -q old1 old2 old3 old5 old6; ci; for f in n/*; do sed -i 4d $f; done; ci
new exact-copies; s 1 20 >x; mkdir a b c; cp x a/f; cp x b/g; ci; git mv a/f c/g; git mv b/g c/h; git mv x c/x; ci; sed -i 3s/$/z/ c/*; ci
new basename; mkdir a b; s 1 40 >a/name; s 1 40 >a/other; ci; { s 1 32; s 1 6 n; } >b/name; { s 1 39; } >b/zzz; git rm -q a/name a/other; ci; sed -i 2d b/*; ci
new small-rename; printf '1\n2\n' >a; ci; git rm -q a; printf '1\n2\n3\n' >b; : >e1; ci; git mv e1 e2; ci; echo text >e2; ci
new dir-to-file; mkdir a; s 1 20 >a/x; s 1 9 >k; ci; git rm -rq a; s 1 20 >a; ci; sed -i 4d a; ci; git rm -q a; mkdir a; s 1 19 >a/x; ci
new modes; s 1 20 >a; ln -s a l; ci; chmod +x a; ci; sed -i 4d a; rm l; ln -s k l; ci; rm l; s 1 5 >l; ci; sed -i 3d l; ci
new same-dates; s 1 80 >a; STEP=0 ci; for i in 1 2 3 4; do git checkout -q -b s$i master; for k in 1 2; do sed -i "$((i*12+k))s/$/ s$i$k/" a; STEP=0 ci; done; git checkout -q master; sed -i "$((i*3))s/$/ m$i/" a; STEP=0 ci; done; for i in 1 2 3 4; do STEP=0 mg s$i || { sed -i "/^[<=>]/d" a; STEP=0 ci; }; done
new skewed; s 1 80 >a; ci; for i in 1 2 3; do git checkout -q -b s$i master; for k in 1 2 3; do sed -i "$((i*12+k))s/$/ s$i$k/" a; STEP=-500 ci; done; git checkout -q master; sed -i "$((i*3))s/$/ m$i/" a; ci; mg s$i || { sed -i "/^[<=>]/d" a; ci; }; done
new crlf; printf '* text=auto\n*.bin -diff\n*.lf text eol=lf\n*.raw -text\n[attr]asis -text -diff\nq/** asis\n*.w diff=words\n/top*.x text\nd?r/[a-c]*.y crlf\n' >.gitattributes; mkdir q dir; for f in a.txt b.bin c.lf d.raw q/z e.w top1.x dir/b.y dir/d.y; do s 1 12 | sed 's/$/\r/' >$f; done; git add -A >/dev/null 2>&1; ci
  for f in a.txt b.bin c.lf d.raw q/z e.w top1.x dir/b.y dir/d.y; do sed -i 4d $f; done; ci; for f in a.txt c.lf d.raw e.w top1.x dir/b.y dir/d.y; do printf 'dirty\r\n' >>$f; done
new crlf-config; git config core.autocrlf true; s 1 12 | sed 's/$/\r/' >a; printf 'a\r\nb\rc\r\n' >lone; ci 2>/dev/null; sed -i 5d a; ci 2>/dev/null; printf 'x\r\n' >>a; echo y >>lone
new crlf-committed; s 1 12 | sed 's/$/\r/' >a; s 1 12 >b; ci; sed -i 's/\r$//' a; sed -i 's/$/\r/' b; ci; sed -i 3d a b; ci
new worktree; s 1 40 >a; s 1 5 >gone; s 1 5 >bin; mkdir w; s 1 9 >w/x; ci; sed -i 4d a; ci; { echo top; sed '20,22s/$/ new/; 30d' a; echo end; } >b; mv b a; rm gone; printf 'a\0b\n' >bin; echo untracked >un; rm -r w; echo file >w; : >empty; git add empty; s 1 3 >part; printf tail >>part
new binary; printf 'a\0b\nc\n' >once; printf 'a\0b\nc\n' >twice; s 1 9 >turned; ci; printf 'a\0b\nd\n' >twice; printf '1\0\n' >turned; ci; s 1 9 >turned; ci
new bytes; printf 'caf\xe9\nok\n\xff\xfe\xe2\x82\nend \xe2\x82\xac\n\xf0\x9f\x98\x80\xf0\x9f\n\xed\xa0\x80\n\xc0\x80\xf5\n' >"l$(printf '\xe9')tin"; ci; echo more >>"l$(printf '\xe9')tin"; ci
new shallow-src; for i in 1 2 3 4 5; do s 1 $((i*4)) >a; ci; done; cd "$root"; rm -rf shallow; git clone -q --depth 3 "file://$root/shallow-src" shallow
new detached; s 1 9 >a; ci; sed -i 3d a; ci; git tag -a t -m t; sed -i 3d a; ci; git checkout -q --detach HEAD~1; git pack-refs --all
new bare-src; s 1 9 >a; ci; printf '*.d -diff\n' >.gitattributes; s 1 9 >x.d; ci; sed -i 3d a x.d; ci; cd "$root"; rm -rf bare; git clone -q --bare bare-src bare
new minimal; git config diff.algorithm minimal; for i in 1 2 3 4 5 6; do awk -v s=$i 'BEGIN{srand(s); for(i=0;i<900;i++) print int(rand()*'$((i*9))')}' >a; ci; done
new long; for i in 1 2 3 4; do awk -v s=$i 'BEGIN{srand(s); for(i=0;i<9000;i++) print int(rand()*3000)}' >a; ci; done
new deep; mkdir -p a/b/c/d/e; s 1 20 >a/b/c/d/e/f; s 1 20 >a/b/c/d/g; ci; for i in 1 2 3; do sed -i ${i}s/$/k/ a/b/c/d/g; ci; sed -i ${i}d a/b/c/d/e/f; ci; done; git mv a/b/c z; ci; sed -i 9d z/d/e/f; ci
