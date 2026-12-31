# bgit.refs

Differences from git: `verify` of the branch of a symbolic ref writes no reflog line (git logs a change to the null id); after packing, a loose
file is only deleted if `packed-refs` still has the ref (git can lose a ref that was deleted and made again with the same id meanwhile);
`show-ref` passes over broken refs; a failed transaction leaves no empty folders except new ones directly below `refs/`.
`Refs.begin`, `commit` and `abort` are the two halves of `apply`; `Pending.lines` is what the reference-transaction hook reads (`bgit.hooks.apply` runs it).
edit.blood: requests are followed to the refs they end at (`Goal`), all names are sorted and checked together (`Claim`), locked in that order, read again under the locks, and written. The order of the steps from the
locks on (check, write the lock files, then on commit new values with the reflog before the ref, then deletions) follows gitoxide's gix-ref/src/store/file/transaction/{prepare,commit}.rs (MIT/Apache-2.0); there the entry in
`packed-refs` goes after the reflog, here first. If two refs of one request are in each other's way, bgit always says so; git names the existing one if it is to be deleted in the same request. A symbolic ref that names something
that is no valid ref is refused; git writes there.
`apply_each` in bgit.hooks is for a server that takes a push: each request stands or falls by itself, and names that are in each other's way refuse only the later one. `update-ref --batch-updates` is not there.
`packed-refs`: some commands of bgit read all of it, and fail on a damaged line that git does not reach. A ref that stands there twice goes with both lines. Written anew, a tab after the id becomes a blank and an id in upper case one in lower case. A tag without its `^` line gets one, also where the old head did not say `peeled`; git leaves it out.
For a name without `refs/` git can end with `BUG:`; bgit says that the name is dangerous.
Held locks and what cannot be written: `reset --hard` with `HEAD.lock` ends with 128 (git 1), `gc` with `packed-refs.lock` and `add` with a folder in the place of `packed-refs` with 128 (git 0). `checkout -b` that cannot write HEAD leaves the new branch. When something is in the way of a branch, git has already written the change into the log of HEAD, and bgit writes nothing.
Not said: that a log `has gap after` or `unexpectedly ended on` a date, and `ignoring dangling symref`.
Unsupported: reftable, unknown extensions, the reference-transaction hook in `apply` and `pack_all`, core.sharedRepository, core.preferSymlinkRefs, other date forms in
GIT_COMMITTER_DATE than `[@]<seconds> <zone>`.

## for core
- `extra.blood`: `Held`, a lock that waits (core.filesRefLockTimeout), keeps no descriptor open and makes its folders again if another process removes them; `committer`; `remove_empty`. `packed.blood`: `hex_id`.
- `Repo.resolve`: follows six files where git follows five; does not check the names it reads (`ref: ../../x` leaves the repository); refuses ids in
  upper case; accepts `<id>junk`; hides read errors; looks for `foo` in the worktree's folder instead of the common one. `Refs.resolve` does all this.
- `Odb.kind(h)`: the type of an object without decoding it (peeling and checking branches load whole objects).
- `Meta`: nanoseconds of mtime and ctime, to see that a file changed.
