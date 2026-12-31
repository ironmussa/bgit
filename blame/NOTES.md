# blame

`Digger` (git.blood, moves.blood, guess.blood, ranges.blood, local.blood) gives the lines that `git blame` finds and is what `bgit blame` and `bgit annotate` print (cli/blame.blood).

    let g = Digger.new(file, Dig { white: true })     // the options: first_parent, white, minimal, indent, since, hidden, ignored, children, moved, copied, depth
    let c = g.draft_of(mut s, text, mode, parents, now, index)?   // only for what is not committed; `local` reads and converts the file of the worktree
    g.start(mut s, f, c)?                             // false: that commit does not have the file. From here on g.text, g.starts, g.line(i), g.count()
    let r = g.page().range(b"/main/,+5", 0, headings)?       // one `-L`; `Drivers.headings` of bgit.diff gives the lines where functions begin
    g.run(mut s, f, c, [r])?                          // g.settled in the order of the search, g.told(x) the lines of one of these (`--incremental`), g.joined() in the order of the file
    g.edge(mut s, f, commit)?                         // INSIDE, ROOT or LIMIT: whether a commit is a boundary

`s` is a `bgit.rev.Store`. Names of files are numbers in `g.trees.names`; 0 is the file itself.

## Where the rules come from
Git's source was not opened. But who wrote this (a language model) knew from its training something of how git works inside, and some of the rules began as guesses from that memory: the order in which a commit
asks its parents (1 to 3), and what is not committed as something on top of HEAD and MERGE_HEAD (4). An earlier form also modelled how git keeps contents and lists of lines; that is taken out.
The rules below are what git shows in its output, and the search is written from them. For 1 to 4 section `rules` of `bin/suite blame-cli` has for each a history in which another rule would name other commits, and
checks first what git shows. For moved lines and ignored commits the writer also remembered some of git's way: for `-M` and `-C` a line diff of what is left against each source, and for ignored commits prints of the pairs of bytes
in a line, of which what was used is taken off. Neither is used: moves.blood and guess.blood work from an index, by the rules below, and those are from the manual, from outputs, or our own. The other rules were found by comparing outputs and are covered by the rest of the test.

1. A parent with an equal file takes all lines, even if an earlier parent has some of them too. Of several the first with the file at the same path; if there is none, the first that has it at another path.
2. Without an equal file the parents take in their order the lines that their versions have, whether at the same path or another.
3. A link where the file was, or a file where the link was, has no lines for it, and then no other file is looked for in that parent.
4. What is not committed shows only where the worktree, not the index, differs from HEAD and, in a merge that is not finished, from MERGE_HEAD. Moves of files are those that the index has. Its time is that of the run.
   A file that only the index has is blamed too.

Others:
- The diff has git's rules (`Rules.Git`) and leaves out what both versions have at their ends in pieces of 1024 bytes, as `diff -U0` does. `diff.algorithm`, `--diff-algorithm`, `--minimal`
  and `diff.indentHeuristic` count.
- An origin at another path is looked for as if this file were the only new one, so that several new files can come from one. Neither copies nor `diff.renames` nor `diff.renameLimit` count.
- Text conversions count, each version with the driver of its path.
- `--reverse` asks children instead of parents, from the oldest commit on; the children of a commit are in the reverse order of `rev-list`.
  Those are children that the search between the ends meets, also if they turn out later to be behind the start or, with `--since`, behind a commit that is too old: then they are boundaries. With `--first-parent`
  and `--since` git goes on behind older commits for a while and then gives up; that is refused as `unsupported:`.

## Lines that moved: `-M`, `-C` (moves.blood)
The method is our own. From git's manual come the aim, the thresholds (20 and 40 letters and digits) and the files that each `-C` looks in; which files those are exactly, that the threshold itself is enough, and rules 2, 4 and
5 were seen in what git prints for small histories (sections `moves` and `blocks` of `bin/suite blame-cli`). The case is always a commit whose lines no parent took by the diff.
1. Lines that follow each other in the blamed file and in the commit are one run. Of all blocks (equal lines that follow each other in the run and in the source) the one with the most letters and digits (`[A-Za-z0-9]`) goes to the
   parent, if it has as many as the threshold; then the same for what is left of the run before and after it.
2. Of equally heavy blocks the one with more lines wins, then the one in the later file by path, then the one that begins first in its file, then the one that begins first in the blamed file.
3. Only where a source and the runs have more than 10 million pairs of equal lines: there a block needs a line that at most 64 lines of the runs are equal to. This keeps files of equal lines from taking the square of their length.
4. The parents are asked in their order: all with `-M` first, then all with `-C`. `-M` looks in the whole version of the same file (or of the file that it was before a move), also in lines that are taken already.
5. `-C` looks in the files that the parent has and the commit has not or has otherwise (content or mode; links and binary files too); `-C -C` in all files of the parent if it does not have the path; `-C -C -C` always in all.
   For what is not committed the index says which files differ. The number of the last `-M` and `-C` that has one counts, 0 is none.
