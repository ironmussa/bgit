# Tests of gix-merge

The tests of the crate `gix-merge` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

`tables`, `bases`, `texts`, `programs` are sections of `suite/merge` in `suite/merge_shapes.blood`; `links`, `raw` and the options of merge-tree (part of `raw`) are in `suite/merge_objects.blood`.
gitoxide can settle a conflict of trees by taking the entry of the base or of ours, and can stop at the first conflict; git has no option for the former. The trees of those tests are merged as cases all the same.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/tree/function/change.rs | tests::an_empty_side_tree_need_not_exist_in_the_object_database | translated | `suite/merge` raw: an empty folder ... |
| src/tree/function/directories.rs | tests::git_hashmap_order::rehashes_on_the_fifty_second_insertion | translated | `suite/merge` tables: growth ..., 51, 52 and 53 folders. Which of two files with one text is the renamed one follows from the order in the table of git |
| src/tree/function/directories.rs | tests::git_hashmap_order::visits_buckets_in_order_and_prepends_collisions | translated | `suite/merge` tables: order-of-buckets, and two-colliding, two-front-... and the others in `SHAPE_ORDER` |
| src/tree/function/directories.rs | tests::votes_preserve_suffixes_ties_root_and_existing_destinations | translated | `suite/merge` tables: suffixes, tie, directory-rename-tie, directory-rename-plurality, root, nested-root, directory-rename-existing-majority |
| src/tree/function/normalize.rs | tests::original_changes_preserve_the_first_leaf_and_immutable_inputs | translated | `suite/merge` tables: rename-tracker-global-best, crossed-sources, relocated-merged-content. That the inputs of a function stay as they were is Rust |
| src/tree/function/path.rs | tests::buffered_collection_marks_initial_and_later_opaque_expansions | not applicable | a flag inside of one function. What it decides, that a folder which one side left alone stays closed or not: `suite/merge` tables, removed-ancestor-... and relevant |
| src/tree/function/path.rs | tests::buffered_fallback_rolls_back_common_siblings_and_preserves_previous_names | translated | `suite/merge` raw: file and folder, file and folder, apart, twice ... |
| src/tree/function/path.rs | tests::collection_preserves_inputs_and_original_paths_after_normalization | translated | `suite/merge` tables: common-front, crossed-sources, replaced-source |
| src/tree/function/path.rs | tests::collection_retains_three_input_order_across_file_directory_names | translated | `suite/merge` tables: common-front, punctuation, common-blocked-front, two-front-parent-file |
| src/tree/function/path.rs | tests::common_fronts_propagate_later_decode_errors_without_buffered_fallback | translated | `suite/merge` raw: twice below, looked at, no name, missing folder, looked at |
| src/tree/function/path.rs | tests::compact_blob_edits_keep_a_live_unchanged_sibling_for_each_parent | translated | `suite/merge` tables: siblings, absent-both |
| src/tree/function/path.rs | tests::compact_blob_edits_preserve_every_identity_when_topology_or_names_can_change | translated | `suite/merge` tables: siblings, tree-to-non-tree, non-tree-to-tree, deeds ... |
| src/tree/function/path.rs | tests::empty_trees_need_not_exist_in_the_object_database | translated | `suite/merge` raw: an empty folder, an empty folder against files |
| src/tree/function/path.rs | tests::expanding_for_normalization_preserves_inputs_and_invalidates_changed_stages | translated | `suite/merge` tables: relocated-..., returned-..., with the index entries of what is in conflict |
| src/tree/function/path.rs | tests::file_only_order_checks_preserve_punctuation_and_duplicate_validation | translated | `suite/merge` raw: twice ..., file and folder, apart; tables: punctuation |
| src/tree/function/path.rs | tests::identical_subtrees_remain_opaque_and_emit_the_original_tree | translated | `suite/merge` raw: twice below, untouched, slash below, untouched, missing folder, the same |
| src/tree/function/path.rs | tests::live_children_and_blocking_parents_follow_results | translated | `suite/merge` tables: structural-path-..., blocked-parent, relocated-addition-blocked-by-rename |
| src/tree/function/path.rs | tests::namespace_expansion_sees_hidden_entries_without_resurrecting_discarded_subtrees | translated | `suite/merge` tables: folder-given-up, link-over-moved-folder, nested-rename-blocks-relocated-addition |
| src/tree/function/path.rs | tests::raw_common_front_reuse_keeps_buffer_local_names_and_pending_lookahead | translated | `suite/merge` tables: common-front, punctuation; raw: file and folder |
| src/tree/function/path.rs | tests::raw_common_front_reuse_preserves_follower_decode_error_order | translated | `suite/merge` raw: no name, slash ..., no id ...: which of several faults a function returns first is Rust, that git refuses them is compared |
| src/tree/function/path.rs | tests::raw_common_front_reuse_preserves_hidden_tree_file_duplicate_checks | translated | `suite/merge` raw: file and folder, file and folder, apart |
| src/tree/function/path.rs | tests::raw_common_front_reuse_requires_identical_mode_encoding_and_hash_kind | translated | `suite/merge` raw: 664 everywhere, 664 both, 664 below ...; with `--sha256` for the other kind of ids |
| src/tree/function/path.rs | tests::reservations_consider_all_inputs_and_previous_allocations | translated | `suite/merge` tables: shared-distinct-types-..., crossed-sources and the others in `SHAPE_MEET`, whose names `dst~BRANCH` are taken already |
| src/tree/function/path.rs | tests::sibling_collection_preserves_duplicate_unsorted_and_malformed_names | translated | `suite/merge` raw: twice ..., slash ..., no name. Trees out of order bgit refuses (`merge/NOTES.md`) |
| src/tree/function/path.rs | tests::streaming_siblings_match_a_directory_behind_multiple_punctuation_names | translated | `suite/merge` tables: common-front, punctuation; raw: file and folder |
| src/tree/function/path.rs | tests::trivial_inputs_preserve_occupancy_and_forced_restoration | translated | `suite/merge` tables: deeds 0 ... and deeds ... 0, where only one side does something. A forced choice for trees git does not have |
| src/tree/function/pipeline.rs | tests::selected_intermediate_entries_preserve_their_original_conflict_stages | translated | `suite/merge` tables: rename-to-link, rename-to-program, premerged, crossed-sources |
| tests/merge/blob/builtin_driver.rs | binary | translated | `suite/merge` texts: binary, binary-and-text, with `--ours`, `--theirs`, `--union`; tables: [binary] ..., [-merge] ... with `-Xours` and `-Xtheirs` |
| tests/merge/blob/builtin_driver.rs | text::adjacent_changes_conflict_while_changes_with_a_gap_merge_cleanly | covered | `suite/merge` files (random texts of few different lines, all with changes that touch or nearly do), texts: gap-..., two-lines-one-line |
| tests/merge/blob/builtin_driver.rs | text::both_differ_partially_resolution_is_conflicting | translated | `suite/merge` texts: zdiff3-basic, partial-match, in all styles; the exit code tells whether there are conflicts |
| tests/merge/blob/builtin_driver.rs | text::both_sides_same_changes_are_conflict_free | translated | `suite/merge` texts: same-add, same-remove |
| tests/merge/blob/builtin_driver.rs | text::clusterfuzz_timeout_regression | translated | `suite/merge` texts: empty lines, 12,000 on each side |
| tests/merge/blob/builtin_driver.rs | text::false_conflict::myers_false_conflict_with_blank_line_ambiguity | translated | `suite/merge` texts: blank-line-ambiguity |
| tests/merge/blob/builtin_driver.rs | text::fuzzed | translated | `suite/merge` texts: bytes ... |
| tests/merge/blob/builtin_driver.rs | text::run_baseline | translated | `suite/merge` texts, both ways round |
| tests/merge/blob/pipeline.rs | above_large_file_threshold | translated | `suite/merge` tables: [...] with `core.bigFileThreshold=8` |
| tests/merge/blob/pipeline.rs | binary_below_large_file_threshold | translated | `suite/merge` tables: [...] binary with `core.bigFileThreshold=8` |
| tests/merge/blob/pipeline.rs | non_existing | translated | `suite/merge` tables: symlink-addition, add-add, links-over-nothing: what is not there counts as empty |
| tests/merge/blob/pipeline.rs | without_transformation | covered | `suite/merge` trees and gitgit: the texts of the objects are merged as they are |
| tests/merge/blob/pipeline.rs | worktree_filter | translated | `suite/merge` tables, renormalized: with and without `merge.renormalize` |
| tests/merge/blob/platform.rs | merge::binary_merge_requires_available_identity_or_content | not applicable | states of a Rust object that was given an id and no content. A merge whose object is missing: `suite/merge` raw, missing ... |
| tests/merge/blob/platform.rs | merge::builtin_text_uses_binary_if_needed | translated | `suite/merge` texts: binary-and-text; tables: [merge=text] binary |
| tests/merge/blob/platform.rs | merge::builtin_with_conflict | translated | `suite/merge` texts, in all styles; tables: [merge=union], [binary], [conflict-marker-size=10] |
| tests/merge/blob/platform.rs | merge::data_by_pick_preserves_resource_state | not applicable | which buffer of a Rust object holds the result |
| tests/merge/blob/platform.rs | merge::external_driver_conflict_exit_codes_yield_the_conflicted_result | translated | `suite/merge` programs: exit 1, 2 and 128 |
| tests/merge/blob/platform.rs | merge::external_driver_failure_is_unclassified | translated | `suite/merge` programs: exit 129, exit 255, kill -9, /nowhere/driver |
| tests/merge/blob/platform.rs | merge::external_driver_preserves_clean_edits_and_conflicts_with_builtin_resolution_configured | translated | `suite/merge` programs with `-Xours`: conflict, clean, binary |
| tests/merge/blob/platform.rs | merge::missing_and_empty_resources_have_distinct_result_ids | translated | `suite/merge` programs: deleted, added; tables: content-against-none |
| tests/merge/blob/platform.rs | merge::missing_resources_are_empty_only_for_merge_drivers | translated | `suite/merge` programs: added |
| tests/merge/blob/platform.rs | merge::one_buffer_too_large | translated | `suite/merge` tables: [...] all changed with `core.bigFileThreshold=8` |
| tests/merge/blob/platform.rs | merge::same_binaries_do_not_count_as_conflicted | translated | `suite/merge` programs: same; texts: same-add; tables: deeds 1 1 |
| tests/merge/blob/platform.rs | merge::with_external | translated | `suite/merge` programs: cat %A %O %B, with `%L`, `%P`, `%S`, `%X`, `%Y` |
| tests/merge/blob/platform.rs | merge::with_external_mergiraf_like_driver_uses_worktree_tempfiles_from_context | translated | `suite/merge` programs: test -f %O ..., in a folder of its own too (`d/f`) |
| tests/merge/blob/platform.rs | prepare_merge::ancestor_and_current_and_other_do_not_exist | not applicable | a merge of three files of which none is there; no tree can ask for it |
| tests/merge/blob/platform.rs | prepare_merge::driver_selection | translated | `suite/merge` tables: [merge=...] with `merge.default`; programs: other, text, and `merge.mine.recursive` |
| tests/merge/blob/platform.rs | set_resource::failed_replacement_unsets_only_its_resource | not applicable | states of a Rust object after a call that failed |
| tests/merge/blob/platform.rs | set_resource::invalid_resource_types | not applicable | folders and submodules handed to a Rust function for files. That git merges no texts there: `suite/merge` programs, links |
| tests/merge/tree/cartesian.rs | records_status_quo_sha1 | translated | `suite/merge` tables: deeds ... with files, 14 deeds against 14 |
| tests/merge/tree/cartesian.rs | records_submodule_status_quo_sha1 | translated | `suite/merge` tables: deeds ... with submodules |
| tests/merge/tree/conflict_policies.rs | added_modes_do_not_change_content_sides | translated | `suite/merge` tables: same-content-different-modes-add, rename-add-exe-bit-conflict, same-rename-different-mode |
| tests/merge/tree/conflict_policies.rs | forced_entries_discard_only_unused_content | not applicable | git has no option that takes a whole entry of the base or of ours for a conflict of trees. The trees of its fixture: `suite/merge` tables, shared-distinct-types-..., structural-path-... |
| tests/merge/tree/conflict_policies.rs | forced_entries_preserve_sources_and_unrelated_paths_across_pairs | not applicable | the same option. The trees: `suite/merge` tables, structural-path-...-A and -B |
| tests/merge/tree/conflict_policies.rs | modes_without_shared_ancestor_conflict_independently_of_contents | translated | `suite/merge` tables: same-content-different-modes-..., program-and-file-over-link |
| tests/merge/tree/conflict_policies.rs | recursive_renames_preserve_paths | translated | `suite/merge` tables: recursive-... |
| tests/merge/tree/directory_outcomes.rs | directory_destinations_and_diagnostics_match_git | translated | `suite/merge` tables: blocked-file to tie, with the messages |
| tests/merge/tree/gitlink_renames.rs | gitlinks_use_typed_merges_during_rename_normalization | translated | `suite/merge` tables: add-add to type-regular; links: renamed, to where it is |
| tests/merge/tree/mod.rs | directory_relocation_colliding_with_modified_file | translated | `suite/merge` tables: relocated-onto-changed, relocated-same, relocated-both, relocated-different. gitoxide keeps what git loses there; bgit does as git |
| tests/merge/tree/mod.rs | directory_rename_controls | translated | `suite/merge` tables: directory-rename-..., with `merge.directoryRenames` and with `merge.renames=false` |
| tests/merge/tree/mod.rs | directory_rename_destination_already_consumed | translated | `suite/merge` tables: destination-taken |
| tests/merge/tree/mod.rs | directory_renames_are_disabled_in_virtual_merge_bases | translated | `suite/merge` tables: recursive-..., two merge bases with `merge.directoryRenames=true` |
| tests/merge/tree/mod.rs | relocated_rename_conflicts_and_forced_content | translated | `suite/merge` tables: relocated-rename-failures, relocated-merged-content |
| tests/merge/tree/mod.rs | rename_add_after_destination_was_consumed | translated | `suite/merge` tables: add-taken |
| tests/merge/tree/mod.rs | run_baseline | translated | `suite/merge` tables: `SHAPE_TREES`, each history of the fixture on a line, both ways round |
| tests/merge/tree/mod.rs | unrelated_commits_require_explicit_permission | translated | `suite/merge` bases: unrelated |
| tests/merge/tree/recursive_bases.rs | recursive_bases_match_git_with_and_without_commit_graph | translated | `suite/merge` bases: five histories with five kinds of commit-graph, also for `merge-base` |
| tests/merge/tree/rename_order.rs | merge_context_controls_ambiguous_rename_destinations | translated | `suite/merge` tables: `SHAPE_ORDER`, growth ... |
| tests/merge/tree/rename_parent_namespace.rs | a_single_return_to_source_rename_matches_git_with_an_opposite_deletion | translated | `suite/merge` tables: returned-single, returned ... |
| tests/merge/tree/rename_parent_namespace.rs | forced_rename_choices_preserve_the_selected_file_directory_namespace | translated | `suite/merge` tables: returned-for-folder. The forced choice git does not have |
| tests/merge/tree/rename_parent_namespace.rs | inferred_moves_back_to_a_rename_source_preserve_its_conflict_stages | translated | `suite/merge` tables: returned, returned-distinct |
| tests/merge/tree/renormalized_delete.rs | normalized_modify_delete_matches_git | translated | `suite/merge` tables: newline, mode, content, rename, with `merge.renormalize` |
| tests/merge/tree/structural_differential.rs | generated_structural_histories_match_git | translated | `suite/merge` tables: `SHAPE_MEET`, `SHAPE_KINDS`, premerged, under-file, source-directory |
| tests/merge/tree/submodule_history.rs | forward_history_wins_before_tree_favor_and_virtual_base_policy | translated | `suite/merge` links: base: ahead further, two bases ..., with `-Xours` |
| tests/merge/tree/submodule_history.rs | incomparable_history_retains_conflicts_until_the_tree_policy_selects_an_entry | translated | `suite/merge` links: base: ahead other, base: ahead unrelated |
| tests/merge/tree/submodule_history.rs | provided_submodule_history_matches_git_trees_and_index_stages | translated | `suite/merge` links: nine commits against nine from nine bases, and wherever the submodule is |
| tests/merge/tree/submodule_history.rs | unavailable_callback_facts_preserve_the_unmerged_gitlink | translated | `suite/merge` links: ... missing, blob, tag, orphan; an empty folder, no folder |
| tests/merge/tree/synthetic_trees.rs | ancestor_symlink_resolution_does_not_restore_a_discarded_subtree | translated | `suite/merge` tables: link-for-folder |
| tests/merge/tree/synthetic_trees.rs | built_in_text_merges_check_blob_sizes_before_loading | not applicable | a limit that the caller of a Rust function sets. git's own, `core.bigFileThreshold`: `suite/merge` tables, [...] |
| tests/merge/tree/synthetic_trees.rs | compatible_absences_keep_common_siblings_and_independent_directories | translated | `suite/merge` tables: absent-both |
| tests/merge/tree/synthetic_trees.rs | directory_results_preserve_siblings_and_remain_editable | translated | `suite/merge` tables: siblings |
| tests/merge/tree/synthetic_trees.rs | duplicate_input_names_keep_one_final_identity | translated | `suite/merge` raw: twice ..., file and folder. git refuses such trees, and so does bgit |
| tests/merge/tree/synthetic_trees.rs | early_forced_directory_collisions_retain_content_stages | translated | `suite/merge` tables: early-collision |
| tests/merge/tree/synthetic_trees.rs | exhaustive_copies_keep_opaque_sources_and_modify_delete_conflicts | translated | `suite/merge` tables: copied. A search for copies git does not make in a merge |
| tests/merge/tree/synthetic_trees.rs | fail_on_conflict_stops_before_merging_later_blobs | translated | `suite/merge` tables: two-conflicts ...; options: `--quiet`, which stops at the first conflict |
| tests/merge/tree/synthetic_trees.rs | forced_crossing_renames_do_not_reinstall_discarded_subtrees | translated | `suite/merge` tables: crossing-into-folder |
| tests/merge/tree/synthetic_trees.rs | forced_directories_restore_sources_of_crossing_renames | translated | `suite/merge` tables: crossing-direct, crossing-chained |
| tests/merge/tree/synthetic_trees.rs | forced_directory_cancellation_discards_completed_content_conflicts | translated | `suite/merge` tables: folder-given-up |
| tests/merge/tree/synthetic_trees.rs | forced_entries_report_only_retained_rename_premerges | translated | `suite/merge` tables: rename-to-link, rename-to-program |
| tests/merge/tree/synthetic_trees.rs | forced_relocated_additions_keep_the_accepted_directory | translated | `suite/merge` tables: follows-to-link |
| tests/merge/tree/synthetic_trees.rs | forced_rename_keeps_compatible_directory_replacements | translated | `suite/merge` tables: folder-replaced, folder-replaced-within |
| tests/merge/tree/synthetic_trees.rs | forced_rename_restores_a_file_without_retaining_its_replacement_directory | translated | `suite/merge` tables: file-back-for-folder |
| tests/merge/tree/synthetic_trees.rs | forced_tree_choices_discard_content_from_replaced_directories | translated | `suite/merge` tables: folders-replaced |
| tests/merge/tree/synthetic_trees.rs | index_plans_are_repeatable_owned_snapshots | not applicable | a list of Rust that outlives the merge. The entries of an index: every case of `suite/merge` tables shows them |
| tests/merge/tree/synthetic_trees.rs | index_plans_reject_duplicate_and_overlapping_paths | translated | `suite/merge` raw: twice ..., file and folder, apart, slash ..., no name, no id |
| tests/merge/tree/synthetic_trees.rs | index_plans_validate_final_paths_with_their_modes | translated | `suite/merge` raw: link .gitmodules, link nested/.gitmodules, link .gitmodules in all but one, folder .git. git merges them; it refuses them in an index |
| tests/merge/tree/synthetic_trees.rs | mode_conflicts_are_independent_of_content_resolution | translated | `suite/merge` tables: program-and-file-over-link |
| tests/merge/tree/synthetic_trees.rs | nested_filenames_still_receive_structural_resolution | translated | `suite/merge` raw: slash |
| tests/merge/tree/synthetic_trees.rs | noncanonical_executable_mode_in_add_add_merge_keeps_side_orientation | translated | `suite/merge` raw: 775 added |
| tests/merge/tree/synthetic_trees.rs | noncanonical_executable_mode_in_rename_edit_merge | translated | `suite/merge` raw: 775 renamed |
| tests/merge/tree/synthetic_trees.rs | noncanonical_modes_in_modify_modify_merge | translated | `suite/merge` raw: 775 changed, 664 changed |
| tests/merge/tree/synthetic_trees.rs | renamed_gitlink_colliding_with_a_replacement_gitlink | translated | `suite/merge` tables: gitlink-for-file |
| tests/merge/tree/synthetic_trees.rs | replacing_a_file_with_links_to_its_content_keeps_a_link | translated | `suite/merge` raw: link 777 |
| tests/merge/tree/synthetic_trees.rs | symlink_ancestor_resolution_does_not_relocate_the_ancestor_directory | translated | `suite/merge` tables: link-over-moved-folder |
| tests/merge/tree/synthetic_trees.rs | symlink_ancestor_resolution_preserves_an_absent_ancestor_in_the_index | translated | `suite/merge` tables: links-over-nothing |
| tests/merge/tree/synthetic_trees.rs | symlink_ancestor_resolution_restores_the_whole_ancestor_entry | translated | `suite/merge` tables: links-over-submodule, links-over-file, links-over-link |
| tests/merge/tree/synthetic_trees.rs | virtual_blob_merges_preserve_explicit_tree_policy | translated | `suite/merge` tables: content-against-none, recursive-rename-delete-... |
| tests/merge/tree/synthetic_trees.rs | virtual_distinct_types_preserve_explicit_tree_policy | translated | `suite/merge` tables: type-against-text, recursive-rename-typechange-... |
