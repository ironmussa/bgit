# Tests of gix-diff

The tests of the crate `gix-diff` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/blob/pipeline.rs | tests::renames_keep_binary_bytes_and_ignore_display_conversions | translated | `suite/diff` contents-measured |
| src/rewrites/similarity.rs | tests::crlf_is_normalized_only_when_hashing_text | translated | `suite/diff` origins-more: a carriage return; a carriage return, binary |
| src/rewrites/similarity.rs | tests::hash_collisions_count_as_copied_bytes | translated | `suite/diff` origins-more: equal pieces by chance; nothing and something |
| src/rewrites/similarity.rs | tests::large_counts_keep_integer_precision_and_do_not_overflow | not applicable | sizes near 2^64, which no file has |
| src/rewrites/similarity.rs | tests::long_lines_and_binary_data_are_split_at_64_bytes | translated | `suite/diff` origins-more: the first 64 bytes; the first 64 bytes, binary; high bytes |
| src/rewrites/similarity.rs | tests::repeated_spans_only_count_the_bytes_present_in_both_files | translated | `suite/diff` origins-more: lines that repeat |
| src/rewrites/similarity.rs | tests::span_order_does_not_affect_similarity | translated | `suite/diff` origins-more: another order, no line end |
| src/rewrites/similarity.rs | tests::span_subsets_match_a_direct_intersection | translated | `suite/diff` origins-more: pieces 1 1 to 15 15 |
| src/rewrites/tracker.rs | limit_is_exceeded::maximum_counts_and_unbalanced_candidates | translated | `suite/diff` origins-more: many (20,000 new files and more, with and without a file they could come from); numbers near 2^64 no repository reaches |
| src/rewrites/tracker.rs | limit_is_exceeded::overflowing_products_are_compared_without_saturation | translated | `suite/diff` origins-more: numbers (`-l70000`, `-l2147483647`); that many files no repository has |
| src/tree/function.rs | tests::compare_select_samples | translated | `suite/diff` origins: a file for a folder of like name |
| src/tree/visit.rs | tests::size_of_change | not applicable | the size of a type in memory |
| tests/diff/blob/mod.rs | git_hunk_sections_are_omitted_from_unified_diff_baselines | not applicable | about a helper of the crate's tests that shortens the output of git |
| tests/diff/blob/pipeline.rs | convert_to_diffable::above_large_file_threshold | translated | `suite/diff` contents: with `core.bigFileThreshold` |
| tests/diff/blob/pipeline.rs | convert_to_diffable::binary_below_large_file_threshold | translated | `suite/diff` contents: with `core.bigFileThreshold` |
| tests/diff/blob/pipeline.rs | convert_to_diffable::binary_by_buffer_inspection | translated | `suite/diff` contents; contents-converted |
| tests/diff/blob/pipeline.rs | convert_to_diffable::failing_textconv_is_unclassified | translated | `suite/diff` contents-converted: false; exit 3; no-such-program |
| tests/diff/blob/pipeline.rs | convert_to_diffable::invalid_resource_modes | not applicable | what a caller in Rust may hand over; git compares folders and submodules by themselves: `suite/diff` origins: submodules |
| tests/diff/blob/pipeline.rs | convert_to_diffable::non_existing | translated | `suite/diff` contents: from and to `gone`; origins-more: a content that is missing |
| tests/diff/blob/pipeline.rs | convert_to_diffable::simple | translated | `suite/diff` contents |
| tests/diff/blob/pipeline.rs | convert_to_diffable::with_driver | translated | `suite/diff` contents: the kinds of drivers |
| tests/diff/blob/pipeline.rs | convert_to_diffable::worktree_filter | translated | `suite/diff` contents-ends |
| tests/diff/blob/pipeline.rs | convert_to_diffable::worktree_filter_skips_null_id_lookups | translated | `suite/diff` contents-ends: files of the worktree, which have no id yet |
| tests/diff/blob/platform.rs | byte_lines_without_terminator | translated | `suite/diff` hunks: no-end and the others with line ends |
| tests/diff/blob/platform.rs | cached_resources_preserve_the_supplied_mode | not applicable | a cache that callers in Rust fill; that a changed mode shows: `suite/diff` origins: modes |
| tests/diff/blob/platform.rs | diff_binary | translated | `suite/diff` contents |
| tests/diff/blob/platform.rs | diff_performed_despite_external_command | translated | `suite/diff` contents-commands: with `--no-ext-diff` |
| tests/diff/blob/platform.rs | diff_skipped_due_to_external_command_and_enabled_option | translated | `suite/diff` contents-commands |
| tests/diff/blob/platform.rs | invalid_resource_types | not applicable | what a caller in Rust may hand over; git compares folders and submodules by themselves: `suite/diff` origins: submodules |
| tests/diff/blob/platform.rs | line_endings_are_counted_and_diffed_like_git_does | translated | `suite/diff` hunks: unchanged, modified, crlf-to-lf and the others with line ends, also with `--numstat` |
| tests/diff/blob/platform.rs | missing_resources_keep_their_own_attributes | translated | `suite/diff` contents: from and to `gone` |
| tests/diff/blob/platform.rs | one_unset_resource_is_not_a_missing_resource | not applicable | a caller in Rust that forgets a side |
| tests/diff/blob/platform.rs | resource_setup_errors_retain_paths_causes_and_clear_the_failed_side | not applicable | what an error of the crate holds and what a cache keeps after it; that a missing content is refused: `suite/diff` origins-more |
| tests/diff/blob/platform.rs | resources_of_worktree_and_odb_and_check_link | translated | `suite/diff` contents: with the files of the worktree; contents-converted: link.bin |
| tests/diff/blob/platform.rs | source_and_destination_do_not_exist | not applicable | a caller in Rust that sets no side |
| tests/diff/blob/platform.rs | validated_text_changes_cover_resource_states | translated | `suite/diff` contents: each state to each other |
| tests/diff/blob/platform.rs | worktree_resources_at_the_same_path_have_distinct_roots | not applicable | compares two worktrees at once; `git diff` has one. Two folders: `suite/diff` paths |
| tests/diff/blob/slider.rs | baseline | translated | `suite/diff` hunks: smoke; the fixture of the crate has no other input |
| tests/diff/blob/slider.rs | baseline::classification_distinguishes_slider_from_content_mismatches | not applicable | about the report that the crate's tests make of differences |
| tests/diff/blob/slider.rs | baseline::slider_detail_uses_changed_line_positions | not applicable | about the report that the crate's tests make of differences |
| tests/diff/blob/slider.rs | heuristics::basic_usage | translated | `suite/diff` hunks: basic |
| tests/diff/blob/slider.rs | heuristics::custom_context_size | translated | `suite/diff` hunks: one-line, with `-U1` |
| tests/diff/blob/slider.rs | heuristics::empty_diff_with_slider_heuristics | translated | `suite/diff` hunks: nothing; same-no-end |
| tests/diff/blob/slider.rs | heuristics::hunks_iterator | translated | `suite/diff` hunks: two, with `-U0` |
| tests/diff/blob/slider.rs | heuristics::indent_heuristic_available | translated | `suite/diff` hunks: fields, with and without `--no-indent-heuristic` |
| tests/diff/blob/slider.rs | heuristics::multi_hunk_diff_with_slider_heuristics | translated | `suite/diff` hunks: engine |
| tests/diff/blob/slider.rs | heuristics::myers_with_slider_heuristics | translated | `suite/diff` hunks: short, with `--diff-algorithm=myers` |
| tests/diff/blob/slider.rs | heuristics::postprocess_no_heuristic | translated | `suite/diff` hunks: three, with `--no-indent-heuristic` |
| tests/diff/blob/slider.rs | heuristics::slider_heuristics_with_indentation | translated | `suite/diff` hunks: indented |
| tests/diff/blob/slider.rs | heuristics::unified_diff_with_bstr_printer_usage | translated | `suite/diff` hunks: basic, short |
| tests/diff/blob/textconv.rs | binary_diff_with_textconv | translated | `suite/diff` contents-converted |
| tests/diff/blob/unified_diff.rs | added_on_top_keeps_context_correctly_sized | translated | `suite/diff` hunks: between-1.5 to between-9.5 |
| tests/diff/blob/unified_diff.rs | all_added_or_removed | translated | `suite/diff` hunks: all, all-back |
| tests/diff/blob/unified_diff.rs | context_overlap_by_one_line_move_down | translated | `suite/diff` hunks: up-back |
| tests/diff/blob/unified_diff.rs | context_overlap_by_one_line_move_up | translated | `suite/diff` hunks: up |
| tests/diff/blob/unified_diff.rs | crlf_fallback_preserves_existing_line_endings | translated | `suite/diff` hunks: crlf-to-lf, one-crlf, lf-to-crlf |
| tests/diff/blob/unified_diff.rs | empty | translated | `suite/diff` hunks: nothing |
| tests/diff/blob/unified_diff.rs | non_utf8 | translated | `suite/diff` hunks: no-characters |
| tests/diff/blob/unified_diff.rs | removed_modified_added | translated | `suite/diff` hunks: gone-changed-new |
| tests/diff/blob/unified_diff.rs | removed_modified_added_with_newlines_in_tokens | translated | `suite/diff` hunks: gone-changed-new |
| tests/diff/copy_sources.rs | cancellation_stops_file_changes_and_inferred_directories | not applicable | a function of the caller that stops the work |
| tests/diff/copy_sources.rs | copy_threshold_does_not_lower_the_rename_threshold | translated | `suite/diff` origins: a weaker copy after it, with `-M80% -C50%` and the others |
| tests/diff/copy_sources.rs | directories_with_only_empty_files_have_no_renames_to_infer_from | translated | `suite/diff` origins: only empty files |
| tests/diff/copy_sources.rs | equally_split_directory_remains_unpaired | translated | `suite/diff` origins: into two |
| tests/diff/copy_sources.rs | existing_directory_votes_are_counted | translated | `suite/diff` origins: into a folder that is there; mostly into a new folder; half into each; two into one |
| tests/diff/copy_sources.rs | identical_directories_do_not_preempt_duplicate_file_sources | translated | `suite/diff` origins: folders with the same file |
| tests/diff/copy_sources.rs | identical_directory_does_not_reserve_the_exact_copy_as_a_rename | translated | `suite/diff` origins: a copy with the folder |
| tests/diff/copy_sources.rs | identical_directory_does_not_reserve_the_first_copy_as_a_rename | translated | `suite/diff` origins: a changed copy with the folder |
| tests/diff/copy_sources.rs | incompatible_sizes_skip_payloads | translated | `suite/diff` origins: much smaller; much larger; whether a content is read at all git does not show |
| tests/diff/copy_sources.rs | location_projection_preserves_file_and_directory_matches | translated | `suite/diff` origins: the same pairs with `--raw`, `--name-status`, `-p` and `--stat`; that a caller asks for names alone is of the crate |
| tests/diff/copy_sources.rs | nested_directory_move_does_not_imply_a_root_move | translated | `suite/diff` origins: below another name |
| tests/diff/copy_sources.rs | nested_directory_move_into_a_new_parent | translated | `suite/diff` origins: deeper |
| tests/diff/copy_sources.rs | nested_directory_move_is_retained_beside_a_root_move | translated | `suite/diff` origins: a folder in a folder |
| tests/diff/copy_sources.rs | root_directory_votes_are_counted | translated | `suite/diff` origins: to the top; half to the top; up one folder |
| tests/diff/copy_sources.rs | split_directory_follows_the_unique_highest_destination | translated | `suite/diff` origins: a folder split |
| tests/diff/copy_sources.rs | tree_and_index_copies_use_the_original_source | translated | `suite/diff` origins: a copy that is not a file that can be run; a copy of a link; each also from the index |
| tests/diff/index.rs | changes_against_modified_tree_with_filename_tracking | translated | `suite/diff` origins-history, from the index |
| tests/diff/index.rs | copies_by_identity | translated | `suite/diff` origins-history, from the index |
| tests/diff/index.rs | copies_by_similarity | translated | `suite/diff` origins-history, from the index |
| tests/diff/index.rs | copies_in_entire_tree_by_similarity | translated | `suite/diff` origins-history, from the index with `-C -C` |
| tests/diff/index.rs | copies_in_entire_tree_by_similarity_with_limit | translated | `suite/diff` origins-history: `-C -C -l1` |
| tests/diff/index.rs | empty_to_new_tree_without_rename_tracking | translated | `suite/diff` origins-history: state 1; origins: only new |
| tests/diff/index.rs | intent_to_add_replacements_match_git | translated | `suite/diff` origins-worktree |
| tests/diff/index.rs | realistic_renames_2 | translated | `suite/diff` origins-history, from the index |
| tests/diff/index.rs | realistic_renames_3_without_identity | translated | `suite/diff` origins-history, from the index |
| tests/diff/index.rs | realistic_renames_by_identity | translated | `suite/diff` origins-history, from the index |
| tests/diff/index.rs | realistic_renames_by_identity_3 | translated | `suite/diff` origins-history, from the index |
| tests/diff/index.rs | realistic_renames_disabled | translated | `suite/diff` origins-history: `diff.renames=0` |
| tests/diff/index.rs | realistic_renames_disabled_3 | translated | `suite/diff` origins-history: `diff.renames=0` |
| tests/diff/index.rs | rename_by_similarity | translated | `suite/diff` origins-history: `-M76%`, `-M60% -l1` |
| tests/diff/index.rs | renames_by_identity | translated | `suite/diff` origins-history, from the index |
| tests/diff/index.rs | renames_by_similarity_with_limit | translated | `suite/diff` origins-history: `-M60% -l1` |
| tests/diff/index.rs | sparse_indices_are_invalid_diff_input | translated | `suite/diff` origins-worktree: a sparse index; bgit refuses it with `unsupported:` |
| tests/diff/index.rs | unmerged_entries_and_intent_to_add | translated | `suite/diff` origins-worktree |
| tests/diff/rewrites/git_baseline.rs | a_later_weaker_copy_does_not_take_the_rename_label | translated | `suite/diff` origins: a weaker copy after it; an equal file and a weaker copy |
| tests/diff/rewrites/git_baseline.rs | cancellation_stops_file_pairs_and_unmatched_changes | not applicable | a function of the caller that stops the work |
| tests/diff/rewrites/git_baseline.rs | copy_harder_preserves_distinct_sources_with_truncated_locations | not applicable | names that a caller of the crate cuts short; the copies themselves: `suite/diff` origins: sources that stay |
| tests/diff/rewrites/git_baseline.rs | matching_reads_each_inexact_blob_once_and_skips_exact_payloads | translated | `suite/diff` origins-more: a content that is missing, which matters only where it is read; how often it is read git does not show |
| tests/diff/rewrites/git_baseline.rs | stricter_copy_threshold_does_not_crowd_out_a_valid_rename | translated | `suite/diff` origins: a rename among strict copies |
| tests/diff/rewrites/git_baseline.rs | zero_threshold_does_not_match_edited_symlinks | translated | `suite/diff` origins: a link with another target |
| tests/diff/rewrites/git_baseline.rs | exact_basename (macro) | translated | `suite/diff` origins: the same name |
| tests/diff/rewrites/git_baseline.rs | exact_ignores_limit (macro) | translated | `suite/diff` origins: the same name, with `-l1` |
| tests/diff/rewrites/git_baseline.rs | unique_basename_prepass (macro) | translated | `suite/diff` origins: a name before a better match |
| tests/diff/rewrites/git_baseline.rs | basename_respects_threshold (macro) | translated | `suite/diff` origins: a name before a better match, with other thresholds |
| tests/diff/rewrites/git_baseline.rs | basename_precedes_limit (macro) | translated | `suite/diff` origins: a name before a better match, with `-l1` |
| tests/diff/rewrites/git_baseline.rs | globally_best_pairs (macro) | translated | `suite/diff` origins: the best pairs of all |
| tests/diff/rewrites/git_baseline.rs | exhaustive_limit (macro) | translated | `suite/diff` origins: the best pairs of all, with `-l1` |
| tests/diff/rewrites/git_baseline.rs | reordered_lines (macro) | translated | `suite/diff` origins: lines in another order |
| tests/diff/rewrites/git_baseline.rs | reordered_threshold (macro) | translated | `suite/diff` origins: lines in another order, with other thresholds |
| tests/diff/rewrites/git_baseline.rs | exact_threshold (macro) | translated | `suite/diff` origins: lines in another order, with `-M100%` |
| tests/diff/rewrites/git_baseline.rs | crlf_bytes (macro) | translated | `suite/diff` origins: other line ends |
| tests/diff/rewrites/git_baseline.rs | crlf_threshold (macro) | translated | `suite/diff` origins: other line ends, with other thresholds |
| tests/diff/rewrites/git_baseline.rs | long_line_spans (macro) | translated | `suite/diff` origins: long lines |
| tests/diff/rewrites/git_baseline.rs | binary_spans (macro) | translated | `suite/diff` origins: binary |
| tests/diff/rewrites/git_baseline.rs | unterminated_span (macro) | translated | `suite/diff` origins: no line end |
| tests/diff/rewrites/git_baseline.rs | modified_copy_source (macro) | translated | `suite/diff` origins: copies of what changed |
| tests/diff/rewrites/git_baseline.rs | deleted_source_reuse (macro) | translated | `suite/diff` origins: copies of what is gone |
| tests/diff/rewrites/git_baseline.rs | unchanged_copy_source_excluded (macro) | translated | `suite/diff` origins: copies of what stays, with `-C` |
| tests/diff/rewrites/git_baseline.rs | unchanged_copy_source_included (macro) | translated | `suite/diff` origins: copies of what stays, with `-C -C` |
| tests/diff/rewrites/git_baseline.rs | single_addition_copy_harder (macro) | translated | `suite/diff` origins: only a copy |
| tests/diff/rewrites/git_baseline.rs | copy_harder_limit_fallback (macro) | translated | `suite/diff` origins: too many that stay |
| tests/diff/rewrites/git_baseline.rs | empty_excluded (macro) | translated | `suite/diff` origins: empty, with `--no-rename-empty` |
| tests/diff/rewrites/git_baseline.rs | empty_included (macro) | translated | `suite/diff` origins: empty |
| tests/diff/rewrites/git_baseline.rs | symlink_and_executable_modes (macro) | translated | `suite/diff` origins: modes |
| tests/diff/rewrites/git_baseline.rs | size_delta_rejected (macro) | translated | `suite/diff` origins: much smaller |
| tests/diff/rewrites/git_baseline.rs | size_delta_threshold (macro) | translated | `suite/diff` origins: much smaller, with other thresholds |
| tests/diff/rewrites/git_baseline.rs | exact_copy_competition (macro) | translated | `suite/diff` origins: who comes first |
| tests/diff/rewrites/git_baseline.rs | exact_candidate_cap (macro) | translated | `suite/diff` origins: 99, 100 and 101 others before the name |
| tests/diff/rewrites/git_baseline.rs | exact_candidate_cap_boundary (macro) | translated | `suite/diff` origins: 99, 100 and 101 others before the name |
| tests/diff/rewrites/git_baseline.rs | four_candidate_ties (macro) | translated | `suite/diff` origins: six for six |
| tests/diff/rewrites/git_baseline.rs | four_candidate_replacement (macro) | translated | `suite/diff` origins: better ones come later |
| tests/diff/rewrites/git_baseline.rs | below_threshold_candidates_preserve_tie_order (macro) | translated | `suite/diff` origins: weak ones take a place |
| tests/diff/rewrites/git_baseline.rs | size_rejected_candidates_preserve_tie_order (macro) | translated | `suite/diff` origins: small ones take a place |
| tests/diff/rewrites/mod.rs | similarity_preserves_git_scores_and_validates_the_range | translated | `suite/diff` origins-more: numbers; the type that holds them is of the crate |
| tests/diff/rewrites/tracker.rs | add_only | translated | `suite/diff` origins: only new |
| tests/diff/rewrites/tracker.rs | copy_by_50_percent_similarity | translated | `suite/diff` origins: nearly a copy |
| tests/diff/rewrites/tracker.rs | copy_by_id | translated | `suite/diff` origins: changed, both to the same |
| tests/diff/rewrites/tracker.rs | copy_by_id_in_additions_only | translated | `suite/diff` origins: changed to the same |
| tests/diff/rewrites/tracker.rs | copy_by_id_search_in_all_sources | translated | `suite/diff` origins: sources that stay |
| tests/diff/rewrites/tracker.rs | copy_by_similarity_reports_limit_if_encountered | translated | `suite/diff` origins: nearly a copy, with `-l1`; git's warning about the limit bgit does not give (`cli/NOTES.md`) |
| tests/diff/rewrites/tracker.rs | copy_source_selection_is_order_independent | not applicable | the order in which a caller hands over the files; git takes them by name |
| tests/diff/rewrites/tracker.rs | directories_are_not_tracked | translated | `suite/diff` origins-history: `--raw -t`, where folders are listed and none is renamed |
| tests/diff/rewrites/tracker.rs | explicit_destination_order_preserves_the_generic_default | not applicable | an order that a caller chooses; git's own: `suite/diff` origins: a source for each name |
| tests/diff/rewrites/tracker.rs | failed_similarity_sources_are_reported_once_and_only_skipped_on_request | translated | `suite/diff` origins-more: a content that is missing; that a caller goes on without it is of the crate |
| tests/diff/rewrites/tracker.rs | gitlinks_are_renamed_only_by_id | translated | `suite/diff` origins: submodules |
| tests/diff/rewrites/tracker.rs | many_additions_without_sources | translated | `suite/diff` origins-more: many |
| tests/diff/rewrites/tracker.rs | optional_ids_require_content_to_match | translated | `suite/diff` origins-worktree: files that have no id before they are read |
| tests/diff/rewrites/tracker.rs | remove_only | translated | `suite/diff` origins: only gone |
| tests/diff/rewrites/tracker.rs | rename_by_50_percent_similarity | translated | `suite/diff` origins: one of two |
| tests/diff/rewrites/tracker.rs | rename_by_id | translated | `suite/diff` origins: the first new one |
| tests/diff/rewrites/tracker.rs | rename_by_similarity_is_skipped_above_squared_limit | translated | `suite/diff` origins: three and two |
| tests/diff/rewrites/tracker.rs | rename_by_similarity_limit_applies_per_side | translated | `suite/diff` origins: two and two |
| tests/diff/rewrites/tracker.rs | rename_by_similarity_prefers_stronger_match_over_same_filename_match | translated | `suite/diff` origins: a better match than the name |
| tests/diff/rewrites/tracker.rs | rename_by_similarity_reports_limit_if_encountered | translated | `suite/diff` origins: one of two, with `-l1`; git's warning about the limit bgit does not give (`cli/NOTES.md`) |
| tests/diff/rewrites/tracker.rs | rename_tracking_is_order_independent | not applicable | the order in which a caller hands over the files; git takes them by name |
| tests/diff/rewrites/tracker.rs | unavailable_destination_id_can_match_only_with_available_content | translated | `suite/diff` origins-worktree: a new file that is announced, there and gone |
| tests/diff/rewrites/tracker.rs | unavailable_empty_ids_respect_track_empty_and_missing_resources | translated | `suite/diff` origins-worktree: empty files, with and without `--rename-empty` |
| tests/diff/rewrites/tracker.rs | unavailable_ids_do_not_match | translated | `suite/diff` origins-worktree: announced files that are gone |
| tests/diff/tree.rs | cancellation_is_intrinsically_classified_and_failure_sources_survive | not applicable | the kinds of errors of the crate |
| tests/diff/tree.rs | cancellation_vetoes_sibling_retryable_failures | not applicable | the kinds of errors of the crate |
| tests/diff/tree.rs | changes::to_obtain_tree::directory_rename | translated | `suite/diff` origins-history |
| tests/diff/tree.rs | changes::to_obtain_tree::many_different_states | translated | `suite/diff` origins-history: files and folders in each other's place |
| tests/diff/tree.rs | changes::to_obtain_tree::many_different_states_nested | translated | `suite/diff` origins-history: the same one folder deeper |
| tests/diff/tree.rs | changes::to_obtain_tree::maximal_difference | translated | `suite/diff` origins-history: far states against each other |
| tests/diff/tree.rs | changes::to_obtain_tree::maximal_difference_nested | translated | `suite/diff` origins-history: far states against each other |
| tests/diff/tree.rs | changes::to_obtain_tree::reverse_directory_rename | translated | `suite/diff` origins-history: far states against each other, both ways |
| tests/diff/tree_with_rewrites.rs | changes_against_modified_tree_with_filename_tracking | translated | `suite/diff` origins-history |
| tests/diff/tree_with_rewrites.rs | copies_by_identity | translated | `suite/diff` origins-history: `-C` |
| tests/diff/tree_with_rewrites.rs | copies_by_similarity | translated | `suite/diff` origins-history: `-C` |
| tests/diff/tree_with_rewrites.rs | copies_by_similarity_with_limit | translated | `suite/diff` origins-history: `-C -l1` |
| tests/diff/tree_with_rewrites.rs | copies_in_entire_tree_by_similarity | translated | `suite/diff` origins-history: `-C -C` |
| tests/diff/tree_with_rewrites.rs | copies_in_entire_tree_by_similarity_with_limit | translated | `suite/diff` origins-history: `-C -C -l1` |
| tests/diff/tree_with_rewrites.rs | empty_to_new_tree_without_rename_tracking | translated | `suite/diff` origins-history: state 1; origins: only new |
| tests/diff/tree_with_rewrites.rs | only_rewrite_tracking_requires_a_cache_before_visiting_changes | not applicable | when a caller in Rust has to provide a cache |
| tests/diff/tree_with_rewrites.rs | realistic_renames_2 | translated | `suite/diff` origins-history |
| tests/diff/tree_with_rewrites.rs | realistic_renames_3_without_identity | translated | `suite/diff` origins-history |
| tests/diff/tree_with_rewrites.rs | realistic_renames_by_identity | translated | `suite/diff` origins-history |
| tests/diff/tree_with_rewrites.rs | realistic_renames_by_identity_3 | translated | `suite/diff` origins-history |
| tests/diff/tree_with_rewrites.rs | realistic_renames_disabled | translated | `suite/diff` origins-history: `diff.renames=0` |
| tests/diff/tree_with_rewrites.rs | realistic_renames_disabled_2 | translated | `suite/diff` origins-history: `diff.renames=0` |
| tests/diff/tree_with_rewrites.rs | realistic_renames_disabled_3 | translated | `suite/diff` origins-history: `diff.renames=0` |
| tests/diff/tree_with_rewrites.rs | rename_by_similarity | translated | `suite/diff` origins-history: `-M76%`, `-M60% -l1` |
| tests/diff/tree_with_rewrites.rs | renames_by_identity | translated | `suite/diff` origins-history |
| tests/diff/tree_with_rewrites.rs | renames_by_similarity_with_limit | translated | `suite/diff` origins-history: `-M60% -l1` |
