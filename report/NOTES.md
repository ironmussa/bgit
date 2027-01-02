# bgit.report
What `git status` tells, and the texts that `commit` puts below a message. The judge is git 2.98.

## Use
- `collect(repo, worktree, write store, rev store, files, Options) -> Report`: changes between HEAD (or `base`), index and files, with renames, conflicts, untracked and
  ignored files, submodules. `Options.index` names another index file; `details` also finds ids for porcelain v2 and patches.
- `State.read` (merge, rebase, am, cherry-pick, revert, bisect, sparse checkout) and `Tracking.read` (ahead and behind) go into `Place`.
- `Report.short`, `.porcelain` (v2), `.long` and `.closing` print into `Bytes`; `Style` says how (colours, comment character, hints, the folder names are seen from).
- `committable`, `staged`, `dirty`, `changed_later` answer what `commit` asks.
- `names`: `short_ref`, `only_ref`, `relative`, `put_name`.
The patches of `-v` are made in cli/status.blood (`verbose`), as they need the diff drivers of the command line.

`state` reads a table of files that show an operation (gitrepository-layout(5)). `Lines` in `print` writes the long form and puts the comment character. Both, the list of steps and the short names of refs are
written from git-status(1), gitrevisions(7) and comparisons with the program on random states.

- `Report.summary` (`summary.blood`) makes one list of files with their lines out of what `collect_base` and `collect_finish_with` gathered with `SummaryOptions.gather`.

## Known differences from git
- In the text for a commit message, the hint about an upstream that is gone is missing.
- Untracked cache and fsmonitor are not used. What `status.submoduleSummary` adds comes from the caller (`Style.links`).
- Hooks and editors see `next-index-PID.lock` as GIT_INDEX_FILE in `commit -a` and `-i`, where git names `index.lock`. The content is the same.
- `commit`: `-p`, `--interactive`, `--trailer`, `--pathspec-from-file`, `-S` and `notes.rewriteRef` are "unsupported:".
- `status --column` on a window that is narrower than the indent with its colour writes one name in each line; git takes the width for endless, or dies ("size_t overflow").
