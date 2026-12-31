# Tests of gix-blame

The tests of the crate `gix-blame` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/file/tests.rs | blame_ranges::adding_a_range_turns_whole_file_into_partial_file | translated | `suite/blame-cli` spans: `1,10` |
| src/file/tests.rs | blame_ranges::add_range_merges_adjacent | translated | `suite/blame-cli` spans: `1,5 6,10` |
| src/file/tests.rs | blame_ranges::add_range_merges_overlapping_both | translated | `suite/blame-cli` spans: `1,3 5,7 2,6` |
| src/file/tests.rs | blame_ranges::add_range_merges_overlapping | translated | `suite/blame-cli` spans: `1,5 3,7` |
| src/file/tests.rs | blame_ranges::add_range_non_sorted | translated | `suite/blame-cli` spans: `5,7 1,3` |
| src/file/tests.rs | blame_ranges::convert_full_file_to_zero_based | translated | `suite/blame-cli` spans: without `-L` |
| src/file/tests.rs | blame_ranges::convert_to_zero_based_exclusive | translated | `suite/blame-cli` spans: `1,5 10,15` |
| src/file/tests.rs | blame_ranges::create_from_multiple_ranges | translated | `suite/blame-cli` spans: `1,4 10,14` |
| src/file/tests.rs | blame_ranges::create_from_single_range | translated | `suite/blame-cli` spans: `20,40` |
| src/file/tests.rs | blame_ranges::create_with_empty_ranges | translated | `suite/blame-cli` spans: without `-L` |
| src/file/tests.rs | blame_ranges::create_with_invalid_range | translated | `suite/blame-cli` spans: `0,10`, whose words are compared too |
| src/file/tests.rs | blame_ranges::default_is_full_file | translated | `suite/blame-cli` spans: without `-L` |
| src/file/tests.rs | blame_ranges::non_sorted_ranges | translated | `suite/blame-cli` spans: `10,15 1,5` |
| src/file/tests.rs | blame_ranges::to_zero_based_exclusive_ignores_range_past_max_lines | translated | `suite/blame-cli` spans: `1,5 16,20` of file `seven`; git refuses it |
| src/file/tests.rs | blame_ranges::to_zero_based_exclusive_merged_ranges_dont_exceed_max_lines | translated | `suite/blame-cli` spans: `1,4 6,10` of file `seven` |
| src/file/tests.rs | blame_ranges::to_zero_based_exclusive_range_doesnt_exceed_max_lines | translated | `suite/blame-cli` spans: `1,5 6,10` of file `seven` |
| src/file/tests.rs | process_change::added_hunk_10 | translated | `suite/blame-cli` pieces: added-over-its-end |
| src/file/tests.rs | process_change::added_hunk_11 | translated | `suite/blame-cli` pieces: added-over-its-end-too |
| src/file/tests.rs | process_change::added_hunk_2 | translated | `suite/blame-cli` pieces: added-inside |
| src/file/tests.rs | process_change::added_hunk_3 | translated | `suite/blame-cli` pieces: added-inside-after-more |
| src/file/tests.rs | process_change::added_hunk_4 | translated | `suite/blame-cli` pieces: added-inside-moved |
| src/file/tests.rs | process_change::added_hunk_5 | translated | `suite/blame-cli` pieces: replaced-at-start |
| src/file/tests.rs | process_change::added_hunk_6 | translated | `suite/blame-cli` pieces: replaced-at-start-moved |
| src/file/tests.rs | process_change::added_hunk_7 | translated | `suite/blame-cli` pieces: replaced-inside-moved |
| src/file/tests.rs | process_change::added_hunk_8 | translated | `suite/blame-cli` pieces: replaced-from-its-line-on |
| src/file/tests.rs | process_change::added_hunk_9 | translated | `suite/blame-cli` pieces: replaced-up-to-its-line |
| src/file/tests.rs | process_change::added_hunk | translated | `suite/blame-cli` pieces: added-at-start |
| src/file/tests.rs | process_change::addition_only | translated | `suite/blame-cli` pieces: no-line-of-what-is-replaced |
| src/file/tests.rs | process_change::deleted_hunk_2 | translated | `suite/blame-cli` pieces: removed-at-the-first-line |
| src/file/tests.rs | process_change::deleted_hunk_3 | translated | `suite/blame-cli` pieces: removed-near-its-end |
| src/file/tests.rs | process_change::deleted_hunk | translated | `suite/blame-cli` pieces: removed-at-its-end |
| src/file/tests.rs | process_change::deletion_only | translated | `suite/blame-cli` pieces: no-line-near-what-is-removed |
| src/file/tests.rs | process_change::enclosing_addition | translated | `suite/blame-cli` pieces: inside-what-is-replaced |
| src/file/tests.rs | process_change::enclosing_deletion | translated | `suite/blame-cli` pieces: removed-inside |
| src/file/tests.rs | process_change::enclosing_unchanged_lines | translated | `suite/blame-cli` pieces: inside-what-stays |
| src/file/tests.rs | process_change::no_overlap_2 | translated | `suite/blame-cli` pieces: added-before |
| src/file/tests.rs | process_change::no_overlap_3 | translated | `suite/blame-cli` pieces: replaced-just-before |
| src/file/tests.rs | process_change::no_overlap_4 | translated | `suite/blame-cli` pieces: the-same-before |
| src/file/tests.rs | process_change::no_overlap_5 | translated | `suite/blame-cli` pieces: removed-behind |
| src/file/tests.rs | process_change::no_overlap_6 | translated | `suite/blame-cli` pieces: removed-before |
| src/file/tests.rs | process_change::no_overlap | translated | `suite/blame-cli` pieces: replaced-behind |
| src/file/tests.rs | process_change::nothing | translated | `suite/blame-cli` pieces: nothing |
| src/file/tests.rs | process_changes::added_hunk_10 | translated | `suite/blame-cli` pieces: three-runs |
| src/file/tests.rs | process_changes::added_hunk_2 | translated | `suite/blame-cli` pieces: new-then-old |
| src/file/tests.rs | process_changes::added_hunk_3 | translated | `suite/blame-cli` pieces: old-new-old |
| src/file/tests.rs | process_changes::added_hunk_4_0 | translated | `suite/blame-cli` pieces: new-new-old; in a file both changes are one |
| src/file/tests.rs | process_changes::added_hunk_4_1 | translated | `suite/blame-cli` pieces: one-new |
| src/file/tests.rs | process_changes::added_hunk_4_2 | translated | `suite/blame-cli` pieces: one-new-moved |
| src/file/tests.rs | process_changes::added_hunk_5 | translated | `suite/blame-cli` pieces: replaced-then-old |
| src/file/tests.rs | process_changes::added_hunk_6 | translated | `suite/blame-cli` pieces: behind-the-new |
| src/file/tests.rs | process_changes::added_hunk_7 | translated | `suite/blame-cli` pieces: fewer-than-before |
| src/file/tests.rs | process_changes::added_hunk_8 | translated | `suite/blame-cli` pieces: new-old-new |
| src/file/tests.rs | process_changes::added_hunk_9 | translated | `suite/blame-cli` pieces: two-runs |
| src/file/tests.rs | process_changes::added_hunk | translated | `suite/blame-cli` pieces: all-new |
| src/file/tests.rs | process_changes::deleted_hunk | translated | `suite/blame-cli` pieces: removed-and-new; in a file both changes are one |
| src/file/tests.rs | process_changes::nothing | translated | `suite/blame-cli` pieces: empty |
| src/file/tests.rs | process_changes::subsequent_hunks_overlapping_end_of_addition | translated | `suite/blame-cli` pieces: runs-that-overlap; git joins the runs first |
| src/file/tests.rs | process_change::unchanged_hunk_2 | translated | `suite/blame-cli` pieces: the-same-behind-its-end |
| src/file/tests.rs | process_change::unchanged_hunk_3 | translated | `suite/blame-cli` pieces: the-same-to-its-inside-moved |
| src/file/tests.rs | process_change::unchanged_hunk | translated | `suite/blame-cli` pieces: the-same-to-its-inside |
| src/file/tests.rs | process_change::unchanged_only | translated | `suite/blame-cli` pieces: no-line-of-what-stays |
| tests/blame.rs | added_line_before_changed_line (macro) | translated | `suite/blame-cli` histories: file `added-line-before-changed-line` |
| tests/blame.rs | added_lines_around (macro) | translated | `suite/blame-cli` histories: file `added-lines-around` |
| tests/blame.rs | added_lines (macro) | translated | `suite/blame-cli` histories: file `added-lines` |
| tests/blame.rs | after_move_to_sub_directory (macro) | translated | `suite/blame-cli` histories: file `sub/after-move` |
| tests/blame.rs | after_rename (macro) | translated | `suite/blame-cli` histories: file `after-rename` |
| tests/blame.rs | after_rewrite (macro) | translated | `suite/blame-cli` histories: file `after-rewrite` |
| tests/blame.rs | after_second_rename (macro) | translated | `suite/blame-cli` histories: file `after-second-rename` |
| tests/blame.rs | blame_ranges::line_range | translated | `suite/blame-cli` histories: `-L 1,2 simple` |
| tests/blame.rs | blame_ranges::multiple_ranges_using_add_range | translated | `suite/blame-cli` histories: `-L 1,2 -L 1,1 -L 4,4 simple` |
| tests/blame.rs | blame_ranges::multiple_ranges_using_from_ranges | translated | `suite/blame-cli` histories: `-L 1,2 -L 1,1 -L 4,4 simple` |
| tests/blame.rs | changed_line_between_unchanged_lines (macro) | translated | `suite/blame-cli` histories: file `changed-line-between-unchanged-lines` |
| tests/blame.rs | changed_lines (macro) | translated | `suite/blame-cli` histories: file `changed-lines` |
| tests/blame.rs | coalesce_adjacent_hunks (macro) | translated | `suite/blame-cli` histories: file `coalesce-adjacent-hunks` |
| tests/blame.rs | deleted_lines (macro) | translated | `suite/blame-cli` histories: file `deleted-lines` |
| tests/blame.rs | deleted_lines_multiple_hunks (macro) | translated | `suite/blame-cli` histories: file `deleted-lines-multiple-hunks` |
| tests/blame.rs | diff_algorithm_parity | translated | `suite/blame-cli` histories: file `empty-lines`, with each algorithm |
| tests/blame.rs | different_file_in_another_chain_of_ancestors (macro) | translated | `suite/blame-cli` histories: file `in-another-chain` |
| tests/blame.rs | diff_resources::binary_comparisons_are_rejected | translated | `suite/blame-cli` contents: old-binary, new-binary, both-binary; git blames them as text, and so does bgit |
| tests/blame.rs | diff_resources::empty_text_is_not_a_missing_resource | translated | `suite/blame-cli` contents: empty-before |
| tests/blame.rs | diff_resources::external_diff_configuration_still_uses_blames_algorithm | translated | `suite/blame-cli` contents: `diff.custom.command=false`, `diff.external=false`, `diff.custom.algorithm` |
| tests/blame.rs | diff_resources::missing_comparison_resources_are_rejected | translated | `suite/blame-cli` contents: without the old, the new, and both versions |
| tests/blame.rs | diff_resources::text_converted_comparisons_are_rejected | translated | `suite/blame-cli` contents: `diff.custom.textconv` with `sed 1d` and `cat`; git converts, and so does bgit |
| tests/blame.rs | file_changed_in_two_branches (macro) | translated | `suite/blame-cli` histories: file `changed-in-two` |
| tests/blame.rs | file_in_one_chain_of_ancestors (macro) | translated | `suite/blame-cli` histories: file `in-one-chain` |
| tests/blame.rs | file_only_changed_in_branch (macro) | translated | `suite/blame-cli` histories: file `changed-in-branch` |
| tests/blame.rs | file_that_was_added_in_two_branches | translated | `suite/blame-cli` histories: `roots` |
| tests/blame.rs | file_topo_order_different_than_date_order (macro) | translated | `suite/blame-cli` histories: file `dates` |
| tests/blame.rs | histogram_trims_common_tail (macro) | translated | `suite/blame-cli` histories: file `common-tail` |
| tests/blame.rs | multiline_hunks (macro) | translated | `suite/blame-cli` histories: file `multiline-hunks` |
| tests/blame.rs | rename_tracking::historical_paths_are_used_for_diff_resources_and_hunk_boundaries | translated | `suite/blame-cli` histories: `paths`, with the `previous` lines of the porcelain form |
| tests/blame.rs | rename_tracking::rename_and_change_in_merge_commit | translated | `suite/blame-cli` histories: `moves`, file `changed` |
| tests/blame.rs | rename_tracking::source_file_name_is_tracked_per_hunk | translated | `suite/blame-cli` histories: `moves`, file `after` |
| tests/blame.rs | resolved_conflict (macro) | translated | `suite/blame-cli` histories: file `resolved-conflict` |
| tests/blame.rs | same_line_changed_twice (macro) | translated | `suite/blame-cli` histories: file `same-line-changed-twice` |
| tests/blame.rs | simple_case (macro) | translated | `suite/blame-cli` histories: file `simple` |
| tests/blame.rs | since | translated | `suite/blame-cli` histories: `--since=2025-01-31 simple` |
| tests/blame.rs | sub_directory (macro) | translated | `suite/blame-cli` histories: file `sub/file` |
| tests/blame.rs | switched_lines (macro) | translated | `suite/blame-cli` histories: file `switched-lines` |
| tests/blame.rs | symlinks::file_becomes_symlink | translated | `suite/blame-cli` histories: `links`, file `file-then-link` |
| tests/blame.rs | symlinks::lines_added_to_file_targeted_by_symlink | translated | `suite/blame-cli` histories: `links`, file `link` |
| tests/blame.rs | symlinks::symlink_becomes_file | translated | `suite/blame-cli` histories: `links`, file `link-then-file` |
| tests/blame.rs | symlinks::symlink_changing_target | translated | `suite/blame-cli` histories: `links`, file `changing` |
| tests/blame.rs | symlinks::symlink_renamed | translated | `suite/blame-cli` histories: `links`, file `after-rename` |
| tests/blame.rs | untracked_changes::untracked_file | translated | `suite/blame-cli` histories: file `untracked-file`, which only the index has |
| tests/blame.rs | untracked_changes::untracked_lines | translated | `suite/blame-cli` histories: file `untracked-lines` |
| tests/blame.rs | untracked_changes::untracked_lines_with_ranges | translated | `suite/blame-cli` histories: `-L 3,7 untracked-lines` |
