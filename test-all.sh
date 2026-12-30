#!/bin/sh
# Runs every suite, many at a time; QUICK=1 for the short forms. SHA256=1 makes the repositories of the cases in that format. Exit 0 only if all pass. ONLY="a b" runs just those. JOBS is how many run at once: as many as there are cores.
# status also compares large worktrees (BIG): without them it fails.
# Programs are built once, unless NO_BUILD is set; BGIT names another bgit. Every part of a suite runs in a folder of its own below TMPDIR, because a disk that many write to
# at once is slow. The log of suite X is work/X.log, and
# work/times.log has the seconds of each part; the folder of a part that failed stays in work/X/.
# A part that takes more than LIMIT seconds (20 minutes in the short form, 4 hours in the long one) stands still: it is ended, fails, and its log says which programs were running.

# How the long suites are split: NAME PART|PART..., where a part is SECTION,SECTION...; with @N at its end it runs as N shares of its cases.
# One more part has all the other sections (--but), so that a new or renamed one is never left out: name all but the last of a suite. What takes longest comes first.
split() { cat <<'END'
indexpack damaged|hand,git
depth bundle@3|shallow@3
rev big
blame git
merge told@4|cleanup|rebases|steps|bisect|random,gitgit,trees|patches@3|patched|octopus,hooks,subtree,folders|stash,ranges|autostash,titles,rerere,drivers
blame-cli real|files|fuzz,blocks,filters
gc random|race,kill
patch random|ways|edit
serve pairs|push
mv submodules|removing submodules|files
attr cleaning|encodings,conversions,filters,pathspecs
worktree sparse|random,content
submodule recurse|update
sign sequence|merge,ssh,status
mail threes@3|ams|infos,splits
net fetch|random fetches,broken servers
history attributes,walks|changes
remote pull|pushsubs,subs
write young_entries
END
}
ALL="apply tools report options push lists diff small status refs fsck hooks config where cli pack notes http pretty init archive lang graph format"

