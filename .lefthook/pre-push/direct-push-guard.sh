#!/bin/sh
# Pre-push guard for a direct push to main. See docs/agents/landing.md.
#
# A push to any other branch passes. A push to main is refused
# when it carries a merge commit (the branch is linear; GitHub refuses it too).
#
# Git passes the pushed refs on stdin: <local ref> <local sha> <remote ref> <remote sha>.

zero=0000000000000000000000000000000000000000
status=0

while read -r _local_ref local_sha remote_ref remote_sha; do
  [ "$remote_ref" = "refs/heads/main" ] || continue
  # A deletion: nothing to read, and GitHub refuses it.
  [ "$local_sha" = "$zero" ] && continue

  if [ "$remote_sha" = "$zero" ]; then
    range=$local_sha
  elif git cat-file -e "$remote_sha^{commit}" 2>/dev/null; then
    range="$remote_sha..$local_sha"
  else
    echo "direct-push-guard: the remote main has commits this checkout does not have." >&2
    echo "  Run: git pull --rebase" >&2
    exit 1
  fi

  merges=$(git rev-list --merges "$range")
  if [ -n "$merges" ]; then
    echo "direct-push-guard: main is linear, and this push carries merge commits:" >&2
    # shellcheck disable=SC2086
    git log --no-walk --format='  %h %s' $merges >&2
    echo "  Rebase them away (git pull --rebase), or land the branch with a squash." >&2
    status=1
  fi
done

exit $status
