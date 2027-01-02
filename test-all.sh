#!/bin/sh
# Runs every suite, many at a time; QUICK=1 for the short forms. SHA256=1 makes the repositories of the cases in that format. Exit 0 only if all pass. ONLY="a b" runs just those, and a/PART one part of suite a, by its name in tests-map.txt. JOBS is how many run at once: as many as there are cores.
# COVER=1 also writes tests-map.txt, which test-changed.sh reads: the parts that run each source file. It takes several times as long; with ONLY it renews the lines of what ran.
# status also compares large worktrees (BIG): without them it fails.
# Programs are built once, unless NO_BUILD is set; BGIT names another bgit. Every part of a suite runs in a folder of its own below TMPDIR, because a disk that many write to
# at once is slow. The log of suite X is work/X.log, and
# work/times.log has the seconds of each part; the folder of a part that failed stays in work/X/.
# FUNNY_TEST_EVENTS=1 also tells what runs and how it ends, in lines for funny_run_checks (scripts/events.sh).
# A part that takes more than LIMIT seconds (20 minutes in the short form, 4 hours in the long one) stands still: it is ended, fails, and its log says which programs were running.

# How the long suites are split: NAME PART|PART..., where a part is SECTION,SECTION...; with @N at its end it runs as N shares of its cases.
# One more part has all the other sections (--but), so that a new or renamed one is never left out: name all but the last of a suite. What takes longest comes first.
split() { cat <<'END'
indexpack damaged|hand,git
depth bundle@3|shallow@3
rev big|short_ids|gix|leaving
blame git
merge told@4|cleanup|rebases|steps|bisect|random,gitgit,trees|patches@3|patched|octopus,hooks,subtree,folders|stash,ranges|autostash,titles,rerere,drivers
blame-cli real|files|fuzz,blocks,filters
gc random|race,kill
patch random|ways|edit
serve pairs|push|partial|wire,sieves|hostile,bitmaps
mv submodules|removing submodules|files
attr cleaning|encodings,conversions,filters,pathspecs|changed|changed and filtered,changed in time|contents converted,contents encoded|filter programs,filter protocol
worktree sparse|random,content
submodule recurse|update|settings,ranks
sign sequence|merge,ssh,status
mail threes@3|ams|infos,splits
net fetch|random fetches,broken servers
history attributes,walks|changes
remote pull|pushsubs,subs
write young_entries
known options@4|opposites@4
options three-trees|perl|found,conflicts|trees,digits|paths,carry|config reads|config writes@2|config files
END
}
ALL="apply tools report push lists live diff small status refs fsck hooks config where cli pack notes http pretty init archive lang graph format names refstore objects packs stores odd urls"

# The names of all parts, as in ONLY; with --shares those of ONLY, each as many times as it has shares.
if [ "$1" = --parts ]; then
  split | while read -r x line; do echo "$line|rest" | tr '|' '\n' | sed "s/@.*//; s/ /_/g; s#^#$x/#"; done
  printf '%s\n' $ALL
  exit 0
fi
if [ "$1" = --shares ]; then
  { split | while read -r x line; do echo "$line|rest" | tr '|' '\n' | sed "s/ /_/g; s#^#$x/#"; done; printf '%s\n' $ALL; } |
    awk -v only="$(echo $ONLY)" 'BEGIN { n = split(only, o, " "); for (i = 1; i <= n; i++) want[o[i]] = 1 }
      { k = split($0, a, "@") > 1 ? a[2] : 1; x = a[1]; sub("/.*", "", x); if (!n || (a[1] in want) || (x in want)) for (i = 0; i < k; i++) print a[1] }'
  exit 0
fi

