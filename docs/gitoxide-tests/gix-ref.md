# Tests of gix-ref

The tests of the crate `gix-ref` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/raw.rs | tests::size_of_reference | not applicable | about a type of the crate |
| src/store/file/log/line.rs | decode::test_decode::entry_with_empty_message | translated | `suite/refstore` entries |
| src/store/file/log/line.rs | decode::test_decode::entry_with_message_without_newline_and_with_newline | translated | `suite/refstore` entries |
| src/store/file/log/line.rs | decode::test_decode::invalid::completely_bogus_shows_error_with_context | translated | `suite/refstore` entries |
| src/store/file/log/line.rs | decode::test_decode::invalid::missing_whitespace_between_signature_and_message | translated | `suite/refstore` entries |
| src/store/file/log/line.rs | decode::test_decode::two_lines_in_a_row_with_and_without_newline | translated | `suite/refstore` entries |
| src/store/file/loose/reflog/create_or_update/tests.rs | missing_reflog_creates_it_even_if_similarly_named_empty_dir_exists_and_append_log_lines | covered | `suite/refs` scenarios: create, empty folders in the way, logs off |
| src/store/file/loose/reflog/create_or_update/tests.rs | non_empty_reflog_directory_preserves_open_error_context | covered | `suite/refs` scenarios: log folder in the way |
| src/store/file/loose/reflog/create_or_update/tests.rs | reflog_write_normalizes_committer_name_and_email_like_git | covered | `suite/names` people |
| src/store/file/loose/reflog/create_or_update/tests.rs | should_autocreate_is_unaffected_by_writemode | covered | `suite/refs` scenarios: logs only some, logs always, logs off |
| src/store/file/overlay_iter.rs | tests::packed_record_waits_for_earlier_loose_refs | translated | `suite/refstore` lookup, packed all, then changed |
| src/store/packed/decode/tests.rs | header::invalid | translated | `suite/refstore` damaged: heads |
| src/store/packed/decode/tests.rs | header::the_strongest_peel_trait_wins_in_any_order | translated | `suite/refstore` packed: heads |
| src/store/packed/decode/tests.rs | header::valid_empty | translated | `suite/refstore` packed: heads |
| src/store/packed/decode/tests.rs | header::valid_fully_peeled_stored | translated | `suite/refstore` packed: heads |
| src/store/packed/decode/tests.rs | header::valid_peeled_unsorted | translated | `suite/refstore` packed: heads |
| src/store/packed/decode/tests.rs | name_at_record_start::does_not_validate_name_or_hash_contents | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | name_at_record_start::extracts_name_terminated_by_crlf | translated | `suite/refstore` damaged: crlf |
| src/store/packed/decode/tests.rs | name_at_record_start::extracts_name_terminated_by_lf | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | name_at_record_start::ignores_trailing_peeled_line | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | name_at_record_start::rejects_empty_name | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | name_at_record_start::rejects_input_shorter_than_hash | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | name_at_record_start::rejects_missing_space_after_hash | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | name_at_record_start::rejects_name_terminated_by_bare_cr | translated | `suite/refstore` damaged: crlf |
| src/store/packed/decode/tests.rs | name_at_record_start::rejects_truncated_input_without_newline | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | name_at_record_start::sha256_record | translated | `suite/refstore` packed, loose, with `--sha256` |
| src/store/packed/decode/tests.rs | record_at_offset::first_record_starts_at_zero | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | record_at_offset::offset_after_peeled_record_finds_next_record_start | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | record_at_offset::offset_on_later_record_finds_that_record_start | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | record_at_offset::offset_on_peeled_line_finds_owning_record_start | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | reference::invalid | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | reference::sha256_hex | translated | `suite/refstore` packed, loose, with `--sha256` |
| src/store/packed/decode/tests.rs | reference::two_refs_in_a_row | translated | `suite/refstore` packed, damaged |
| src/store/packed/decode/tests.rs | reference::uppercase_hex | translated | `suite/refstore` packed, damaged |
| src/store/packed/transaction.rs | tests::deletion_without_packed_refs_succeeds_after_lock_acquisition | covered | `suite/refs` scenarios: delete |
| tests/refs/equality.rs | name_types_compare_with_text_and_byte_strings | not applicable | about how types of the crate are compared |
| tests/refs/equality.rs | names_compare_as_exact_bytes | not applicable | about how types of the crate are compared |
| tests/refs/equality.rs | references_compare_by_name_without_changing_structural_equality | not applicable | about a type of the crate |
| tests/refs/error.rs | a_depth_limit_does_not_imply_corruption | translated | `suite/refstore` chains: more than git follows |
| tests/refs/error.rs | custom_name_conversion_errors_keep_their_sources | not applicable | about types and causes of errors of the crate |
| tests/refs/error.rs | invalid_reflog_input_is_classified | translated | `suite/refstore` entries: messages with a line end |
| tests/refs/error.rs | loose_reference_diagnostics_keep_input_with_the_failure | translated | `suite/refstore` loose |
| tests/refs/error.rs | malformed_packed_names_and_reflog_signatures_retain_parser_errors | translated | `suite/refstore` damaged, entries |
| tests/refs/error.rs | malformed_reference_data_is_classified | translated | `suite/refstore` loose, damaged |
| tests/refs/error.rs | malformed_tags_are_corruption_instead_of_missing_objects | translated | `suite/refstore` chains: a tag that names nothing |
| tests/refs/error.rs | missing_references_retain_their_name_and_classification | covered | `suite/refs` messages; `suite/refs` scenarios: delete missing, update missing with old |
| tests/refs/error.rs | missing_transaction_targets_are_classified | covered | `suite/refs` messages; `suite/refs` scenarios: delete missing, update missing with old |
| tests/refs/error.rs | object_lookup_failures_retain_their_causes | not applicable | about types and causes of errors of the crate |
| tests/refs/error.rs | peeling_missing_objects_has_one_classified_diagnostic | translated | `suite/refstore` loose: ids of objects that are not there |
| tests/refs/error.rs | peeling_missing_targets_is_classified | translated | `suite/refstore` loose: ids of objects that are not there |
| tests/refs/file/log.rs | iter::backward::with_buffer_big_enough_for_largest_line::realistic_logs_can_be_read_completely | translated | `suite/refstore` entries |
| tests/refs/file/log.rs | iter::backward::with_buffer_big_enough_for_largest_line::single_line | translated | `suite/refstore` entries |
| tests/refs/file/log.rs | iter::backward::with_buffer_big_enough_for_largest_line::two_lines | translated | `suite/refstore` entries |
| tests/refs/file/log.rs | iter::backward::with_buffer_too_small_for_single_line::single_line | not applicable | the caller of the crate gives the buffer; bgit has none to give |
| tests/refs/file/log.rs | iter::backward::with_zero_sized_buffer::any_line | not applicable | the caller of the crate gives the buffer; bgit has none to give |
| tests/refs/file/log.rs | iter::forward::a_single_failure_does_not_abort_iteration | translated | `suite/refstore` entries |
| tests/refs/file/log.rs | iter::forward::all_success | translated | `suite/refstore` entries |
| tests/refs/file/log.rs | line::parse::angle_bracket_in_comment | translated | `suite/refstore` entries |
| tests/refs/file/log.rs | line::write_to::newlines_in_message_of_the_input_fails_and_we_trust_signature_writing_validation | translated | `suite/refstore` entries |
| tests/refs/file/log.rs | line::write_to::round_trips | translated | `suite/refstore` entries |
| tests/refs/file/reference.rs | parse::invalid::hex_id (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::invalid::other_invalid_symbolic_target (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::invalid::ref_tag (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::invalid::reftable_placeholder (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::invalid::sha256_sized_id_for_sha1 (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::invalid::trailing_garbage_after_id (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::valid::peeled (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::valid::peeled_uppercase (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::valid::symbolic (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::valid::symbolic_more_than_one_space (macro) | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | parse::valid::peeled_sha256 | translated | `suite/refstore` packed, loose, with `--sha256` |
| tests/refs/file/reference.rs | parse::valid::symbolic_ignores_nul_suffix_like_git | translated | `suite/refstore` loose |
| tests/refs/file/reference.rs | peel::one_level | translated | `suite/refstore` chains |
| tests/refs/file/reference.rs | peel::packed_tags_without_a_peeled_id_use_the_object_finder | translated | `suite/refstore` chains |
| tests/refs/file/reference.rs | peel::peel_one_level_with_pack | translated | `suite/refstore` chains |
| tests/refs/file/reference.rs | peel::peel_with_packed_involvement | translated | `suite/refstore` lookup, packed |
| tests/refs/file/reference.rs | peel::symbolic_refs_peel_with_the_finders_replacement_settings | translated | `suite/refstore` chains: replaced before and after packing |
| tests/refs/file/reference.rs | peel::to_id_cycle | translated | `suite/refstore` chains |
| tests/refs/file/reference.rs | peel::to_id_long_jump | translated | `suite/refstore` chains |
| tests/refs/file/reference.rs | peel::to_id_multi_hop | translated | `suite/refstore` chains |
| tests/refs/file/reference.rs | reflog::loose::iter | translated | `suite/refstore` entries |
| tests/refs/file/reference.rs | reflog::loose::iter_rev | translated | `suite/refstore` entries |
| tests/refs/file/reference.rs | reflog::packed::iter | translated | `suite/refstore` entries, gaps: the refs are packed |
| tests/refs/file/reference.rs | reflog::packed::iter_rev | translated | `suite/refstore` entries, gaps: the refs are packed |
| tests/refs/file/store/access.rs | is_pristine | not applicable | a question that only the crate answers: whether `init` was the last to touch a ref |
| tests/refs/file/store/access.rs | set_packed_buffer_mmap_threshold | not applicable | how the crate reads the file; no command shows it |
| tests/refs/file/store/find.rs | existing::convert::possible_inputs | not applicable | about types and causes of errors of the crate |
| tests/refs/file/store/find.rs | existing::various_repositories | translated | `suite/refstore` lookup |
| tests/refs/file/store/find.rs | loose::existing::capitalized_branch | translated | `suite/refstore` lookup, packed |
| tests/refs/file/store/find.rs | loose::existing::success_and_failure | translated | `suite/refstore` lookup |
| tests/refs/file/store/find.rs | loose::failure | translated | `suite/refstore` lookup |
| tests/refs/file/store/find.rs | loose::fetch_head_can_be_parsed | translated | `suite/refstore` lookup |
| tests/refs/file/store/find.rs | loose::prefix_file_collision_is_not_found | translated | `suite/refstore` lookup |
| tests/refs/file/store/find.rs | loose::success | translated | `suite/refstore` lookup |
| tests/refs/file/store/find.rs | resolved_lookup_skips_unresolvable_candidates_but_keeps_the_original_reference | translated | `suite/refstore` lookup |
| tests/refs/file/store/iter.rs | emoji_parent_does_not_duplicate_precomposed_references | not applicable | only for a file system of macOS that folds Unicode |
| tests/refs/file/store/iter.rs | loose_iter_with_broken_refs | translated | `suite/refstore` loose; `suite/refs` scenarios: pack skips symbolic and broken |
| tests/refs/file/store/iter.rs | loose_iter_with_partial_prefix | translated | `suite/refstore` lookup |
| tests/refs/file/store/iter.rs | loose_iter_with_partial_prefix_dir | translated | `suite/refstore` lookup |
| tests/refs/file/store/iter.rs | loose_iter_with_prefix | translated | `suite/refstore` lookup |
| tests/refs/file/store/iter.rs | no_packed_available_thus_no_iteration_possible | translated | `suite/refstore` packed: an empty file, only the head; lookup without `packed-refs` |
| tests/refs/file/store/iter.rs | overlay_iter | translated | `suite/refstore` lookup, packed all, then changed |
| tests/refs/file/store/iter.rs | overlay_iter_reproduce_1850 | translated | `suite/refstore` lookup, packed all, then changed |
| tests/refs/file/store/iter.rs | overlay_iter_reproduce_1928 | translated | `suite/refstore` lookup, packed all, then changed |
| tests/refs/file/store/iter.rs | overlay_iter_survives_refs_packed_and_deleted_while_iterating | covered | `suite/refs` races |
| tests/refs/file/store/iter.rs | overlay_partial_prefix_iter | translated | `suite/refstore` lookup, packed all, then changed |
| tests/refs/file/store/iter.rs | overlay_partial_prefix_iter_reproduce_1934 | translated | `suite/refstore` lookup, packed all, then changed |
| tests/refs/file/store/iter.rs | overlay_partial_prefix_iter_when_prefix_is_dir | translated | `suite/refstore` lookup, packed all, then changed |
| tests/refs/file/store/iter.rs | overlay_prefixed_iter | translated | `suite/refstore` lookup, packed all, then changed |
| tests/refs/file/store/iter.rs | packed_file_iter | translated | `suite/refstore` lookup, packed |
| tests/refs/file/store/iter.rs | pseudo_refs_iter | translated | `suite/refstore` lookup |
| tests/refs/file/store/iter.rs | with_namespace::iteration_can_trivially_use_namespaces_as_prefixes | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/file/store/iter.rs | with_namespace::iteration_on_store_with_namespace_makes_namespace_transparent | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/file/store/iter.rs | with_namespace::missing_refs_dir_yields_empty_iteration | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/file/store/mod.rs | packed_reference_precomposition_is_component_local | not applicable | only for a file system of macOS that folds Unicode |
| tests/refs/file/store/mod.rs | precompose_unicode_journey | not applicable | only for a file system of macOS that folds Unicode |
| tests/refs/file/store/reflog.rs | iter_and_iter_rev::for_head_and_main | translated | `suite/refstore` entries, folders |
| tests/refs/file/store/reflog.rs | iter_and_iter_rev::non_existing_and_directory_returns_none | translated | `suite/refstore` entries, folders |
| tests/refs/file/store/reflog.rs | iter_and_iter_rev::read_failures_preserve_context | translated | `suite/refstore` folders: a folder in the place of a log |
| tests/refs/file/store/reflog.rs | iter_rev::for_head_and_main | translated | `suite/refstore` entries, folders |
| tests/refs/file/store/reflog.rs | iter_rev::non_existing_and_directory_returns_none | translated | `suite/refstore` entries, folders |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/collisions.rs | conflicting_creation_into_packed_refs | covered | `suite/refs` scenarios: file in the way, folder in the way, packed file in the way, names between |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/collisions.rs | conflicting_creation_without_packed_refs | covered | `suite/refs` scenarios: file in the way, folder in the way, packed file in the way, names between |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/collisions.rs | non_conflicting_creation_without_packed_refs_work | covered | `suite/refs` scenarios: file in the way, folder in the way, packed file in the way, names between |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/collisions.rs | packed_refs_lock_is_mandatory_for_multiple_ongoing_transactions_even_if_one_does_not_need_it | covered | `suite/refs` scenarios: locked packed-refs |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | cancellation_after_preparation_leaves_no_change | covered | `suite/refs` scenarios: all or none, locked. The empty folders that stay: `refs/NOTES.md` |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | intermediate_directories_are_removed_on_rollback | covered | `suite/refs` scenarios: all or none, locked. The empty folders that stay: `refs/NOTES.md` |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | lock_failure_on_symbolic_referent_is_reported_for_the_symbolic_ref | translated | `suite/refstore` held: `refs/heads/main.lock` |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | namespaced_updates_or_deletions_are_transparent_and_not_observable | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | packed_refs_are_looked_up_when_checking_existing_values | covered | `suite/refs` scenarios: update a packed ref |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | packed_refs_creation_with_packed_refs_mode_leave_keeps_original_loose_refs | covered | `suite/refs` scenarios: pack without prune |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | packed_refs_creation_with_packed_refs_mode_prune_removes_original_loose_refs | covered | `suite/refs` scenarios: pack |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | packed_refs_creation_with_tag_loop_are_not_handled_and_cannot_exist_due_to_object_hashes | not applicable | checks that such a tag cannot be made |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | packed_refs_deletion_in_deletions_and_updates_mode | covered | `suite/refs` scenarios: delete a packed ref |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | packing_the_last_loose_reference_preserves_refs_directory_like_git | covered | `suite/refs` scenarios: pack |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | reference_with_equally_named_empty_or_non_empty_directory_already_in_place_can_potentially_recover | translated | `suite/refstore` folders: `HEAD`, refs and logs; `suite/refs` scenarios: empty folders in the way, junk in the way |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | reference_with_explicit_value_must_match_the_value_on_update | covered | `suite/refs` scenarios: update, update missing with old, no-deref with old; `suite/refs` messages |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | reference_with_must_exist_constraint_must_exist_already_with_any_value | covered | `suite/refs` scenarios: update, update missing with old, no-deref with old; `suite/refs` messages |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | reference_with_must_not_exist_constraint_cannot_be_created_if_it_exists_already | covered | `suite/refs` scenarios: create existing, update must not exist |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | reference_with_must_not_exist_constraint_may_exist_already_if_the_new_value_matches_the_existing_one | covered | `suite/refs` scenarios: create existing, update must not exist |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | reference_with_old_value_must_exist_when_creating_it | covered | `suite/refs` scenarios: update, update missing with old, no-deref with old; `suite/refs` messages |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | reflog_messages_preserve_bytes | translated | `suite/refstore` entries: messages |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | rollback_preserves_resolved_reference_roots | covered | `suite/refs` scenarios: all or none, locked. The empty folders that stay: `refs/NOTES.md` |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | shared_permissions_cover_refs_reflogs_and_packed_refs | translated | `suite/refstore` refusals: bgit has no `core.sharedRepository` |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | shared_reflogs_can_be_appended_by_another_owner | translated | `suite/refstore` refusals: bgit has no `core.sharedRepository` |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | symbolic_head_missing_referent_then_update_referent | covered | `suite/refs` scenarios: write through unborn HEAD, logs off, logs always |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | symbolic_reference_preserves_target_bytes | covered | `suite/names` refs; `suite/refs` scenarios: bytes |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | symbolic_reference_writes_reflog_if_previous_value_is_set | translated | `suite/refstore` entries: `symbolic-ref -m`; `suite/refs` scenarios: symbolic ref |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | target_mismatch_sources_retain_expected_and_actual_content_and_resolved_name | covered | `suite/refs` scenarios: update, update missing with old, no-deref with old; `suite/refs` messages |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | the_existing_must_match_constraint_allow_non_existing_references_to_be_created | covered | `suite/refs` scenarios: update, update missing with old, no-deref with old; `suite/refs` messages |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | the_existing_must_match_constraint_requires_existing_references_to_have_the_given_value_to_cause_failure_on_mismatch | covered | `suite/refs` scenarios: update, update missing with old, no-deref with old; `suite/refs` messages |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | windows_device_name_check_runs_before_lock_acquisition | not applicable | gitoxide refuses the name before the lock; git and bgit take it |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | windows_device_name_is_illegal_with_enabled_windows_protections | translated | `suite/refstore` lookup: git makes `refs/heads/CON` where the system allows it, and so does bgit |
| tests/refs/file/transaction/prepare_and_commit/create_or_update/mod.rs | write_reference_to_which_head_points_to_does_not_update_heads_reflog_even_though_it_should | covered | `suite/refs` scenarios: update. git writes the log of HEAD too, and so does bgit |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | a_loose_ref_with_old_value_check_and_outdated_packed_refs_value_deletes_both_refs | covered | `suite/refs` scenarios: delete a ref packed and loose |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | all_contained_references_deletes_the_packed_ref_file_too | covered | `suite/refs` scenarios: delete the last packed ref |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | delete_a_ref_which_is_gone_but_must_exist_fails | covered | `suite/refs` scenarios: delete missing, delete missing with old |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | delete_a_ref_which_is_gone_succeeds | covered | `suite/refs` scenarios: delete missing, delete missing with old |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | delete_broken_ref_that_may_not_exist_works_even_in_deref_mode | covered | `suite/refs` scenarios: broken ref |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | delete_broken_ref_that_must_exist_fails_as_it_is_no_valid_ref | covered | `suite/refs` scenarios: broken ref |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | delete_ref_and_reflog_on_symbolic_no_deref | covered | `suite/refs` scenarios: delete a symbolic ref without deref |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | delete_ref_with_incorrect_previous_value_fails | covered | `suite/refs` scenarios: delete with old |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | delete_reflog_only_of_symbolic_no_deref | not applicable | a transaction that deletes only the log; `reflog delete` and `reflog expire`: `suite/refstore` entries |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | delete_reflog_only_of_symbolic_with_deref | not applicable | a transaction that deletes only the log; `reflog delete` and `reflog expire`: `suite/refstore` entries |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | deleting_packed_refs_normalizes_crlf_records_for_git | translated | `suite/refstore` damaged: crlf |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | deleting_the_last_loose_reference_preserves_refs_directory_like_git | covered | `suite/refs` scenarios: delete nested leaves no folder |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | non_existing_can_be_deleted_with_the_may_exist_match_constraint | covered | `suite/refs` scenarios: delete missing, delete missing with old |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | packed_refs_are_consulted_when_determining_previous_value_of_ref_to_be_deleted_and_are_deleted_from_packed_ref_file | covered | `suite/refs` scenarios: delete a packed ref |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | rename_a_to_a_slash_b_in_one_transaction | covered | `suite/refs` scenarios: delete file and create folder |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | rewriting_packed_refs_preserves_peel_coverage | translated | `suite/refstore` packed: heads, nothing peeled, each changed |
| tests/refs/file/transaction/prepare_and_commit/delete.rs | store_write_mode_has_no_effect_and_reflogs_are_always_deleted | covered | `suite/refs` scenarios: logs off, logs always, delete |
| tests/refs/file/worktree.rs | read_only::linked | translated | `suite/refstore` others |
| tests/refs/file/worktree.rs | read_only::main | translated | `suite/refstore` others |
| tests/refs/file/worktree.rs | writable::linked | translated | `suite/refstore` others |
| tests/refs/file/worktree.rs | writable::main | translated | `suite/refstore` others |
| tests/refs/fullname.rs | cow | not applicable | about a type of the crate |
| tests/refs/fullname.rs | display | not applicable | about a type of the crate |
| tests/refs/fullname.rs | file_name | not applicable | about a type of the crate |
| tests/refs/fullname.rs | local_branch_head_is_representable_as_full_ref_name | covered | `suite/names` branches |
| tests/refs/fullname.rs | native_reference_paths_reject_invalid_encoding | not applicable | only for Windows |
| tests/refs/fullname.rs | partial_name_from_os_str_retains_concrete_error | not applicable | about a type of the crate |
| tests/refs/fullname.rs | prefix_with_namespace_and_stripping | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/fullname.rs | shorten_and_category | translated | `suite/refstore` lookup: `--abbrev-ref`, `--symbolic-full-name` |
| tests/refs/fullname.rs | to_full_name | translated | `suite/refstore` lookup: `--abbrev-ref`, `--symbolic-full-name` |
| tests/refs/main.rs | partialname::display | not applicable | about a type of the crate |
| tests/refs/main.rs | partialname::join | not applicable | about a type of the crate |
| tests/refs/namespace.rs | expand::backslashes_are_no_component_separators_and_invalid | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/namespace.rs | expand::bare_slashes_are_not_allowed | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/namespace.rs | expand::components_end_with_trailing_slash_to_help_with_prefix_stripping | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/namespace.rs | expand::each_component_expands_to_the_namespace_prefix_individually | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/namespace.rs | expand::empty_namespaces_are_not_allowed | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/namespace.rs | expand::repeated_slashes_are_invalid | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/namespace.rs | expand::trailing_slashes_are_not_allowed | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/namespace.rs | into_namespaced_prefix | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/packed/find.rs | a_lock_file_would_not_be_a_valid_partial_name | translated | `suite/refstore` lookup, packed |
| tests/refs/packed/find.rs | all_iterable_refs_can_be_found | translated | `suite/refstore` lookup, packed |
| tests/refs/packed/find.rs | binary_search_a_name_past_the_end_of_the_packed_refs_file | translated | `suite/refstore` lookup, packed |
| tests/refs/packed/find.rs | capitalized_branch | translated | `suite/refstore` lookup, packed |
| tests/refs/packed/find.rs | find_packed_refs_with_peeled_items_and_full_or_partial_names | translated | `suite/refstore` lookup, packed |
| tests/refs/packed/find.rs | find_speed | not applicable | a measurement, without a result to compare |
| tests/refs/packed/find.rs | invalid_refs_within_a_file_do_not_lead_to_incorrect_results | translated | `suite/refstore` packed, damaged |
| tests/refs/packed/find.rs | partial_name_to_full_name_conversion_rules_are_applied | translated | `suite/refstore` lookup, packed |
| tests/refs/packed/iter.rs | broken_ref_doesnt_end_the_iteration | translated | `suite/refstore` packed, damaged |
| tests/refs/packed/iter.rs | empty | translated | `suite/refstore` packed: an empty file, only the head; lookup without `packed-refs` |
| tests/refs/packed/iter.rs | error_metadata_counts_peeled_lines_and_retains_unterminated_input | translated | `suite/refstore` packed, damaged |
| tests/refs/packed/iter.rs | invalid_header_has_one_classified_diagnostic | translated | `suite/refstore` damaged: heads |
| tests/refs/packed/iter.rs | iter_prefix | translated | `suite/refstore` lookup, packed |
| tests/refs/packed/iter.rs | packed_refs_with_header | translated | `suite/refstore` packed: heads |
| tests/refs/packed/iter.rs | packed_refs_without_header | translated | `suite/refstore` packed: heads |
| tests/refs/packed/iter.rs | performance | not applicable | a measurement, without a result to compare |
| tests/refs/packed/open.rs | bogus_content_triggers_an_error | translated | `suite/refstore` packed, damaged |
| tests/refs/packed/open.rs | cached_snapshot_is_reused_until_the_file_is_replaced | covered | `suite/refs` races: each command reads the file anew |
| tests/refs/packed/open.rs | empty_buffers_should_not_exist_but_are_fine_to_open | translated | `suite/refstore` packed: an empty file, only the head; lookup without `packed-refs` |
| tests/refs/packed/open.rs | opening_without_a_sorted_trait_preserves_record_bytes | translated | `suite/refstore` packed: heads |
| tests/refs/packed/open.rs | sorted_buffer_works | translated | `suite/refstore` packed: heads |
| tests/refs/packed/open.rs | unsorted_buffers_or_those_without_a_header_can_be_opened_and_searched | translated | `suite/refstore` packed: heads |
| tests/refs/reference.rs | strip_namespace | translated | `suite/refstore` refusals: bgit has no namespaces |
| tests/refs/transaction.rs | refedit::constructors_apply_common_defaults | not applicable | about a type of the crate |
| tests/refs/transaction.rs | refedit_ext::preprocessing_checks_duplicates_after_splits | covered | `suite/refs` scenarios: same ref twice, write HEAD and its branch |
| tests/refs/transaction.rs | refedit_ext::reject_duplicates | covered | `suite/refs` scenarios: same ref twice, write HEAD and its branch |
| tests/refs/transaction.rs | refedit_ext::splitting::empty_inputs_are_ok | covered | `suite/refs` scenarios: write through HEAD, no-deref option, chain through HEAD |
| tests/refs/transaction.rs | refedit_ext::splitting::non_symbolic_refs_are_ignored_or_if_the_deref_flag_is_not_set | covered | `suite/refs` scenarios: write through HEAD, no-deref option, chain through HEAD |
| tests/refs/transaction.rs | refedit_ext::splitting::symbolic_refs_are_split_into_referents_handling_the_reflog_and_previous_values_recursively | covered | `suite/refs` scenarios: write through HEAD, no-deref option, chain through HEAD |
| tests/refs/transaction.rs | refedit_ext::splitting::symbolic_refs_cycles_are_handled_gracefully | covered | `suite/refs` scenarios: loop |
| tests/threaded.rs | is_send_and_sync | not applicable | about a type of the crate |
| tests/transaction_fd_limit.rs | large_transactions_hold_a_constant_number_of_file_descriptors | translated | `suite/refstore` many |

Where git and gitoxide differ, or git is no model:

- gitoxide returns a damaged line of `packed-refs` as an error of that line. git ends the command, but only if it comes to the line, and that depends on its binary search. bgit may fail where git does not come to the line, and never gives another answer (section damaged).
- gitoxide has a kind of its own for `ref: refs/heads/.invalid`, which stands in repositories with reftable. For git it is a broken ref, and for bgit too; the format in the configuration is what makes bgit say `unsupported:`.
- gitoxide does not write the reflog of HEAD when the branch it leads to changes. git and bgit do.
- git can make refs with names that Windows does not have; gitoxide refuses them with an option.
- git follows five symbolic refs. gitoxide has the same limit, but peels in one call.
- `packed-refs` without the word `peeled` in its head: git writes a tag anew without what it stands for, and `# pack-refs with: peeled fully-peeled` above it. bgit looks that up.
- Between a deletion and the next entry of a reflog there is a gap: `main@{1}` is then the new value of the entry before (section gaps).
