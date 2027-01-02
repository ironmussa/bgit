#!/bin/sh
# Whether a bgit works at all on this system: a new repository, a commit, log, status and a clone. It is for macOS and Windows, where the suites do not run yet.
# usage: sh scripts/smoke.sh BGIT
# Ids, files and short answers are compared with the git of this machine, whatever its version: it is no judge of details. Exit 0 if all pass; the rest still runs after a failure.
bgit=${1:?usage: sh scripts/smoke.sh BGIT}
case $bgit in /*|?:*) ;; *) bgit=$(pwd)/$bgit;; esac
tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT
cd "$tmp" || exit 2
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL="$tmp/settings" LC_ALL=C TZ=UTC
export GIT_AUTHOR_NAME=A GIT_AUTHOR_EMAIL=a@example.com GIT_COMMITTER_NAME=C GIT_COMMITTER_EMAIL=c@example.com
export GIT_AUTHOR_DATE='1700000000 +0100' GIT_COMMITTER_DATE='1700000100 +0100'
printf '[init]\n\tdefaultBranch = main\n[core]\n\tautocrlf = false\n' >settings
good=0; bad=0
pass() { good=$((good + 1)); echo "ok    $1"; }
fail() { bad=$((bad + 1)); echo "FAIL  $1"; sed 's/^/      /' "$tmp/said" | head -n 20; }
# run NAME COMMAND...: it has to end with 0
run() { name=$1; shift; if "$@" >"$tmp/out" 2>"$tmp/said"; then pass "$name"; else echo "exit $?" >>"$tmp/said"; fail "$name"; fi; }
# same NAME DIR ARGUMENTS...: bgit and git say the same in DIR
same() {
  name=$1; dir=$2; shift 2
  (cd "$dir" && "$bgit" "$@") >"$tmp/a" 2>"$tmp/said"; a=$?
  (cd "$dir" && git "$@") >"$tmp/b" 2>/dev/null; b=$?
  if [ $a = $b ] && cmp -s "$tmp/a" "$tmp/b"; then pass "$name"; else { echo "exit $a, git $b"; diff "$tmp/b" "$tmp/a"; } >>"$tmp/said"; fail "$name"; fi
}
# A worktree with a file in a folder, an empty one, one that runs, a name that is not ASCII and, where there are links, a link.
fill() {
  mkdir -p "$1/folder" && printf 'one\ntwo\n' >"$1/a.txt" && printf 'deep\n' >"$1/folder/b.txt" && : >"$1/empty" && printf 'x\n' >"$1/ni"$(printf '\303\261')"o"
  printf '#!/bin/sh\n' >"$1/run.sh" && chmod +x "$1/run.sh"
  [ -n "$windows" ] || ln -s a.txt "$1/link"
}
case $(uname -s) in MINGW*|MSYS*|CYGWIN*) windows=1;; *) windows=;; esac

git --version
run "--version" "$bgit" --version; cat out
run "init" "$bgit" init ours
git init -q theirs
for key in core.ignorecase core.filemode core.bare; do
  a=$(git -C ours config $key); b=$(git -C theirs config $key); echo "$key: '$a', git '$b'" >said
  if [ "$a" = "$b" ]; then pass "init sets $key as git"; else fail "init sets $key as git"; fi
done
fill ours; fill theirs
same "status of new files" ours status --porcelain
run "add" "$bgit" -C ours add .
git -C theirs add .
same "status of added files" ours status --porcelain
run "commit" "$bgit" -C ours commit -m "First"
git -C theirs commit -q -m "First"
printf 'three\n' >>ours/a.txt; printf 'three\n' >>theirs/a.txt
same "status of a changed file" ours status --porcelain
same "diff" ours diff
run "commit -a" "$bgit" -C ours commit -a -m "Second"
git -C theirs commit -q -a -m "Second"
head=$(git -C theirs rev-parse HEAD); a=$(git -C ours rev-parse HEAD 2>&1); echo "$a, git $head" >said
if [ "$a" = "$head" ]; then pass "the commits have git's ids"; else fail "the commits have git's ids"; fi
same "log" ours log
same "log --stat" ours log --stat
same "status of a clean worktree" ours status
run "git fsck finds nothing wrong" git -C ours fsck --strict
# Both ends, and then each with the other side of git.
run "clone with bgit at both ends" "$bgit" clone --upload-pack "'$bgit' upload-pack" ours copy
run "clone from git" "$bgit" clone theirs copy2
run "git clones from bgit" git clone -q --upload-pack "'$bgit' upload-pack" ours copy3
for d in copy copy2 copy3; do
  a=$(git -C $d rev-parse HEAD 2>&1); c=$(git -C $d status --porcelain 2>&1); echo "$a, want $head; status: $c" >said
  if [ "$a" = "$head" ] && [ -z "$c" ]; then pass "$d is whole"; else fail "$d is whole"; fi
done
run "git fsck of the clone" git -C copy fsck --strict
same "log of the clone" copy log --oneline
# What is asked from the system, and not from files of Linux.
same "var GIT_COMMITTER_IDENT" ours var GIT_COMMITTER_IDENT
same "rev-parse --show-toplevel" ours/folder rev-parse --show-toplevel
run "gc" "$bgit" -C ours gc
run "git fsck after gc" git -C ours fsck --strict
echo "$good passed, $bad failed"
[ $bad = 0 ]