# The programs that work below folder $1: number, that of the parent, where the kernel holds it, and the words.
running() {
  set +f
  for q in /proc/[0-9]*; do
    case $(readlink "$q/cwd") in "$1"|"$1"/*) echo "  ${q#/proc/} $(sed -n 's/^PPid:.//p' "$q/status") $(cat "$q/wchan") $(tr '\0' ' ' <"$q/cmdline" | cut -c1-200)";; esac
  done
}

# One part, called by xargs: test-all.sh --part TMP ID SUITE ARGUMENTS, these with commas between them.
if [ "$1" = --part ]; then
  . ./scripts/events.sh
  tmp=$2 id=$3 x=$4 top=$PWD; d=$tmp/run/$id; log=$tmp/log/$x.$id
  if [ "$x" = verify ]; then blood test bgit.verify >"$log" 2>&1; echo $? >"$log.exit"; exit 0; fi
  mkdir -p "$d" && cp workspace.blood "$d" || exit 0
  if [ -n "$COVER" ]; then
    # Suites give programs an environment of their own, so a script in front of each program says where its counts go.
    mkdir -p "$d/bin" "$tmp/cover/$id" || exit 0
    for p in "$tmp"/bin/*; do
      printf '#!/bin/sh\nLLVM_PROFILE_FILE=%s exec %s "$@"\n' "$tmp/cover/$id/%m.profraw" "$p" >"$d/bin/${p##*/}" && chmod +x "$d/bin/${p##*/}"
    done
    export BGIT="$d/bin/bgit"
  else ln -s "$tmp/bin" "$d/bin" || exit 0; fi
  cd "$d" || exit 0
  args=$5 key=$6; share=$(echo "$args" | sed -n 's/^--share,\([0-9/]*\).*/ \1/p'); name=$x${key:+/$key}$share; began "$name"
  IFS=,; set -f; set -- $args; unset IFS; t=$(date +%s)
  limit=${LIMIT:-$([ -n "$QUICK" ] && echo 1200 || echo 14400)}
  { timeout "$((limit - 3))" tail --pid=$$ -f /dev/null || running "$d" >"$log.running"; } >/dev/null 2>&1 &
  timeout -k 10 "$limit" bin/suite "$x" ${QUICK:+--quick} ${SHA256:+--sha256} "$@" >"$log" 2>&1; r=$?
  [ $r != 124 ] && [ $r != 137 ] || { echo "FAIL $x $args: ended after $limit seconds, while these were running"; cat "$log.running"; } >>"$log"
  cd "$top" || exit 0
  [ $r = 0 ] || { mkdir -p "work/$x" && mv "$d/work/$x/t" "work/$x/failed.$id"; } 2>/dev/null
  rm -rf "$d"
  if [ -n "$COVER" ]; then
    set +f # the functions of bgit that ran, by their names in Blood. A program that was killed may leave a file that is not whole.
    "$PROFDATA" merge --failure-mode=all -o "$tmp/cover/$id.all" "$tmp/cover/$id"/*.profraw >>"$log.cover" 2>&1 &&
      "$PROFDATA" show --all-functions --counts "$tmp/cover/$id.all" 2>>"$log.cover" | sh scripts/tests-map.sh names >"$tmp/cover/$id.fns"
    [ -s "$tmp/cover/$id.fns" ] && echo "$id $x${key:+/$key} $r" >>"$tmp/covered"
    rm -rf "$tmp/cover/$id" "$tmp/cover/$id.all"
  fi
  t=$(($(date +%s) - t))
  echo "$t $x.$id $args" >>"$tmp/times"
  echo $r >"$log.exit"
  if [ -n "$FUNNY_TEST_EVENTS" ]; then
    n=$(sed -n 's/^\([0-9]*\) checks, [0-9]* failed$/\1/p' "$log" | tail -n 1)
    if [ $r = 0 ]; then passed "$name" "${n:-0} checks" "$t"
    elif grep -aq '^FAIL' "$log"; then grep -a '^FAIL' "$log" | head -n 5 | while IFS= read -r line; do failed "$name" "${line#FAIL }" "$t" "see work/$x.log"; done
    else failed "$name" "exit $r" "$t" "$(tail -n 1 "$log")"; fi
    ended "$name" "$t"
  fi
  exit 0
fi

cd "$(dirname "$0")" || exit 1
. ./scripts/events.sh
mkdir -p work bin; fail=0
# As in CI, also from a desktop: with a terminal or a screen an editor, a merge tool or gpg would open there and wait.
unset DISPLAY WAYLAND_DISPLAY; export TERM=dumb
started $(($(sh test-all.sh --shares | wc -l) + $([ -n "$NO_BUILD" ] && echo 0 || echo 1) + $([ -n "$ONLY" ] && echo 0 || echo 2)))
if [ -z "$ONLY" ]; then
  watched "blood check" work/check.log blood check; checked=$?; cat work/check.log
  [ $checked = 0 ] && watched "test blocks" work/unit.log blood test || { echo "FAILED: check or test blocks, see work/unit.log"; fail=1; }
fi
suites=$(split | cut -d' ' -f1; echo "$ALL")
[ -z "$ONLY" ] || suites=$(printf '%s\n' $ONLY | cut -d/ -f1 | awk '!seen[$0]++')

if [ -z "$JOBS" ]; then
  JOBS=$(nproc)
  # A container may use less than the machine has.
  if read -r quota period 2>/dev/null </sys/fs/cgroup/cpu.max && [ "$quota" != max ]; then
    n=$(((quota + period - 1) / period)); [ "$n" -ge "$JOBS" ] || JOBS=$n
  fi
fi

bin=bin
if [ -n "$COVER" ]; then
  [ -z "$NO_BUILD$BGIT" ] || { echo "COVER needs programs of its own: without NO_BUILD and BGIT"; exit 1; }
  PROFDATA=${PROFDATA:-$("${BLOOD_CC:-clang}" --print-prog-name=llvm-profdata)}; export COVER PROFDATA
  "$PROFDATA" --help >/dev/null 2>&1 || { echo "COVER needs llvm-profdata, of the package llvm"; exit 1; }
  # Not in bin/, which holds the fast ones. What is counted without the script in front goes to `lost`.
  # Without optimization, or small functions become part of their callers and have no count.
  bin=work/cover/bin; mkdir -p "$bin"; cover="--opt 0 --pgo generate=$PWD/work/cover/lost"
fi

if [ -z "$NO_BUILD" ]; then
  build=$(date +%s); began build
  # broken WHAT LOG: ends everything, since a program is missing.
  broken() { failed build "build of $1" $(($(date +%s) - build)) "see $2"; echo "FAILED: build of $1, see $2"; exit 1; }
  # The programs of single packages that the suites test.
  progs=
  for x in $suites; do
    case $x in
      net|push|http|depth|serve|remote|submodule|urls) p=net;;
      pack) p="pack indexpack";;
      config|diff|indexpack|merge|pretty|refs|rev|sign|status|write) p=$x;;
      *) p=;;
    esac
    for y in $p; do case " $progs " in *" $y "*) ;; *) progs="$progs $y";; esac; done
  done
  blood build bgit.suite.main ${cover:---release} -o $bin/suite >work/suite.log 2>&1 || broken "the suites" work/suite.log
  [ -n "$BGIT" ] || blood build bgit.cli.main ${cover:---opt 3 --lto thin} -o $bin/bgit >work/build.log 2>&1 || broken bgit work/build.log
  # At once; one that fails is tried again alone, since they share a database.
  [ -z "$progs" ] || printf '%s\n' $progs | xargs -P "$JOBS" -I @ sh -c 'blood build bgit.@.main '"$cover"' -o '"$bin"'/@ >work/build.@.log 2>&1 || echo again >>work/build.@.log'
  for y in $progs; do
    [ "$(tail -n 1 "work/build.$y.log")" != again ] || blood build "bgit.$y.main" $cover -o "$bin/$y" >"work/build.$y.log" 2>&1 || broken "bgit.$y" "work/build.$y.log"
  done
  build=$(($(date +%s) - build)); passed build build $build; ended build $build
fi

tmp=$(mktemp -d "${TMPDIR:-/tmp}/bgit.XXXXXX") && tmp=$(cd "$tmp" && pwd -P) || exit 1
trap 'rm -rf "$tmp"' EXIT
trap 'exit 130' INT; trap 'exit 143' TERM HUP
mkdir "$tmp/bin" "$tmp/log" "$tmp/run" && cp $bin/* "$tmp/bin" || exit 1
case $BGIT in "") BGIT=$tmp/bin/bgit;; /*) ;; *) BGIT=$PWD/$BGIT;; esac
export BGIT QUICK SHA256 NO_BUILD=1

# The parts: first those that `split` names, in its order, then the rest of each suite.
id=0
# part SUITE ARGUMENTS KEY: KEY is the name of the part in ONLY and in tests-map.txt, the same for all shares.
part() {
  if [ -n "$ONLY" ]; then case " $(echo $ONLY) " in *" $1 "*|*" $1/$3 "*) echo "$1/$3" >>"$tmp/found";; *) return;; esac; fi
  id=$((id + 1)); printf '%s\0%s\0%s\0%s\0' "$id" "$1" "$2" "$3"; echo "$1.$id" >>"$tmp/parts"
}
for x in $suites; do
  rm -rf work/"$x"/failed.*
  line=$(split | sed -n "s/^$x //p")
  if [ -n "$line" ]; then
    IFS='|'
    for p in $line; do
      unset IFS; key=$(echo "${p%@*}" | tr ' ' _)
      case $p in
        *@*) n=${p#*@}; k=0; while [ $k -lt "$n" ]; do k=$((k + 1)); part "$x" "--share,$k/$n,${p%@*}" "$key"; done;;
        *) part "$x" "$p" "$key";;
      esac
    done
    unset IFS
    part "$x" "--but,$(echo "$line" | sed 's/@[0-9]*//g; s/|/,/g')" rest
  else part "$x" "" ""; fi
done >"$tmp/jobs"
for p in $ONLY; do
  case $p in */*) grep -qxF "$p" "$tmp/found" 2>/dev/null || { echo "FAILED: no part $p"; exit 1; };; esac
done
xargs -0 -n 4 -P "$JOBS" sh "$PWD/test-all.sh" --part "$tmp" <"$tmp/jobs"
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
[ -z "$COVER" ] || sh scripts/tests-map.sh write "$tmp" "$ONLY" || fail=1
exit $fail
