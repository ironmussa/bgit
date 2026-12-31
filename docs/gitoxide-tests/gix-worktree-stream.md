# Tests of gix-worktree-stream

The tests of the crate `gix-worktree-stream` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

`filters` is the section of `suite/archive` in `suite/archive_filters.blood`. git has no stream of a tree that a program could read; `git archive` is where the same things show.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/stream.rs | from_tree::additional_entries_have_optional_ids_independently_of_content | translated | `suite/archive` filters: every case with `--add-file` and `--add-virtual-file`. That such an entry has no id is a field of gitoxide's stream |
| tests/stream.rs | from_tree::can_drop_entry_without_reading_it | not applicable | a caller of a Rust stream that reads only half of it |
| tests/stream.rs | from_tree::can_receive_err_if_attribute_not_found | translated | `suite/archive` filters: no attributes, no attributes below |
| tests/stream.rs | from_tree::can_receive_err_if_root_is_not_found | translated | `suite/archive` filters: no root |
| tests/stream.rs | from_tree::filter_process_failure_during_shutdown_is_ignored | translated | `suite/archive` filters: process good, process die and the others |
| tests/stream.rs | from_tree::will_provide_all_information_and_respect_export_ignore | translated | `suite/archive` filters: a filter, a filter and line ends, line ends, process good |
| tests/stream.rs | impossible_path_allocation_preserves_its_source | not applicable | a path longer than the memory, as an error of Rust |
