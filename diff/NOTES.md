# bgit.diff

- `lines.blood`: the shared line diff. `Lines` interns lines, `Version` is one text, `tokenise` and `tokenise_like` (only hashes lines where a text differs
  from a similar one), `Differ.new(algorithm)`, `Differ.diff(lines, old, new)`, result in `Differ.changes` as `Change { at, len, del }`.
- `unique.blood`: patience and histogram. `tree.blood`: tree against tree, raw and name-status output, quoted paths. `rename.blood`: renames and copies.
- `patch.blood`: `Patcher`: `hunks` for two texts, `pair` for a pair of `trees`. `Patcher.with(options, Drivers.of_repo(...))` follows the attributes, `Patcher.new(options)` does not.
- `driver.blood`: `Drivers`: the attribute `diff`, `diff.<name>.*`, and the drivers that `languages.blood` makes of a language when it is first asked for: rules for headings and an expression for words, put together from lists of signs and
  keywords; written from descriptions and from what git prints, checked by `bin/suite lang`. `convert.blood`: `Patcher.convert_for` runs text conversions before `pair`; the commands come
  from the configuration only. `pen.blood`: white space that does not count, colours with errors in white space, differences of words. `stat.blood`: `--numstat`, `--stat`, `--shortstat`; names count by their columns.
- `core.quotePath=false` is `high: false` in `PatchOptions`, `RawOptions` and `StatOptions`, and `numstat_as` and `quote_as(out, prefix, path, high)`; `quote` and `numstat` are those with true.
- `PatchOptions.bytes` (`--binary`, bytes.blood): literals and deltas with whole ids. The packed bytes are not those of zlib, so they differ from git's; `git apply` takes them, both ways.

- For `bgit.blame`: `Differ.diff_as`, `suffix_toks`, `loose` (one line without its white space), `converted` (one content through a text conversion), `Drivers.number_of` and `Drivers.headings` (the lines of a text that name functions).

## Origin
- `rename.blood` follows gitoxide's gix-diff/src/rewrites/tracker.rs and similarity.rs (MIT/Apache-2.0), the hash of pieces included, so that percentages are git's.
- `patch`, `pen`, `stat`, `languages` and `unique` are written from descriptions of the behaviour, the published methods, and tests with the program. But `rarest` in `unique.blood` follows the method of
  the histogram diff of JGit and git, which are under the Eclipse Distribution License 1.0 (BSD): THIRD-PARTY.md, section 5. The numbers of Rust are those of its reference.
- `lines.blood` follows gix-imara-diff (`myers.rs`, `myers/preprocess.rs`, `myers/middle_snake.rs`, `postprocess.rs`, `slider_heuristic.rs`) and is, alone in this package, under Apache-2.0.
  What it does otherwise was written from the list below and from what git prints.

## Where git and gix-imara-diff differ in Myers: here it is as git does
1. A long snake found by the backward search gets its score from the distance to diagonal 0 in gix, to the diagonal of the end in git; and gix adds the distance
   where git subtracts it, in both directions. So for git a snake counts twice the way in the text where the search has come less far. The cells next to the border that may hold it differ by one
   in the backward search. All that needs texts of more than 65536 lines that both files have (section `snakes` of `bin/suite diff`).
