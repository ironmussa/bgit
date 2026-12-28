#!/bin/bash
# compare.sh BIN... -- WORKTREE FILE... : compares stdout and success with gix. Prints one line per difference; the last line has the counts.
G=${GIX:-/home/claude/src/gitoxide/target/release/gix}; bins=()
while [ "$1" != -- ]; do bins+=("$1"); shift; done; shift
w=$1; shift; t=$(mktemp -d); n=0; bad=0; cd "$w" || exit 2
for f in "$@"; do
  "$G" blame "$f" >$t/g 2>$t/ge; g=$?; [ $g = 0 ] || g=1
  for b in "${bins[@]}"; do
    "$b" .git "$f" >$t/o 2>$t/oe; o=$?; [ $o = 0 ] || o=1; n=$((n+1))
    if [ $o != $g ] || ! cmp -s $t/g $t/o; then bad=$((bad+1)); echo "DIFF $w $f $b: gix exit $g ($(tail -1 $t/ge | cut -c1-90)), ours $o ($(tail -1 $t/oe)), $(diff $t/g $t/o | grep -c '^[<>]') lines"; fi
  done
done
rm -rf $t; echo "compared $n, different $bad"; [ $bad = 0 ]
