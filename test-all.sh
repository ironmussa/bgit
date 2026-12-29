#!/bin/sh
# Runs every suite; QUICK=1 for the short forms. Exit 0 only if all pass. ONLY="a b" runs just those.
cd "$(dirname "$0")" || exit 1
mkdir -p work; fail=0; q=${QUICK:+--quick}
[ -n "$ONLY" ] || { blood check && blood test >work/unit.log 2>&1 || { echo "FAILED: check or test blocks, see work/unit.log"; fail=1; }; }
blood build bgit.suite.main --release -o bin/suite >work/suite.log 2>&1 || { echo "FAILED: build of the suites, see work/suite.log"; exit 1; }
one() { # name, file; some suites are in Blood, in suite/
  case $1 in archive|fsck|graph|init|notes) set -- "$1" bin/suite "$1";; *) set -- "$1" python3 -I "$2";; esac
  "$2" "$3" ${4:+"$4"} $q >"work/$1.log" 2>&1 && echo "ok   $1: $(tail -1 "work/$1.log" | cut -c1-150)" || { echo "FAIL $1: see work/$1.log"; fail=1; }
}
for x in ${ONLY:-config refs write rev attr diff pack indexpack gc graph fsck pretty history archive notes report apply mail cli hooks merge worktree submodule net push http depth serve init remote mv where small patch sign blame-cli lists}; do
  case $x in verify) blood test bgit.verify >work/verify.log 2>&1 && echo "ok   verify" || { echo "FAIL verify: see work/verify.log"; fail=1; };; push|http|depth|serve) one $x net/${x}_test.py;; init|remote|mv|where|small|patch) one $x cli/${x}_test.py;; blame-cli) one $x cli/blame_test.py;; lists) one $x cli/refs_test.py;; *) one $x $x/test.py;; esac
done
[ -n "$ONLY" ] || for x in status blame; do bash $x/test.sh >work/$x.log 2>&1 && echo "ok   $x" || { echo "FAIL $x: see work/$x.log"; fail=1; }; done
exit $fail
