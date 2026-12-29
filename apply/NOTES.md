# bgit.apply
Patches as text, and applying them. The judge is git 2.43.
- `read(text, Reading) -> patches`, `Patch.reverse`, `Patch.title`; `fit(text, patch text, patch, Fit, name, all, notes) -> Fitted`, `fit_binary`; `space_errors`, `mend` (white space).
- `Desk.new(...)`, `look_at_blanks`, `run(patches, text, files, converter, act) -> Outcome`, `sum_up`, `ancestor`: files and index of a worktree. All patches are worked out before
  anything is written. The caller reads and saves the index (`Desk.ix`) and prints `Desk.said`.
- `--3way` merges by the attributes `merge` and `conflict-marker-size` with the rules of bgit.merge; conflicts become stages 1 to 3.
The command is cli/apply.blood; `apply_texts` there is also what `am` uses, with an index in memory if wanted.

## Origin
`patch`, `fit`, `spaces` and what `desk` asks before it takes a patch (`Facts`, `Shape`, `objection`) are written from a description of the behaviour and from what `git apply` prints.

## Known differences from git
- Not supported: -N, `--inaccurate-eof` (the library has it as `Fit.odd_end`, but some cases differ from git), submodule patches.
- If writing fails half way (a folder with files stands where a file should go), what was written before stays, as in git.
- A last line without a line feed must match a last line. git 2.43 also matches it with the beginning of a longer line and then joins lines; its suite counts those cases.
- `--recount`: with a line that belongs to no hunk the numbers of the header count, as in git, but its warning about that line is not printed, and packed data that is damaged gets one message, not that of zlib too.
- White space errors of a file are told only when all of it was read; git tells them before it finds a bad header further down.
