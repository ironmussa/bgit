# Still to do

What bgit lacks or does otherwise, and is meant to be mended. Found while the tests of gitoxide were gone through, and tried again with git 2.98.0 on 2027-01-01.
Limits that stay are in the `NOTES.md` of each package. Take a line out when its work is on `main`.

## Options of `clone` that are not there
- `-c KEY=VALUE`: refused with `unsupported:`. The most useful of them.
- `--revision=REF`: refused with `unsupported:`.
- `-s` (`--shared`), `--reference` and the rest that git names: refused with `unsupported:`.
- With `core.sharedRepository`, `clone.*`, GIT_WORK_TREE, GIT_DIR or GIT_INDEX_FILE: refused with `unsupported:`.

## Other results than git
- A local `clone` of a repository with a damaged or a missing object fails and leaves nothing; git copies it as it is.
- A clone or fetch that is ended by a signal in the middle of a pack leaves the half-made folder, or `objects/tmp_objdir-bgit-*`; git takes them away. Blood has no signal handlers without FFI, so this waits for Blood.
- `init` in a repository that is there, with a GIT_DEFAULT_HASH of the other format, is `unsupported:`; git leaves the format as it is.
- `config` with a new key in a section that ends in an empty line, in a file with CR LF: git writes the key behind that empty line, bgit in front of it. What is read is the same.
- `status` does not write into the index the new time of a file that was touched but not changed, so `diff-files` names it afterwards and each `status` reads it again; git writes it.
- `checkout-index` without `-u` takes the lock of the index, and fails when it is held or `.git` can't be written; git does not need it.
- `stash push`, `diff` and `merge` do not warn that the line ends of a file will change ("LF will be replaced by CRLF the next time Git touches it").
- `@{push}` is `unsupported:`.
- `bundle create FILE main -- PATH`, which keeps only the commits that change these paths, is `unsupported:`; without the `--`, the path is taken for a revision that is not there.
- Small ones that `bin/suite known opposites` tells in lines with `~`: `diff-tree` without `-r` but with `-w`, `-b` or `-I` still names folders; `blame --show-stats` counts commits otherwise; `repack --write-midx` and `--unpack-unreachable` where `repack.writeBitmaps` is set; `pull --depth=1` with a rebase that stops leaves another `rebase-merge/patch`.

## Other things that are `unsupported:`
- `worktree repair`, `--namespace` and GIT_NAMESPACE, GIT_SHALLOW_FILE, the ref format `reftable`, and `init` with `core.sharedRepository` other than `false` and `umask`.
- `cli`, `net`, `worktree` and `merge` have about 195 different texts of `unsupported("...")`. To be put in order by how much they are used: the natural next plan.

## Options that are left refused
Of the 572 names (of 4,237) that `bin/suite known` still counts as `unsupported:` (2027-01-02), groups 3 to 6 of `openspec/changes/everyday-options` do those of daily use. The rest stays refused until somebody needs it, as `cli/NOTES.md` says. The whole list is `LACKED` in `cli/lacking.blood`.

## To measure
- `BENCHMARKS.md` is from before group 6 of the tests of gitoxide. To be measured again, with nothing else running.
