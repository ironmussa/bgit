#!/bin/sh
# Makes the repositories that some tests and the benchmark need, below DIR: git.git (bare), wt (a worktree), wt-cg (with a commit-graph).
# usage: bench/repos.sh DIR [URL]. Then run the tests with REPOS=DIR. The history ends at v2.43.0, so results can be repeated.
set -e
d=${1:?usage: bench/repos.sh DIR [URL]}; url=${2:-https://github.com/git/git}
mkdir -p "$d"; d=$(cd "$d" && pwd)
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
[ -d "$d/git.git" ] || {
  rm -rf "$d/tmp.git"
  # Only what v2.43.0 reaches, with the tags in it.
  git clone -q --bare --single-branch --branch v2.43.0 "$url" "$d/tmp.git"
  git -C "$d/tmp.git" update-ref refs/heads/master "v2.43.0^{commit}"
  git -C "$d/tmp.git" symbolic-ref HEAD refs/heads/master
  git -C "$d/tmp.git" pack-refs --all
  mv "$d/tmp.git" "$d/git.git"
}
[ -d "$d/wt" ] || git clone -q --shared -b master "$d/git.git" "$d/wt"
[ -d "$d/wt-cg" ] || { git clone -q --shared --no-checkout -b master "$d/git.git" "$d/wt-cg"; git -C "$d/wt-cg" commit-graph write --reachable --no-progress; }
echo "$d"
