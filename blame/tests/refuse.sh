#!/bin/bash
# Things that must end in an error, not in a wrong result. Usage: refuse.sh DIR BIN...
d=$1; shift; mkdir -p $d; bad=0
for b in "$@"; do
  for set in "diff.algorithm histogram" "core.worktree /tmp"; do
    rm -rf $d/r; git init -q $d/r; (cd $d/r; printf '1\n' >a; git add a; git -c commit.gpgsign=false commit -qm x; printf '2\n' >>a; git -c commit.gpgsign=false commit -qam x; git config $set; echo 3 >>a; "$b" .git a >out 2>err && { echo "no refusal: $b $set"; exit 1; }; [ ! -s out ]) || bad=1
  done
  for f in "" /a ../a ./a a/ nope; do (cd $d/r; git config core.ignorecase false; "$b" .git "$f" >out 2>err && { echo "no error: $b '$f'"; exit 1; }; [ ! -s out ]) || bad=1; done
done; exit $bad
