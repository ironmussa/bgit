#!/bin/bash
# Rebuilds all binaries and compares them with gix. Exit status 0 only if everything is equal. SEEDS and FILES change the amount.
cd "$(dirname "$0")" || exit 2; here=$PWD; root=$(dirname "$here"); wt=${REPOS:-/home/claude/bench/repos}/wt; work=$root/work/blame; fail=0
export GIX=${GIX:-/home/claude/src/gitoxide/target/release/gix} GIT_CONFIG_COUNT=0
bad() { echo "FAILED: $1"; fail=1; }
(cd "$root" && blood check bgit.blame && blood build bgit.blame.main --opt 3 --lto thin -o bin/blame) || exit 1
bins=("$root/bin/blame")
rm -rf "$work"; mkdir -p "$work"

echo "== hand-made repositories"
tests/handmade.sh "$work/hand" >/dev/null 2>&1 || bad handmade.sh
tests/hm.sh "$work/hand" "${bins[@]}" | tee "$work/hand.log" | grep DIFF; grep -c 'different 0$' "$work/hand.log"
[ "$(grep -vc 'different 0$' "$work/hand.log")" = 0 ] || bad hand-made
echo "== bare repository"
for f in a x.d .gitattributes; do
  (cd "$work/hand/bare" && "$GIX" blame $f 2>/dev/null) >"$work/g"
  for b in "${bins[@]}"; do "$b" "$work/hand/bare" $f 2>/dev/null | cmp - "$work/g" || bad "bare $f"; done
done
echo "== errors instead of wrong results"; tests/refuse.sh "$work/refuse" "${bins[@]}" || bad refuse
echo "== random histories"
n=0; for s in $(seq 1 ${SEEDS:-200}); do
  python3 tests/fuzzrepo.py "$work/fuzz" $s || bad "fuzzrepo $s"
  o=$(cd "$work/fuzz" && git ls-files -z | xargs -0 "$here/tests/compare.sh" "${bins[@]}" -- "$work/fuzz") || { bad "seed $s"; echo "$o"; }
  n=$((n + $(echo "$o" | sed -n 's/^compared \([0-9]*\),.*/\1/p'))); rm -rf "$work/fuzz"
done; echo "$n comparisons"
echo "== git repository"
python3 tests/pick.py $wt ${FILES:-120} | xargs -0 tests/compare.sh "${bins[@]}" -- $wt || bad "git repository"
echo "== git repository with a commit-graph"
git clone -q --local $wt "$work/graph" && git -C "$work/graph" commit-graph write --no-progress --reachable 2>/dev/null
python3 tests/pick.py $wt 30 | xargs -0 tests/compare.sh "${bins[@]}" -- "$work/graph" || bad "commit-graph"
rm -rf "$work"; [ $fail = 0 ] && echo "all equal"; exit $fail
