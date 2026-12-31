#!/bin/sh
# Installs the git that is the judge of every result, 2.98.0, in DIR: then put DIR/bin first in PATH.
# usage: sh scripts/judge-git.sh DIR   JOBS is how many run at once. Does nothing if it is there.
# It takes the archive from kernel.org, checks its sum, builds it in a temporary folder and leaves nothing of the source behind.
# On Ubuntu 24.04 it needs: make gcc cargo gettext perl curl xz-utils ca-certificates libcurl4-openssl-dev libssl-dev libexpat1-dev zlib1g-dev libpcre2-dev
set -e
version=2.98.0
sum=e47d8a27b093a7f1c3bb7dd0b11af9a9f187b14b62349033f45e7e3c7ad15725
dir=${1:?usage: sh scripts/judge-git.sh DIR}
mkdir -p "$dir"; dir=$(cd "$dir" && pwd)
[ "$("$dir/bin/git" --version 2>/dev/null)" != "git version $version" ] || { echo "$dir"; exit 0; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
curl -fsSL --retry 5 --retry-all-errors -o git.tar.xz "https://mirrors.edge.kernel.org/pub/software/scm/git/git-$version.tar.xz"
echo "$sum  git.tar.xz" | sha256sum -c - >&2
tar xf git.tar.xz && cd "git-$version"
for goal in all install; do
  make -j"${JOBS:-$(nproc)}" prefix="$dir" USE_LIBPCRE=1 NO_TCLTK=1 INSTALL_SYMLINKS=1 $goal >"$tmp/log" 2>&1 || { tail -n 40 "$tmp/log" >&2; exit 1; }
done
"$dir/bin/git" --version >&2
echo "$dir"
