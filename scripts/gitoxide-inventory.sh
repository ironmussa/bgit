#!/bin/sh
# Checks docs/gitoxide-tests/CRATE.md against the tests in gitoxide's source, which has to be at commit 5fde445.
# usage: sh scripts/gitoxide-inventory.sh GITOXIDE_DIR [CRATE...]   without a name, every crate that has an inventory
#        sh scripts/gitoxide-inventory.sh --list GITOXIDE_DIR CRATE...   prints the tests as lines of a new inventory
# An inventory is a table: | file | test | verdict | case or reason |. A test is named by its modules and its function: a::b::name.
# Tests are found by their attribute. One that a macro makes is not: its line is added by hand, with " (macro)" behind the name.
# Exit 0 when every inventory is right, 1 when one is not, 2 when it could not check. A line that says `translate` is right, but the crate is not finished.
export LC_ALL=C
list=; [ "$1" != --list ] || { list=1; shift; }
[ $# -gt 0 ] && [ -d "$1" ] || { echo "usage: sh scripts/gitoxide-inventory.sh [--list] GITOXIDE_DIR [CRATE...]" >&2; exit 2; }
src=$(cd "$1" && pwd) || exit 2; shift
docs=$(cd "$(dirname "$0")/.." && pwd)/docs/gitoxide-tests || exit 2
[ $# -gt 0 ] || { [ -z "$list" ] || exit 2; for f in "$docs"/*.md; do c=$(basename "$f" .md); [ "$c" = README ] || [ "$c" = "*" ] || set -- "$@" "$c"; done; }
[ $# -gt 0 ] || { echo "no inventory in $docs" >&2; exit 2; }
tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT

# Each test of crate $1 as "file<TAB>name". gitoxide is formatted by rustfmt, so a module ends at the brace that stands as far in as its beginning.
tests() {
  (cd "$src/$1" && find . -name '*.rs' -type f | sort | sed 's/^\.\///') | while read -r f; do
    awk -v file="$f" '
      { match($0, /^ */); in_ = RLENGTH }
      n > 0 && in_ == at[n] && /^ *}/ { n-- }
      /^ *(pub(\([a-z]+\))? )?mod [A-Za-z0-9_]+ \{$/ { s = $0; sub(/ \{$/, "", s); sub(/.*mod /, "", s); n++; at[n] = in_; name[n] = s; next }
      /^ *#\[([A-Za-z0-9_]+::)*test(\(.*)?\]/ || /^ *#\[maybe_async::test/ { want++; next }
      want && /^ *(pub(\([a-z]+\))? )?(async )?fn \$/ { want = 0 } # the text of a macro, not a test
      want && /^ *(pub(\([a-z]+\))? )?(async )?fn [A-Za-z0-9_]+/ {
        s = $0; sub(/^ *(pub(\([a-z]+\))? )?(async )?fn /, "", s); sub(/[^A-Za-z0-9_].*/, "", s)
        p = ""; for (i = 1; i <= n; i++) p = p name[i] "::"
        print file "\t" p s; want = 0
      }
      END { if (want) print file "\t?" }' "$src/$1/$f"
  done
}

bad=0
for c; do
  [ -d "$src/$c" ] || { echo "$c: no such crate in $src" >&2; exit 2; }
  tests "$c" | sort >"$tmp/have"
  if [ -n "$list" ]; then sed 's/\t/ | /; s/^/| /; s/$/ | translate | |/' "$tmp/have"; continue; fi
  f=$docs/$c.md; ok=1
  [ -f "$f" ] || { echo "$c: no inventory"; bad=1; continue; }
  # The lines of the table as "file<TAB>test<TAB>verdict<TAB>rest"; a | inside a cell is written \|.
  sed -n 's/\\|/\&#124;/g; s/^| *\([^ |]*\.rs\) *| *\([^|]*[^ |]\) *| *\([^|]*[^ |]\) *| *\([^|]*\)|$/\1\t\2\t\3\t\4/p' "$f" >"$tmp/said"
  n=$(grep -c '^|.*\.rs *|' "$f")
  [ "$n" = "$(wc -l <"$tmp/said" | tr -d ' ')" ] || { echo "$c: a line of the table does not have four filled cells and an end"; ok=; }
  grep -v ' (macro)	' "$tmp/said" | cut -f1,2 | sort >"$tmp/named"
  comm -23 "$tmp/have" "$tmp/named" | sed "s/\t/ /; s/^/$c: no entry for /" >"$tmp/out"
  comm -13 "$tmp/have" "$tmp/named" | sed "s/\t/ /; s/^/$c: no such test: /" >>"$tmp/out"
  grep ' (macro)	' "$tmp/said" | cut -f1 | sort -u | while read -r x; do [ -f "$src/$c/$x" ] || echo "$c: no such file: $x"; done >>"$tmp/out"
  awk -F '\t' -v c="$c" '
    $3 != "covered" && $3 != "translate" && $3 != "translated" && $3 != "not applicable" { print c ": unknown verdict \"" $3 "\": " $1 " " $2 }
    ($3 == "covered" || $3 == "translated") && $4 ~ /^ *$/ { print c ": " $3 " without a case: " $1 " " $2 }
    $3 == "not applicable" && $4 ~ /^ *$/ { print c ": not applicable without a reason: " $1 " " $2 }' "$tmp/said" >>"$tmp/out"
  [ ! -s "$tmp/out" ] || { cat "$tmp/out"; ok=; }
  count() { awk -F '\t' -v v="$1" '$3 == v { n++ } END { print n + 0 }' "$tmp/said"; }
  echo "$c: $(wc -l <"$tmp/have" | tr -d ' ') tests, $(grep -c ' (macro)	' "$tmp/said") more by macros; $(count covered) covered, $(count translated) translated, $(count translate) to translate, $(count "not applicable") not applicable${ok:+: ok}"
  [ -n "$ok" ] || bad=1
done
exit $bad
