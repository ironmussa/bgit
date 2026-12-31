# Tests of gix-odb

The tests of the crate `gix-odb` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/store_impls/dynamic/find.rs | tests::local_pack_entries_do_not_lock_shared_retention | not applicable | locks between threads of a Rust interface |
| src/store_impls/dynamic/find.rs | tests::stable_handles_retain_one_lookup_per_multi_index | not applicable | how handles of a Rust interface hold on to files |
| src/store_impls/dynamic/find.rs | tests::warm_stable_lookups_do_not_lock_retention | not applicable | locks between threads of a Rust interface |
| src/store_impls/dynamic/load_index.rs | tests::a_vacant_recorded_slot_can_be_reconciled | not applicable | the table of slots in gitoxide's store; bgit has none |
| src/store_impls/dynamic/load_index.rs | tests::shared_refresh_preserves_error_details | not applicable | how the error of a Rust interface is shared |
| src/store_impls/dynamic/load_one.rs | tests::exhausted_pack_ids_do_not_wrap | not applicable | the numbers that gitoxide gives to packs |
| src/store_impls/dynamic/types.rs | tests::cloned_load_errors_have_the_original_io_error_as_immediate_source | not applicable | how the error of a Rust interface is shared |
| src/store_impls/dynamic/types.rs | tests::replacement_during_failed_load_is_retried | translated | `suite/stores` changing: `damaged index is replaced` |
| src/store_impls/dynamic/types.rs | tests::transient_io_failures_are_retried_without_content_changes | translated | `suite/stores` changing: `pack comes back` |
| src/store_impls/dynamic/types.rs | tests::unchanged_load_failures_are_not_retried | translated | `suite/stores` changing: `damaged index stays, another pack comes`. git and bgit do look again, and the result is the same |
| tests/odb/alternate.rs | alternates_reachable_on_multiple_paths_are_not_a_cycle | translated | `suite/stores` alternates: `one by two ways` |
| tests/odb/alternate.rs | circular_alternates_are_detected_with_relative_paths | translated | `suite/stores` alternates: `circle`. git takes each store once and goes on, and so does bgit; gitoxide fails |
| tests/odb/alternate.rs | cycles_between_alternates_also_listed_by_the_root_are_detected | translated | `suite/stores` alternates: `circle of two that the first names` |
| tests/odb/alternate.rs | nested_rooted_alternates_use_the_current_drive | not applicable | only for Windows |
| tests/odb/alternate.rs | no_alternate_in_first_objects_dir | translated | `suite/stores` alternates: `nothing` |
| tests/odb/alternate.rs | parse::a_properly_quoted_path_is_unquoted | translated | `suite/stores` alternates: `quoted`, `quoted tab`, `quoted octal` |
| tests/odb/alternate.rs | parse::a_quote_that_is_never_closed_is_used_as_a_literal_path | translated | `suite/stores` alternates: `quotes never closed` |
| tests/odb/alternate.rs | parse::a_quoted_path_may_contain_the_line_separator | translated | `suite/stores` alternates: `quoted line end` |
| tests/odb/alternate.rs | single_link_with_comment_before_path_and_ansi_c_escape | translated | `suite/stores` alternates: `comment` |
| tests/odb/error.rs | corrupt_single_pack_offsets_are_propagated | translated | `suite/packs` damaged: `place far behind`, `place above 4 GB` |
| tests/odb/error.rs | delta_lookup_distinguishes_missing_bases_from_recursion_limits | translated | `suite/packs` deltas: `no base`; `suite/packs` circles |
| tests/odb/error.rs | disappearing_loose_objects_keep_retryable_diagnostics | translated | `suite/stores` loose: `a link to nothing` |
| tests/odb/error.rs | healthy_indices_remain_searchable_after_index_load_failures | translated | `suite/packs` indexes: each case has a sound pack beside the damaged index |
| tests/odb/error.rs | in_pack_ref_delta_preserves_malformed_base_entry | translated | `suite/packs` damaged: `kind 0`, `delta for a longer base` |
| tests/odb/error.rs | memory_presence_checks_preserve_index_load_errors | not applicable | objects that are kept in memory only; no command of git has them |
| tests/odb/error.rs | multi_index_invalid_large_offset_reference | translated | `suite/packs` midx: `place out of the table` |
| tests/odb/error.rs | multi_index_invalid_pack_reference | translated | `suite/packs` midx: `pack out of the list` |
| tests/odb/error.rs | multi_index_pack_generation_invalid_large_offset_reference | translated | `suite/packs` midx: `place out of the table`. bgit takes the place from the index of the pack |
| tests/odb/error.rs | multi_index_pack_generation_invalid_pack_reference | translated | `suite/packs` midx: `pack far out of the list`. bgit takes the place from the index of the pack |
| tests/odb/error.rs | multi_index_ref_delta_preserves_corrupt_base_lookup | translated | `suite/packs` midx: `wrong place` |
| tests/odb/error.rs | newly_published_sources_are_discovered_after_index_load_failures | translated | `suite/stores` changing: `damaged index stays, another pack comes`, `alternate comes` |
| tests/odb/error.rs | pack_location_preserves_native_load_errors | not applicable | the error of a Rust interface that gives places in packs |
| tests/odb/error.rs | pack_location_respects_decode_limits | not applicable | limits of memory that the caller sets; git's commands have none for this |
| tests/odb/error.rs | pack_lookup_preserves_index_load_errors | translated | `suite/packs` indexes: `cut by one`, `5 bytes`, `empty`; `suite/stores` alternates: `itself, as a dot` |
| tests/odb/error.rs | pack_lookup_unavailable_is_not_an_error | translated | `suite/stores` changing: `folder of packs comes late` |
| tests/odb/error.rs | repaired_indices_are_retried_after_unchanged_index_failures | translated | `suite/stores` changing: `damaged index is mended` |
| tests/odb/error.rs | write_failures_preserve_custom_sources_and_metadata | not applicable | the fault of a reader that the caller gives |
| tests/odb/find.rs | into_arc_restarts_the_decoded_pack_cache | not applicable | a cache behind a Rust interface |
| tests/odb/find.rs | loose_object | translated | `suite/stores` loose: `sound` |
| tests/odb/find.rs | pack_object | translated | `suite/packs` deltas: `all kinds` |
| tests/odb/header.rs | loose_object | translated | `suite/stores` loose: `sound`, with `cat-file -t` and `-s` |
| tests/odb/header.rs | pack_object | translated | `suite/packs` deltas: `all kinds`, with `cat-file -t` and `-s` |
| tests/odb/memory.rs | storage_pack_lookups | not applicable | objects that are kept in memory only; no command of git has them |
| tests/odb/memory.rs | with_memory | not applicable | objects that are kept in memory only; no command of git has them |
| tests/odb/memory.rs | with_memory_trusts_known_id | not applicable | objects that are kept in memory only; no command of git has them |
| tests/odb/memory.rs | without_memory | not applicable | objects that are kept in memory only; no command of git has them |
| tests/odb/memory.rs | without_memory_forwards_known_id_writes | not applicable | objects that are kept in memory only; no command of git has them |
| tests/odb/regression.rs | repo_with_small_packs::all_packed_objects_can_be_found | translated | `suite/stores` changing: `many new packs` |
| tests/odb/sink.rs | write | covered | `suite/write`: `hash-object` without `-w` |
| tests/odb/store/compound.rs | locate::loose_object | translated | `suite/stores` loose: `sound` |
| tests/odb/store/compound.rs | locate::pack_object | translated | `suite/packs` deltas: `all kinds` |
| tests/odb/store/dynamic.rs | a_hit_moves_its_index_to_the_front_and_keeps_the_others_in_order | not applicable | the order in which indexes are searched; it shows in no result |
| tests/odb/store/dynamic.rs | a_reader_open_before_fetch_can_resolve_the_updated_remote_ref | translated | `suite/stores` changing: `new pack` |
| tests/odb/store/dynamic.rs | a_ref_delta_header_keeps_its_pack_after_loading_the_base | translated | `suite/packs` deltas: `base in another pack` |
| tests/odb/store/dynamic.rs | a_ref_delta_lookup_keeps_its_pack_after_loading_the_base | translated | `suite/packs` deltas: `base in another pack` |
| tests/odb/store/dynamic.rs | alternate_dbs_query | translated | `suite/stores` alternates: `nested, relative`, `way over a missing folder` |
| tests/odb/store/dynamic.rs | an_object_in_a_pack_moved_by_an_external_process_can_be_found_from_a_stale_handle | translated | `suite/stores` changing: `many packs become one`, `other pack with the same objects` |
| tests/odb/store/dynamic.rs | auto_refresh_with_and_without_id_stability | translated | `suite/stores` changing: `new pack`, `pack goes while it is open` |
| tests/odb/store/dynamic.rs | contains | translated | `suite/stores` changing: `new loose object`, `new pack` |
| tests/odb/store/dynamic.rs | contains_for_write_does_not_refresh | not applicable | a rule of a Rust interface: a writer there may miss a new pack. bgit looks for it, and finds the object |
| tests/odb/store/dynamic.rs | conversion_preserves_pack_location_access | not applicable | only how a Rust value is turned into another |
| tests/odb/store/dynamic.rs | decode_limits_are_configurable_and_default_to_none | not applicable | limits of memory that the caller sets; git's commands have none for this |
| tests/odb/store/dynamic.rs | disambiguate_prefix::no_work_is_done_for_unambiguous_potential_prefixes | not applicable | how much work is done; the result is that of the other cases |
| tests/odb/store/dynamic.rs | disambiguate_prefix::returns_disambiguated_prefixes_when_needed | translated | `suite/stores` prefixes: `rev-parse --short` |
| tests/odb/store/dynamic.rs | disambiguate_prefix::returns_none_if_id_does_not_exist | translated | `suite/stores` prefixes: `rev-parse --short` of an id that is not there |
| tests/odb/store/dynamic.rs | disambiguate_prefix::unambiguous_hex_lengths_yield_prefixes_of_exactly_the_given_length | translated | `suite/stores` prefixes: `rev-parse --short=N` |
| tests/odb/store/dynamic.rs | explicit_invalidation_recovers_a_failed_pack_in_a_retired_multi_index | not applicable | a function of a Rust interface that forgets files; what git does by itself: `suite/stores` changing |
| tests/odb/store/dynamic.rs | explicit_invalidation_retries_repairs_with_unchanged_metadata | not applicable | a function of a Rust interface that forgets files; what git does by itself: `suite/stores` changing |
| tests/odb/store/dynamic.rs | iter::iteration_ordering_is_effective | translated | `suite/stores` prefixes: `cat-file --batch-all-objects`, also `--unordered` |
| tests/odb/store/dynamic.rs | iterate_over_a_bunch_of_loose_and_packed_objects | translated | `suite/stores` prefixes: `cat-file --batch-all-objects` of loose and packed objects |
| tests/odb/store/dynamic.rs | lookup | translated | `suite/stores` changing: `multi-pack-index over some packs` |
| tests/odb/store/dynamic.rs | lookup_prefix::iterable_objects_can_be_looked_up_with_varying_prefix_lengths | translated | `suite/stores` prefixes; `suite/packs` indexes: `ids spread` |
| tests/odb/store/dynamic.rs | lookup_prefix::mixed_packed_and_loose_ambiguity_matches_git | translated | `suite/stores` prefixes: `dead`, `dead01`, `cafe` |
| tests/odb/store/dynamic.rs | lookup_prefix::returns_none_for_prefixes_without_any_match | translated | `suite/stores` prefixes: `dead03`, `1234` |
| tests/odb/store/dynamic.rs | lookup_prefix::returns_some_err_for_prefixes_with_more_than_one_match | translated | `suite/stores` prefixes: `dead`, `dead0` |
| tests/odb/store/dynamic.rs | missing_objects_triggers_everything_is_loaded | translated | `suite/stores` changing: `multi-pack-index over some packs` asks for one that is nowhere |
| tests/odb/store/dynamic.rs | multi_index_access | translated | `suite/packs` midx: `sound` |
| tests/odb/store/dynamic.rs | multi_index_keep_open | translated | `suite/stores` changing: `multi-pack-index is written again` |
| tests/odb/store/dynamic.rs | multi_index_pack_locations_after_lazy_loading | not applicable | places in packs that a Rust interface gives |
| tests/odb/store/dynamic.rs | object_replacement | covered | `suite/cli` replace, with and without `--no-replace-objects` |
| tests/odb/store/dynamic.rs | packed_object_count_causes_all_indices_to_be_loaded | covered | `suite/gc`: `count-objects -v` |
| tests/odb/store/dynamic.rs | sharing_changes_apply_to_open_databases_without_affecting_other_handles | not applicable | the settings of handles of a Rust interface |
| tests/odb/store/dynamic.rs | stable_locations_distinguish_packs_with_colliding_path_crcs | not applicable | the numbers that gitoxide gives to packs |
| tests/odb/store/dynamic.rs | unallocatable_initial_slot_count_is_an_error | not applicable | the table of slots in gitoxide's store; bgit has none |
| tests/odb/store/dynamic.rs | verify::integrity | covered | `suite/fsck`: loose and packed objects |
| tests/odb/store/dynamic.rs | write | covered | `suite/write`: `hash-object -w` |
| tests/odb/store/dynamic_scenarios.rs | a_failed_refresh_does_not_renew_the_freshness_window | not applicable | a time in which gitoxide does not look for new packs; git and bgit always look |
| tests/odb/store/dynamic_scenarios.rs | a_loaded_index_recovers_after_its_pack_and_index_are_republished | translated | `suite/stores` changing: `all packs go and come back` |
| tests/odb/store/dynamic_scenarios.rs | a_midx_rewrite_does_not_require_a_spare_slot | not applicable | the table of slots in gitoxide's store; bgit has none |
| tests/odb/store/dynamic_scenarios.rs | a_midx_rewrite_does_not_reuse_a_stable_standalone_pack_id | not applicable | the numbers that gitoxide gives to packs |
| tests/odb/store/dynamic_scenarios.rs | a_missing_index_recovers_without_an_mtime_change | translated | `suite/stores` changing: `index comes back, and the folder has its old time` |
| tests/odb/store/dynamic_scenarios.rs | a_missing_known_pack_bypasses_the_refresh_deadline | not applicable | a time in which gitoxide does not look for new packs; git and bgit always look |
| tests/odb/store/dynamic_scenarios.rs | a_multi_index_can_replace_a_standalone_index_in_the_same_slot | translated | `suite/stores` changing: `multi-pack-index comes` |
| tests/odb/store/dynamic_scenarios.rs | a_multi_index_subset_and_standalone_index_use_their_own_packs | translated | `suite/stores` changing: `multi-pack-index over some packs` |
| tests/odb/store/dynamic_scenarios.rs | a_multi_index_with_a_missing_pack_does_not_refresh_forever | translated | `suite/stores` changing: `multi-pack-index over a pack that is gone` |
| tests/odb/store/dynamic_scenarios.rs | a_pack_missing_on_first_access_is_shared_and_recovers | translated | `suite/stores` changing: `pack comes back` |
| tests/odb/store/dynamic_scenarios.rs | a_stable_location_keeps_a_deleted_midx_pack_available_across_refresh | translated | `suite/stores` changing: `pack goes while it is open` |
| tests/odb/store/dynamic_scenarios.rs | alternates_can_change_while_handles_are_alive | translated | `suite/stores` changing: `alternate comes`, `alternate gets another` |
| tests/odb/store/dynamic_scenarios.rs | copied_stores_preserve_slot_growth_policy | not applicable | the table of slots in gitoxide's store; bgit has none |
| tests/odb/store/dynamic_scenarios.rs | disk_sized_slots_can_grow_beyond_the_opening_estimate | translated | `suite/stores` changing: `many new packs` |
| tests/odb/store/dynamic_scenarios.rs | failed_initial_scan_stays_visible_until_initialization_succeeds | not applicable | the table of slots in gitoxide's store; bgit has none |
| tests/odb/store/dynamic_scenarios.rs | fixture_actions_build_a_valid_odb_from_empty | not applicable | checks the tools of these tests |
| tests/odb/store/dynamic_scenarios.rs | growable_slots_expand_without_invalidating_existing_handles | translated | `suite/stores` changing: `many new packs` |
| tests/odb/store/dynamic_scenarios.rs | independent_stable_handles_resolve_live_pack_locations | not applicable | places in packs that a Rust interface gives |
| tests/odb/store/dynamic_scenarios.rs | integrity_verification_accepts_older_unchanged_slots | covered | `suite/gc`: `fsck` by git after each run |
| tests/odb/store/dynamic_scenarios.rs | iteration_objects_are_readable_after_an_unchanged_index_gets_its_pack_back | translated | `suite/stores` changing: `pack comes back` |
| tests/odb/store/dynamic_scenarios.rs | making_a_stale_handle_stable_discards_invalid_pack_ids | not applicable | the settings of handles of a Rust interface |
| tests/odb/store/dynamic_scenarios.rs | malformed_index_can_be_restored_for_an_existing_handle | translated | `suite/stores` changing: `damaged index is mended` |
| tests/odb/store/dynamic_scenarios.rs | newly_published_packs_bypass_the_refresh_deadline | translated | `suite/stores` changing: `three new packs, one by one` |
| tests/odb/store/dynamic_scenarios.rs | pack_generation_copies_entries_retained_by_the_counting_clone | covered | `suite/gc` race: packs are written while others pack anew and prune |
| tests/odb/store/dynamic_scenarios.rs | refresh_after_duration_is_shared_by_handles_until_the_deadline | not applicable | a time in which gitoxide does not look for new packs; git and bgit always look |
| tests/odb/store/dynamic_scenarios.rs | slot_exhaustion_during_midx_rewrite_keeps_the_loaded_pack_usable | not applicable | the table of slots in gitoxide's store; bgit has none |
| tests/odb/store/dynamic_scenarios.rs | slot_exhaustion_keeps_the_loaded_pack_usable | not applicable | the table of slots in gitoxide's store; bgit has none |
| tests/odb/store/dynamic_scenarios.rs | stale_handles_follow_multi_index_rewrites | translated | `suite/stores` changing: `multi-pack-index is written again`, `multi-pack-index goes` |
| tests/odb/store/dynamic_scenarios.rs | stale_handles_interleave_pack_publication_and_removal | translated | `suite/stores` changing: `packs become one, twice` |
| tests/odb/store/linked.rs | init::a_db_without_alternates | translated | `suite/stores` alternates: `nothing` |
| tests/odb/store/linked.rs | init::has_packs | translated | `suite/stores` alternates: `packs` |
| tests/odb/store/linked.rs | init::multiple_linked_repositories_via_alternates | translated | `suite/stores` alternates: `two`, `nested` |
| tests/odb/store/linked.rs | iter::a_bunch_of_loose_and_packed_objects | translated | `suite/stores` prefixes: `cat-file --batch-all-objects` of loose and packed objects |
| tests/odb/store/linked.rs | locate::loose_object | translated | `suite/stores` alternates: `plain` |
| tests/odb/store/linked.rs | locate::pack_object | translated | `suite/stores` alternates: `packs` |
| tests/odb/store/loose.rs | contains::iterable_objects_are_contained | translated | `suite/stores` loose: `sound`, with `cat-file -e` |
| tests/odb/store/loose.rs | find::blob | translated | `suite/stores` loose: `sound` |
| tests/odb/store/loose.rs | find::blob_big | translated | `suite/stores` loose: `1.3 MB` |
| tests/odb/store/loose.rs | find::blob_data | translated | `suite/stores` loose: `sound` |
| tests/odb/store/loose.rs | find::blob_not_existing | translated | `suite/stores` prefixes: `1234` |
| tests/odb/store/loose.rs | find::commit | covered | `suite/objects` commits, tags and trees: all are loose |
| tests/odb/store/loose.rs | find::completed_object_size_is_validated_before_allocation | translated | `suite/stores` loose: `1 MB of nothing`, `size of 64 bits` |
| tests/odb/store/loose.rs | find::decode_workspace_limit_is_checked_before_reserving | not applicable | limits of memory that the caller sets; git's commands have none for this |
| tests/odb/store/loose.rs | find::header::all | covered | `suite/objects` headers, with `cat-file -t` and `-s` |
| tests/odb/store/loose.rs | find::header::existing | covered | `suite/objects` headers, with `cat-file -t` and `-s` |
| tests/odb/store/loose.rs | find::header::non_existing | translated | `suite/stores` prefixes: `1234`, with `cat-file -t` |
| tests/odb/store/loose.rs | find::invalid_object_does_not_trigger_panics | translated | `suite/stores` loose: `empty file`, also with `fsck` |
| tests/odb/store/loose.rs | find::loose_object_stream_validation | translated | `suite/stores` loose: `no sum`, `one byte behind`, `shorter by one`, `longer`, `size of 64 bits` |
| tests/odb/store/loose.rs | find::tag | covered | `suite/objects` commits, tags and trees: all are loose |
| tests/odb/store/loose.rs | find::tree | covered | `suite/objects` commits, tags and trees: all are loose |
| tests/odb/store/loose.rs | iter | translated | `suite/stores` loose: `other names beside them` |
| tests/odb/store/loose.rs | lookup_prefix::iterable_objects_can_be_looked_up_with_varying_prefix_lengths | translated | `suite/stores` prefixes: `face`, `dead0101` |
| tests/odb/store/loose.rs | lookup_prefix::parsed_prefixes_match_git_for_each_object_format | translated | `suite/stores` prefixes, also with `--sha256` |
| tests/odb/store/loose.rs | lookup_prefix::returns_none_for_prefixes_without_any_match | translated | `suite/stores` prefixes: `fac0` |
| tests/odb/store/loose.rs | lookup_prefix::returns_some_err_for_prefixes_with_more_than_one_match | translated | `suite/stores` prefixes: `dead0` |
| tests/odb/store/loose.rs | shared_object_permissions_match_git_after_umask | translated | `suite/stores` loose: `modes`, for the umask; bgit refuses core.sharedRepository as not supported (`suite/packs` stored) |
| tests/odb/store/loose.rs | verify_integrity | translated | `suite/stores` loose: `fsck` of all cases |
| tests/odb/store/loose.rs | write::collisions_do_not_cause_failure | translated | `suite/stores` loose: `written twice`, `two at once` |
| tests/odb/store/loose.rs | write::compression_level_is_respected | translated | `suite/stores` loose: `levels` |
| tests/odb/store/loose.rs | write::it_writes_objects_with_similar_permissions | translated | `suite/stores` loose: `modes` |
| tests/odb/store/loose.rs | write::read_and_write | covered | `suite/objects`: each object is written by git and by bgit |
| tests/threaded.rs | multi_threaded_access_will_not_panic | covered | `suite/pack` options, with one thread and with many; each opens the store |
| tests/threaded_dynamic_scenarios.rs | a_failed_pack_load_is_shared_and_recovers_after_replacement | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | a_handle_rechecks_its_snapshot_after_waiting_for_an_index_loader | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | a_handle_rechecks_its_uninitialized_snapshot_after_waiting_for_initialization | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | a_throttled_handle_rechecks_the_catalog_before_returning_a_miss | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | an_eligible_handle_reuses_a_refresh_that_finishes_before_it_requests_one | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | an_index_load_is_registered_before_its_slot_is_reserved | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | debug_hooks_coalesce_successful_refreshes | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | debug_hooks_coordinate_contending_failed_index_loaders | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | debug_hooks_share_refresh_errors_with_waiters | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | healthy_index_loads_do_not_block_independent_slots | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | invalidation_during_refresh_preserves_newly_published_packs | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | live_pack_locations_do_not_wait_for_unrelated_index_loads | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | multi_index_rewrite_during_refresh_publishes_one_current_state | translated | `suite/stores` changing: `multi-pack-index is written again` |
| tests/threaded_dynamic_scenarios.rs | pack_removal_during_loading_is_observed_by_all_waiters | covered | `suite/gc` race: packs go while others read |
| tests/threaded_dynamic_scenarios.rs | retired_multi_index_pack_errors_are_retried_by_all_lookup_kinds | translated | `suite/stores` changing: `multi-pack-index over a pack that is gone` |
| tests/threaded_dynamic_scenarios.rs | stable_location_remains_readable_while_slot_growth_is_published | not applicable | locks between threads of a Rust interface |
| tests/threaded_dynamic_scenarios.rs | stale_handles_mix_operations_after_pack_publication | translated | `suite/stores` changing: `new pack` |
