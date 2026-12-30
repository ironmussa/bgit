#!/bin/sh
# Sets up this clone: the git hooks declared in lefthook.yml and the local git
# config the landing rules rely on (docs/agents/landing.md). Run once per clone:
#   sh scripts/git-hooks/install.sh
git rev-parse --git-dir >/dev/null 2>&1 || exit 0
cd "$(git rev-parse --show-toplevel)" || exit 1

git config --local pull.rebase true
git config --local fetch.prune true

if ! command -v lefthook >/dev/null 2>&1; then
  echo "lefthook is not installed, so the git hooks are NOT active." >&2
  echo "  Install it: https://lefthook.dev/install (for example: uv tool install lefthook)" >&2
  echo "  Then run this script again." >&2
  exit 1
fi
lefthook install || exit 1
echo "git hooks installed (lefthook), pull.rebase=true, fetch.prune=true"
