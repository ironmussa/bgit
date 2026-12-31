# Tests of gix-ignore

The tests of the crate `gix-ignore` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

Where git and gitoxide differ, git is right:
- Precious files (`$name`) are not in git: the dollar is a letter of the name.
- A line of blanks alone, or an empty one with a CR, is a pattern without letters for git; `check-ignore dir/` shows it. gitoxide leaves it out.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/ignore/parse.rs | backslashes_before_hashes_are_no_comments | translated | `suite/attr` ignore files: file N, the same lines |
| tests/ignore/parse.rs | byte_order_marks_are_no_patterns | translated | `suite/attr` ignore files: file N, the same lines |
| tests/ignore/parse.rs | comments_are_ignored_as_well_as_empty_ones | translated | `suite/attr` ignore files: file N, the same lines |
| tests/ignore/parse.rs | line_endings_can_be_windows_or_unix | translated | `suite/attr` ignore files: file N, the same lines |
| tests/ignore/parse.rs | line_numbers_are_counted_correctly | translated | `suite/attr` ignore files: file N, the same lines |
| tests/ignore/parse.rs | precious | translated | `suite/attr` ignore files: file 1; git has no precious files, for it `$` is a letter |
| tests/ignore/parse.rs | trailing_carriage_return_without_newline_is_a_line_ending | translated | `suite/attr` ignore files: file N, the same lines |
| tests/ignore/parse.rs | trailing_spaces_can_be_escaped_to_be_literal | translated | `suite/attr` ignore files: file N, the same lines |
| tests/ignore/search.rs | baseline_from_git_dir | translated | `suite/attr` ignore files: ruled |
| tests/ignore/search.rs | from_overrides | translated | `suite/attr` ignore files: given (`ls-files -x`) |
| tests/ignore/search.rs | from_overrides_preserves_literal_trailing_carriage_return | translated | `suite/attr` ignore files: given (`ls-files -x`) |
| tests/ignore/search.rs | from_overrides_with_excludes | translated | `suite/attr` ignore files: given (`ls-files -x`) |
| tests/ignore/search.rs | from_overrides_with_precious | not applicable | git has no precious files |
