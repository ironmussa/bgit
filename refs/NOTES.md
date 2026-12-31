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
Unsupported: reftable, unknown extensions, the reference-transaction hook in `apply` and `pack_all`, core.sharedRepository, core.preferSymlinkRefs, other date forms in
GIT_COMMITTER_DATE than `[@]<seconds> <zone>`.

## for core
- `extra.blood`: `Held`, a lock that waits (core.filesRefLockTimeout), keeps no descriptor open and makes its folders again if another process removes them; `committer`; `remove_empty`. `packed.blood`: `hex_id`.
- `Repo.resolve`: follows six files where git follows five; does not check the names it reads (`ref: ../../x` leaves the repository); refuses ids in
  upper case; accepts `<id>junk`; hides read errors; looks for `foo` in the worktree's folder instead of the common one. `Refs.resolve` does all this.
- `Odb.kind(h)`: the type of an object without decoding it (peeling and checking branches load whole objects).
- `Meta`: nanoseconds of mtime and ctime, to see that a file changed.