2. `minimal`: git still drops lines that are very frequent in the other file; gix does not.
3. Sliding: a line that is indented less than the one before, with only blank lines after it, is the end of a block for git (penalty 23) and the start of one for gix (24).
4. Sliding: a form feed counts as a blank for gix, not for git.
5. Sliding: with exactly twenty blank lines up to an end of the file git takes the border for a line without indentation, gix only if one more line follows.
How often this shows, in files whose patch differs: git.git v1.5.0..v2.0.0..v2.43.0..HEAD, against git 2.43, Myers 0 of 11431, minimal 569 of 11431; random files of the test, Myers 11 and minimal 17 of 3228.
Patience and histogram follow git too (gix's histogram is another algorithm). A run of the histogram may be found by a line that occurs 65 times in the old text, but its rarest line may occur 64 times at most.

## Not supported
`-B` with `log -L` and `log --follow`.
`--cc` is in `bgit.history`.

## Differences
- `--check` (check.blood): in `log --graph` the line about blank lines at the end of a file stands without the graph, as in git.
- Expressions work on bytes. In a UTF-8 locale git's `.` and `[^...]` stop at bytes that are no character; that only shows in files with other encodings.
- A text conversion always gets a temporary file with the name of the original in it, without the conversions of line ends; git may give it the file in the worktree.
- `diff.<name>.cachetextconv` is taken, but nothing is cached.
- Words in Rust: digits and letters that are no number of Rust (`0x1.80xFF`, `1f320o17`) can be cut elsewhere. `bin/suite lang` counts them apart; about 65 of 1600 lines of its random soup, none with valid numbers.
- Where git's histogram meets 64 different lines in one slot of its hash table it gives up with an error; here it goes on.
- `-W`: a change goes on with the hunk before if the heading of its function, or its context, begins no later than where that hunk ends. The comment above the heading is shown, but does not count for this, so two hunks
  can show the same lines, as in git (120000 random small files, all equal). With `--inter-hunk-context` or `--ignore-blank-lines` as well, about 1 of 4000 is split in another way than git's.
- `core.attributesFile`, `attr.tree` and bare repositories: see attr/NOTES.md.
- `diff --no-index` in a repository refuses `attr.tree` and `GIT_ATTR_SOURCE`. It reads files of attributes as if the current folder were the top. Below the top `info/attributes` does not count, unless GIT_DIR or a file `.git` names the repository: so does git 2.98.
- Where not every change counts (`-w`, `-b`, `-I`...; for `diff --exit-code` also `--ignore-blank-lines` and text conversions), `Patcher.solid` asks what a patch would show, so `-a` and text conversions count in `--raw` and `--name-only`, too.
- `diff A 'B^{/...[...]...}:path'`: git takes the last word for a pattern of paths if it is no revision, or tells the usage if it is a file; bgit fails.
- `--stat=W,N` with N below 3 gives `...` alone; git writes bytes from in front of the name.
- Differences of words: git stops at a NUL in a word and forgets the rest of that piece with the mark that closes it. A text with NUL is refused there.
- `core.whitespace` with both `tab-in-indent` and `indent-with-non-tab` is an error in git; here both count.
- Trees deeper than 2048 folders are an error, as in git with its default `core.maxTreeDepth`.

- Attributes say whether a file is binary when similarity is measured, too (`RenameOptions.judge`): a text is compared without the carriage returns before its line ends. The renames of a merge do not ask for attributes yet: there only a NUL makes a file binary.
- `core.bigFileThreshold` makes a file binary unless its driver says something else. Git forgets that size for a file whose content it has read before (in `git diff` with the worktree where both sides have as many bytes, or where it looked for renames), bgit never. Similarity does not follow it.
- When a text conversion fails, git has already written what came before; bgit writes nothing. The end is the same.

## Rewrites (`-B`, `-D`)
`rewrite.blood`, found by experiments; `bin/suite diff anew` repeats them.
- A pair is cut if both sides have the same name and are files or links, the larger one has 400 bytes, the old one is not empty, and gone and new bytes together are the share `N` (50%) of the larger side.
  Bytes are counted in the pieces of `sign`. A change between file and link is always a rewrite of 100%.
- The number shown is the share of the old side that is gone. With less than `M` (60%) the pair is an ordinary change again, unless its new half was found elsewhere; its old half then is an origin only for copies.
- Old and new half take part in the search for renames like files that are gone and new. As long as the new half comes from nowhere else the file is still there, so others are copies of it.
- The patch has all old lines and then all new ones, without words, and with `-R` git leaves the prefixes above it as they were. A last line without its end is never one that moved.

## Moved lines and anchors
`--color-moved` (moved.blood) works on all patches of one difference together: a caller calls `Patcher.hold` before the first pair and `settle` after the last, and may write nothing out in between.
The rules were found by experiments on random files, `bin/suite diff moved` repeats them. Refused: `--color-moved-ws=allow-indentation-change`, and moved lines together with an external program for differences.
`--anchored` is patience whose chain has to go through the lines that begin so, if they are once on each side.
