# bgit.hooks

    let h = bgit.hooks.Hooks.of(repo, cfg, prefix)?      // prefix: the folder of the user below the top
    let code = h.run("pre-rebase", [args], input, [("GIT_INDEX_FILE", path)])?   // 0 if there is no such hook
    for n in h.notes { ... }                              // "hint: ... ignored because it's not set as executable", "error: ... died of signal 9"

In the command line: `p.hooked()?`, `c.hook(mut h, name, args, more)?` (writes out first what is waiting, shows the notes), `c.checked_out(...)`, `c.save_index(...)`.

- Folder: `core.hooksPath` (relative to where hooks run), else `<common dir>/hooks`. They run at the top of the worktree, or in a bare git dir.
- As git: no standard input unless given, standard output goes to standard error, GIT_PREFIX always, GIT_DIR only where the repository is not `.git` of the top
  (linked worktrees, submodules, bare). A script without `#!` runs in `sh`. The exit code of a hook killed by a signal is 128 + its number.
- Besides the file in that folder there are hooks from the configuration: `hook.<name>.event` with `hook.<name>.command`, and `hook.<name>.enabled`. They run first, in the order of the configuration, then the file. `git hook list` shows them. `hook.jobs` is not read: they run one after the other.
- reference-transaction is called with `preparing`, `prepared`, and `committed` or `aborted`; a hook that fails in one of the first two stops the change.
- `git commit` gives its hooks GIT_INDEX_FILE, GIT_EDITOR=: and GIT_AUTHOR_*; `-n` leaves out pre-commit and commit-msg.

## Safety
Hooks come from the git dir or from the configuration, never from the worktree. A clone has no hooks: nothing in a tree can be written into `.git`, there are no
templates, and the configuration of the other side is not read. `bin/suite hooks clone` checks it.

## Known differences from git
- With `commit -a` the index that hooks see is `next-index-PID.lock`, git's is `index.lock`.
- reference-transaction: `bgit.hooks.apply` in place of `Refs.apply` (in the command line `c.change`, in worktree `Site.change`); bgit.refs alone refuses where there is such a hook. `remote` runs it for a rename with one transaction per ref.
  Where refs are deleted git changes `packed-refs` in a transaction of its own inside the other one, and the hook hears of both (`Begun.gone`): `preparing` and `prepared` of the inner one before the outer `prepared`, its
  `committed` while the files of the refs are still there; or one `aborted` if none of the refs is packed. bgit does the same, but at the inner `preparing` the new file is already written, and when `aborted` is told no lock is left.
  Deletions of AUTO_MERGE and the like in passing are not told. A `branch -m` that the hook refuses changes nothing; git loses the reflog. Where a lock is in the way the hook hears `aborted`, where git may have told `committed` by then (`begin_as`). `pack-refs` with such a hook is refused. The tests are `bin/suite stores "refs gone"` and `"asked refs"`.
- `commit` decides before pre-commit whether there is something to commit, as git. What it then shows (in the editor, or when it refuses) is the index after the hook; git shows that
  from before it, with untracked files from after it.
- post-index-change is refused by the commands that do not run it (merge, rebase, ...).
- Hooks in a worktree whose path is not UTF-8 are "unsupported:".
