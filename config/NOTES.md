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
