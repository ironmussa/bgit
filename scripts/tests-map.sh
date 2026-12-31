#!/bin/sh
# tests-map.txt: for each function, the parts of the suites that run it. test-all.sh calls this when COVER=1.
#   sh scripts/tests-map.sh names            from `llvm-profdata show --all-functions --counts` to the names of the functions that ran
#   sh scripts/tests-map.sh write TMP ONLY   writes the map from TMP/covered (ID PART EXIT) and TMP/cover/ID.fns; with ONLY the other parts keep what they had
export LC_ALL=C
case $1 in
  names)
    # [blood;]blood$PACKAGE_NAME[_HASH]$HASH, where NAME is that of `blood map`; one that is generic has a hash more for each of its forms.
    awk '/^  [^ ].*:$/ { name = $1 } /Block counts:|Function count:/ && /[1-9]/ && name ~ /^(blood;)?blood\$bgit/ { print name; name = "" }' |
      sed -E 's/:$//; s/\$[0-9a-f]{32}$//; s/_[0-9a-f]{12,}$//; s/^(blood;)?blood\$[a-z.]*_//' | sort -u
    exit;;
  write) tmp=$2 only=$3;;
  *) sed -n '2,4s/^# *//p' "$0" >&2; exit 2;;
esac
# To look at: the functions of each part.
while read -r id part _; do mkdir -p "work/cover/parts/$(dirname "$part")" && cp "$tmp/cover/$id.fns" "work/cover/parts/$part.$id"; done <"$tmp/covered"
# Only the functions that `blood map` knows, not those that the compiler makes.
mkdir -p work/complexity
blood map --hotspots --limit 1000000 --json --db work/complexity/db >"$tmp/map.json" 2>work/cover/map.log || { echo "FAILED: blood map, see work/cover/map.log"; exit 1; }
sed 's/},{/}\n{/g' "$tmp/map.json" | sed -n '/"kind":"fn"/s/.*"name":"\(bgit[^"]*\)","file":.*/\1/p' | sort -u >"$tmp/known"
[ -s "$tmp/known" ] && [ -s "$tmp/covered" ] || { echo "FAILED: nothing was counted, see work/cover"; exit 1; }
sh test-all.sh --parts >"$tmp/there"
old=tests-map.txt; [ -f "$old" ] || old=/dev/null
# Lines `part NAME SECONDS` and `fn NAME PART`. What a part had stays when it did not run now, or failed: it may have ended early. One that test-all.sh no longer has, as after a split, goes.
{
  awk 'NR == FNR { part[$1] = $2; next } { id = $2; sub(/.*\./, "", id) } id in part { s[part[id]] += $1 } END { for (p in s) print "part", p, s[p] }' "$tmp/covered" "$tmp/times"
  while read -r id part _; do sed "s#^#fn #; s#\$# $part#" "$tmp/cover/$id.fns"; done <"$tmp/covered"
  awk -v some="$only" -v there="$tmp/there" '
    BEGIN { while ((getline p < there) > 0) is[p] = 1 }
    NR == FNR { ran[$2] = 1; if ($3 != 0) failed[$2] = 1; next }
    $1 == "part" { if (!($3 in is)) next; name[$2] = $3; if (some != "" && !($3 in ran)) print "part", $3, $4; next }
    $1 == "fn" { n = split($3, k, ","); for (i = 1; i <= n; i++) if (k[i] in name) { p = name[k[i]]; if ((p in failed) || some != "" && !(p in ran)) print "fn", $2, p } }' "$tmp/covered" "$old"
} | sort -u >"$tmp/lines"
grep '^part' "$tmp/lines" >"$tmp/parts.sorted"; grep '^fn' "$tmp/lines" >"$tmp/fns.sorted"
{
  echo "# The parts of the suites that run each function. Written by COVER=1 QUICK=1 sh test-all.sh, read by test-changed.sh: part NUMBER NAME SECONDS (of the slow programs), fn NAME NUMBERS."
  # A map in which only some parts are new is as old as the rest.
  if [ -n "$only" ] && [ "$old" != /dev/null ]; then sed -n 2p "$old"; else echo "# $(git rev-parse --short HEAD) $(date +%F)"; fi
  awk 'FILENAME != last { file++; last = FILENAME }
    file == 1 { known[$1] = 1; next }
    $1 == "part" { number[$2] = ++n; print "part", n, $2, $3; next }
    !($2 in known) { next }
    $2 != name { if (name) print line; name = $2; line = "fn " $2 " " number[$3]; next }
    { line = line "," number[$3] }
    END { if (name) print line }' "$tmp/known" "$tmp/parts.sorted" "$tmp/fns.sorted"
} >"$tmp/new" && cp "$tmp/new" tests-map.txt
echo "tests-map.txt: $(grep -c '^fn' tests-map.txt) functions, $(grep -c '^part' tests-map.txt) parts"
