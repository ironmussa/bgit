#!/bin/sh
# Runs every suite; QUICK=1 for the short forms. Exit 0 only if all pass. ONLY="a b" runs just those.
# blame and status also compare with gix (GIX), and status with large worktrees (BIG): without those they fail.
cd "$(dirname "$0")" || exit 1
mkdir -p work; fail=0; q=${QUICK:+--quick}
[ -n "$ONLY" ] || { blood check && blood test >work/unit.log 2>&1 || { echo "FAILED: check or test blocks, see work/unit.log"; fail=1; }; }
blood build bgit.suite.main --release -o bin/suite >work/suite.log 2>&1 || { echo "FAILED: build of the suites, see work/suite.log"; exit 1; }
for x in ${ONLY:-config refs write rev attr diff lang pack indexpack gc graph fsck pretty history archive notes report apply mail cli hooks merge worktree submodule net push http depth serve init remote mv where small patch sign blame-cli lists status blame}; do
  case $x in verify) set -- blood test bgit.verify;; *) set -- bin/suite "$x" $q;; esac
  "$@" >"work/$x.log" 2>&1 && echo "ok   $x: $(tail -1 "work/$x.log" | cut -c1-150)" || { echo "FAIL $x: see work/$x.log"; fail=1; }
done
exit $fail