# The programs that work below folder $1: number, that of the parent, where the kernel holds it, and the words.
running() {
  set +f
  for q in /proc/[0-9]*; do
    case $(readlink "$q/cwd") in "$1"|"$1"/*) echo "  ${q#/proc/} $(sed -n 's/^PPid:.//p' "$q/status") $(cat "$q/wchan") $(tr '\0' ' ' <"$q/cmdline" | cut -c1-200)";; esac
  done
}

# One part, called by xargs: test-all.sh --part TMP ID SUITE ARGUMENTS, these with commas between them.
if [ "$1" = --part ]; then
  tmp=$2 id=$3 x=$4 top=$PWD; d=$tmp/run/$id; log=$tmp/log/$x.$id
  if [ "$x" = verify ]; then blood test bgit.verify >"$log" 2>&1; echo $? >"$log.exit"; exit 0; fi
  mkdir -p "$d" && cp workspace.blood "$d" && ln -s "$tmp/bin" "$d/bin" && cd "$d" || exit 0
  args=$5; IFS=,; set -f; set -- $args; unset IFS; t=$(date +%s)
  limit=${LIMIT:-$([ -n "$QUICK" ] && echo 1200 || echo 14400)}
  { timeout "$((limit - 3))" tail --pid=$$ -f /dev/null || running "$d" >"$log.running"; } >/dev/null 2>&1 &
  timeout -k 10 "$limit" bin/suite "$x" ${QUICK:+--quick} ${SHA256:+--sha256} "$@" >"$log" 2>&1; r=$?
  [ $r != 124 ] && [ $r != 137 ] || { echo "FAIL $x $args: ended after $limit seconds, while these were running"; cat "$log.running"; } >>"$log"
  cd "$top" || exit 0
  [ $r = 0 ] || { mkdir -p "work/$x" && mv "$d/work/$x/t" "work/$x/failed.$id"; } 2>/dev/null
  rm -rf "$d"
  echo "$(($(date +%s) - t)) $x.$id $args" >>"$tmp/times"
  echo $r >"$log.exit"
  exit 0
fi

cd "$(dirname "$0")" || exit 1
mkdir -p work bin; fail=0
[ -n "$ONLY" ] || { blood check && blood test >work/unit.log 2>&1 || { echo "FAILED: check or test blocks, see work/unit.log"; fail=1; }; }
suites=${ONLY:-$(split | cut -d' ' -f1) $ALL}

if [ -z "$JOBS" ]; then
  JOBS=$(nproc)
  # A container may use less than the machine has.
  if read -r quota period 2>/dev/null </sys/fs/cgroup/cpu.max && [ "$quota" != max ]; then
    n=$(((quota + period - 1) / period)); [ "$n" -ge "$JOBS" ] || JOBS=$n
  fi
fi

if [ -z "$NO_BUILD" ]; then
  # The programs of single packages that the suites test.
  progs=
  for x in $suites; do
    case $x in
      net|push|http|depth|serve|remote|submodule) p=net;;
      pack) p="pack indexpack";;
      config|diff|indexpack|merge|pretty|refs|rev|sign|status|write) p=$x;;
      *) p=;;
    esac
    for y in $p; do case " $progs " in *" $y "*) ;; *) progs="$progs $y";; esac; done
  done
  blood build bgit.suite.main --release -o bin/suite >work/suite.log 2>&1 || { echo "FAILED: build of the suites, see work/suite.log"; exit 1; }
  [ -n "$BGIT" ] || blood build bgit.cli.main --opt 3 --lto thin -o bin/bgit >work/build.log 2>&1 || { echo "FAILED: build of bgit, see work/build.log"; exit 1; }
  # At once; one that fails is tried again alone, since they share a database.
  [ -z "$progs" ] || printf '%s\n' $progs | xargs -P "$JOBS" -I @ sh -c 'blood build bgit.@.main -o bin/@ >work/build.@.log 2>&1 || echo again >>work/build.@.log'
  for y in $progs; do
    [ "$(tail -n 1 "work/build.$y.log")" != again ] || blood build "bgit.$y.main" -o "bin/$y" >"work/build.$y.log" 2>&1 || { echo "FAILED: build of bgit.$y, see work/build.$y.log"; exit 1; }
  done
fi

tmp=$(mktemp -d "${TMPDIR:-/tmp}/bgit.XXXXXX") && tmp=$(cd "$tmp" && pwd -P) || exit 1
trap 'rm -rf "$tmp"' EXIT
trap 'exit 130' INT; trap 'exit 143' TERM HUP
mkdir "$tmp/bin" "$tmp/log" "$tmp/run" && cp bin/* "$tmp/bin" || exit 1
case $BGIT in "") BGIT=$tmp/bin/bgit;; /*) ;; *) BGIT=$PWD/$BGIT;; esac
export BGIT QUICK SHA256 NO_BUILD=1

# The parts: first those that `split` names, in its order, then the rest of each suite.
id=0
part() { id=$((id + 1)); printf '%s\0%s\0%s\0' "$id" "$1" "$2"; echo "$1.$id" >>"$tmp/parts"; }
for x in $suites; do
  rm -rf work/"$x"/failed.*
  line=$(split | sed -n "s/^$x //p")
  if [ -n "$line" ]; then
    IFS='|'
    for p in $line; do
      unset IFS
      case $p in
        *@*) n=${p#*@}; k=0; while [ $k -lt "$n" ]; do k=$((k + 1)); part "$x" "--share,$k/$n,${p%@*}"; done;;
        *) part "$x" "$p";;
      esac
    done
    unset IFS
    part "$x" "--but,$(echo "$line" | sed 's/@[0-9]*//g; s/|/,/g')"
  else part "$x" ""; fi
done >"$tmp/jobs"
xargs -0 -n 3 -P "$JOBS" sh "$PWD/test-all.sh" --part "$tmp" <"$tmp/jobs"
sort -rn "$tmp/times" >work/times.log 2>/dev/null

for x in $suites; do
  ok=0 n=0 bad=; : >"work/$x.log"
  # What failed comes last in the log.
  for p in $(grep "^$x\.[0-9]*\$" "$tmp/parts"); do
    log=$tmp/log/$p
    if [ "$(cat "$log.exit" 2>/dev/null)" = 0 ]; then cat "$log" >>"work/$x.log"; else bad="$bad $p"; fi
  done
  for p in $bad; do { cat "$tmp/log/$p" 2>/dev/null; echo "part $p: exit $(cat "$tmp/log/$p.exit" 2>/dev/null || echo unknown)"; } >>"work/$x.log"; done
  n=$(sed -n 's/^\([0-9]*\) checks, [0-9]* failed$/\1/p' "work/$x.log" | awk '{ n += $1 } END { print n + 0 }')
  if [ -z "$bad" ]; then echo "ok   $x: $n checks"
  else
    echo "FAIL $x: see work/$x.log"; fail=1
    for p in $bad; do { grep -a '^FAIL' "$tmp/log/$p" || tail -n 3 "$tmp/log/$p"; } 2>/dev/null | head -n 5 | cut -c1-200 | sed 's/^/       /'; done
  fi
done
exit $fail
