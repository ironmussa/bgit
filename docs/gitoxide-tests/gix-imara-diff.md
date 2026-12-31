# Tests of gix-imara-diff

The tests of the crate `gix-imara-diff` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/histogram.rs | tests::overlapping_seeds_cannot_use_their_count_in_the_block_alone | translated | `suite/diff` hunks: tail-twice, tail-twice-changed |
| src/histogram.rs | tests::shortened_suffix_restores_positions_for_formerly_frequent_tokens | translated | `suite/diff` hunks: tail-frequent, tail-frequent-cut |
| src/histogram.rs | tests::suffix_seeds_use_the_cutoff_in_input_order | translated | `suite/diff` hunks: tail-odd |
| src/myers/preprocess.rs | tests::candidate_line_counts_exactly_twice | translated | `suite/diff` hunks: six-around, seven-around, seven-around-too |
| src/myers/preprocess.rs | tests::common_line_pruning_ignores_distant_context | translated | `suite/diff` hunks: far-context |
| src/myers/preprocess.rs | tests::forward_scan_reaches_a_hundred_lines_past_the_candidate | translated | `suite/diff` hunks: window-74, window-75, window-76 |
| src/postprocess.rs | tests::compact_releases_the_map_after_a_large_group | not applicable | how much memory the crate keeps |
| src/slider_heuristic.rs | tests::ascii_indent_clamps_before_overflow | translated | `suite/diff` hunks: deep-spaces, deeper-spaces, deep-tabs; another width of a tab git does not have |
| src/slider_heuristic.rs | tests::trailing_blanks_are_counted_not_positioned | translated | `suite/diff` hunks: blanks-at-end-0 to blanks-at-end-3 |
| src/slider_heuristic.rs | tests::unicode_indent_treats_zero_tab_width_as_one | not applicable | a width of a tab that the caller sets; in git it is always 8 |
| src/tests.rs | myers_is_even | translated | `suite/diff` hunks: even |
| src/tests.rs | myers_is_odd | translated | `suite/diff` hunks: odd |
| src/tests.rs | the_frequency_limit_rounds_the_way_git_rounds | translated | `suite/diff` hunks: below-limit; numbers near 2^64 no file reaches |
| tests/integration/main.rs | a_frequent_line_between_short_unmatched_runs_is_kept | translated | `suite/diff` hunks: short-runs |
| tests/integration/main.rs | a_repeated_line_below_gits_frequency_limit_is_kept | translated | `suite/diff` hunks: below-limit |
| tests/integration/main.rs | an_expensive_minimal_split_keeps_searching_until_the_optimum_is_found | translated | `suite/diff` hunks: expensive-minimal, with `--minimal` |
| tests/integration/main.rs | an_expensive_split_gives_up_after_as_many_rounds_as_git | translated | `suite/diff` hunks: expensive |
| tests/integration/main.rs | fuzzed::timeout_regression | translated | `suite/diff` hunks: long; a text of the same kind, not the bytes of the crate's fixture |
| tests/integration/main.rs | hand_checked_unidiffs | translated | `suite/diff` hunks: engine |
| tests/integration/main.rs | histogram_anchors_on_lines_with_up_to_64_occurrences | translated | `suite/diff` hunks: 64-times |
| tests/integration/main.rs | histogram_diffs_a_shifted_change_group_again | translated | `suite/diff` hunks: slide-again |
| tests/integration/main.rs | histogram_does_not_strip_the_common_prefix_and_suffix | translated | `suite/diff` hunks: common-ends |
| tests/integration/main.rs | histogram_preserves_hunks_around_a_common_block_before_a_terminal_edit | translated | `suite/diff` hunks: tail-shifted, last-anchor, cut-block |
| tests/integration/main.rs | histogram_preserves_hunks_before_a_repetitive_tail | translated | `suite/diff` hunks: tail-repeated, tail-in-turns, tail-mixed, tail-pairs |
| tests/integration/main.rs | histogram_skips_occurrences_up_to_the_end_of_the_match_in_the_old_file | translated | `suite/diff` hunks: skip-after-match |
| tests/integration/main.rs | histogram_skips_seeds_with_more_than_65_occurrences | translated | `suite/diff` hunks: 65-times, 66-times |
| tests/integration/main.rs | identical_files | translated | `suite/diff` hunks: same-no-end |
| tests/integration/main.rs | latin_word_diff::pure_insertion_or_removal | translated | `suite/diff` hunks: insert, insert-back, with `--word-diff` |
| tests/integration/main.rs | line_frequency_is_counted_across_the_common_prefix_and_postfix | translated | `suite/diff` hunks: whole-file |
| tests/integration/main.rs | modification | translated | `suite/diff` hunks: words, with `--word-diff` |
| tests/integration/main.rs | near_trivial_myers_changes_still_need_preprocessing | translated | `suite/diff` hunks: near-end, near-kept, near-pruned |
| tests/integration/main.rs | postprocess | translated | `suite/diff` hunks: comments |
| tests/integration/main.rs | replace | translated | `suite/diff` hunks: replace |
| tests/integration/main.rs | simple_insert | translated | `suite/diff` hunks: insert |
| tests/integration/main.rs | trivial_myers_changes_match_git | translated | `suite/diff` hunks: trivial-empty to trivial-no-end, trivial-repeated, trivial-frequent |
| tests/integration/main.rs | unified_diff_context_lines_near_input_start_and_end | translated | `suite/diff` hunks: nine |
| tests/integration/main.rs | words_tokenizer | translated | `suite/diff` hunks: tokens, with `--word-diff-regex` |
| tests/package_provenance.rs | only_vcs_metadata_may_be_missing_from_package | not applicable | about the files of a Rust package |
| tests/package_provenance.rs | packaged_files_have_matching_provenance_and_modified_files_have_notices | not applicable | about the files of a Rust package |
| tests/package_provenance.rs | vcs_metadata_needs_an_entry_even_when_not_packaged | not applicable | about the files of a Rust package |
