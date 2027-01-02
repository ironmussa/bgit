# bgit.config

Differences from git: `--rename-section` on a missing file does not create it; a value with CR is quoted so that it reads back; `~user` is looked up in /etc/passwd only;
`%(prefix)/` is unsupported. `Pick.OneOf` takes the values that an expression matched; matching them is for the caller (`config` in cli/settings.blood).

A name with a NUL in its subsection is shown whole (git shows what is before it).

As git does: `includeIf "hostname:..."` compares with `*` over slashes too. A path that begins with `:(optional)` and names
nothing counts as not set, also where an earlier value was there; `config --type=path` passes over it instead and shows the earlier one. `include.path` does not know the prefix.

Who opens a file that a setting names takes `Config.file` (or `attributes_file`, `excludes_file`), not `Config.path`: git stands at the top of the worktree, so a relative path counts from there
and not from the folder of the user. `path` is for what is told or handed on as it is. No path to git at all, so without `~`: `core.worktree` and `format.outputDirectory`, which counts from the folder of the user.
`core.worktree` and `core.bare` count only in the files of the repository itself (`Config.own_var`): from an include, the user or `-c` git passes over them.
No checks: git refuses a wrong value of some settings that bgit does not read, and a number that does not fit its 32 bits; bgit does not look.

`--rename-section` goes by the headers that the parser finds: a line of a continued value that looks like a header stays, where git changes it.
`edit.blood` is written from git-config(1) and compared with the program on random files.

`Config.of_text` reads a text with its includes, `of_repo` and `of_user` can leave them out.

`safe.blood` decides whether a repository may be used, and has to run before its configuration is read: `check_found` for one that the search (`bgit.Found.search`) met, `check_git_dir` for one that was named to a server or is copied.
Git 2.98.0, by trying it, wants these to belong to the user (for root also to `SUDO_UID`): the folder of the worktree, its `.git` (a link by its own owner) and the git dir that a `.git` file names; for a git dir that was met itself, that alone.
The main repository of a linked worktree, alternates, submodules and what is around a submodule are not asked. Only a stranger costs more than one or two looks at a file: then the settings of the system, the user and the command line are read;
for a git dir that was met itself always, because of `safe.bareRepository`. `%(prefix)/` in `safe.directory` is unsupported, and then nothing of a stranger is opened. Where git warns twice of a value that is no whole path, bgit may do it once.

A relative `includeIf "gitdir:./"` that comes from the environment holds, as in git, which also prints an error; bgit prints none.

The cases in `values_tests.blood`, `include_tests.blood`, `pretty/color_tests.blood` and `suite/configfile.blood` follow the tests of gitoxide (commit 5fde445, MIT or Apache-2.0),
crates gix-config and gix-config-value; `docs/gitoxide-tests/` has the lists. What is expected
comes from git, which does not always do what gitoxide does.

## for core
- `extra.blood`: `wildmatch` (`bgit.wildmatch` with `PATHNAME`, and `FOLD` if wanted), `link_target`, `absolute`, `real_path`.
- `Lock`: a way to keep the mode of the replaced file (config does `fchmod` on `l.fd`).
- `is_git_dir` does not look into HEAD: git takes a folder with a damaged HEAD for no repository. `Repo.discover` ignores GIT_DIR and GIT_CEILING_DIRECTORIES.
- `format_of` in `core/repo.blood`: mended (was a substring match of "objectformat" inside "compatobjectformat"). `compatObjectFormat` counts on v1 only, as in git (`Format.second_kind`).

Values that git refuses. `Config.check_values` has those that stop every command that opens a repository. `index.threads`, `core.bigFileThreshold` and `checkout.workers` stop only some commands;
`cli/reads.blood` has the list, found by running each command of git with a bad value. What differs (suite `where`, section "refused values", has the rest):
- `core.commitGraph`, `core.deltaBaseCacheLimit` and `fetch.negotiationAlgorithm`: git passes over a bad one where it lists or renames branches, in `hash-object`, `count-objects`, `rerere`, `config -l` and `notes list` where there are no notes; of these bgit does so only in `config`.
- Of two bad values at once `status` of git tells `core.commitGraph` before those of `check_usual`; bgit tells it after them, as git does elsewhere.
- `core.disambiguate=bad`: git lets `remote`, `mktree`, `cherry` and `bisect` go on, bgit does not.
- `core.bigFileThreshold=bad` counts once git looks into a file (`Index.right_size`, `Place.right_content`; suite `where`, section "looked into"). It stops `bisect start`, `rerere`, `checkout FILE` without `--`, and a merge, cherry-pick or rebase that has nothing to do or is refused, in bgit alone. `stash` of a file of another size gives 128, and 1 in git; `mv` moves the file in git before it stops, and bgit moves nothing. `diff-tree -p` prints the commit in only one of the two before it stops.
- `index.threads=bad` stops `rev-parse :FILE` and `cat-file :FILE` in git alone, and `grep` with a revision in bgit alone.
- `core.logAllRefUpdates=bad` stops `bisect start`, `checkout HEAD`, a rebase that has nothing to do, and `push` after it has written the ref of the remote, in git alone. `worktree add` gives 255 in git, and leaves the new branch; bgit gives 128. `gc` goes on in git. After a `cherry-pick` that it stops, the index has the change in bgit and not in git.
- `checkout.workers=bad` stops a `checkout` that is refused for changed files with 128 in bgit; git tells of the files, with 1.
- `merge.conflictStyle=bad`: git refuses it in every `checkout`, bgit only where it merges; `stash` refuses it in bgit alone.
- `core.packedRefsTimeout` and `core.filesRefLockTimeout`: bgit refuses a bad one also where it only reads refs.
- A version of the format below 0 with `extensions.objectFormat = sha256`: git takes the ids for SHA-1 and finds HEAD broken, bgit goes by the extension.
- `core.bare` together with `core.worktree`: git tells that they make no sense once more in programs that it starts (`fetch`, `ls-remote`), bgit does so in `diff`.
- `ls-remote` inside `.git` of a repository with `core.worktree` takes a relative path from that folder; git takes it from the worktree.
- A bad `pack.indexVersion` or `core.bigFileThreshold` gives 1 in git's `push` and `bundle create`; bgit's `bundle create` gives 128, and its `push` looks at neither.

Differences from git in format version validation:
- `repositoryformatversion = x`, `objectFormat = zz`: both refuse (128), also in commands that need no repository; git names the file and the line, bgit does not, and calls the latter `unsupported:`.
- `help` and an unknown command look at the repository in git, and say something about its format; in bgit they do not.
- `compatObjectFormat` on v1: bgit reads such a repository, moves refs and packs what is there, but refuses to write objects, as it cannot write both names of each. `bgit.config.takes_objects` is asked by `bgit.write.Store` before the first new object, by `net` before a pack comes in, and by `cli/reads.blood` (`stores_objects`) before the command does anything; a new command that writes objects goes on that list. Names of the other format are not resolved. The suite is `bin/suite format "two kinds"`.
