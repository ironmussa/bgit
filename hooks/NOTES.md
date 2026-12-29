# bgit.hooks

    let h = bgit.hooks.Hooks.of(repo, cfg, prefix)?      // prefix: the folder of the user below the top
    let code = h.run("pre-rebase", [args], input, [("GIT_INDEX_FILE", path)])?   // 0 if there is no such hook
    for n in h.notes { ... }                              // "hint: ... ignored because it's not set as executable", "error: ... died of signal 9"

In the command line: `p.hooked()?`, `c.hook(mut h, name, args, more)?` (writes out first what is waiting, shows the notes), `c.checked_out(...)`, `c.save_index(...)`.

- Folder: `core.hooksPath` (relative to where hooks run), else `<common dir>/hooks`. They run at the top of the worktree, or in a bare git dir.
- As git: no standard input unless given, standard output goes to standard error, GIT_PREFIX always, GIT_DIR only where the repository is not `.git` of the top
  (linked worktrees, submodules, bare). A script without `#!` runs in `sh`. The exit code of a hook killed by a signal is 128 + its number.
- `git commit` gives its hooks GIT_INDEX_FILE, GIT_EDITOR=: and GIT_AUTHOR_*; `-n` leaves out pre-commit and commit-msg.

## Safety
Hooks come from the git dir or from the configuration, never from the worktree. A clone has no hooks: nothing in a tree can be written into `.git`, there are no
templates, and the configuration of the other side is not read. `hooks/test.py --only clone` checks it.

## Known differences from git
- With `commit -a` the index that hooks see is `next-index-PID.lock`, git's is `index.lock`.
- reference-transaction: `bgit.hooks.apply` in place of `Refs.apply` (in the command line `c.change`, in worktree `Site.change`). bgit.refs alone still refuses where
  there is such a hook: merge, rebase, stash, fetch, push, pack-refs. `remote` runs it, for a rename with one transaction per ref. git's extra calls for its work on `packed-refs` are left out, and a deletion tells the old id.
- `commit` decides before pre-commit whether there is something to commit, as git. What it then shows (in the editor, or when it refuses) is the index after the hook; git shows that
  from before it, with untracked files from after it.
- post-index-change is refused by the commands that do not run it (merge, rebase, ...).
- Hooks in a worktree whose path is not UTF-8 are "unsupported:".
