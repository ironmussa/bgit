# bgit.cli

The program `bin/bgit`. `opts` parses command lines, `place` finds the repository, its settings, paths and identities, `main` chooses the command;
`work` (worktree and index), `files` (ls-files, check-ignore, check-attr, clean), `objects` (objects and packs), `names` (refs, reflogs), `settings` (config), `stage` (add, rm), `mv`, `revparse`, `parseopt` (`rev-parse --parseopt`), `grep`, `difftree` (diff-tree, whatchanged), `index_tools` (checkout-index, merge-index, merge-one-file), `trailers`, `blame` (blame, annotate), `patch` (hunks for `-p`, `add -e`), `menu` (`add -i`), `small` (version, var, stripspace, column,
name-rev, patch-id, hook, show-index, get-tar-commit-id, for-each-repo, maintenance), `history` (rev-list, merge-base, describe, diff), `log`, `shortlog`, `cat` (ls-tree, cat-file), `people` (check-mailmap), `sign` (verify-commit, verify-tag), `net` (clone, fetch, ls-remote).
Output and exit codes are git's: 128 for errors, 129 for wrong usage, 1 where git says 1. Texts of errors on stderr are not git's.
What an option, a setting or a hook would change and this can't do ends with "unsupported:" and changes nothing. `-c` reaches every package through
`GIT_CONFIG_PARAMETERS` in a layer over the environment; there is no `chdir`, so `-C` is a prefix of all paths (`Cx.path`).
GIT_DIR and GIT_WORK_TREE (or `--git-dir`, `--work-tree`, `--bare`) stay in `Cx` and leave the environment, so that hooks, transports and submodules don't take them for theirs; `Cx.repo` and
`Place.open` are the only places that turn them, `core.worktree`, `core.bare` and GIT_CEILING_DIRECTORIES into a repository. Who makes a `Cx` for the same repository has to pass them on.