With `-w` lines are compared without white space. `--reverse` works the same way with children.

How it is fast: all blocks of a source are found in one pass over its lines, from an index of the lines that look for an origin (`match_hits`); choosing works on the list of blocks. For `-C` a file is read once in a run and only those of
its lines are kept that the blamed file has too. For `-C -C -C` there is a list of files for each such line, and folders that were seen need no second look, so a commit costs what changed since the last one and the files that share enough with it.

## Ignored commits: `--ignore-rev` (guess.blood)
The manual only says that the lines go to the commit that changed "that line or nearby lines". The way to find an older line is our own, by the words (letters, digits, `_` and bytes above 127, without regard to capitals) that two lines share:
1. A line takes the old line that shares the most (each word once, by its length) among those that its change replaced; of equals the one that is nearest to where the line would be had the new lines taken the place of the old evenly.
2. Without such a word it takes the replaced line that no line has taken and that shares the most different letters and digits, if that is half of those of the line that has fewer.
3. Else it takes the line anywhere in the old file that shares the most, if that is at least 10 letters and a third of the words of both.
4. Else it stays (`*`, STUCK). What was found is `?` (GUESSED). Then come `-M` and `-C`, which leave marks as they are.
An old line can be taken by any number of new ones, but for rule 2. Of lines that share a word with more than 2000, and by rule 2, only the 1000 before and behind the place in rule 1 count.

## How often `-M`, `-C` and `--ignore-rev` differ from git
Measured by `bin/suite blame-cli` against git 2.43; the second number counts only lines that the option gives another origin, in git or here.
| | all lines equal to git's | of the lines that the option changes |
|---|---|---|
| `-M`, path.c, builtin/blame.c, wt-status.c and revision.c of git (and once more with `--reverse`) | 99.6% of 20244 | 84.4% of 552 |
| `-C`, and the same for `-C -C`, the four files | 99.2% of 10768 | 89.3% of 852 |
| `-M -w`, the four files | 98.8% of 10768 | 82.2% of 746 |
| `--ignore-rev`, 24 commits of these files, each against its parent | 99.9% of 46695 | 71.5% of 144 |
| `-M` and `-C`, 65 random histories, one commit at a time | 99.8% of 28977 | 96.2% of 1347 |
| `--ignore-rev`, the same histories, whole | 96.5% of 14508 | 80.3% of 2603 |

Where they differ, `-M` and `-C` mostly find a heavier block than git, or one that git leaves with the commit: by the test `blocks` no line stays with a commit that is in a block above the threshold. For ignored commits the difference is a matter of
taste, as nobody can say which old line is meant.

## `-S`
Each line of the file gives a commit and its parents, as in `info/grafts`. This changes `HEAD~2` and ranges too, as in git. A line that is not of this form is told on stderr and left out. A parent that does not exist is an error, where git goes on without it.

Differences:
- The order in which `--incremental` tells the lines of one commit is our own: by their place in the commit, then by that in the file. The commits come in git's order.
- `--show-stats` has git's words, but the numbers are those of our own work: versions read, pairs compared, commits looked at.
- `--score-debug` is refused.
- An equal file that moved to a path with another text conversion can have other commits than in git, as each version is converted by its own path.
- With wrong dates git does not always know which commits are behind the end of a range `A..B`; here 64 commits more than needed are looked at, so that this is seldom wrong.

## Parts that make it fast
- Decoded objects stay in a two-way cache (512 trees and blobs up to 96 MiB, 1024 commits up to 32 MiB), results as well as bases: walking back in history, a tree or blob is the delta base of the next.
- Finding a path in a tree starts from a sample of an earlier tree: equal runs are skipped by vector comparison, and entry borders are followed from one common border to the next, so the result is as certain as a full scan.
  Results are kept per tree id and path part, so an unchanged directory is not read again.
- Lines are interned once for the whole run. A version is split and hashed only where its bytes differ from the version before. Occurrence counts for Myers are changed by the differing lines.
- Hunks have their suspect as a number in an array of its own (compared eight at a time). Changes that only shift a hunk are skipped by binary search.

## Tests
`bin/suite blame`: `--line-porcelain` of the worktree and of HEAD for hand-made and random histories, files of git.git with and without a commit-graph, and odd names (`SEEDS=`, `FILES=` change the amount).
`bin/suite blame-cli`: the options, the rules above, moved lines and ignored commits.
Its sections `pieces`, `spans`, `histories` and `contents` follow the tests of gitoxide; `docs/gitoxide-tests/gix-blame.md` says which case stands for which test.
Until December 2026 this package also had a search that printed what `gix blame` does; git is the judge now, so it is gone.
