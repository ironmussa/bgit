# Landing work on main

`main` is linear: it never gets a merge commit. These words ask for a finished branch to reach it:

| The user says | Do this |
| --- | --- |
| **"aterriza"** / "land" | Integrate the branch into the LOCAL `main`. Do not push. |
| **"publica"** / "publish" | Push the local `main` to `origin/main`, then watch its CI. |
| **"abre PR"** / "open PR" | Push the branch and open a pull request. Do not touch local `main`. |

"aterriza y publica" is both, in that order. When the request is not one of these, ask which one is meant before touching `main`.

## Land
1. Run the checks that `AGENTS.md` asks for ("Finished means").
2. Choose the method, unless the user named one:
   - **Fast-forward** when every commit is one topic with a final message: `git rebase main` on the branch, then `git merge --ff-only <branch>` on `main`.
   - **Squash** when the branch has work-in-progress commits or merges, or is one logical change: `git merge --squash <branch>` on `main`, then `git commit`.
3. Never `git merge <branch>` without one of those options: the hook refuses the merge commit.

## Publish
1. `git pull --rebase` on `main`, then `git push origin main`.
2. Watch the CI of the pushed commit (`gh run list --branch main --commit <sha>`) and report the result. No check is required, so CI runs after the push: when it fails, `git revert` first, then investigate on a branch.

## Open PR
Push the branch, `gh pr create`, wait for CI, then `gh pr merge --squash` when the user asks for the merge. GitHub deletes the branch.
To bring a branch up to date, `git rebase origin/main`; a merge of `main` into the branch is allowed, because the squash leaves it out.

## Setup, once for each clone

    sh scripts/git-hooks/install.sh

It installs the hooks of `lefthook.yml` and sets `pull.rebase` and `fetch.prune`.

## What enforces it

| Rule | Where |
| --- | --- |
| No merge commit made on `main` | `scripts/git-hooks/no-merge-on-default.sh` (`pre-merge-commit`, `pre-commit`) |
| No merge commit pushed to `main` | `.lefthook/pre-push/direct-push-guard.sh` (`pre-push`) |
| Pull requests merge only with a squash | GitHub repository settings |
| Linear history, no force push, no delete | GitHub ruleset "main linear history", with no bypass for anyone |
