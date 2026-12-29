#!/bin/sh
# Builds status and compares it with git on scenarios, damaged input, random repositories and large worktrees. Exit 0 only if all pass.
cd "$(dirname "$0")/.." || exit 1
fail=0; ok() { "$@" || { echo "FAILED: $*"; fail=1; }; }
w=$PWD/work/status; t=status/t; P=$PWD/bin/status; big=${BIG:-/home/claude/spike/status}
blood check bgit.status && blood build bgit.status.main --opt 3 --lto thin -o bin/status || exit 1
mkdir -p "$w"
echo "== scenarios"; ok python3 $t/scen.py "$w/repos"; GIX_PATH=${GIX:-/home/claude/src/gitoxide/target/release/gix} GIX=1 ok python3 $t/cmp.py "$w/repos" "$P"
echo "== refusals and damaged indexes"; ok python3 $t/refuse.py "$w/refuse" "$P"
echo "== random repositories"; ok python3 $t/fuzz.py "$w/fz" ${SEED:-1} ${COUNT:-400} "$P"
echo "== large worktrees"
mkdir -p "$w/bigs"; for x in big touched synth synth-edited edited1 edited2 edited3; do ln -sfn "$big/$x" "$w/bigs/$x"; done
ok python3 $t/cmp.py "$w/bigs" "$P"
[ $fail = 0 ] && echo "ALL PASS" || echo "SOME FAILED"; exit $fail
