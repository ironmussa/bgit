# bgit.worktree

Files of the worktree, HEAD, branches and linked worktrees. Commands: `cli/worktree.blood` (checkout, switch, restore, reset), `cli/branches.blood` (branch,
worktree), `cli/changes.blood` (diff with index or worktree, diff-index, diff-files). A library function returns a value, a refusal or a Fault.

## Files
- `checkout.blood` writes entries of an index as files. `checkout` is what `net` uses for a clone. Conversions (ident, line ends, encoding) are those of bgit.attr;
  attribute files come from the index first; for `restore`, `checkout -- PATH` and `checkout-index` from the worktree first (`Rules.by_path`). `prepare` finds out what can't be done before the first file is written.
  Filters run through a `bgit.attr.Converter`: one for each piece of work (`Site.filters`, `Site.close`), so that a `process` filter starts once. They get ref, treeish
  and blob as from git. Their messages end up in `Site.w.notes`, which the caller shows.
- `Site.hooks` runs post-index-change where git does; without it (the default) no hook runs and the caller has to refuse where there is one.
- `update.blood` `plan` moves an index from tree A to tree B by the rules of `read-tree -m -u` (`Two`, `Force`, `One`), and gives a `Plan` or a `Refused` with
  the paths; `apply` carries the plan out. For two trees only the paths that differ between them are looked at (`tree_changes`, equal folders stay closed), and the table of git-read-tree(1)
  decides each (`two_trees`); for one tree the index is compared with it. Then comes what that means for the files.
- `site.blood` `Site` is a repository with its worktree, refs and signature. `switch.blood` switch, reset, set_index. `trees.blood` read-tree, `three.blood` with three trees. `paths.blood` restore.
  `sparse.blood` sparse checkouts: patterns, cone mode, `Site.sparsify`; `Site.sparse` holds the patterns, and `plan_with` heeds them.
  `branch.blood` upstream, rename, copy, delete. `linked.blood` linked worktrees. `changes.blood` differences as pairs for the printers of bgit.diff.
- `move.blood` `git mv`: `plan_move` finds out and checks everything, `apply_moves` renames the files and gives the index its new names in one go; what the system refuses
  half-way through is taken back. Submodules are tied to their git dirs again by the caller (`cli/mv.blood`), as this package does not know them.
- Order of a switch: index lock, all checks, files, index, refs. A stop in between leaves files and index ahead of HEAD, never the other way round, and nothing lost.

## Not as git
- A staged file `g/h` where HEAD has a file `g`: git overwrites it silently on checkout if the target has another `g/h` or a file `g`; here the switch is refused.
- `reset --keep` and `--merge` tell one reason; which one can be another than git's if there are several. No warnings "unable to unlink" for a folder in place of a file.
- In a sparse checkout git overwrites an untracked file where a switch brings one, although it warns that it left it alone. bgit refuses the switch.
- Where a filter fails the old file stays, git has deleted it by then. A `process` filter that dies is told with its reason.
- `mv`: a folder together with something in it, a target in `.git`, behind a link or in a submodule is refused before anything moves; git stops half-way through, or
  loses the entry. Sparse patterns that are no cone: git leaves entries without files there, or files without entries; here index and files agree afterwards.
- `checkout -- X` and `restore X` where `X` is only announced (`add -N`): git writes an empty file over it, and its content is lost; here the file stays as it is.
- A file with assume-unchanged that the user wrote to: where a merge that has to write it refuses, git overwrites it with the text of HEAD all the same; here it stays as the user left it.
- A file with skip-worktree that stands where `stash pop`, `apply` or `branch` writes: git puts a copy named `f.stash.XXXXXX` beside it and warns; here there is no copy, the file and the index are as in git.
- `stash -u` where a folder of new files stands in the place of a file without one (left out by the patterns of a sparse checkout, or with skip-worktree): with `-k` git puts the file in the place of the folder, also without `-u`, when its files are in no stash; here the folder stays. With pathspecs that name it git refuses in a sparse checkout, with its changes half undone, and bgit does it; with the mark alone it is the other way round: git does it, bgit refuses and leaves the files, and the stash is made.
- `stash -u` that a file with a mark stops: git has removed the new files by then, here they stay. They are in the stash in both.
- `sparse-checkout reapply`, `read-tree -m` and `apply --index` on a file with the right content but other stat data: git calls it changed, bgit looks at the content and goes on.
- `stash push -k PATH` without anything staged overwrites a changed file with assume-unchanged in git; here it stays, as it does without `-k`. Plain `stash` overwrites it in both.
- `stash push` that fails on a path with such a mark leaves the index as it was; git has staged other changed files by then.
- A nested directory with a broken .git file (e.g. `echo "gitdir: nowhere" >n/.git`): `status -s` and `clean -nd` list `n/` and `n/.git` in bgit; git does the same for status. `clean -ffdx` removes the directory in git but bgit keeps `n/` and `n/.git`.
- `grep --recurse-submodules` with a broken submodule gitfile: git exits 0 (skips the submodule), bgit exits 1.
- `rm --cached f` with HEAD's tree missing: git exits 1 ("staged content different from ... the HEAD"), bgit exits 128 ("object ... not found").
- Messages when HEAD's tree is missing: git says "error: bad tree object HEAD" for status, diff HEAD, stash, commit -am, describe; bgit says the same for status, but "object ... not found" or "fatal:" for some of the others where the tree is read in a different path.
- The marks skip-worktree of the user, without a sparse checkout, are heeded as in git: such a file is moved, written and removed like others, and keeps its mark.
  With a sparse checkout on, a marked entry is one without a file (`has_no_file`); `show_present` takes the mark from those that have one, and has to run before the index is asked.
