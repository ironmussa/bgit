# Landing work on main

`main` is linear: it never gets a merge commit. These words ask for a finished branch to reach it:

| The user says | Do this |
| --- | --- |
| **"aterriza"** / "land" | Integrate the branch into the LOCAL `main`. Do not push. |
| **"publica"** / "publish" | Push the local `main` to `origin/main`. Do not wait for its CI. |
| **"abre PR"** / "open PR" | Push the branch and open a pull request. Do not touch local `main`. |

One person develops bgit, so the usual way is small changes that land on `main` with the tests they need, and no pull request. Open one only when asked, or for the work of someone else.

"aterriza y publica" is both, in that order. When the request is not one of these, ask which one is meant before touching `main`.

## Land
1. Run `sh test-changed.sh` on the branch: only what the change can break, not all suites; `sh test-changed.sh --list` says which. A change of a few functions takes about a tenth of the time of all, one of fifty about half: land small.
2. Choose the method, unless the user named one:
   - **Fast-forward** when every commit is one topic with a final message: `git rebase main` on the branch, then `git merge --ff-only <branch>` on `main`.
   - **Squash** when the branch has work-in-progress commits or merges, or is one logical change: `git merge --squash <branch>` on `main`, then `git commit`.
3. Never `git merge <branch>` without one of those options: the hook refuses the merge commit.

## Publish
1. `git pull --rebase` on `main`, then `git push origin main`.
   Several landed changes can go in one push.
2. The push runs only the units in CI (check, test blocks, complexity). Do not wait for them: say that they run, and look at them when asked (`gh run list --branch main --commit <sha>`).
   When they fail, mend it or `git revert`.

## Everything, each night
The workflow `tests` runs all suites at night when `main` has commits that have not passed them, and when asked: `gh workflow run tests --ref main`. Run it so before a release, and after a large change in
`core/`; a release is made only from a commit that passed everything.

`test-changed.sh` does not see all that a change breaks: of a function that many parts run it takes only the quickest 12, the map may be old, a program that is killed leaves no counts, and a new version of git or of Blood is in no file. So when the night fails:
1. Take the last commit that passed (`gh run list --workflow tests --event schedule --status success --limit 1`) as good.
2. `git bisect` between it and the one that failed, with only the part that failed: `ONLY="merge/rebases" QUICK=1 sh test-all.sh` (`sh test-all.sh --parts` has the names).
3. Mend it or `git revert`, and see why `test-changed.sh --list` did not name that part; `COVER=1 ONLY="merge" QUICK=1 sh test-all.sh` measures it again.

## Open PR
Push the branch, `gh pr create`, start all suites on it when the change is large (`gh workflow run tests --ref <branch>`: the pull request itself runs only the units), then `gh pr merge --squash` when the user asks for the merge. GitHub deletes the branch.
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
