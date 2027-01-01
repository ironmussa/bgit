# bgit.refs

Differences from git: `verify` of the branch of a symbolic ref writes no reflog line (git logs a change to the null id); after packing, a loose
file is only deleted if `packed-refs` still has the ref (git can lose a ref that was deleted and made again with the same id meanwhile);
`show-ref` passes over broken refs; a failed transaction leaves no empty folders except new ones directly below `refs/`.
`Refs.begin`, `commit` and `abort` are the two halves of `apply`; `Pending.lines` is what the reference-transaction hook reads (`bgit.hooks.apply` runs it).
`Edit.moves` is for giving a branch another name (`Site.move_branch`): the caller prepares the reflog in a file, and the transaction puts it in place with the ref and writes no lines itself. `a` and `a/b` can't both have files, so there the new name
gets its id in `packed-refs` in the write that takes the old one out.
edit.blood: requests are followed to the refs they end at (`Goal`), all names are sorted and checked together (`Claim`), locked in that order, read again under the locks, and written. The order of the steps from the
locks on (check, write the lock files, then on commit new values with the reflog before the ref, then deletions) follows gitoxide's gix-ref/src/store/file/transaction/{prepare,commit}.rs (MIT/Apache-2.0); there the entry in
`packed-refs` goes after the reflog, here first. If two refs of one request are in each other's way, bgit always says so; git names the existing one if it is to be deleted in the same request. A symbolic ref that names something
that is no valid ref is refused; git writes there.
A change that points a symbolic ref (`Change.Point`) can go through the ref it is asked for (`deref`), and `Expect.Leads` asks for the ref that one leads to. HEAD can't be made to lead outside of `refs/`: "unsupported:".
`Refs.begin_told` also says, where it fails, which deletions git had come to by then, as the hook hears of them; `commit_most` is all of `commit` but the files of deleted refs.
`apply_each` in bgit.hooks is for a server that takes a push: each request stands or falls by itself, and names that are in each other's way refuse only the later one. `update-ref --batch-updates` is not there.
`packed-refs`: some commands of bgit read all of it, and fail on a damaged line that git does not reach. A ref that stands there twice goes with both lines. Written anew, a tab after the id becomes a blank and an id in upper case one in lower case. A tag without its `^` line gets one, also where the old head did not say `peeled`; git leaves it out.
For a name without `refs/` git can end with `BUG:`; bgit says that the name is dangerous.
Held locks and what cannot be written: `reset --hard` with `HEAD.lock` ends with 128 (git 1), `gc` with `packed-refs.lock` and `add` with a folder in the place of `packed-refs` with 128 (git 0). `checkout -b` that cannot write HEAD leaves the new branch. When something is in the way of a branch, git has already written the change into the log of HEAD, and bgit writes nothing.
HEAD that leads in a circle: `status` and `diff --cached` of git take it for a branch without commits and end with 0; bgit says that the refs nest too deeply.
Not said: that a log `has gap after` or `unexpectedly ended on` a date, and `ignoring dangling symref`.
Unsupported: reftable, unknown extensions, the reference-transaction hook in `apply` and `pack_all`, core.sharedRepository, core.preferSymlinkRefs, other date forms in
GIT_COMMITTER_DATE than `[@]<seconds> <zone>`.

## Together with git
Two faults of git 2.98.0 lose a change, with git alone as well; `refs races` keeps off both.
- `git pack-refs` lets go of `packed-refs.lock` and then deletes the file of each ref that still has the id it packed. A ref that was deleted and made again with that id meanwhile is gone then, for its line has left
  `packed-refs`. Shown with a packer that waits after it has let go of the lock (`strace -e inject=unlink:delay_exit=2000000:when=1`), while another process deletes the ref and creates it with the same id. bgit looks for the line first.
- `git update-ref` can read `packed-refs` before it has the lock of the ref, and later looks only at size, inode and time in seconds to see whether it is another file. Packed twice in one second the inode comes round
  again; git then takes the old value for the one of now, finds it as expected and writes over a newer one. Shown with `update-ref --stdin`: `start` and `update`, then another writer and two packings, then `prepare` and `commit`.
  bgit looks at the file again under the lock, and at nanoseconds.

## for core
- `extra.blood`: `Held`, a lock that waits (core.filesRefLockTimeout), keeps no descriptor open and makes its folders again if another process removes them; `committer`; `remove_empty`. `packed.blood`: `hex_id`.
- `Repo.resolve`: follows six files where git follows five; does not check the names it reads (`ref: ../../x` leaves the repository); refuses ids in
  upper case; accepts `<id>junk`; hides read errors; looks for `foo` in the worktree's folder instead of the common one. `Refs.resolve` does all this.
- `Odb.kind(h)`: the type of an object without decoding it (peeling and checking branches load whole objects).
- `Meta`: nanoseconds of mtime and ctime, to see that a file changed.
