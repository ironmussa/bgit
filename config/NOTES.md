# bgit.config

Differences from git 2.43: `--rename-section` on a missing file does not create it; a value with CR is quoted so that it reads back; a NUL in a
subsection is an error (git cuts the name); `~user` is looked up in /etc/passwd only; `%(prefix)/` is unsupported. `Pick.OneOf` takes the
values that an expression matched; matching them is for the caller (`config` in cli/settings.blood).

`--rename-section` goes by the headers that the parser finds: a line of a continued value that looks like a header stays, where git changes it.
`edit.blood` is written from git-config(1) and compared with the program on random files.

`Config.of_text` reads a text with its includes, `of_repo` and `of_user` can leave them out.

A relative `includeIf "gitdir:./"` that comes from the environment does not hold; git also prints an error there, and goes on too.

The cases in `values_tests.blood`, `include_tests.blood` and `pretty/color_tests.blood` follow gitoxide 0.62 (MIT or Apache-2.0): the inputs of
`gix-config/tests/config` (`parse`, `value`, `key`, `file/init`, `file/mutable`, `file/write`) and `gix-config-value/tests/value`. What is expected
comes from git 2.43, which does not always do what gitoxide does.

## for core
- `extra.blood`: `wildmatch` (`bgit.wildmatch` with `PATHNAME`, and `FOLD` if wanted), `link_target`, `absolute`, `real_path`.
- `Lock`: a way to keep the mode of the replaced file (config does `fchmod` on `l.fd`).
- `is_git_dir` does not look into HEAD: git takes a folder with a damaged HEAD for no repository. `Repo.discover` ignores GIT_DIR and GIT_CEILING_DIRECTORIES.
