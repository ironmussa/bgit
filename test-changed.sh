#!/bin/sh
# Runs only the tests that a change can break: `blood check`, the test blocks of the packages that changed, and the parts of the suites that run the changed functions, by tests-map.txt.
# usage: sh test-changed.sh [--list] [--wide] [BASE]
# The change is the worktree against BASE: where this branch left main when it is not told, so on main what is not committed. `origin/main` is all that is not published.
# --list only says what would run. Everything runs short; JOBS, REPOS and BIG are those of test-all.sh.
# A changed function takes the parts that run it. A changed type or constant takes those that run a function which names it, and so does a function that has no part.
# What more than LIMIT parts run (12) takes only the quickest LIMIT of them; --wide takes them all. What this leaves out CI runs each night (docs/agents/landing.md).
# FUNNY_TEST_EVENTS=1 also tells what runs and how it ends, in lines for funny_run_checks (scripts/events.sh).
# Exit 0 when all pass, 1 when something fails, 2 when it cannot tell.
cd "$(dirname "$0")" || exit 2
export LC_ALL=C
list=; limit=${LIMIT:-12}
while :; do case $1 in --list) list=1;; --wide) limit=100000;; -*) sed -n '3s/^# //p' "$0" >&2; exit 2;; *) break;; esac; shift; done
base=${1:-$(git merge-base HEAD main)} && base=$(git rev-parse --verify -q "$base^{commit}") || { echo "test-changed: no such commit" >&2; exit 2; }
[ -f tests-map.txt ] || { echo "test-changed: no tests-map.txt, make it with: COVER=1 QUICK=1 sh test-all.sh" >&2; exit 2; }
tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT
sh test-all.sh --parts >"$tmp/parts"
# Renames are a file that goes and one that comes.
{ git diff --name-only --no-renames "$base"; git ls-files --others --exclude-standard; } | sort -u >"$tmp/files"
[ -s "$tmp/files" ] || { echo "test-changed: nothing changed"; exit 0; }

# Items begin in the first column. This is put before the awk programs that read Blood: `item` is then what the line belongs to, as `fn NAME`, `test` or `type NAME`.
cat >"$tmp/items.awk" <<'END'
FNR == 1 { ns = ""; item = "" }
/^namespace / { ns = $2; item = "" }
/^(pub |priv )?(linear )?(fn|struct|enum|const|type|trait|impl|layer|union|interface|effect|test) / {
  s = $0; sub(/^(pub |priv )?(linear )?/, "", s); kind = s; sub(/ .*/, "", kind); sub(/^[a-z]+ +/, "", s)
  # `impl TRAIT for NAME`
  if (kind == "impl") sub(/^.* for /, "", s)
  sub(/[^A-Za-z0-9_.].*/, "", s)
  item = kind == "test" ? "test" : (kind == "fn" ? "fn " : "type ") ns "." s
}
END

# The items that changed in file $1, on both sides.
changed() {
  if git cat-file -e "$base:$1" 2>/dev/null; then git show "$base:$1"; fi >"$tmp/old"
  if [ -f "$1" ]; then cat "$1"; fi >"$tmp/now"
  git diff --no-index -U0 --no-ext-diff --no-color "$tmp/old" "$tmp/now" | sed -n 's/^@@ -\([0-9,]*\) +\([0-9,]*\) @@.*/\1 \2/p' >"$tmp/hunks"
  for side in 1 2; do
    if [ $side = 1 ]; then which=$tmp/old; else which=$tmp/now; fi
    { cat "$tmp/items.awk"; echo '
      BEGIN { while ((getline line < hunks) > 0) { split(line, h, " "); n = split(h[side], r, ","); len = n > 1 ? r[2] : 1; for (i = 0; i < len; i++) hit[r[1] + i] = 1 } }
      (FNR in hit) && item && !/^[ \t]*(\/\/.*)?$/ { print item }'; } >"$tmp/changed.awk"
    awk -v side=$side -v hunks="$tmp/hunks" -f "$tmp/changed.awk" "$which"
  done | sort -u
}

: >"$tmp/items"; : >"$tmp/units"; all=
while read -r file; do
  case $file in
    # What decides how everything is built or run.
    workspace.blood|package.lock|test-all.sh|suite/package.blood) all="$all $file";;
    */package.blood) ;; # `blood check` tells
    */*.blood) echo "${file%%/*}" >>"$tmp/units"; changed "$file" | grep -v '^test$' >>"$tmp/items";;
    *) ;; # Texts, and what no test runs.
  esac
done <"$tmp/files"
sort -u -o "$tmp/items" "$tmp/items"

# What has no part of its own: types, and functions that are new or that no part ran. Instead, the functions that name it: in its namespace by its name alone, elsewhere after the namespace.
awk 'NR == FNR { if ($1 == "fn") mapped[$2] = 1; next } $1 == "type" || !($2 in mapped) { print $2 }' tests-map.txt "$tmp/items" >"$tmp/names"
: >"$tmp/namers"
if [ -s "$tmp/names" ]; then
  { cat "$tmp/items.awk"; echo '
    BEGIN {
      while ((getline name < names) > 0) {
        # bgit.merge.Work.carry is known as carry, bgit.merge.Work as Work.
        space = "bgit"; rest = substr(name, 6)
        if (rest ~ /^[a-z_0-9]+\../) { space = space "." substr(rest, 1, index(rest, ".") - 1); rest = substr(rest, index(rest, ".") + 1) }
        method = rest ~ /\./; sub(/.*\./, "", rest)
        if (method) { methods[rest] = 1; continue }
        here[space, rest] = 1; there[space "." rest] = 1
      }
    }
    item !~ /^fn / || (item in done) || /^[ \t]*\/\// { next }
    {
      line = $0
      while (match(line, /[A-Za-z_][A-Za-z_0-9.]*/)) {
        word = substr(line, RSTART, RLENGTH); call = substr(line, RSTART + RLENGTH, 1) ~ /[(<]/; line = substr(line, RSTART + RLENGTH)
        n = split(word, w, "."); found = ((ns, w[1]) in here) || call && (w[n] in methods); path = ""
        for (i = 1; i <= n && !found; i++) { path = path (i > 1 ? "." : "") w[i]; found = path in there }
        if (found && item != "fn " ns "." w[1]) { done[item] = 1; print item; next }
      }
    }'; } >"$tmp/namers.awk"
  git ls-files -co --exclude-standard '*.blood' | grep -v '_tests\.blood$' | while read -r file; do [ ! -f "$file" ] || echo "$file"; done |
    xargs awk -v names="$tmp/names" -f "$tmp/namers.awk" | sort -u >"$tmp/namers"
