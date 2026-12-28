#!/bin/bash
# hm.sh DIR BIN...: compares every file of every repository in DIR.
here=$(cd "$(dirname "$0")"; pwd); d=$1; shift; bad=0
for r in $d/*/; do [ -d $r/.git ] || continue
  o=$(cd $r; { git ls-files -z; git ls-files -z -o; } | sort -zu | xargs -0 $here/compare.sh "$@" -- $r) || bad=1
  echo "$(basename $r): $o"
done; exit $bad
