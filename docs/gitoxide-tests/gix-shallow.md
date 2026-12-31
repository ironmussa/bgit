# Tests of gix-shallow

The tests of the crate `gix-shallow` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/shallow.rs | read::counts_the_newline_toward_the_record_length | translated | `suite/graph` shallow: `long line that just fits`, `line end that no longer fits` |
| tests/shallow.rs | read::splits_long_lines_at_git_record_boundaries | translated | `suite/graph` shallow: `an id behind a long line`, `the same with its line end`; with `--sha256` too |
