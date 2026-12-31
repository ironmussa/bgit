# bgit.history

`git log`, `git show` and `git shortlog` as a library; `cli/log.blood` and `cli/shortlog.blood` only read options and settings.

- `History.start(s, f, tips, lefts, Options)`, then `next` until `None`. Without exclusions and `--topo-order` it reads no more of history than it gives out.
  `Options` has order, dates, numbers, parents, people and words (`Match`), and paths with git's simplification: a commit that leaves the paths as a parent has them is passed over, and of a merge only such a parent is followed. `full` and `sparse` change that; `join` gives shown commits shown parents (`--parents`, `--graph`).
- `Choice` (choice.blood) is what needs all commits first: `--boundary`, `--left-only`, `--cherry-pick` and `--cherry-mark`, `--ancestry-path`, `--children`, `--source`; simplify.blood has `--simplify-merges` and `--simplify-by-decoration`.
- `Graph`: the picture beside the commits, one line at a time. Where the lines of several merges of three or more parents cross, a few rows may differ from git's.
  A commit whose line ends stands to the right if the next one would come right below without having to do with it (`indent`, `--no-graph-indent`, `log.graphIndent`). The rule comes from comparing thousands of small histories: only the line furthest to the right; not the last commit; if the next commit ends its line too and is not the last, that one moves instead, and each one after it one lane more, up to three and then from one again; never a commit that a merge has behind its first parent. `History.behind` looks up to two commits ahead for it.
- `Changes`: which differences belong to a commit (`-M`, `--follow`, `--full-diff`) and in which forms. `Picks` (picks.blood) chooses among them for all commands that compare: `-R`, `-S`, `-G`, `--find-object`, `-O`, `--skip-to`, `--rotate-to`, `--relative`, `--diff-filter`. `Joint` is a merge against all parents (`-c`, `--cc`).
- `Printer.tool` (from `bgit.sign`) answers the placeholders about signatures, and with `signed` shows them above each commit. Without it no signature is looked at.
- `Printer.commit` puts head, message, notes, differences and graph together.
- `Shortlog` gathers titles by name.

Kept from git, though odd:
- `log` forgets the parents of a commit once it is shown. With dates that go back, a child that comes later is then not joined to what is behind it (`Options.forget`).
- With `--reverse` nothing is forgotten; a shown commit keeps the parents that it was shown with, so a line may go on through a merge whose lines had met in one commit.
- Limits by date and an order: with `--topo-order` or `--date-order`, commits that `--until`, `--since` or `--since-as-filter` leave out take no part in the order, so they hold back no parent.
- An old commit (`--since`) in a walk whose set has to be known first excludes all that it reaches, by the parents that were left when it was simplified. Else the walk only ends there, and lines go on through it.
- A merge is judged when the walk meets it, by what is known then to be excluded. If later some of its parents turn out to be excluded and others not, it is judged again.
- `diff A B C -- PATH` compares only `B` below the paths and all others whole, so that a rename from elsewhere counts for those (`first_limits`). Merges in `log`, `show` and `diff-tree` do not.
- With `--first-parent`, paths and `--parents` or `--graph`: only the first parent is compared, but the others count as being of interest; a merge whose first parent alone is excluded changes nothing.
  Lines go through merges along the first parent, also where the merge is shown. A parent that the walk has not met stays as it is, and if the walk comes to it after all it is shown, whatever it changes, and ends there.
- `--diff-filter` alone, with letters of either size, leaves out the commits where nothing passes it.
- `-c` without rename detection shows a change of type as `M`.
- `--text` changes nothing in a merge against all parents: what is binary there stays so. The attributes of the path in the result count for all sides.
- `--ancestry-path=COMMIT` finds what is behind the commit in one pass by date, so it stops at a parent that is newer than its child.
- Commits left out by a choice still hold back their parents in `--topo-order` and `--date-order`.
- `--left-only` without `A...B` shows nothing, as no commit is on the left; `--right-only` then shows all.
- The border is in reversed order of discovery, but children before parents.
- `--no-walk` (and `show`) with paths and an order shows all the named commits, whether they change the paths or not.
- `--show-pulls` keeps a merge whose way leads along another parent than the first. With the simplifications it is shown, but lines go past it.
- `--remove-empty` ends at a commit that has none of the paths, as if it were the first; with `--sparse` only merges look for that.
- `--exit-code` tells of the last commit whose differences were looked for, not of all. Merges shown against all parents at once do not count, nor does a message of `--remerge-diff` without a change.
- `whatchanged` walks as with `--full-history`, and does not take `--first-parent` for a way to show merges.
- `show -g` without a number shows no commits.
- `--children` names the children before lines are joined, `%p` the parents after.
- `--show-linear-break` writes its line as soon as the walk comes to a commit that does not follow from the one before, also if that commit is then not shown. Commits of the border do not count.
- The colours of `--grep`, `--author` and `--committer` (`Dye`): where a word fits at the beginning (`^`), it does not fit again in the rest of the line.

