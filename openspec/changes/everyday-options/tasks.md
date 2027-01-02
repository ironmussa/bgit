# Tasks

Every task ends with `sh test-changed.sh` passing, cases in `suite/` that compare with git 2.98.0, and its line taken out of `docs/pending.md`. "Do" an option means: git's output, code and repository, or `unsupported:` for the combinations that are left out, written in `NOTES.md`.

## 1. Nothing silent, nothing unknown

- [x] 1.1 Refuse to write objects where `extensions.compatObjectFormat` is set; verify that `add`, `commit`, `hash-object -w` and `fetch` say `unsupported:` and that the repository is unchanged, and that `log` and `status` still work if they are right there
- [ ] 1.2 Write the suite `known`; verify that it names the options of the trial of 2027-01-01 that were unknown, and that it fails when one is taken out of a list on purpose
- [ ] 1.3 Refuse with `unsupported:` each option it names; verify that `bin/suite known` passes and that an option git does not have still ends with 129
- [ ] 1.4 Mend `remote add` and `rename` with a name below another one, and `update-ref`, `stash` and `merge` that need no identity; verify with cases in `remote`, `refs` and `merge`

## 2. config

- [ ] 2.1 Do `config list` and `config get` with their options (`--all`, `--regexp`, `--value`, `--fixed-value`, `--url`, `--default`, `--type`, `--show-origin`, `--show-scope`, `--show-names`, `-z`, the files); verify with cases for values that are missing, repeated and wrong
- [ ] 2.2 Do `config set` and `config unset` (`--all`, `--value`, `--fixed-value`, `--append`, `--comment`, `--type`); verify that the file is the same byte for byte
- [ ] 2.3 Do `rename-section`, `remove-section` and `edit`; verify with cases, and that the older options give what they gave before

## 3. clone and init

- [ ] 3.1 Do `clone -c`, `clone.defaultRemoteName` and the other settings `clone.*`; verify with settings that change files (`core.autocrlf`), refs (`remote.origin.fetch`) and the format of output, and with a wrong value
- [ ] 3.2 Do `--template`, `init.templateDir` and GIT_TEMPLATE_DIR in `init` and `clone`; verify permissions, links, a template with a `config`, and that its hooks run when git runs them
- [ ] 3.3 Do `--shared`, `--reference`, `--reference-if-able` and `--dissociate`; verify that git's `fsck` passes in the new repository and that the source is unchanged
- [ ] 3.4 Do `--sparse`, `--revision`, `--tags`, `--local`, `--no-hardlinks`, `--jobs`, `-v`, `--progress`, `--naked`, `--remote-submodules` and `--also-filter-submodules`; verify with cases alone and together with `--depth`, `--filter` and `--recurse-submodules`
- [ ] 3.5 Do `clone` with GIT_WORK_TREE, GIT_DIR and GIT_INDEX_FILE, a local clone of a repository with a damaged or missing object, and `init` in a repository of the other format; verify with cases
- [ ] 3.6 Measure `BENCHMARKS.md` again with nothing else running; verify that `bin/bench guard` passes, clone included
- [ ] 3.7 Report what groups 1 to 3 cost and found; verify that the owner has decided on groups 4 to 6 and their order

## 4. Remotes (after the decision)

- [ ] 4.1 Do `-4`, `-6` and `--server-option` in `clone`, `fetch`, `pull`, `push` and `ls-remote`
- [ ] 4.2 Do `fetch --refmap`, `--prefetch`, `--negotiation-tip` and its like, `--negotiate-only`, `--write-commit-graph` and `fetch.showForcedUpdates`
- [ ] 4.3 Do `fetch.fsckObjects` and `transfer.fsckObjects`; verify that a damaged object is refused as git refuses it, and that nothing of it stays
- [ ] 4.4 Do `push --force-if-includes`, `@{push}`, and `ls-remote --branches` and `--sort` by any field

## 5. Daily work (after the decision)

- [ ] 5.1 Do `worktree repair` and `worktree prune --expire` with any date
- [ ] 5.2 Do `core.ignoreCase=true` in `checkout` and the commands that refuse it
- [ ] 5.3 Do `cherry-pick --empty`, `rebase --empty` and `--trailer`, `reflog drop`, `apply --ours`, `--theirs` and `--union`, and `merge --compact-summary`
- [ ] 5.4 Do `clean -i`, `interactive.singleKey`, `difftool --dir-diff` and `--no-index`
- [ ] 5.5 Do `log --format=email`, `range-diff` with colours, `cat-file --textconv` and `--follow-symlinks`, `--attr-source`, and `help -g` and `-c`

## 6. Large repositories (after the decision)

- [ ] 6.1 Do `commit-graph write --changed-paths`, `--split`, `--append` and `--stdin-commits`; verify that git reads what bgit wrote and the other way round
- [ ] 6.2 Do the tasks of `maintenance` and `is-needed`, and `pack-refs` without `--all`, with `--auto`, `--include` and `--exclude`
- [ ] 6.3 Do `repack` and `gc` with `--max-pack-size`, `--max-cruft-size` and their like, `multi-pack-index write --bitmap`, and the options of `pack-objects` that `repack` of git uses

## 7. End

- [ ] 7.1 Go through each `unsupported("...")` that is left; verify that `NOTES.md`, `FUNCIONES.md` or `docs/pending.md` names it
- [ ] 7.2 Run `test-all.sh` with SHA-1 and with SHA-256; verify that both pass
