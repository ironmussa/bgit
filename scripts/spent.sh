#!/bin/sh
# Where the time of the suites goes: in git, in bgit, or in the rest (the suite itself, copies, other programs).
# usage: sh scripts/spent.sh PART...    the parts as in ONLY of test-all.sh, whose variables also count here: `sh test-all.sh --parts` has the names
# Runs them short and one at a time (JOBS), with a script in front of git and of bgit that notes how long each call took. The answer is also in work/spent.log.
# The rest has the start of that script too, some milliseconds for each call: compare with work/times.log of a run without it. Under load all of it takes much longer: read the shares, not the seconds.
# What git or bgit starts itself is in the time of the outer call. Programs of single packages, as bin/net, count as rest. Calls at the same time add up, as with servers.
# Not for the part gc/race,kill: it kills bgit, and here only the script in front of it would die.
cd "$(dirname "$0")/.." || exit 2
[ $# -gt 0 ] || { sed -n '3s/^# //p' "$0" >&2; exit 2; }
bash=$(command -v bash) && "$bash" -c '[ -n "$EPOCHREALTIME" ]' || { echo "spent: needs bash 5" >&2; exit 2; }
git=$(command -v git) || { echo "spent: no git" >&2; exit 2; }
if [ -z "$BGIT" ]; then
  BGIT=$PWD/bin/bgit; mkdir -p bin work
  [ -n "$NO_BUILD" ] || blood build bgit.cli.main --opt 3 --lto thin -o bin/bgit >work/build.log 2>&1 || { echo "spent: cannot build bgit, see work/build.log" >&2; exit 2; }
fi
case $BGIT in /*) ;; *) BGIT=$PWD/$BGIT;; esac
[ -x "$BGIT" ] || { echo "spent: no program $BGIT" >&2; exit 2; }
tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/bin"; : >"$tmp/calls"

# front NAME PROGRAM: a line for each call has the number of the part, NAME, `b` in a repository of bgit (folders b and bgit; some suites name them otherwise), the command and the microseconds.
front() {
  { echo "#!$bash"; echo "who=$1 real='$2' calls='$tmp/calls'"; cat <<'END'
[ -z "$BGIT_SPENT" ] || exec "$real" "$@"
# The shell adds these to the environment; the suite leaves them out on purpose.
export -n PWD OLDPWD SHLVL
id=0; case $PWD in */run/*) id=${PWD#*/run/}; id=${id%%/*};; esac
side=-; case $PWD/ in */t/*bgit/*|*/t/b/*|*/t/*/b/*) side=b;; esac
what=-; skip=
for a in "$@"; do
  if [ -n "$skip" ]; then skip=; continue; fi
  case $a in -c|-C|--git-dir|--work-tree|--namespace) skip=1;; -*) ;; *) what=${a//[^a-zA-Z0-9-]/_}; break;; esac
done
from=$EPOCHREALTIME
BGIT_SPENT=1 "$real" "$@"
code=$?
to=$EPOCHREALTIME
echo "$id $who $side ${what:--} $((${to/[.,]/} - ${from/[.,]/}))" >>"$calls"
exit $code
END
  } >"$tmp/bin/$1" && chmod +x "$tmp/bin/$1"
}
front git "$git"; front bgit "$BGIT"

rm -f work/times.log
PATH=$tmp/bin:$PATH BGIT=$tmp/bin/bgit ONLY=$* QUICK=${QUICK-1} JOBS=${JOBS:-1} sh test-all.sh; failed=$?
[ -s work/times.log ] && [ -s "$tmp/calls" ] || { echo "spent: nothing was measured" >&2; exit 1; }

# `could` is the most that a cache of answers could save: git where it only reads, except in the repository of bgit's side, whose content bgit has written.
awk '
  BEGIN {
    n = split("annotate archive blame cat-file check-attr check-ignore check-mailmap check-ref-format cherry count-objects describe diff diff-files diff-index diff-tree for-each-ref fsck grep log ls-files ls-tree merge-base name-rev range-diff rev-list rev-parse shortlog show show-branch show-ref var verify-commit verify-pack verify-tag whatchanged", r, " ")
    for (i = 1; i <= n; i++) reads[r[i]] = 1
    form = "%-52s %7s %7s %7s %7s %7s %7s %7s\n"
    printf form, "seconds of each part", "all", "git", "bgit", "rest", "could", "gits", "bgits"
  }
  FILENAME != last { file++; last = FILENAME }
  file == 1 { id = $2; sub(/.*\./, "", id); all[id] = $1; name[id] = $2 " " $3; order[++parts] = id; next }
  {
    s = $5 / 1000000; time[$1, $2] += s; count[$1, $2]++
    if ($2 == "git") { by[$4] += s; calls[$4]++; if ($3 == "b") by_b[$4] += s; if (($4 in reads) && $3 != "b") could[$1] += s }
    if (!($1 in all)) stray++
  }
  END {
    for (i = 1; i <= parts; i++) {
      p = order[i]; rest = all[p] - time[p, "git"] - time[p, "bgit"]
      printf form, substr(name[p], 1, 52), all[p], sprintf("%.1f", time[p, "git"]), sprintf("%.1f", time[p, "bgit"]), sprintf("%.1f", rest), sprintf("%.1f", could[p]), count[p, "git"] + 0, count[p, "bgit"] + 0
      A += all[p]; G += time[p, "git"]; B += time[p, "bgit"]; C += could[p]
    }
    if (A) printf "\nof all: git %.0f%%, bgit %.0f%%, rest %.0f%%; a cache of answers could save at most %.0f%%\n", 100 * G / A, 100 * B / A, 100 * (A - G - B) / A, 100 * C / A
    if (stray) print stray " calls ran outside the folder of a part and are only in the list below"
    print "\nthe commands of git that took longest: seconds, of them in the repository of bgit, calls"
    for (k = 1; k <= 15; k++) {
      best = ""; for (c in by) if (best == "" || by[c] > by[best]) best = c
      if (best == "") break
      printf "%8.1f %8.1f %7d  %s\n", by[best], by_b[best], calls[best], best; delete by[best]
    }
  }' work/times.log "$tmp/calls" >work/spent.log
cat work/spent.log
exit $failed