Refused: `-R` with `--follow`, `-S` and `-G` for files that a program turns into text, `-L` with A...B, `--find-object`, `-O`, `--skip-to`, `--rotate-to`, `-R`, `--boundary` and the simplifications of merges, `--exit-code` with `--follow` and where some differences do not count (`-w`, `-I`), `--remerge-diff` with `--reverse`, `-S`, `-G`, `--find-object`, `--diff-filter` and `--relative`, `-g` with paths or dates, attributes in pathspecs. Of the options in `Choice` some do not go together: see `fits_together` in cli/log.blood; there git's result follows from its way through the commits.
There is no pager.

`--remerge-diff` (`Merges.Again`): cli/remerge.blood merges the two parents once more, in memory, and `Printer.made` holds the tree and what the merge had to say; the differences go
from that tree to the merge. The messages stand in the head of the patch of the file that they are about (`Patcher.notes`). The settings `merge.renames` and `diff.renames` do not count
in it, `merge.conflictStyle` does. With `--reverse` git has forgotten the parents by then and merges without a common commit, so that is refused. `Odb.take_back` drops the objects made for a merge.
The test is `bin/suite history remade`.

Tests: `bin/suite history [--quick]`, on random histories with merges, renames and dates that go back. The group `rules` has a history of a few commits for each rule above, and many random ones of that size.

From looking at git for `Picks`: with `--quiet` the commands that compare do not look for renames (`log` and `show` do), `diff` looks at all pairs, and the plumbing only at the first one unless there is a `--diff-filter` (`diff-index` without `--cached`: the first that the tree has); `--summary` has whole names even with `--relative`;
`--relative=X` compares letters, so that `d` also takes `dd/z`; several copies of a file that is gone are `C` but for the last one shown; `log` does not mind if a commit lacks the path of `--skip-to`, `diff` and `diff-tree` do.

In a merge against all parents git ends a line at a NUL (in files that `diff` marks as text), and with `-U0` counts one line too few on every side in a hunk that takes
lines away at the end, so that 0 becomes 2^64 - 1. Here the line is whole and the counts are right.

`-L`: `History.trail` finds which lines of which files each commit changed, with a plain comparison; `Changes.lines` then hands the files to the usual forms, and `Patcher.parts` keeps the patch to the lines.
A change of name is no rename there (`M` in `--raw`), the heading of a hunk is that of one with as much context as the longest range has lines, and `-W` does nothing.
`--stat`, `--numstat`, `--shortstat`, `--dirstat` and `--check` fail, as in git.

## Encodings
`log`, `show`, `whatchanged`, `diff-tree`, `rev-list` and `shortlog` write messages in the set of `--encoding`, `i18n.logOutputEncoding` or `i18n.commitEncoding`: UTF-8 and the sets of
one byte that `pretty/charset.blood` can write. Others (UTF-16, windows-1255, windows-1258, sets it does not know) are refused, and so is any but UTF-8 in `format-patch` and `blame`.
The test is `bin/suite history encodings`.
An excluded tree or file (`TREE..HEAD`) takes away no commits, as in git. The empty tree is known in each repository (`Odb.know_blanks`), and `fsck` still counts it as missing.

## `log -L` (lines.blood)
Learned by experiments with git 2.98; `bin/suite history lines` compares random histories. What is not in the manual:
- A change that only borders on the lines does not count; one that reaches out of them gives the parent all lines that it took away.
- Each change is looked at once, with the first range that ends no earlier than where the change begins. The ranges behind it do not see that change any more, also if the first only touched its border: the commit may then be left out, and
  the lines are moved by the whole change. Where git dies of an assertion for such ranges (`range_set_append`), bgit goes on; the suite counts these as "git dies".
- Merges stand without differences. If one parent has the lines unchanged, the first such parent is the only one that is followed.
- The options about how a patch looks do nothing except the colours; names stand unquoted; copies are never looked for.
- "\ No newline at end of file" stands without the graph.
