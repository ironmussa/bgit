# blame

Two searches over the same parts: `Blame` (blame.blood, main.blood) gives what `gix blame FILE` prints at HEAD (gitoxide 5fde445) and is the program `bin/blame`;
`Digger` (git.blood, ranges.blood, local.blood) gives the lines that `git blame` finds and is what `bgit blame` and `bgit annotate` print (cli/blame.blood).

# As git: `Digger`

    let g = Digger.new(file, Dig { white: true })     // the options: first_parent, white, minimal, indent, since, hidden, ignored, children
    let c = g.draft_of(mut s, text, mode, parents, now, index)?   // only for what is not committed; `local` reads and converts the file of the worktree
    g.start(mut s, f, c)?                             // false: that commit does not have the file. From here on g.text, g.starts, g.line(i), g.count()
    let r = g.range(b"/main/,+5", 0, headings)?       // one `-L`; `Drivers.headings` of bgit.diff gives the lines where functions begin
    g.run(mut s, f, c, [r])?                          // g.settled in the order of the search, g.told(x) the lines of one of these (`--incremental`), g.joined() in the order of the file
    g.edge(mut s, f, commit)?                         // INSIDE, ROOT or LIMIT: whether a commit is a boundary

`s` is a `bgit.rev.Store`. Names of files are numbers in `g.trees.names`; 0 is the file itself.

## Where the rules come from
Git's source was not opened. But who wrote this (a language model) knew from its training something of how git works inside, and some of the rules began as guesses from that memory: the order in which a commit
asks its parents (1 to 3), and what is not committed as something on top of HEAD and MERGE_HEAD (4). An earlier form also modelled how git keeps contents and lists of lines; that is taken out.
The rules below are what git 2.43 shows in its output, and the search is written from them. For 1 to 4 section `rules` of cli/blame_test.py has for each a history in which another rule would name other commits, and
checks first what git shows. The other rules were found by comparing outputs and are covered by the rest of the test.

1. A parent with an equal file takes all lines, even if an earlier parent has some of them too. Of several the first with the file at the same path; if there is none, the first that has it at another path.
2. Without an equal file the parents take in their order the lines that their versions have, whether at the same path or another.
3. A link where the file was, or a file where the link was, has no lines for it, and then no other file is looked for in that parent.
4. What is not committed shows only where the worktree, not the index, differs from HEAD and, in a merge that is not finished, from MERGE_HEAD. Moves of files are those that the index has. Its time is that of the run.
   A file that only the index has is blamed too.

Others:
- The diff has git's rules (`Rules.Git`) and leaves out what both versions have at their ends in pieces of 1024 bytes, as `diff -U0` does. `diff.algorithm` and the options for it do not count, `--minimal`
  and `diff.indentHeuristic` do.
- An origin at another path is looked for as if this file were the only new one, so that several new files can come from one. Neither copies nor `diff.renames` nor `diff.renameLimit` count.
- Text conversions count, each version with the driver of its path.
- `--reverse` asks children instead of parents, from the oldest commit on; the children of a commit are in the reverse order of `rev-list`.