- `branch -m` with a locked configuration: git renames the ref first and then tries the configuration, reporting "fatal: branch is renamed, but update of config-file failed"; bgit locks both before it begins and changes nothing when the lock fails.
- No advice text for a detached HEAD, no warning about commits left behind.
- A pipe, a socket or a device in place of a file is a changed file without an id. git's `diff` takes it for an empty file where the index has one, its plumbing does not; so here.
- An empty file of which a filter makes something: `diff` compares it as empty, `status` asks the filter. So does git, but its `status` tells the file now and then as `diff` does; here never. In the text of that `diff` git leaves out the line `index`.
- Stat-dirty files with equal content are left out by diff-files and diff-index with `-p`, `--stat` or `-M`.
- The file of a path with a conflict counts as a new one in the search for renames of `diff` and `status`, as in git: a deleted file can hide behind the name of one.
- `diff -U0` of a deleted file with a conflict: git counts 18446744073709551615 lines.
- `branch -m` and `-C` take all locks (both names, `packed-refs`, the HEADs that go along, the configuration) and ask the hook before anything changes, so a failure leaves all as it was. git has renamed the branch by the time it finds the configuration or the HEAD of another worktree locked, and loses the reflog where the hook refuses. A kill in between can leave both names, never none; what it leaves of the reflog is in `logs/refs/.renamed-log-*`.
  The hook hears of a replaced branch and of the HEADs in changes of their own after the rename, as from git: it can't stop it any more there, the command ends with 128 all the same. The test is `bin/suite stores "branch moves"`.
- `worktree add --relative-paths` with the configuration locked, and a `config.worktree` that cannot be read: git has other words ("could not lock config file", "could not set ...", "unable to access"); both end with 128.
- HEAD in a cycle of symbolic refs, or through more than five: git shows a branch without commits in `status` ("## " without a name) and `diff --cached`; bgit says "symbolic refs nest too deeply", 128. `log` and `branch` fail in both, with other words.
- Linked worktrees: one may be named `@` (git makes a part of it and fails). A move that cannot write its links is taken back.
  Of a reason with a zero byte git shows the part before it.
- `checkout-index` with a path in the index that no command puts there (`../x`, `.git/hooks/x`, `.`): git writes it, also outside of the worktree, and with `-f` can delete the repository; bgit says "invalid path"
  and writes nothing (`must_be_inside`). Its messages with `--prefix` show the path with the prefix.
- A filter that is `required` and has neither `smudge` nor `process` nor `clean`: git's checkout writes the file as it is, here it fails as everywhere else in git.
- Bad patterns in a sparse checkout are told once, and by `worktree add` as often as git tells them; git tells them each time that it reads them, in `reset --hard` up to three times.
- `checkout-index -a` on a file of the same size that was written in the second of the index: git takes it for the one of the index and says nothing, bgit looks inside and says "already exists, no checkout". Neither writes it.
- No warnings about a `.gitattributes` that cannot be read. No `capability=delay` for filters: they answer at once, with the same files.
- With `core.logAllRefUpdates=always` the logs of ORIG_HEAD and AUTO_MERGE after merge, rebase and am have other texts.

- `core.ignoreCase`, on a disk that does not tell `A` from `a` (`suite/case.blood` has one where Linux can make it: a tmpfs with `casefold`):
  - `restore --source=X` and `checkout --no-overlay X`, where X has the file under other letters: git writes it and then removes it under its old name, so that there is none. bgit removes first, and the file is there.
  - Two names of the index that are one file (a branch made on another system): `add`, `commit -a` and the like are `unsupported:` when it has changed, as nobody can tell whose content it is. git says "will not add file alias", or nothing.
    After a merge that is refused the one file can be spelled as the other name.

## Refused with "unsupported:"
core.sharedRepository and `repair` for linked worktrees; targets of links to a git dir that are not UTF-8; sparse index (`--sparse-index`), `check-rules --rules-file`; checkout/switch/restore `-m`, `--conflict`, `-p`, `--recurse-submodules` with paths,
`--no-overwrite-ignore`; pathspecs with attributes; `checkout -m` that makes conflicts of links or submodules anew; `branch --sort/--format/--column`;
`worktree prune --expire` with a date; diff `-R` and `--relative` with conflicts, `-R` with changes inside of submodules,
`--find-copies-harder` with files.

## For others
- core: `Odb.give(id, kind, bytes)` has objects in memory. `Scratch` keeps up to 64 MiB of changed files that way for `diff`; what is more goes to loose objects below TMPDIR. `status -v -v` and
  the search for renames in `status` still write files there (`x.store.write`), `diff --no-index` needs them for its repository.
- write: public `modified`, `content_of`, `see`, `sub_head`, `is_real` would replace most of `extra.blood`.
- refs: a message per edit, and moving a ref with its reflog in one step; `move_branch` writes some log lines itself.
- config: copying a section (`copy_section` in `branch.blood`).
- merge: `plan` knows no sparse patterns; `plan_with(.., k.t.sparse)` takes them.
- merge, stash with a sparse checkout: refused where they meet an entry without a file.
- write: `Edit.save` checks racy files without filters and then marks them with size 0; the next refresh repairs that, only `diff-files` right after shows it.
