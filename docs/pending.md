# Still to do

What bgit lacks or does otherwise, and is meant to be mended. Found while the tests of gitoxide were gone through, and tried again with git 2.98.0 on 2027-01-01.
Limits that stay are in the `NOTES.md` of each package. Take a line out when its work is on `main`.

## First: a wrong result without a word
- In a repository with `extensions.compatObjectFormat`, `add` and `commit` work with code 0 but do not write `objects/loose-object-idx`, so that git no longer knows the SHA-256 name of these objects. They have to say `unsupported:`, as `config/NOTES.md` claims.

## Options of `clone` that are not there
- `-c KEY=VALUE`: refused with `unsupported:`. The most useful of them.
- `--revision=REF`: refused with `unsupported:`.
- `-s` (`--shared`) and `--reference`: refused as unknown options, with code 129; until they exist they should say `unsupported:`.
- With `core.sharedRepository`, `clone.*`, GIT_WORK_TREE, GIT_DIR or GIT_INDEX_FILE: refused with `unsupported:`.

## Other results than git
- `remote add origin/sub URL` is taken although there is a remote `origin`; git refuses a name that is below another one (128).
- `update-ref`, `stash` with nothing to save, and `merge` that is up to date fail without an identity; git does without.
- A local `clone` of a repository with a damaged or a missing object fails and leaves nothing; git copies it as it is.
- A clone or fetch that is ended by a signal in the middle of a pack leaves the half-made folder, or `objects/tmp_objdir-bgit-*`; git takes them away. Blood has no signal handlers without FFI, so this waits for Blood.
- `init` in a repository that is there, with a GIT_DEFAULT_HASH of the other format, is `unsupported:`; git leaves the format as it is.
- `@{push}` is `unsupported:`.

## Other things that are `unsupported:`
- `worktree repair`, `--namespace` and GIT_NAMESPACE, GIT_SHALLOW_FILE, the ref format `reftable`, and `init` with `core.sharedRepository` other than `false` and `umask`.
- `cli`, `net`, `worktree` and `merge` have about 195 different texts of `unsupported("...")`. To be put in order by how much they are used: the natural next plan.

## To measure
- `BENCHMARKS.md` is from before group 6 of the tests of gitoxide. To be measured again, with nothing else running.