Not supported by `Digger`, with an error that starts with "unsupported:": `-M`, `-C` (the manual does not say how the lines that moved are chosen, and we don't read the source); ignored commits that lines
still come from (git guesses which older line is meant; ignoring any other commit works, so a list in `blame.ignoreRevsFile` is no harm for files that it does not concern).

Differences:
- The order in which `--incremental` tells the lines of one commit is our own: by their place in the commit, then by that in the file. The commits come in git's order.
- `--show-stats` has git's words, but the numbers are those of our own work: versions read, pairs compared, commits looked at.
- An equal file that moved to a path with another text conversion can have other commits than in git, as each version is converted by its own path.
- With wrong dates git does not always know which commits are behind the end of a range `A..B`; here 64 commits more than needed are looked at, so that this is seldom wrong.

# As gix: `Blame`

## Run
Paths are relative to the root of the worktree; the working directory is the worktree.

    cd /home/claude/bench/repos/wt
    /home/claude/src/gitoxide/target/release/gix blame revision.c
    git blame revision.c                          # other format, and other lines where the diff heuristics differ
    /home/claude/spike/blame/b3 .git revision.c   # Blood, x86-64-v3; b4 for v4
    /home/claude/spike/blame/r3 .git revision.c   # Rust control, v3; r4 for v4

`./test.sh` rebuilds everything and runs all comparisons (`SEEDS=`, `FILES=` change the amount). It needs about 10 minutes.

## Files
Each `blood/X.blood` has a twin `rust/src/X.rs` with the same design:
`odb` (packs, loose objects, cache), `commits` (commit facts, commit-graph), `trees` (path lookup, rename detection),
`diff` (line diff), `hunks` (unblamed ranges), `attrs` (configuration, gitattributes, line endings), `blame` (walk, output), `main`.
`delta` is from the micro spike. The Rust control uses gix-zlib and gix's delta code; Blood uses std's inflate.
The control has its own line diff, because the design below cannot be had through gix-imara-diff's interface;
`rust/src/difftest.rs` checks it against gix-imara-diff, and the Blood port against it.

## Design, compared with gix
- Decoded objects stay in a two-way cache (512 trees and blobs up to 96 MiB, 1024 commits up to 32 MiB). Results are
  put in the cache too, not only bases: walking back in history, a tree or blob is the delta base of the next.
  Nothing is copied out, and reused buffers are not zeroed.
- Finding a path in a tree starts from a sample of an earlier tree: equal runs are skipped by vector comparison, entry
  borders are followed from one common border to the next, so the result is as certain as a full scan.
  Results are kept per tree id and path part, so an unchanged directory is not read again.
- If the parent has the path with another blob, that is the modification. The tree diff only runs if the path is
  missing, for renames, and rename detection stops when the result for the blamed path is certain.
- Lines are interned once for the whole run. A version is split and hashed only where its bytes differ from the version
  before. Occurrence counts for Myers are changed by the differing lines, and flags are only scanned near the change.
- Hunks have their suspect as a number in an array of its own (compared eight at a time). Changes that only shift a hunk
  are skipped by binary search.
- Dates of parents are read only when the parent enters the queue. Order for equal dates is that of Rust's BinaryHeap.

## Tests (last run of `test.sh`: all equal; stdout byte for byte, and success or failure)
Each count is over b3, b4, r3 and r4 together.
- git repository: 120 files (28 chosen by hand, 92 with a fixed seed), 480 comparisons; 30 files again in a clone with a commit-graph, 120 comparisons.
- 29 hand-made repositories with 71 files: conflicting, evil and octopus merges, renames with edits and on both sides of a merge,
  ambiguous rename candidates, deleted and added again, equal and decreasing dates, single root commit, CRLF with attributes and
  configuration, dirty worktree, binary, bytes that are not UTF-8, symbolic links, shallow, detached, bare.
- 200 random histories (`tests/fuzzrepo.py`; loose, packed, commit-graph, split commit-graph), 3104 comparisons.
- Line diff: 108000 diffs of random edits, Rust against gix-imara-diff (Myers and minimal), then Blood against Rust.
- `tests/refuse.sh`: configurations and paths that must end in an error.

## Not supported: ends with an error (exit 1, nothing on stdout)
`diff.algorithm` histogram or patience (myers, default and minimal work), SHA-256, alternates, linked worktrees, replacement objects, reftable,
`core.worktree`, `core.bigFileThreshold`, `core.ignoreCase=true`, includes in the configuration, filter drivers, `working-tree-encoding`,
`ident` if the file has `$Id:`, `core.safecrlf=true` with CRLF in the file, quoted patterns in gitattributes, objects above 512 MiB.

## Differences that give no error
- Options of `gix blame` (`-L`, `--since`, `--statistics`) do not exist. FILE is not resolved against the working directory.
- Where a worktree has no `.gitattributes`, gix reads it from the index and this from HEAD. They differ only with staged attribute changes.
- Configuration and attributes that belong to the git installation (not `/etc`) are not read.
- Texts of errors differ from gix.
- gix reads the index to size its cache; this does not. A missing commit that never matters may go unnoticed, as its date is not read.

## Not done
- Inflating is the largest part of the time that is left in both programs. Commit messages are inflated although only
  the header is needed, because gix does so too and thereby checks the stream.
- Histogram diff. Two threads (for example, decoding first parents ahead).
