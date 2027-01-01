# bgit.submodule

The library: `.gitmodules` (`Modules`), which submodules take part (`is_active`), relative URLs, tying worktree and git dir together (`connect`, `absorb`), the name of
a commit for `status`. The command with everything that needs the network or another command is `cli/submodule.blood`; each level of a recursion is opened as a
repository of its own, and fetch, checkout, merge and rebase in a submodule are our own commands with another folder.

Works: add, status, init, update (checkout, merge, rebase, none, `!command`; --init --recursive --remote --force --no-fetch), sync, deinit, foreach, absorbgitdirs,
set-url, set-branch, summary; `--depth` and `--single-branch` for new ones, and `submodule.<name>.shallow`; `mv` and `rm` of a submodule with its worktree; `clone --recurse-submodules[=PATHSPEC]`; checkout, switch and reset with `--recurse-submodules` or `submodule.recurse`; diff, diff-files,
diff-index and the list after a checkout show submodules with changes (`-dirty`), by `submodule.<name>.ignore`. `--submodule=log` and `=diff` (`history/links.blood`)
for diff, log, show, format-patch, diff-tree, diff-files and diff-index, and `diff.submodule`; the patch inside comes from bgit itself, run in the submodule. Not with
`--relative`, nor in the menu of `add -p`.

`Modules.load` refuses a `.gitmodules` that is a link; `Modules.seen`, for commands that only look, follows it. Both take that of the worktree, else of the index, else
of HEAD, and none in conflict. Of a setting that is there twice the last counts, but the first in the file of a commit (`Modules.parse`). `notes` is what git warns of.
What of a submodule does not count: `--ignore-submodules`, else `submodule.<name>.ignore` of the configuration, else that of `.gitmodules`, else `diff.ignoreSubmodules`
(not for the plumbing). `all` hides it from log, show and diff-tree too. This package may not lead to `bgit.status`, which reads `.gitmodules` with it.

## Safety
`.gitmodules` comes with the repository. So: names with `..` are ignored; paths and URLs that begin with `-` are ignored; URLs that git's fsck would reject are not
used; `update = !command` there is an error, only the configuration may have one; `.gitmodules` as a link is refused. No part of a submodule's path may be a link
(CVE-2024-32002), its git dir may not lie in that of another. Local repositories (`protocol.file.allow`) are refused for submodules unless allowed, as in git:
the command runs with GIT_PROTOCOL_FROM_USER=0. Hooks of the other side never run. `bin/suite submodule safety`.

## Not as git
- `.gitmodules` as a symbolic link: git reads through it for `status`, `submodule status` and `update`; bgit refuses it (safety, `Modules.load`). `Modules.seen` follows it for commands that only look.
- In a repository without a worktree git names the file of its own script in the message; the exit status is the same.
- Clones run one after the other (`-j` is taken and ignored); one that fails is tried again at once, in git after the others.
- `absorbgitdirs` where `.git` leads nowhere and `modules/` has no such repository: both fail with the same words, but git has written `.git` and a configuration by then; bgit changes nothing.
- A submodule with a damaged index: `add` of it refuses in git, as it asks `status`; here it goes into the index. One whose HEAD names a commit that is not there: `commit -a` fails in git and works here, `diff --name-only` and `diff-files` work in git and fail here; `status` and `diff` fail in both, git with "bad object HEAD".
- A `.git` file that leads nowhere: `diff --ignore-submodules=dirty` and a `stash` without changes do not mind in git, here they fail.
- checkout --recurse-submodules leaves the folder of a submodule that was never cloned empty; git fails after half of the work.
- `submodule.recurse` does not reach restore. `fetch`, `pull` and `push` look after submodules (`cli/fetch.blood`, `cli/push.blood`; `cli/recurse.blood` finds those that new commits
  change), one after another. `fetch --dry-run` does not know which submodules new commits change, as nothing is kept.
- Between two trees only the `.gitmodules` of the worktree says which submodules do not count; git also takes that of the index or HEAD. One that is wrong says nothing there; git fails.
- `status` with a `submodule.<name>.ignore` without a value in the configuration fails with other words than git.
- Of a setting that is there twice in the file of a commit git warns, bgit does not.
Refused: --reference, --dissociate, --filter; all of it with GIT_DIR or GIT_WORK_TREE; --recurse-submodules with paths; the prune of git dirs is up to the user, as in git.
- `Names` (names.blood) is `name-rev`, and `name_after` for `submodule status` asks the same: refs in the order tags first, then by date and name; from each depth first, first parents before others; a commit
  changes its name only for a better one. A step to another parent costs 65535, and so does it to end in `~<n>`, so that `t^2` is better than `t~2`. The rule was found by comparing with git on random histories.
- A submodule with `core.bare` and a worktree: `add` of it refuses in git and works here, and git warns that the two make no sense also in `submodule status`, `stash` and with `--ignore-submodules=dirty`.
- A submodule whose `core.worktree` names another folder than its own, or is empty, is `unsupported:` in `status` and `diff`; git compares with that folder, or dies of the empty one.