fi

# The parts: first all of what few run, then for the rest as many as are missing, the quickest first. Part 0 is what the map does not have: it always runs.
awk -v limit="$limit" -v all="$all" '
  FILENAME != last { file++; last = FILENAME }
  file == 1 { there[$1] = 1; next }
  file == 2 && $1 == "part" { if ($3 in there) { name[$2] = $3; seconds[$2] = $4; total += $4; measured[$3] = 1 }; next }
  file == 2 && $1 == "fn" { runs[$2] = $3; next }
  file == 2 { next }
  $1 == "fn" && ($2 in runs) && !($2 in want) { want[$2] = runs[$2] }
  END {
    if (all) { for (p in name) list = list (list ? "," : "") p; want["everything"] = list }
    for (f in want) {
      n = split(want[f], k, ","); m = 0
      for (i = 1; i <= n; i++) if (k[i] in name) { m++; touched[k[i]] = 1 }
      if (m <= limit) { for (i = 1; i <= n; i++) if (k[i] in name) chosen[k[i]] = 1 } else wide[f] = 1
    }
    # The parts by their seconds.
    for (p in name) order[++count] = p
    for (i = 2; i <= count; i++) { x = order[i]; for (j = i - 1; j > 0 && (seconds[order[j]] > seconds[x] || seconds[order[j]] == seconds[x] && name[order[j]] > name[x]); j--) order[j + 1] = order[j]; order[j + 1] = x }
    for (f in wide) {
      n = split(want[f], k, ","); split("", in_f); have = 0
      for (i = 1; i <= n; i++) if (k[i] in name) { in_f[k[i]] = 1 }
      for (i = 1; i <= count && have < limit; i++) if (order[i] in in_f) { quick[order[i]] = 1; have++ }
    }
    for (p in quick) chosen[p] = 1
    for (p in chosen) { print "run", name[p]; time += seconds[p] }
    for (p in touched) if (!(p in chosen)) left++
    for (p in there) if (!(p in measured)) print "new", p
    print "left", left + 0; print "share", total ? int(100 * time / total + 0.5) : 0
  }' "$tmp/parts" tests-map.txt "$tmp/items" "$tmp/namers" >"$tmp/answer"
sed -n 's/^run //p' "$tmp/answer" | sort >"$tmp/chosen"
# A part that nobody has measured runs whenever something of the program changed.
if [ -s "$tmp/items" ] || [ -n "$all" ]; then sed -n 's/^new //p' "$tmp/answer" | sort >>"$tmp/chosen"; fi

units=$(sort -u "$tmp/units" | sed 's/^core$/bgit/; t; s/^/bgit./' | tr '\n' ' ')
echo "Against $(git log -1 --format='%h %s' "$base" | cut -c1-80): $(grep -c '^fn' "$tmp/items") functions and $(grep -c '^type' "$tmp/items") types or constants changed${all:+, and$all}"
[ -z "$units" ] || echo "test blocks: $units"
echo "$(wc -l <"$tmp/chosen") of $(wc -l <"$tmp/parts") parts, $(sed -n 's/^share //p' "$tmp/answer")% of the time of all: $(tr '\n' ' ' <"$tmp/chosen")"
left=$(sed -n 's/^left //p' "$tmp/answer")
[ "$left" = 0 ] || echo "Left to the night: $left more parts that also run what changed (--wide takes them)"
at=$(sed -n '2s/^# \([0-9a-f]*\) .*/\1/p' tests-map.txt)
behind=$(git rev-list --count "$at..HEAD" 2>/dev/null || echo many)
case $behind in ?|[1-3]?) ;; *) echo "The map is $behind commits old. Renew it: COVER=1 QUICK=1 sh test-all.sh";; esac
[ -z "$list" ] || exit 0

fail=0
mkdir -p work
. ./scripts/events.sh
chosen=$(cat "$tmp/chosen"); parts=0
[ -z "$chosen" ] || parts=$(($(ONLY=$chosen sh test-all.sh --shares | wc -l) + $([ -n "$NO_BUILD" ] && echo 0 || echo 1)))
started $((parts + $([ -n "$units$all" ] && echo 1 || echo 0) + $([ -n "$units" ] && echo 1 || echo 0)))
if [ -n "$units$all" ]; then
  watched "blood check" work/check.log blood check; checked=$?; cat work/check.log
  [ $checked = 0 ] || exit 1
fi
if [ -n "$units" ]; then
  # shellcheck disable=SC2086
  watched "test blocks" work/unit.log blood test $units || { tail -n 20 work/unit.log; echo "FAILED: test blocks, see work/unit.log"; fail=1; }
fi
[ -z "$chosen" ] || ONLY=$chosen QUICK=1 FUNNY_TEST_EVENTS=${FUNNY_TEST_EVENTS:+joined} sh test-all.sh || fail=1
exit $fail
