#!/bin/sh
# Whether a bgit works at all on this system: a new repository, a commit, log, status and a clone. It is for macOS and Windows, where the suites do not run yet.
# usage: sh scripts/smoke.sh BGIT
# What bgit refuses with "unsupported:" is listed and counted apart, and is no failure: git then does it, so that the rest can be tried.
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
good=0; bad=0; lacks=0
pass() { good=$((good + 1)); echo "ok    $1"; }
fail() {
  if grep -q 'unsupported: ' "$tmp/said"; then lacks=$((lacks + 1)); echo "LACKS $1: $(grep -m 1 'unsupported: ' "$tmp/said")"; return; fi
  bad=$((bad + 1)); echo "FAIL  $1"; sed 's/^/      /' "$tmp/said" | head -n 20
}
# What does not end is a failure too. macOS has no `timeout`.
limit=; ! command -v timeout >/dev/null || limit="timeout 120"
# run NAME COMMAND...: it has to end with 0
run() { name=$1; shift; if $limit "$@" >"$tmp/out" 2>"$tmp/said"; then pass "$name"; else echo "exit $?" >>"$tmp/said"; fail "$name"; fi; }
# change NAME DIR ARGUMENTS...: the same with bgit in DIR, and git does it where bgit says that it cannot
change() {
  name=$1; dir=$2; shift 2
  run "$name" "$bgit" -C "$dir" "$@"
  ! grep -q 'unsupported: ' said || git -C "$dir" "$@" >/dev/null 2>&1
}
# same NAME DIR ARGUMENTS...: bgit and git say the same in DIR
same() {
  name=$1; dir=$2; shift 2
  (cd "$dir" && $limit "$bgit" "$@") >"$tmp/a" 2>"$tmp/said"; a=$?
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
# bgit cannot ask Windows whose a folder is, and uses there only what safe.directory names.
[ -z "$windows" ] || printf '[safe]\n\tdirectory = *\n' >>settings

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
# Folders that are not in the index, ignored files and names in other letters.
mkdir -p ours/new/deep && : >ours/new/deep/x && : >ours/new/y.o && printf '*.o\n' >ours/.gitignore && cp ours/a.txt ours/Z.txt
same "status with new folders" ours status --porcelain
same "status -uall --ignored" ours status --porcelain -uall --ignored
same "ls-files --others" ours ls-files --others --exclude-standard
same "clean -n" ours clean -nd
# Branches, a merge, a hook and a push.
change "switch -c" ours switch -q -c side
run "add and commit on a branch" sh -c '"$1" -C ours add . && "$1" -C ours commit -q -m Side' sh "$bgit"
change "switch back" ours switch -q main
same "status after the switch" ours status --porcelain
if [ -e ours/new/deep ]; then echo "ours/new/deep is still there" >said; fail "the switch removes files"; else pass "the switch removes files"; fi
change "merge" ours merge -q --no-ff -m Merge side
same "log --graph" ours log --graph --oneline
echo more >>ours/a.txt
change "stash" ours stash
change "stash pop" ours stash pop
same "diff after the stash" ours diff
mkdir -p ours/.git/hooks && printf '#!/bin/sh\necho ran >hooked\n' >ours/.git/hooks/pre-commit && chmod +x ours/.git/hooks/pre-commit
run "commit with a hook" "$bgit" -C ours commit -q -a -m Hooked
if [ -f ours/hooked ]; then pass "the hook ran"; else echo "no file of it" >said; fail "the hook ran"; fi
git init -q --bare bare.git
git init -q --bare bare2.git; git init -q --bare bare3.git
run "push to git" "$bgit" -C ours push -q ../bare2.git main side
run "git pushes to bgit" git -C ours push -q --receive-pack "'$bgit' receive-pack" ../bare3.git main side
run "push" "$bgit" -C ours push -q --receive-pack "'$bgit' receive-pack" ../bare.git main side
run "fetch" "$bgit" -C copy fetch -q --upload-pack "'$bgit' upload-pack" origin
for d in bare bare2 bare3; do run "git fsck of what was pushed to $d" git -C $d.git fsck --strict; done
a=$(git -C ours rev-parse main side 2>&1); b=$(git -C bare.git rev-parse main side 2>&1); c=$(git -C copy rev-parse origin/main origin/side 2>&1); echo "$a; $b; $c" >said
if [ "$a" = "$b" ] && [ "$a" = "$c" ]; then pass "push and fetch bring the commits"; else fail "push and fetch bring the commits"; fi
run "gc" "$bgit" -C ours gc
run "git fsck after gc" git -C ours fsck --strict
echo "$good passed, $bad failed, $lacks not supported here"
[ $bad = 0 ]
