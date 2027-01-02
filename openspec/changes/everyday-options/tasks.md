# Tasks

Every task ends with `sh test-changed.sh` passing, cases in `suite/` that compare with git 2.98.0, and its line taken out of `docs/pending.md`. "Do" an option means: git's output, code and repository, or `unsupported:` for the combinations that are left out, written in `NOTES.md`.

## 1. Nothing silent, nothing unknown

- [x] 1.1 Refuse to write objects where `extensions.compatObjectFormat` is set; verify that `add`, `commit`, `hash-object -w` and `fetch` say `unsupported:` and that the repository is unchanged, and that `log` and `status` still work if they are right there
- [x] 1.2 Write the suite `known`; verify that it names the options of the trial of 2027-01-01 that were unknown, and that it fails when one is taken out of a list on purpose
- [x] 1.3 Refuse with `unsupported:` each option it names; verify that `bin/suite known` passes and that an option git does not have still ends with 129
- [x] 1.4 Mend `remote add` and `rename` with a name below another one, and `update-ref`, `stash` and `merge` that need no identity; verify with cases in `remote`, `refs` and `merge`

## 1b. Opposites and shortened names (proposed, before groups 2 and 3)

About 640 of the 1,234 names that bgit refuses after group 1 are opposites `--no-X`; shortened names such as `commit --am` come on top, as `known` tries them apart. Commands that use `Opts` can get both in one place.

- [x] 1b.1 Let the list of options of a command say which have an opposite, and do `--no-X` in `Opts`: it takes back what came before it, and a later `--X` counts again; verify with cases in which git's result differs with `--X --no-X`, `--no-X --X` and `--no-X` against a setting, and that an option without an opposite in git still ends with 129
- [x] 1b.2 Take a shortened name in `Opts` when only one option of git begins so, those that bgit lacks counted too; verify with `known` that names that fit several, that git takes whole only, or that stand for a lacking option are answered as git does, or with `unsupported:`
- [x] 1b.3 Do the same in the commands that read their options themselves (`TAKEN` in `cli/lacking.blood`: `push`, `send-pack`, `pack-objects`, `fast-import`, `reflog` and others), or leave them refused and say so in `cli/NOTES.md`
- [x] 1b.4 Mend what still asks for an identity and in git does not: `format-patch`, `cherry-pick -n`, and a `rebase` that only moves the branch forward; verify with cases in the section "nobody"
- [x] 1b.5 Take out of `LACKED` what works now, and renew `tests-map.txt`, which does not have `known` yet; verify that `bin/suite known` passes with SHA-1 and SHA-256 and say how many names are still refused (574 of 4,042)

## 2. config

- [x] 2.1 Do `config list` and `config get` with their options (`--all`, `--regexp`, `--value`, `--fixed-value`, `--url`, `--default`, `--type`, `--show-origin`, `--show-scope`, `--show-names`, `-z`, the files); verify with cases for values that are missing, repeated and wrong
- [x] 2.2 Do `config set` and `config unset` (`--all`, `--value`, `--fixed-value`, `--append`, `--comment`, `--type`); verify that the file is the same byte for byte
- [x] 2.3 Do `rename-section`, `remove-section` and `edit`; verify with cases, and that the older options give what they gave before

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
- [x] 5.2 Do `core.ignoreCase=true` in `checkout` and the commands that refuse it
- [ ] 5.3 Do `cherry-pick --empty`, `rebase --empty` and `--trailer`, `reflog drop`, `apply --ours`, `--theirs` and `--union`, and `merge --compact-summary`
- [ ] 5.4 Do `clean -i`, `interactive.singleKey`, `difftool --dir-diff` and `--no-index`
- [ ] 5.5 Do `log --format=email`, `range-diff` with colours, `cat-file --textconv` and `--follow-symlinks`, `--attr-source`, and `help -g` and `-c`

## 5b. Small ones that no group named (after the decision)

What `known` found in 1.x and 1b.x and is of use by hand or in scripts. Each task takes its options out of `LACKED`.

- [ ] 5b.1 Do `notes add`, `append` and `edit` with `-e`, and `notes merge`; `add --resolved`; `am --retry`; `rebase --allow-empty-message`; `stash apply` with `--label-ours`, `--label-theirs` and `--label-base`; `pull --compact-summary` together with that of `merge` in 5.3; verify with cases that stop in a conflict and go on
- [ ] 5b.2 Do `stash export` and `stash import`; verify that git reads what bgit exports and the other way round
- [ ] 5b.3 Do `branch` with `--dry-run`, `--delete-merged`, `--forked` and `--recurse-submodules`; `sparse-checkout clean`; verify that the dry run changes nothing and names what the real one takes away
- [ ] 5b.4 Do what scripts ask: `for-each-ref --start-after`, `update-ref` with `-0` and `--batch-updates`, `check-mailmap` with `--mailmap-file` and `--mailmap-blob`, `check-ignore --index`, `hash-object --filters`, `reflog write`, `git --no-advice`, `--no-lazy-fetch`, `--exec-path`, `--html-path`, `--man-path` and `--info-path`
- [ ] 5b.5 Do `index-pack` with `-v`, `--verify`, `--strict` and `--fsck-objects`, and `fsck -v`; verify with damaged packs that both refuse the same

## 6. Large repositories (after the decision)

- [ ] 6.1 Do `commit-graph write --changed-paths`, `--split`, `--append` and `--stdin-commits`; verify that git reads what bgit wrote and the other way round
- [ ] 6.2 Do the tasks of `maintenance` and `is-needed`, and `pack-refs` without `--all`, with `--auto`, `--include` and `--exclude`
- [ ] 6.3 Do `repack` and `gc` with `--max-pack-size`, `--max-cruft-size` and their like, `multi-pack-index write --bitmap`, and the options of `pack-objects` that `repack` of git uses

## 7. End

- [ ] 7.1 Go through each `unsupported("...")` that is left; verify that `NOTES.md`, `FUNCIONES.md` or `docs/pending.md` names it
- [ ] 7.2 Run `test-all.sh` with SHA-1 and with SHA-256; verify that both pass