## Only part of the command
- `status`: needs `--porcelain` or `--short`; refuses when an added and a deleted file could be a rename (`--no-renames` works), and paths.
- `log`, `show`, `shortlog`: what is refused is in history/NOTES.md. `rev-list` (revlist.blood) has forms, graph, objects and `--stdin`. Refused there: `--graph` with `--count`, `--header` or `--no-commit-header` (git's output is garbled), `-g` with `--parents`, `--no-walk` with `--boundary`, `--cherry*` or `--ancestry-path`, `--objects` with dates, `--boundary`, `--ancestry-path`, an exclusion that has wildcards, or with paths and a revision to leave out (git then takes the trees of other commits for known). `--no-walk` holds until something behind it asks for a walk (`Cx.stays`); refused with paths and an order. The choice of objects (`--filter`, `--missing`) is `Sift` in rev/sift.blood. Refused there: two conditions that look at the place (`tree:`, `sparse:oid=`) in one filter, such a one with trees that were asked for by name, a filter or `--missing` with paths, `--filter-print-omitted` with mixed conditions or with `--missing` (in all of these git loses objects or hangs on the order of its own walk), `--objects-edge-aggressive`, `--bisect*` with a choice of sides, an order or a border, and `--use-bitmap-index` without `--count` or `--disk-usage` where there is a bitmap. Omitted and missing objects are sorted by id; git has them in the order of a table. The test is `bin/suite history sifted`.
- `cat-file`: no `--textconv`, `--follow-symlinks`, `%(objectsize:disk)`, `%(deltabase)`. `ls-tree`, `check-mailmap`: complete.
- `ls-files`: `--with-tree` is refused where a file of one is a folder of the other. `clean`: no `-i`. `check-ignore`, `check-attr`: complete.
  `clean` tells the files of a folder that stays in sorted order; git in the order of the file system.
- `hash-object`: filters run and line ends are converted as in `add`.
- `blame`, `annotate` (blame.blood): lines and output of git; see blame/NOTES.md. For `-M`, `-C` and `--ignore-rev` the choice among several origins is our own. Refused: `--score-debug`, `-M` and `-C` with something that is not a number, encodings other than UTF-8, and options of rev-list but for `--since` and `--first-parent`.
- `diff`, `diff-tree`, `diff-index`, `diff-files`: the options of `look.blood` (white space, words, colours, whole functions, prefixes, `diff.mnemonicPrefix`, `--binary`, text conversion) and several forms at once. `diff --no-index`, also outside of repositories (compare.blood); not for pipes inside folders. External diff programs and
  Not like git: the warning that the limit of `-l` or `diff.renameLimit` kept renames from being looked for is not given, and `--quiet` with `--find-copies-harder` ends with 1 if something differs (git ends with 0 when an unchanged file comes first).
  settings `diff.*` that would change the output and are not known are refused.
- `merge`, `rebase`, `cherry-pick`, `revert`, `fmt-merge-msg`, `stash`, `rerere`, `bisect`, `cherry`, `range-diff`: see merge/NOTES.md. `range-diff` has no colours.
- `add`: complete but for what is below. `-p`, `-i`, `-e` and `-p` of other commands: see "Choosing by hand". `mv`, `rm`: complete.
- `update-index` (update_index.blood): all options but `--test-untracked-cache`, `--fsmonitor` with a monitor set, and `--[no-]fsmonitor-valid`, which are refused; options are not taken by their first letters. `--untracked-cache` puts in an empty cache, which git fills; what
  `--index-info` can make in git and bgit then refuses to read is a path with an entry that is merged beside others in conflict. `git grep` of a file below a file complains twice for each, in any order; bgit once.
- `diff A B -- PATH...`, `diff A...B`, `--merge-base`: work for two revisions. `diff-tree`: no parents behind a commit on standard input. The sides of a conflict (`-0` to `-3`, `--base`, `--ours`, `--theirs`, `-c`, `--cc`, `diff --merge-base`) are in changes.blood; the test is `bin/suite diff sides`.
- `rev-parse`: complete. A table for `--parseopt` (parseopt.blood) that uses a letter twice, or a `_` in the name of an argument, is refused; git aborts there. `@{push}` nowhere; `@{upstream}` by the configuration file of the repository alone.
- `grep`: `-P` as far as `perl/NOTES.md` says; the locale is known by its name alone (`LC_ALL`, `LC_CTYPE`, `LANG`), whether it is installed or not. `--recurse-submodules` of a commit only without paths and from the top (there git loses files in submodules and gives others wrong names). Not `-O` with `-q`. Faults of basic and extended expressions have not git's words. Its display is in hits.blood. `--end-of-options` counts for every command that `Opts` reads; git 2.43 takes it for a path in `checkout`, refuses it in `reset`, and takes the revisions behind it for paths in `grep`. `checkout-index`: no absolute `--prefix`. `patch-id`: no binary files without an `index` line.
- `credential`: nothing is asked on the terminal; without a helper and an askpass program it fails. `credential-cache`: a process of bgit and one of git serve each other's programs; that of bgit has no `--debug`, and ends as soon as it holds nothing.
- `fast-export`: refused are `--anonymize`, `--boundary`, `--children`, `--cherry-mark`, `--no-walk`, `--merge`, `--reflog` and encodings that `log` does not know (git leaves such text as it is). The files of `--export-marks` are sorted by number; those of git have the order of its table. No warning for a name that is both branch and tag. The test is `bin/suite history fast-export`.
- `show-branch`: `--more=2` and above shows some more commits behind the first shared one, and in histories with many merges some of these can be others than in git (about 20 of 8300 random calls). A `--reflog` that starts at a date is refused. The test is `bin/suite history show-branch`.
- `request-pull`: made of `ls-remote`, `show`, `shortlog` and `diff`. If the other end cannot be reached the message is that of `ls-remote`, and not in the words of git. The test is `bin/suite remote ask`.
- Programs for differences (`GIT_EXTERNAL_DIFF`, `diff.external`, `diff.<driver>.command`) run in `diff` (external.blood); `log --ext-diff`, `diff-tree --ext-diff`, `diff --no-index` and the menu of `add -i` refuse them. As in git, what such a program finds does not count for `--exit-code` together with `-w`. The test is `bin/suite tools programs`.
- `fast-import`: refused are `--max-pack-size`, `--export-pack-edges`, `--rewrite-submodules-*`, `--cat-blob-fd` other than 1, a merge with a branch that has no commits (git writes a broken commit), and more than 255 notes or notes spread over folders. No statistics on standard error, as if `--quiet` were given, and no crash report; `--depth`, `--active-branches` and `--big-file-threshold` are read and change nothing. New objects are held compressed in memory until a checkpoint or the end, and the pack has no deltas: run `gc` after a large import, as with git. `R "" DIR` twice in a commit works here and breaks in git. The test is `bin/suite history fast-import`.
- `--output` and `--line-prefix` (decorate.blood) work on what `diff`, `diff-tree`, `diff-index`, `diff-files`, `log` and `show` have written. `--line-prefix` is refused with `-z`, and with `--check` and differences of words, where git leaves it out of some lines. A `diff.dirstat` with errors is refused (git warns and goes on). The test is `bin/suite small extras`.
- `maintenance run`: gc, pack-refs, commit-graph; nothing is scheduled. `version` tells our own version. `column`: ambiguous widths as in `log`.
- `for-each-ref` and the lists of `branch` and `tag` (listing.blood): complete; see listing/NOTES.md. `branch`: no `--recurse-submodules`.
- `config` (settings.blood, reading.blood): complete but for includes in a blob or in standard input, which are refused where git reads up to them; `--edit --global` leaves the name and the address in a new file empty.
- `describe` (describe.blood): no `--debug`. `pack-refs` needs `--all`. `reflog`: show and exists.
- `log -g` and `reflog show` (reflogs.blood) take several refs, `--all`, paths and dates. Not with `--boundary`, `--left-only`, `--right-only`, `--ancestry-path`, `--simplify-by-decoration`, `--no-walk`, `--source`; `--grep-reflog` not with `--all-match` or `--invert-grep`.
- `ref@{yesterday}` (`Cx.date_words`): before a command of the list `DATED` begins, dates in its words become dates that need no clock. `Cx.as_typed` gives back what the user wrote, for messages and reflogs. A new command that takes revisions has to go on the list; a new option with a text into `takes_text`, or its text would be changed.
- `index-pack`: `--stdin` only without a file and `-o`, and bytes behind the pack are an error (git copies them to its output if they come through a pipe); the bases that `--fix-thin` adds are compressed in another way, so the pack has another name than git's; no `--strict`, `--verify`, `-v`. `read-tree`: with three trees not in a sparse checkout, not `--reset` over conflicts, not where a name is a file in one and a folder in another; of several reasons to stop another one may be told than by git where a name goes on after that of a folder (`d.y` beside `d/`); no more than three trees, no `--reset` with two, no `--index-output`; trees over each other are refused where one has a file and the other a folder. With `-m`, a file with old stat data and the content of the index counts as unchanged (git refuses it until `update-index --refresh`).
- `replace` is not there on purpose: all that reads objects refuses a repository with `refs/replace`, so what it writes could not be used. It needs a swap of ids in `core/`. Before the command: no `--namespace`, no `--attr-source`; the `--*-pathspecs` work in all commands but `bisect`.

## Differences
- `remote remove` also takes `branch.<name>.merge` away if it has several values; git warns and leaves them. `remote rename` and `remove` write the configuration once, after the refs.
- `commit` with nothing to commit prints that one line, not the status. Its summary has no "rewrite" lines (git breaks files that changed almost completely).
- Pathspecs with all of git's magic work in `add`, `rm`, `ls-files`, `clean` and `check-ignore`; those with attributes are refused in history and in `checkout`, `restore`, `reset` and `diff`. `status` takes none yet.
- `core.quotePath=false` counts in `status`, `diff` and the commands of `files`, not in `log`, which refuses such paths, nor in `--summary`.
- No identity is guessed from the host name.
- Settings without a value (`[log] decorate`) are taken as "true", or refused with the words of git (`Config.word`, `Config.string`). Git looks at some settings in every command (`user.name`, `push.default`, `i18n.*`) and fails there; bgit only where it uses them.
  With a few of them (`log.diffMerges`, `diff.submodule`) git 2.43 ends with a segmentation fault; bgit refuses them.
- `log --format=email` and `mboxrd`, `format-patch --raw` and `diff-index -m` are refused.
- A signal that ends bgit leaves `index.lock` behind; git takes it away.
- `core.hooksPath` stops `commit` even if no hook is there. `commit.template` stops it only without a message, as git ignores it otherwise.
- Aliases go as in git, and so do programs `git-X` on the PATH, which come before aliases. Unknown commands get no suggestions, `help.autocorrect` is not followed, and a program that a signal ended gets no message, only its exit code.
- `help X` and `X --help` start `man` or what `man.viewer` names, without git's own folder in MANPATH; `help` and `help -a` have words of their own. `-g`, `-c`, `-i`, `-w` and the lists of interfaces are refused.
- Programs that are started (hooks, filters, editors, tools, aliases) find the options before the command in their environment: `bgit.config.command` starts them, never `std.sys.command`, as std hands them the environment of the process and not the layer over it.
- `GIT_INDEX_FILE` counts for the repository of the command, not for its submodules (`bgit.config.index_path`); an empty one is refused, and so are `clone` and `submodule` with it. The folder of a new index is made, where git fails.
- `GIT_OBJECT_DIRECTORY` and `GIT_ALTERNATE_OBJECT_DIRECTORIES` override the object store (as git does for hooks and quarantined pushes); `Repo.objects` and `Repo.alternates` carry the paths. `upload-pack` and `receive-pack` refuse them, since those commands name the repository.
- `GIT_COMMON_DIR` and the like are refused; `init`, `clone`, `submodule` and submodules that move along also with GIT_DIR. No check of the owner (`safe.directory`). No `gc --auto`.
- `core.untrackedCache`, `core.fsmonitor`, `core.splitIndex`: the index is written without them. An index in two parts (`config/split.blood`) is read by all commands and written whole; only `update-index --split-index` parts it, always with all entries in the shared file.
  git too writes it whole in most commands (`commit`, `checkout`, `reset`, `rm`, `read-tree`), but not in `add`. Shared files that nothing needs any more stay where they are. `tag -d` leaves no empty `packed-refs`.
- `add -N -v` tells all files that are tracked, git only some of them; `rm -n` of a submodule moves nothing, git moves its git dir even then. `mv -n` runs no hook. A wrong option of `submodule summary` ends with 129, in git with 1.
- `grep -W '^$'` with `-o` or `-B1`: rarely a line of context or a `--` differs. `interpret-trailers` with `trailer.*.command` and several files: git runs the command on the value of the file before.
- Trailers of a message whose first line is `Conflicts:`, with indented lines further on: git can end the text elsewhere. 7 of 8000 random messages.
- `GIT_EDITOR` of `var` is `vi` without any setting; git tells what it was built with.
- Partial clones (asker.blood): a command that may read contents starts `promised--helper` beside itself, which fetches promised objects over a socket in the temporary folder. Commands in `CONTENT` never need it; an object that is asked for one at a time costs one connection each, as in git.
- fetch, clone and push: see net/NOTES.md. `fetch` prints git's table. Refused: --refmap, --prefetch, --negotiation-tip, --negotiate-only, --server-option, -4, -6,
  --no-show-forced-updates, --write-commit-graph. `-j` and fetch.parallel only change the words of an error. There is no gc and no commit-graph after a fetch.
  With --dry-run git names a tag twice that only follows; bgit once. Without any remote, `fetch` does nothing, as in git.
- remote: complete but for remotes in `.git/remotes` and `.git/branches`, and patterns that start with `!`. A rename sets the new names first and then deletes the old ones, where git goes the other
  way. `remote show` refuses push refspecs that fit nothing.
- pull: fetch, then our own merge or rebase.
- Tests: `bin/suite options` (describe, config, read-tree, the options before the command and others of the commands of every day), `mv` (mv, add, rm, sparse, submodules), `where` (GIT_DIR and the like, rev-parse), `small` (the small commands, grep, diff-tree), `lists` (for-each-ref, lists of branch and tag, verify-tag --format), `remote` (remote, fetch, pull, push with hook and submodules), `blame-cli` (blame, annotate).


## Tools with a window
`tools.blood` holds the table of the tools that git 2.43 knows, with the words each one gets; measured with a stand-in for every program (`mergetool.<name>.path`), never read from git. `difftool` runs `diff` with
`difftool--helper` as the external program, as git does; `mergetool` goes through the paths with conflicts. Answers are read a line at a time through `/bin/sh`, so that the tool gets the rest of the input.
- Refused: `difftool --dir-diff`, `difftool --no-index`, `mergetool` of a submodule, `mergetool.<vim>.layout`. The environment of a tool lacks what only git's own scripts set (GIT_DIR, GIT_EXEC_PATH, GIT_PAGER).
- Where a merge does not end well, the files with the versions stay, as in git. The tests are `bin/suite tools`.

## Choosing by hand
`patch.blood` makes the patch, prints, reads answers and applies; what an answer does is decided in bgit.choose. `Way` says what is compared and where the parts go, `Held` whether the index is that of the repository or one in memory
(`commit` and `stash`, so that nothing has changed if they stop). `Answers` is the one reader of standard input. Written from git-add(1) and from what git 2.43 prints, writes for the editor and hands to `git apply` (seen with a program in the place of `git` in GIT_EXEC_PATH).
- Refused: `interactive.singleKey`, parts of a submodule for the worktree (for the index they work), `add -e` with a revision, `diff.external` and drivers with a command in the `diff` of the menu.
- `e` at a change of mode is refused with a message; git 2.43 breaks there if it has offered `e` before. Where an edit leaves only the line with `@@`, git ends with a BUG or asks again; bgit asks again.
- With answers after which git 2.43 asks the same thing for ever (split and decided parts, then the end of the input), bgit ends.
- The editor for a hunk does not get GIT_INDEX_FILE, as the index of `commit -p` and `stash -p` is in memory.
- `color.ui=never` also turns the colours of `checkout`, `reset`, `restore` and `stash` off; git ignores `color.ui` there. An edited hunk keeps its line with `@@` where a filter had changed it.
- `apply.whitespace=fix` with `stash -p`: the stash is made with the mended lines; then git also takes them out of the files, bgit says that it can't, and leaves the files.
- What git tells on standard error about an edit that does not apply is told in part. The test is `bin/suite patch`.

## For others
- bgit.rev: `describe --long` on a commit whose nearest tag is a tag of a tag: git shows the id of the inner tag, this that of the commit.
- bgit.refs: `committer` should take author or committer; `date_of` and the author in `place.blood` repeat it.
- init: no templates (so no sample hooks, description or info/exclude). Refused: --shared, --template with a folder, --separate-git-dir where `.git` is a link. An invalid name leaves nothing behind; git leaves half a repository. Test: `bin/suite init` (`suite/init.blood`).

## Repositories with SHA-256
- Work: objects, trees, index, refs, reflogs, history, diff, merge, stash, notes, signatures (`gpgsig-sha256`), archive, worktrees, packs with what stands beside them (`gc`, `repack`, `pack-objects`, `multi-pack-index`,
  `commit-graph`, `index-pack`, `verify-pack`, `show-index`, `fast-import`, `fsck`), `init --object-format=sha256`, and what goes from one repository to another: `clone`, `fetch`, `pull`, `push`, `ls-remote`, serving, bundles and submodules (`net/NOTES.md`, "Object formats").
- Refused with `unsupported:`: alternates with ids of another kind, `init` over a configuration that names a format, and `init` of a repository that is there with another `GIT_DEFAULT_HASH`
  (git writes that one down, which breaks the repository).
- `git stash push` of git 2.43 fails there ("Cannot save the current status"): the id that it stores has its first byte cleared. bgit saves what `git stash create` and `git stash store` save.
- `rev-parse --short=N` gives at most 40 digits, as in git.
