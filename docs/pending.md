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
- `@{push}` is `unsupported:`.
- Without an identity, `format-patch`, `cherry-pick -n` and a `rebase` that only moves the branch forward fail with 128; git does them.

## Other things that are `unsupported:`
- `worktree repair`, `--namespace` and GIT_NAMESPACE, GIT_SHALLOW_FILE, the ref format `reftable`, and `init` with `core.sharedRepository` other than `false` and `umask`.
- `cli`, `net`, `worktree` and `merge` have about 195 different texts of `unsupported("...")`. To be put in order by how much they are used: the natural next plan.

## Options that no plan names
The suite `known` found them on 2027-01-01: git has them, bgit says `unsupported:`, and they are in no group of `openspec/changes/everyday-options`. The whole list is `LACKED` in `cli/lacking.blood`.
- Most of them, about 640, are the opposites `--no-X` of options that bgit has (`commit --no-verbose`, `restore --no-staged`). Names made shorter (`commit --am`) come on top. Both could be done in one place, `Opts`: group 1b of the plan.
- `notes merge`; `notes add` and `append` with `-e`; `stash apply` with `--label-ours`, `--label-theirs` and `--label-base`; `am --retry`; `add --resolved`; `sparse-checkout clean`; `reflog write`.
- `branch` with `--delete-merged`, `--forked`, `--dry-run` and `--recurse-submodules`; `for-each-ref --start-after`; `update-ref` with `-0` and `--batch-updates`.
- `rebase` with `--allow-empty-message`; `read-tree` with `--exclude-per-directory` and `--debug-unpack`; `check-mailmap` with `--mailmap-file` and `--mailmap-blob`; `check-ignore --index`.
- `index-pack` with `-v`, `--verify`, `--strict` and `--fsck-objects`; `fsck -v`; `describe --debug`; `write-tree --ignore-cache-tree`; `hash-object --filters`; `for-each-repo --keep-going`; `rerere --skip-locked`.
- `fast-import` and `fast-export` with `--signed-commits`; `send-pack` with `--stateless-rpc`, `--helper-status` and `--remote`; `format-patch` with `--commit-list-format` and `--range-diff-notes`; `multi-pack-index compact` and `write --incremental`.
- `diff`, `diff-tree` and `diff-index` with `--max-depth` and `--ita-visible-in-index`; `cherry-pick` and `revert` with `--commit`; the options of diff that `rev-list` takes and has no use for (`--full-index`); `diff-tree --combined-all-paths`; `whatchanged -L`; the options of `git` itself that tell a folder (`--exec-path`, `--html-path`, `--man-path`, `--info-path`), `--list-cmds`, `--no-advice` and `--no-lazy-fetch`; `rev-parse --output-object-format`.

## To measure
- `BENCHMARKS.md` is from before group 6 of the tests of gitoxide. To be measured again, with nothing else running.
