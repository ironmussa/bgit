# bgit.write

Objects, index, add/rm/commit. The judge is git 2.98; `bin/suite write` compares the index byte for byte, stat data included.

## Files
`object` (signatures, commits, tags, trees, message cleanup), `store` (loose objects), `index` (whole index), `untracked` (UNTR),
`tree` (write-tree with the cache tree, read-tree), `worktree` (stat comparison, refresh, conversions, `Edit` = locked index), `ops` (add, rm,
update-index, commit), `main` (command line for the tests; the real one is bgit.cli), `extra` (below).
`walk` finds untracked files: `visit` goes through one folder and tells what it met (excluded or not), and `Walk.folder` then decides from that whether the folder stands for its content.
The names in a folder are looked up in the part of the index that belongs to the folder, and `lstat` is only asked where the folder does not tell the type of a file. Written from
git-ls-files(1), git-status(1), git-clean(1) and tries with the program, and so is `clear` in `clean`. `worktree` decides with `verdict` whether an entry and its file are the same: `Same`, `Changed`, or that the content has to be read, because the stat data differ (`Stale`) or because the file is not older than the
index (`Young`). Only whole seconds count, and `core.checkStat=minimal` leaves the change time out, whatever `core.trustCtime` says: found by trying git, gitformat-index(5), racy-git. Ignore rules, attributes and conversions come from `bgit.attr`. What may have to run a filter takes a `Converter`;
the rest of the code asks for it through `Worktree.asks` and gets the result in `cleaned` (see `answer`).

## Known differences from git
- `Index.refresh`, `check_conversion` and `Edit.save` run no filters: a file that needs one counts as changed (`Edit.save` then writes size 0 for an entry
  that is too young to trust, and the next status looks at the content). `Index.refresh_with` and `converted` run them.
- An index in two parts is read as one (`bgit.config.index_bytes`) and written whole, unless `Index.split` is set. Sparse index, objects above 512 MiB, links whose name is not UTF-8, `rm` of a submodule with its worktree: "unsupported:".
- A damaged index is refused; see "Damaged and odd indexes".
- The FSMN extension is dropped when the index is written, as git does without core.fsmonitor; with it, git keeps it. EOIE and IEOT are dropped
  (git writes them only with index.threads or index.record*).
- `add` of a file named outright ignores .gitignore (git: `-f`). When .gitignore is missing in the worktree but in the index, git reads that one; this does not.
- Signatures are made by `bgit.sign`; `ops.commit` refuses to conclude the merge of a signed tag, which `bgit commit` does.
- No hooks, rerere, core.fsync, core.protectHFS. `Store.sync` flushes loose objects; the index is not flushed.
- An object that is stored again gives the time of now to the file that has it (`Odb.renew`), against a `gc` running at the same time: to the `.pack` alone, before a loose one, once for each `Odb`.
  A cruft pack and a file whose time cannot be set do not count; the object is then written loose. Of several packs git takes the newest, and writes the object if that one does not count;
  bgit takes the first it finds that counts. `fast-import` renews packs too, git only loose objects.
- `add -N` of a repository without commits inside this one fails; git stores an entry that names nothing.
- Compressed bytes of loose objects differ; level bytes and content are the same.
- `git update-index` without `--replace` on a clash fails before it writes the blob's index entry, but the blob may be written, as in git.

- `walk`: beside an exclusion such as `:!*.o`, git tells ignored folders that no pathspec names, and so `clean -X -- a ':!*.o'` removes them. `Specs.near` does the same: all pathspecs count alike. A folder without
  tracked files is entered only if `Specs.opens` allows it; one that the index knows also where an exclusion of wildcards alone covers it (`Specs.enters`).
- `clean` with a pattern that is for a folder but for nothing in it (`:(glob)*/`) leaves the folder if there is another in it, as git. The same goes for one of which only a
  part could be meant and nothing was. With `-X` and exclusions bgit now and then removes only a part of what git does; never more.
- Where the index has both a file `f` and `f/bar` in conflict, a rule excludes `f/`, and the worktree has the folder, `git add f` removes `f` and leaves `f/bar` in conflict, although `git add .` and `git add f/bar` settle it. bgit settles it in all three.
- `git -C DIR clean -d` may remove `DIR`, as only the folder where git was started is kept; bgit keeps `DIR`, too.
- A folder that can be listed but not entered is told by `clean` as "failed to remove", where git says "could not lstat"; what is done and the exit code are the same.
- `walk`: `ls-files -o -i --directory` with a pathspec into an excluded folder ends in git with "internal error"; bgit tells the folder. With `-X` or `-i` and a pattern such as `*/`, git takes a folder that is not excluded whole
  for one if a part of it is, and `clean -X` removes the rest too; bgit only the part.
- `status` ends in git with an error where a symbolic link stands in place of a submodule, though `diff` tells it as a change of kind; bgit's `status` tells the same.
- `walk`: `ls-files -o` below a missing folder warns also where the folder above holds an empty `.git`; `add -A -- dir/ ':!x'` finds files in a folder with an empty `.git`, git does not.
- `update-index --refresh` and `status` write the index only if an entry changed; git also writes it when entries were as young as the index, which saves it a look at their content next time.

## Damaged and odd indexes
Compared by `bin/suite options index-shapes index-kept index-unseen`; docs/gitoxide-tests/gix-index.md tells which case is for what.
- Refused, where git reads on: a wrong checksum (git notices it only in `fsck`; `ls-files -s` does not look at it here either), entries out of order or twice,
  sides of a conflict beside a merged entry, a path of another length than its flags say, further flags in version 2, an empty path, a kind of file that git does not have.
- Refused, where git dies of a signal, asks for gigabytes or takes what is left: an entry or an extension that is cut short, more entries than the file has room for.
- Unknown versions and extensions that must be understood are `unsupported:`, in other words than git's.
- Damaged TREE: done without, as in git. Where git believes impossible counts (and tells files as deleted) or dies of them, bgit does without the extension. A cache tree that git forgets
  on some changes is kept here; the trees are right all the same, which the cases check with git's `write-tree`.
- Damaged UNTR: done without; git dies of some.
- The entry keeps its mode as it was read (`write-tree` writes 100664 as git does); comparisons take it as 100644 or 100755.
- A folder in place of its files (sparse index) and `core.sharedRepository`, which would need other permissions, are `unsupported:`.
- A tree with a name twice, with a file and a folder of one name, or in wrong order is refused by `read-tree`; git takes one of the two and the other is lost.
- `read-tree` of three trees refuses where the index has entries that a sparse checkout left out.
- `write-tree --missing-ok` with a blob that is missing is `unsupported:`.
- With a damaged index `cat-file -p :b` says `Not a valid object name`, and `checkout -b` works; git stops at the index in both.
- A file that `lstat` cannot answer for (its folder is closed) is told with its reason and left out, as in git. `reset --hard` stops with another message, and there is no warning for a
  `.gitattributes` that cannot be read.

## for core
- `Meta` with nanoseconds, and an `lstat` that tells "not there" from other errors: the index stores nanoseconds, and "permission denied" must not
  look like "deleted" (`extra.look`).
- `Lock` with fsync, and the permissions of core.sharedRepository.
- `Odb.reopen` only sees packs of other programs; new loose objects are found without it.
- `parse_id` for exactly 40 digits (`object.whole_id`).
- `extra.reaches` (is one commit in the history of others, as git's paint-down): belongs with the walks of `bgit.rev`.
- `extra`: `decimal`, `octal`, `push_octal`, `lower`.
