# bgit.config

Differences from git 2.43: `--rename-section` on a missing file does not create it; a value with CR is quoted so that it reads back; a NUL in a
subsection is an error (git cuts the name); `~user` is looked up in /etc/passwd only; `%(prefix)/` is unsupported; value patterns are exact
values (`--fixed-value`), not regular expressions.

`--rename-section` goes by the headers that the parser finds: a line of a continued value that looks like a header stays, where git changes it.
`edit.blood` is written from git-config(1) and compared with the program on random files.

## for core
- `extra.blood`: `wildmatch` (`bgit.wildmatch` with `PATHNAME`, and `FOLD` if wanted), `link_target`, `absolute`, `real_path`.
- `Lock`: a way to keep the mode of the replaced file (config does `fchmod` on `l.fd`).
- `is_git_dir` does not look into HEAD: git takes a folder with a damaged HEAD for no repository. `Repo.discover` ignores GIT_DIR and GIT_CEILING_DIRECTORIES.
