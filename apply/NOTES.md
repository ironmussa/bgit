# bgit.apply
Patches as text, and applying them. The judge is git 2.43.
- `read(text, Reading) -> patches`, `Patch.reverse`, `Patch.title`; `fit(text, patch text, patch, Fit, name, all, notes) -> Fitted`, `fit_binary`; `space_errors`, `mend` (white space).
- `Desk.new(...)`, `look_at_blanks`, `run(patches, text, files, converter, act) -> Outcome`, `sum_up`, `ancestor`: files and index of a worktree. All patches are worked out before
  anything is written. The caller reads and saves the index (`Desk.ix`) and prints `Desk.said`.
- `--3way` merges by the attributes `merge` and `conflict-marker-size` with the rules of bgit.merge; conflicts become stages 1 to 3.
The command is cli/apply.blood; `apply_texts` there is also what `am` uses, with an index in memory if wanted.

## Origin
`patch`, `fit`, `spaces` and what `desk` asks before it takes a patch (`Facts`, `Shape`, `objection`) are written from a description of the behaviour and from what `git apply` prints.

## Rules found by running git
- `--whitespace=fix`: a hunk that only fits once both sides are mended leaves its context mended too; one that fits as it is, or with `--ignore-whitespace`, leaves it alone. With both options lines are compared loosely only.
- A hunk may go beyond the end of the file by blank lines, kept or removed, if what does stand in the file is not all blank.
- New blank lines count as such at the end of the file only if no removed line and no line without a line feed follows them in the hunk.
- When no patch so far has an error in white space, added lines stay as they are; else a last line without a line feed also loses its carriage return.
- Each line of context that is given up in front moves the place one line up. When that leads before the first line, the search begins at the end of the file.
- A hunk whose old side begins at line 0 only fits at the beginning, also with `--unidiff-zero`.
- Links: what a patch reads is judged by the links before all patches, what it writes by those that all patches together make or take away, in whatever order they stand.

## Known differences from git
- Not supported: -N, `--inaccurate-eof` (the library has it as `Fit.odd_end`, but some cases differ from git), patches that change or remove a submodule; new ones are.
- If writing fails half way (a folder with files stands where a file should go), what was written before stays, as in git. Files are written in the order of their names, git's in that of the patch, so another part may be there.
- A last line without a line feed must match the last line of the file, of which white space at the end may be left over. git 2.43 also takes a line further up and then joins lines; its suite counts those cases.
- `--whitespace=fix` with a new blank line before a last blank line of context that the file lacks: git 2.43 aborts, bgit applies the patch.
- The number of a line that a message names is that in its own patch file. git goes on counting over several files, and leaves out a `\ No newline` after the last line of a hunk.
- Of an invalid mode only its line is told; git repeats the whole rest of the patch.
- `--recount`: with a line that belongs to no hunk the numbers of the header count, as in git, but its warning about that line is not printed, and packed data that is damaged gets one message, not that of zlib too.
- White space errors of a file are told only when all of it was read; git tells them before it finds a bad header further down.
