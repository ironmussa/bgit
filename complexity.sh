#!/bin/sh
# Checks the cyclomatic complexity (cc) that `blood map` gives each function.
# usage: sh complexity.sh [FILE...]   only the functions of these files, or all
#        sh complexity.sh --update    writes complexity.txt again
# A function fails above LIMIT, or, if complexity.txt has it, above the number there.
# Exit 0 when all are within, 1 when one is not, 2 when it could not measure.
LIMIT=20
cd "$(dirname "$0")" || exit 2
PATH="$PATH:$HOME/.blood/bin"; export LC_ALL=C
command -v blood >/dev/null || { echo "complexity: blood is not in PATH" >&2; exit 2; }
tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT
mkdir -p work/complexity
# Its own database, so that it does not stop a build that is running.
blood map --hotspots --limit 1000000 --json --db work/complexity/db >"$tmp/json" 2>"$tmp/err" || {
  blood map --hotspots --limit 1 --db work/complexity/db 2>&1 | head -20 >&2 # the same error, to be read
  echo "complexity: blood map failed" >&2; exit 2
}
# One line for each function of the workspace: name, cc, file.
sed 's/},{/}\n{/g' "$tmp/json" | sed -n '/"kind":"fn"/s/.*"name":"\(bgit\.[^"]*\)","file":"\([^"]*\)".*"cc":\([0-9]*\),.*/\1 \3 \2/p' | sort -u >"$tmp/now"
[ -s "$tmp/now" ] || { echo "complexity: blood map gave no functions" >&2; exit 2; }

if [ "$1" = --update ]; then
  awk -v limit=$LIMIT '$2 > limit { print $1, $2 }' "$tmp/now" >complexity.txt
  echo "complexity.txt: $(wc -l <complexity.txt) functions above $LIMIT"
  exit 0
fi
[ -f complexity.txt ] || { echo "complexity: no complexity.txt, run: sh complexity.sh --update" >&2; exit 2; }
: >"$tmp/files"
[ $# = 0 ] || printf '%s\n' "$@" >"$tmp/files"
awk -v limit=$LIMIT -v some=$# -v files="$tmp/files" '
  FILENAME == files { want[$0] = 1; next }
  FILENAME == "complexity.txt" { old[$1] = $2; next }
  some && !($3 in want) { next }
  { n++; max = ($1 in old) ? old[$1] : limit }
  $2 > max { bad++; print $3 ": " $1 " has cc " $2 (($1 in old) ? ", it was " max : ", the limit is " limit) }
  ($1 in old) && $2 < old[$1] { better++ }
  END {
    print "complexity: " n + 0 " functions checked, " bad + 0 " too complex"
    if (better) print better " are simpler than in complexity.txt: sh complexity.sh --update"
    if (bad) print "Split them, or accept the new numbers with: sh complexity.sh --update"
    exit bad > 0
  }' "$tmp/files" complexity.txt "$tmp/now"
