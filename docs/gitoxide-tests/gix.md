# Tests of gix

The tests of the crate `gix` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

`gix` is the top-level integration crate of gitoxide. Its 1229 tests exercise the `Repository` type and the operations built on all other crates. About a quarter of them belong to the `RepositoryMonitor` and `WorktreeStatusHandle` — a file-system notification daemon with inotify/kqueue/FSEvents, event debouncing, batch delivery, incremental status caching, and recovery from lost events — which bgit does not have (it computes status on demand). Those are `not applicable`. A further handful test Rust-specific concerns (memory layout, trait bounds, panic propagation, iterator drop, signal handling) with no git counterpart.

The rest, about 900 tests, cover git behaviour that bgit should handle: opening and discovering repositories, handling configuration and trust, init, clone, commit, tag, status, diff, merge, blame, clean, discard, worktrees (add, remove, relocate), branches (delete, protect), notes, submodules, revision parsing, remotes, and more. These say `translate`.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/config/cache/tests.rs | configuration_sources_obey_permissions_and_include_conditions | not applicable | gitoxide config cache source tracking and permission model; the include behavior is tested in `suite/configfile` |
| src/config/cache/tests.rs | configuration_sources_preserve_missing_and_empty_roots | not applicable | gitoxide config cache source_paths tracking API |
| src/config/cache/tests.rs | environment_include_conditions_are_resolved_separately | not applicable | gitoxide config cache isolation of environment includes; the includeIf hasconfig behavior is tested in `suite/configfile` |
| src/config/cache/tests.rs | optional_pattern_candidates_use_fallback_until_present | not applicable | gitoxide config cache :(optional) prefix handling API; the git behavior is tested in `suite/configfile` and `suite/attr` |
| src/config/cache/tests.rs | optional_pattern_sources_keep_configured_missing_paths_and_default_selection | not applicable | gitoxide config cache excludes_file/attribute_global_paths API |
| src/config/cache/tests.rs | optional_pattern_sources_preserve_permission_semantics | not applicable | gitoxide config cache permission model for XDG paths |
| src/config/mod.rs | key::tests::helpers_cover_key_value_and_environment_metadata | not applicable | gitoxide's config Key helper API for Rust |
| src/create.rs | tests::default_object_hash_matches_available_hash_support | not applicable | Rust feature flags for hash algorithm selection |
| src/id.rs | tests::size_of_oid | not applicable | Rust memory layout of Id<'_> |
| src/notify/asynchronous.rs | tests::abandoning_a_completed_worker_reply_drops_its_value_off_the_executor | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::common_stack_reaches_shared_views_and_main_private_state | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::coverage_only_uses_configuration_ignore_and_layout_dependencies | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::current_linked_stack_is_private_in_every_scope | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::dependencies_ignore_unrelated_metadata_and_foreign_stacks | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::dependencies_refresh_for_git_directories_and_their_ancestors | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::dependencies_survive_index_and_foreign_metadata_exclusions | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::dependency_classification_observes_configuration_and_table_backed_heads | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::fixture_layouts_keep_private_shared_and_foreign_metadata_separate | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::git_roots_and_layout_markers_request_rediscovery | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::loose_references_and_head_invalidate_their_dependencies | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::main_private_files_are_not_shared_with_linked_checkouts | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::operation_refs_files_and_directories_remain_distinct | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::recorded_dependencies_and_missing_ancestors_keep_their_kinds | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::registration_hints_include_foreign_table_backed_heads | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::shared_configuration_may_activate_an_existing_reference_backend | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::shared_reference_files_belong_to_the_parent | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::tables_use_native_case_folding_and_path_component_boundaries | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/classify.rs | tests::unrelated_paths_and_indexes_are_not_metadata_invalidations | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/excludes.rs | folded_keys_remain_sorted_and_unique_and_sparse_directories_lose_the_slash | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/recovery.rs | tests::recovery_deadlines_exclude_unrelated_verification_and_include_undiscovered_checkouts | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/status.rs | tests::retained_full_invalidation_consumes_only_batches_that_need_no_follow_up | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/status.rs | tests::returned_watches_keep_the_checkouts_opening_policy_until_coverage_ends | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/status.rs | tests::returned_watches_keep_unchecked_submodule_rules_after_service | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/status.rs | tests::selected_status_routes_only_its_checkout_scopes_and_releases_removed_targets | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | a_missing_initial_watch_does_not_prevent_other_subscriptions | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | additional_paths_keep_component_boundaries_debounce_and_loss_invalidations | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | all_coverage_classifies_literal_paths_without_inventory | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | all_coverage_reports_nested_git_topology_without_administrative_contents | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | all_worktrees_require_a_new_monitor_for_a_different_primary | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | all_worktrees_retry_backoff_covers_overdue_child_maintenance | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | all_worktrees_retry_backoff_covers_overdue_undiscovered_worktrees | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | all_worktrees_share_metadata_and_settle_without_reopening | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | an_index_rename_bypasses_batching_only_for_its_own_paths | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | application_ids_share_metadata_deadlines_without_inventing_git_changes | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | application_only_coverage_does_not_classify_git_dependencies | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | bare_main_without_checkout_recovers_undiscovered_registration | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | case_and_unicode_settings_apply_to_event_paths | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | checkout_selection_preserves_metadata_watches_and_only_replaces_affected_domains | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | child_maintenance_failure_and_same_layout_recovery_invalidate_only_that_child | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | dependency_classifier_ignores_unrelated_metadata | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | directory_changes_reuse_unaffected_recursive_subtrees | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | directory_lookup_hashes_components_and_resolves_case_collisions | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | directory_replacement_rebuilds_native_handles | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | disabled_checkout_coverage_retains_all_worktree_metadata_routing | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | disabling_worktree_only_releases_dependency_state | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | duplicate_path_hints_coalesce_independently_and_stay_unknown | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | existing_application_files_keep_their_native_path | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | file_scopes_are_literal_and_do_not_reopen_a_repository | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | filesystem_directory_inference_preserves_native_hints | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | head_changes_rediscover_branch_conditioned_dependencies | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | head_changes_refresh_coverage_with_unchanged_dependency_paths | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | idle_monitor_does_not_refresh_by_elapsed_time | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | ignored_file_events_are_filtered_before_scope_limits_and_status_publication | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | immediate_metadata_does_not_get_delayed_by_a_later_event | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | incomplete_worktrees_do_not_poison_the_shared_metadata_inventory | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | index_and_metadata_dependencies_are_separate | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | index_fingerprint_ignores_content_and_tracks_directory_topology | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | index_fingerprint_tracks_ignore_blob_ids | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | index_fingerprint_tracks_only_ignore_and_repository_entries | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | inventory_honors_nested_ignores_and_nested_repository_boundaries | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | inventory_rechecks_exclusions_and_rediscovers_only_reenabled_subtrees | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | linked_worktree_membership_reconciles_shallow_watches | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | literal_scopes_preserve_native_hints_and_both_rename_endpoints | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | manual_refresh_invalidates_all_caches_even_when_native_recovery_is_delayed | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | merging_changes_preserves_equal_hints_and_sticky_conflicts | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | metadata_classifier_separates_linked_worktrees_and_ignores_housekeeping | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | metadata_debounce_has_a_maximum_latency | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | metadata_inventory_limits_linked_worktrees_to_administrative_roots | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | metadata_inventory_reports_unreadable_worktree_membership | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | metadata_only_all_worktree_maintenance_never_reads_checkout_indexes | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | metadata_watches_exclude_ancestors_and_external_configuration | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | missing_dependencies_follow_the_nearest_existing_ancestor | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | native_errors_count_discarded_registrations | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | native_events_share_the_configured_scope_limits_until_publication | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | pathless_events_and_lost_coverage_invalidate_conservatively | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | pending_diagnostics_survive_metadata_debounce | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | physical_roots_and_config_symlink_replacements_are_both_observed | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | pooled_loss_recovers_metadata_and_checkout_together | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | pooled_worktrees_recheck_ignores_changed_during_registration | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | published_scopes_are_ordered_by_path_bytes | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | reopening_failures_keep_invalidations_and_retry_deadlines | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | repeated_loss_recovers_at_a_fixed_deadline_without_delaying_other_streams | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | retargeting_an_external_ignore_watch_invalidates_ignores_only | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | scope_memory_is_bounded | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | shallow_verification_revisits_only_new_subtrees | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | shared_metadata_loss_throttles_all_checkouts_but_not_forced_recovery | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | special_worktree_files_request_the_correct_refresh | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | stale_worktree_registration_retries_do_not_invalidate_healthy_checkouts | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | startup_verifies_registration_once_and_unchanged_sets_are_stable | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | unicode_and_case_aliases_use_the_native_physical_root_without_precomposition | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | untyped_worktree_writes_identify_files_without_narrowing_missing_paths | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | widened_scopes_do_not_claim_native_events_on_the_parent | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | worktree_batches_do_not_follow_retargeted_checkouts | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | worktree_batches_publish_the_first_change_and_keep_a_fixed_deadline | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | worktree_batches_with_full_scope_cover_new_watches | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | worktree_only_failures_and_manual_refresh_publish_no_metadata | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/notify/tests.rs | worktree_replace_failure_invalidates_coverage_despite_latched_maintenance_failure | not applicable | gitoxide's RepositoryMonitor: a file-system notification daemon; bgit has no daemon |
| src/open/mod.rs | tests::copying_for_another_repository_clears_repository_specific_state | not applicable | gitoxide's internal Repository clone/copy semantics for Rust |
| src/open/mod.rs | tests::retained_bare_submodule_checkout_is_used_for_safe_directory_checks | not applicable | gitoxide retain_inferred_worktree_when_bare API for safe.directory checking |
| src/open/repository.rs | rooted_core_worktree_uses_the_current_drive | not applicable | Windows drive letter handling for core.worktree |
| src/remote/connection/fetch/update_refs/tests.rs | update::checked_out_branches_in_worktrees_are_rejected_with_additional_information | translated | `suite/remote` refs fetched: "into the branch here", "into a branch of a worktree", "into one of a worktree in another", "into one of a worktree that is gone", "into one of a locked worktree" |
| src/remote/connection/fetch/update_refs/tests.rs | update::corrupt_source_object_offsets_are_not_object_absence | covered | `suite/packs` damaged: "place far behind", "place above 4 GB" damage the offsets of an index; commands stop and do not take the object for missing |
| src/remote/connection/fetch/update_refs/tests.rs | update::fast_forwards_are_called_out_even_if_force_is_given | covered | `suite/remote` fetch: new commits come through the forced default refspec `+refs/heads/*`, output and reflogs compared |
| src/remote/connection/fetch/update_refs/tests.rs | update::incomplete_linked_worktrees_without_a_head_are_ignored | translated | `suite/remote` refs fetched: "a worktree without HEAD", "a locked one without HEAD", "a worktree without HEAD, elsewhere" |
| src/remote/connection/fetch/update_refs/tests.rs | update::local_direct_refs_are_written_with_symbolic_ones | translated | `suite/remote` refs fetched: "one that leads to another, over a branch", "HEAD to a new name" |
| src/remote/connection/fetch/update_refs/tests.rs | update::local_symbolic_refs_can_be_overwritten | translated | `suite/remote` refs fetched: "over one that leads to a branch", "back, over one that leads to a branch", "forced, over one that leads to a branch", "over one that leads to nothing" |
| src/remote/connection/fetch/update_refs/tests.rs | update::malformed_commits_cannot_force_reference_updates | translated | `suite/remote` damaged refs: "over a malformed commit"; git and bgit both stop and leave the ref |
| src/remote/connection/fetch/update_refs/tests.rs | update::non_commit_targets_can_still_be_updated | translated | `suite/remote` refs fetched: "a blob over a commit", "a commit over a blob", "a blob to a branch", "a tag to a branch" |
| src/remote/connection/fetch/update_refs/tests.rs | update::non_fast_forward_is_rejected_but_appears_to_be_fast_forward_in_dryrun_mode | translated | `suite/remote` refs fetched: "back", "back, forced", "forward", "a tag that is another" |
| src/remote/connection/fetch/update_refs/tests.rs | update::non_fast_forward_is_rejected_if_dry_run_is_disabled | covered | `suite/remote` fetch: non-ff rejected, +forced accepted |
| src/remote/connection/fetch/update_refs/tests.rs | update::remote_refs_cannot_map_to_local_head | translated | `suite/remote` refs fetched: "to HEAD"; git writes `refs/heads/HEAD`, unlike gix |
| src/remote/connection/fetch/update_refs/tests.rs | update::remote_symbolic_refs_are_peeled_even_if_their_target_is_mapped | translated | `suite/remote` refs fetched: "HEAD and its branch", "one that leads to another" |
| src/remote/connection/fetch/update_refs/tests.rs | update::remote_symbolic_refs_can_always_be_set_as_there_is_no_scenario_where_it_could_be_nonexisting_and_rejected | translated | `suite/remote` refs fetched: "one that leads to another", "HEAD to a new name" |
| src/remote/connection/fetch/update_refs/tests.rs | update::remote_symbolic_refs_with_locally_unavailable_target_dont_overwrite_valid_local_branches | translated | `suite/remote` refs fetched: "one that leads to another, over a branch", "one that leads to nothing, over a branch" |
| src/remote/connection/fetch/update_refs/tests.rs | update::remote_symbolic_refs_with_locally_unavailable_target_result_in_valid_peeled_branches | translated | `suite/remote` refs fetched: "one that leads to another", "HEAD to a new name" |
| src/remote/connection/fetch/update_refs/tests.rs | update::symbolic_tags_with_malformed_referents_are_not_unborn | translated | `suite/remote` damaged refs: "a tag that leads to a malformed one"; git and bgit both stop and leave the ref |
| src/remote/connection/fetch/update_refs/tests.rs | update::symbolic_tags_with_missing_objects_are_not_unborn | translated | `suite/remote` damaged refs: "a tag that leads to one whose object is gone"; git and bgit both stop and leave the ref |
| src/remote/connection/fetch/update_refs/tests.rs | update::unborn_remote_branches_can_be_created_locally_if_they_are_new | translated | `suite/remote` refs fetched: "one that leads to nothing", "unborn on the other side"; git says that it cannot find the ref and makes nothing |
| src/remote/connection/fetch/update_refs/tests.rs | update::unborn_remote_branches_can_update_local_unborn_branches | translated | `suite/remote` refs fetched: "unborn on the other side, HEAD:refs/heads/ls" |
| src/remote/connection/fetch/update_refs/tests.rs | update::unborn_remote_refs_dont_overwrite_valid_local_refs | translated | `suite/remote` refs fetched: "unborn on the other side, HEAD:refs/heads/old", "one that leads to nothing, over a branch" |
| src/remote/connection/fetch/update_refs/tests.rs | update::various_valid_updates | covered | `suite/remote` fetch: fast-forward, forced tag, rejected non-ff, checked-out branch, all compared with git |
| src/remote/name.rs | tests::remote_tracking_ref_preserves_bytes_and_supports_namespace_prefixes | not applicable | pure internal string assembly for refs/remotes/<remote>/<suffix>; tested end-to-end in `suite/remote` fetch and `suite/net` clone |
| src/remote/url/scheme_permission.rs | tests::allow_protocol_overrides_all_other_policy | covered | `suite/remote` push: GIT_ALLOW_PROTOCOL as `ssh:https` and `file`, with protocol.file.allow=always |
| src/remote/url/scheme_permission.rs | tests::helper_forms_use_the_transport_name_for_permissions | not applicable | bgit runs no remote helpers; `foo::x`, `file::x` and `ext::x` are refused whatever the settings allow, tested by `suite/remote` gates |
| src/remote/url/scheme_permission.rs | tests::legacy_protocol_names_are_canonical | translated | `suite/remote` gates: "an old section", "an old section before another name", "another name", with the transport `file` |
| src/remote/url/scheme_permission.rs | tests::the_file_transport_defaults_to_the_user_policy | translated | `suite/remote` gates: "nothing" and "user" with GIT_PROTOCOL_FROM_USER 0, 1, false and not set |
| src/remote/url/scheme_permission.rs | tests::unknown_helpers_default_to_user_while_ext_remains_denied | not applicable | bgit runs no remote helpers; `foo::x`, `file::x` and `ext::x` are refused whatever the settings allow, tested by `suite/remote` gates |
| src/status/collect/tests.rs | cancellation_returns_no_partial_snapshot_and_allows_retry | not applicable | Rust iterator collection API for the status monitor |
| src/status/collect/tests.rs | nested_submodule_changes_are_fully_collected_synchronously | not applicable | Rust iterator collection API for the status monitor |
| src/status/collect/tests.rs | submodule_collection_observes_its_callers_borrowed_interrupt | not applicable | Rust iterator collection API for the status monitor |
| src/status/collect/tests.rs | synchronous_collection_matches_fully_drained_iterators | not applicable | Rust iterator collection API for the status monitor |
| src/status/collect/tests.rs | synchronous_submodule_status_preserves_repository_open_options | not applicable | Rust iterator collection API for the status monitor |
| src/status/monitor/index.rs | tests::additions_deletions_and_content_changes_are_exact | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::compact_tree_streams_all_leaf_modes_and_raw_paths | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::conflict_stages_are_not_discarded | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::every_stat_field_is_preserved_without_staged_invalidation | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::invalid_input_and_cancellation_do_not_produce_a_baseline | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::modes_and_flags_invalidate_status | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::only_identical_paths_share_storage_across_index_versions | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::paths_preserve_bytes_and_share_long_prefixes | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::representative_paths_retain_less_than_two_thirds_of_a_native_index | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::sha256_preserves_the_entire_object_id | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::storage_flags_do_not_invalidate_status_or_change_the_baseline | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/index.rs | tests::timestamp_changes_refresh_only_changed_racy_classifications | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | cached_head_tree_rechecks_path_protection_from_fresh_repositories | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | cached_tree_keeps_rewrite_sources_across_path_buffer_reuse | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | captured_head_tree_is_stable_after_reference_moves | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | checkout_coverage_controls_submodule_watches_and_refresh_deadlines | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | child_recovery_remains_visible_between_bounded_service_rounds | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | child_service_is_fair_bounded_and_does_not_postpone_an_idle_deadline | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | collapsed_untracked_scopes_expand_to_their_top_level_ancestor | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | descendant_scope_mapping_is_component_aware | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | equal_items_still_report_content_refresh_coverage | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | failed_child_preparation_preserves_the_previous_watch_topology | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | failed_refresh_does_not_publish_a_new_head_tree_index | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | failures_and_interruptions_preserve_snapshot_and_pending_work | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | full_and_scoped_snapshots_match_fresh_status | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | head_tree_index_is_reused_until_tree_or_configuration_changes | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | ignored_nested_targets_remain_ignored_during_scoped_refresh | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | initialized_submodules_are_live_recursive_and_obey_ignore_modes | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | invalidation_bounds_and_literal_scopes_are_preserved | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | monitoring_recovery_requires_successful_retry_and_inventory_verification | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | pending_submodule_discovery_reports_updating_without_recovery | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | ref_updates_refresh_submodule_rows_and_watches_when_rules_come_from_head | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | submodule_identity_uses_os_spelling_even_when_configuration_names_a_unicode_alias | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | submodule_initialization_and_removal_update_the_inventory | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | submodule_monitor_discovery_respects_ignore_configuration_trust | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | submodule_monitors_do_not_inherit_root_checkout_selection_or_application_dependencies | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | symbolic_submodule_aliases_are_rejected | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/status/monitor/tests.rs | unrelated_refs_do_not_recompute_staged_or_worktree_status | not applicable | gitoxide's incremental status monitoring cache; bgit computes status on demand |
| src/submodule/mod.rs | tests::git_dir_from_name_keeps_git_compatible_names_below_modules | covered | `suite/names` modules: names `/a`, `hi\..\ho`, `a\0b` through submodule init/update/add --name, modules/ compared |
| src/submodule/url.rs | tests::virtual_drive_upstreams_remain_local | not applicable | Windows virtual drive letter URL resolution |
| tests/freelist.rs | buffered_writes_do_not_allocate_for_duplicate_objects | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/freelist.rs | loose_reference_iteration_reuses_directory_storage | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/freelist.rs | loose_symbolic_reference_iteration_reuses_target_storage | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/freelist.rs | nested_tree_lookup_reuses_scratch_storage | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/freelist.rs | object_reads_reuse_storage_across_object_kinds | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/freelist.rs | packed_reference_iteration_reuses_name_storage | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/freelist.rs | peeled_reference_iteration_returns_its_object_buffer | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/freelist.rs | reading_and_peeling_an_annotated_tag_reuses_object_storage | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/freelist.rs | reusable_buffer_is_cleared_and_returned_on_drop | not applicable | gitoxide's internal buffer freelist for Rust memory reuse |
| tests/gix-init.rs | config::globals_from_open_options_match_repository_opening | not applicable | gitoxide open::Options config override API with includeIf gitdir; the includeIf behavior is tested in `suite/configfile` |
| tests/gix-init.rs | config_mut::edits_one_physical_file_losslessly_without_a_repository | not applicable | gitoxide standalone config_mut() transaction API; editing tested in `suite/configfile` "changes" |
| tests/gix-init.rs | config_mut::global_permissions_honor_shared_repository_policy | not applicable | gitoxide config_mut() permissions API |
| tests/gix-init.rs | config_mut::honors_environment_and_explicit_path_overrides | not applicable | gitoxide config_mut() API with GIT_CONFIG_GLOBAL/SYSTEM; the env vars are tested in `suite/configfile` "places" |
| tests/gix-init.rs | config_mut::lock_timeout_uses_global_configuration_and_option_precedence | not applicable | gitoxide-specific core.configLockTimeout; git has no equivalent |
| tests/gix-init.rs | config_mut::malformed_configuration_cannot_be_overwritten | not applicable | gitoxide config_mut() transaction API with malformed files |
| tests/gix-init.rs | config_mut::missing_files_require_existing_parent_directories | not applicable | gitoxide config_mut() API with missing parent directories |
| tests/gix-init.rs | config_mut::path_lookup_does_not_open_configuration | not applicable | gitoxide API internals: looking up config source paths without opening files |
| tests/gix-init.rs | config_mut::rejects_unsupported_and_disabled_sources | not applicable | gitoxide API internals: which config sources can be opened for transactions |
| tests/gix-init.rs | config_mut::relative_paths_remain_anchored_when_the_current_directory_changes | not applicable | gitoxide config_mut() API CWD anchoring |
| tests/gix-init.rs | config_mut::source_paths_match_standalone_reads | not applicable | gitoxide config source path resolution API; the env vars (GIT_CONFIG_GLOBAL etc.) are tested in `suite/configfile` "places" |
| tests/gix-init.rs | git_index_file_override_is_not_inherited_by_opened_submodules | translated | `suite/where` openings: submodule, own index |
| tests/gix-init.rs | git_index_file_relative_paths_use_the_cwd_when_opening | translated | `suite/where` openings: index other, ../other, d/other, none (git counts from the top of the worktree) |
| tests/gix-init.rs | git_worktree_absolute_over_root_overrides_bare | translated | `suite/where` openings: the root and back |
| tests/gix-init.rs | git_worktree_and_strict_config | not applicable | gitoxide strict_config API option; the GIT_WORK_TREE behavior is tested in `suite/where` where |
| tests/gix-init.rs | git_worktree_over_root_overrides_bare | translated | `suite/where` openings: over the root |
| tests/gix-init.rs | git_worktree_overrides_core_worktree_and_bare | covered | `suite/where` where: core.worktree with GIT_WORK_TREE |
| tests/gix-init.rs | git_worktree_overrides_discovered_worktree | covered | `suite/where` where: GIT_WORK_TREE from within a repo |
| tests/gix-init.rs | initialization_creates_deeply_nested_destinations | covered | `suite/init` (no sections): d/e/f form |
| tests/gix-init.rs | initialization_permissions_match_git | covered | `suite/init` (no sections): file modes compared with umask 022/002/077 |
| tests/gix-init.rs | repository_transitions_do_not_inherit_repository_environment_overrides | not applicable | gitoxide main_repo()/into_repo() API; the env non-inheritance for worktrees is inherent |
| tests/gix-init.rs | submodule_open_propagates_missing_environment_configuration | not applicable | gitoxide submodule open API with incomplete GIT_CONFIG_COUNT; the env vars are tested in `suite/config` |
| tests/gix-init.rs | with_overrides::order_from_api_and_cli_and_environment | not applicable | gitoxide config override precedence API; most keys are gitoxide-specific; the git-visible env vars (GIT_AUTHOR_NAME etc.) are tested in `suite/cli` |
| tests/gix/clone.rs | blocking_io::adopting_sha256_preserves_in_memory_sharing_for_clone_writes | translated | `suite/net` clone: sha256, sha256 bare |
| tests/gix/clone.rs | blocking_io::clone_preserves_the_remote_name_in_config_and_tracking_refs | covered | `suite/net` clone: --origin up/stream |
| tests/gix/clone.rs | blocking_io::clone_rewrites_the_spelling_it_saves | translated | `suite/net` clone: insteadOf (saved URL compared) |
| tests/gix/clone.rs | blocking_io::drop_after_failed_fetch_into_non_empty_directory_preserves_destination | not applicable | gix `destination_must_be_empty: Some(false)` API option; git rejects non-empty destinations before fetch starts |
| tests/gix/clone.rs | blocking_io::failed_checkout_still_cleans_up_an_initially_empty_destination | covered | `suite/net` checkout safety: what stays of a clone whose checkout is refused is compared; git keeps the repository without files, unlike gix |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout | covered | `suite/net` clone: plain; index entries match HEAD tree, files on disk match index |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_does_not_follow_delayed_symlink_prefixes | covered | `suite/net` checkout safety: link then dir |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_empty_remote_repo | covered | `suite/net` clone: empty bare source |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_honors_shared_repository_permissions | covered | `suite/worktree` new ones: shared: group, 0640 and true are `unsupported:` in bgit; false, umask and 0 compared with git |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_into_non_empty_directory | not applicable | gix `destination_must_be_empty: Some(false)` API option (clone.rs:1062); git rejects non-empty destinations |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_into_non_empty_directory_does_not_overwrite_pre_existing_tracked_file | not applicable | gix `destination_must_be_empty: Some(false)` API option; git rejects non-empty destinations |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_into_non_empty_directory_with_existing_dot_git_is_rejected | not applicable | gix `destination_must_be_empty: Some(false)` API option; git rejects non-empty destinations |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_specific_annotated_tag | covered | `suite/net` clone: --branch v1 (the annotated tag; `light` is the lightweight one) |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_specific_non_existing | covered | `suite/net` clone: no such branch |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_specific_ref | covered | `suite/net` clone: --branch |
| tests/gix/clone.rs | blocking_io::fetch_and_checkout_specific_revision | not applicable | bgit has no `clone --revision` and says `unsupported:`, leaving nothing behind; tested by `suite/remote` clones: "clone --revision=refs/heads/side" |
| tests/gix/clone.rs | blocking_io::fetch_only_adopts_remote_sha256_object_format | translated | `suite/net` clone: sha256, sha256 bare |
| tests/gix/clone.rs | blocking_io::fetch_only_with_configuration | not applicable | bgit has no `clone -c` and says `unsupported:`, leaving nothing behind; tested by `suite/remote` clones: "clone -c a.b=c" |
| tests/gix/clone.rs | blocking_io::fetch_only_with_custom_tracking_branch | not applicable | bgit has no `clone -c` and says `unsupported:`, leaving nothing behind; tested by `suite/remote` clones: "clone -o team/origin -c remote.team/origin.fetch=…" |
| tests/gix/clone.rs | blocking_io::fetch_only_without_configuration | covered | `suite/net` clone: plain |
| tests/gix/clone.rs | blocking_io::fetch_shallow_no_checkout_then_unshallow | covered | `suite/depth` shallow: --depth=1 clone then fetch --unshallow |
| tests/gix/clone.rs | blocking_io::fetch_specific_revision_bare_and_shallow | not applicable | bgit has no `clone --revision` and says `unsupported:`, leaving nothing behind; tested by `suite/remote` clones: "clone --revision=HEAD --depth=1 --no-local", "clone --revision=main --bare" |
| tests/gix/clone.rs | blocking_io::from_non_shallow_by_deepen_exclude_then_deepen_to_unshallow | covered | `suite/depth` shallow: --shallow-exclude clone then --deepen to unshallow |
| tests/gix/clone.rs | blocking_io::from_non_shallow_then_deepen_then_deepen_since_to_unshallow | covered | `suite/depth` shallow: --depth clone, then --deepen, then --shallow-since to unshallow |
| tests/gix/clone.rs | blocking_io::from_shallow_allowed_by_default | covered | `suite/depth` shallow: clone from a shallow server succeeds by default |
| tests/gix/clone.rs | blocking_io::from_shallow_prohibited_with_option | translated | `suite/depth` shallow: `--reject-shallow`; the setting `clone.rejectShallow` is `unsupported:`, `suite/remote` clones: "clone.rejectShallow" |
| tests/gix/clone.rs | blocking_io::inherited_core_symlinks_false_is_respected | translated | `suite/net` clone: symlinks=false (global config, link written as plain file) |
| tests/gix/clone.rs | blocking_io::interrupted_checkout_returns_a_partial_outcome_and_keeps_the_repository | translated | `suite/remote` stopped: "the checkout fails"; the repository stays and git says how to go on |
| tests/gix/clone.rs | blocking_io::invalid_specific_revisions_are_rejected | not applicable | bgit has no `clone --revision` and says `unsupported:`, leaving nothing behind; tested by `suite/remote` clones: "clone --revision=nope" |
| tests/gix/clone.rs | blocking_io::pack_entry_limit_set_at_open_applies_to_initial_fetch | not applicable | gitoxide-specific `gitoxide.objects.maxPackEntryBytes`; git has no equivalent config key |
| tests/gix/clone.rs | blocking_io::remote_head_overwrites_a_branch_named_head | covered | `suite/net` clone: odd names (includes a branch named "HEAD", refs compared) |
| tests/gix/clone.rs | blocking_io::remote_head_uses_the_first_peer_before_local_head_updates | not applicable | bgit has no `clone -c` and says `unsupported:`, leaving nothing behind; tested by `suite/remote` clones: "clone -c remote.origin.fetch=+refs/heads/main:refs/heads/b -b side" |
| tests/gix/clone.rs | blocking_io::shallow_clone_uses_single_branch_refspec | covered | `suite/depth` shallow: --single-branch, --depth=1 refspecs compared |
| tests/gix/clone.rs | blocking_io::shallow_clone_with_ambiguous_branch_and_tag_name_prefers_branch | translated | `suite/net` clone: --branch ambiguous (both branch and tag named "feat", branch preferred) |
| tests/gix/clone.rs | clone_and_destination_must_be_empty | covered | `suite/net` clone: into a full folder |
| tests/gix/clone.rs | clone_and_early_persist_without_receive | translated | `suite/remote` clones: "nothing to clone", "nothing to clone -n" |
| tests/gix/clone.rs | clone_bare_into_empty_directory_and_early_drop | translated | `suite/remote` stopped: "the server hangs up, …, clone --bare to e"; the folder that was there stays, empty |
| tests/gix/clone.rs | clone_destination_from_url | covered | `suite/net` clone: folder names |
| tests/gix/clone.rs | clone_destination_from_url_preserves_http_suffixes | covered | `suite/urls` folder names: `http://host/repo.git?ref=main#topic`, `http://user@host:00443?ref=main` |
| tests/gix/clone.rs | clone_destination_from_url_rejects_empty_and_unsafe_names | translated | `suite/urls` folder names: `.GIT.git`, `git~1.git`, `.git..git`, `..` and others; git takes some of the names that gix refuses |
| tests/gix/clone.rs | clone_from_a_host_only_url_requires_an_explicit_destination | covered | `suite/urls` folder names: `http://host`, `http://host:443/`; git takes the name of the host, unlike gix |
| tests/gix/clone.rs | clone_ignores_default_object_format | translated | `suite/net` clone: defaultObjectFormat sha256, defaultObjectFormat invalid |
| tests/gix/clone.rs | clone_ignores_repository_paths_and_keeps_preferences | translated | `suite/remote` clones: "notes and an editor"; with GIT_WORK_TREE, GIT_DIR or GIT_INDEX_FILE bgit says `unsupported:`, "clone with GIT_WORK_TREE" and so on |
| tests/gix/clone.rs | clone_into_empty_directory_and_early_drop | translated | `suite/remote` stopped: "the server hangs up, …, clone to e", "TERM, clone to e", "INT, clone to e"; `suite/remote` clones: "a folder that is empty, and a server without it" |
| tests/gix/clone.rs | clone_with_worktree_accepts_explicit_destination_names | translated | `suite/remote` clones: "clone into .git", "clone into release." |
| tests/gix/clone.rs | clone_with_worktree_and_destination_must_be_empty | covered | `suite/net` clone: into a full folder (code 128, destination preserved) |
| tests/gix/clone_refs.rs | bare_clone_persists_an_explicit_default_mapping | not applicable | bgit has no `clone -c` and says `unsupported:`, leaving nothing behind; tested by `suite/remote` clones: "clone -c remote.origin.fetch=+refs/heads/*:refs/heads/* --bare" |
| tests/gix/clone_refs.rs | reference_and_head_state_agrees_with_git_clone | covered | `suite/net` clone: refs and HEAD comparisons |
| tests/gix/commit.rs | describe::lightweight_tags_are_sorted_lexicographically | translated | `suite/rev` gix, scene `tags`: `describe --tags` |
| tests/gix/commit.rs | describe::malformed_nested_tags_are_skipped | translated | `suite/rev` reflog_edges: describe with malformed nested tag |
| tests/gix/commit.rs | describe::nested_annotated_tags_match_git | translated | `suite/rev` gix, scene `nested-both`: `describe` |
| tests/gix/commit.rs | describe::tags_are_sorted_by_date_and_lexicographically | translated | `suite/rev` gix, scene `tags`: `describe` |
| tests/gix/commit.rs | describe::tags_are_sorted_by_priority | translated | `suite/rev` gix, scene `tags`: `describe --all` |
| tests/gix/commit.rs | describe::with_dirty_suffix::dirty_suffix_applies_automatically_if_dirty | translated | `suite/rev` gix, scene `tags-dirty`: `describe --dirty` |
| tests/gix/commit.rs | describe::with_dirty_suffix::dirty_suffix_does_not_apply_if_not_dirty | translated | `suite/rev` gix, scene `tags`: `describe --dirty` |
| tests/gix/commit.rs | signature::default_signing_key_uses_trusted_identity | covered | `suite/sign` commit: user.signingkey, and commit -S of the committer and of another author |
| tests/gix/commit.rs | signature::expands_verification_program_paths | covered | `suite/sign` programs: gpg.program `~/gpg` with verify-commit, log and commit -S |
| tests/gix/commit.rs | signature::resolves_format_defaults_and_program_paths | covered | `suite/sign` programs: gpg.format, gpg.openpgp.program and gpg.x509.program |
| tests/gix/commit.rs | signature::resolves_signing_options_only_when_enabled | covered | `suite/sign` commit: commit.gpgSign true, false and nope, with and without -S |
| tests/gix/commit.rs | signature::resolves_the_default_ssh_key_command | covered | `suite/sign` ssh: gpg.ssh.defaultKeyCommand with nine commands |
| tests/gix/commit.rs | signature::sign_write_and_verify_an_ssh_commit | covered | `suite/sign` cross: commits signed by bgit and checked by git |
| tests/gix/commit.rs | signature::signing_policy_respects_the_section_filter | not applicable | gitoxide section filter trust model |
| tests/gix/commit.rs | signature::verifies_a_commit_signed_by_git_with_ssh | covered | `suite/sign` cross: commits signed by git and checked by bgit |
| tests/gix/config/file_mut.rs | applies_shared_repository_permissions_to_new_files | not applicable | gitoxide config_file_mut() shared repository permissions API |
| tests/gix/config/file_mut.rs | follows_symlinked_configuration_files | not applicable | gitoxide config_file_mut() API with symlinks; `suite/configfile` "own ways" tests config through links |
| tests/gix/config/file_mut.rs | honors_core_config_lock_timeout | not applicable | gitoxide-specific core.configLockTimeout; git has no config-specific lock timeout |
| tests/gix/config/file_mut.rs | include_changes_take_effect_only_after_reload | not applicable | gitoxide repo.reload() API; git re-reads config per invocation |
| tests/gix/config/file_mut.rs | locks_and_edits_one_physical_file_until_explicit_reload | not applicable | gitoxide config_file_mut() transaction API; the editing preservation is tested in `suite/configfile` "changes" |
| tests/gix/config/file_mut.rs | paths_with_parent_components_retain_symlink_semantics | not applicable | gitoxide config_file_mut() API with parent path components |
| tests/gix/config/file_mut.rs | preserves_permissions | not applicable | gitoxide config_file_mut() permission preservation API; `suite/init` tests config mode preservation |
| tests/gix/config/file_mut.rs | semantic_validation_happens_on_reload | not applicable | gitoxide repo.reload() validation API |
| tests/gix/config/file_mut.rs | supports_empty_and_missing_files | not applicable | gitoxide config_file_mut() API with empty/missing files |
| tests/gix/config/key.rs | boolean_parser_metadata_remains_in_its_own_context | not applicable | Rust config key error metadata |
| tests/gix/config/key.rs | built_in_validators_preserve_intrinsic_parser_classification | not applicable | Rust config key validator API |
| tests/gix/config/key.rs | date_conversion_retains_key_metadata | not applicable | Rust config key error metadata |
| tests/gix/config/key.rs | http_callback_can_return_a_concrete_cause | not applicable | Rust callback error type |
| tests/gix/config/key.rs | integer_metadata_and_cause_survive_wrapping | not applicable | Rust config key error metadata |
| tests/gix/config/key.rs | intrinsic_utf8_validators_classify_invalid_bytes_and_preserve_sources | not applicable | Rust config key validator API |
| tests/gix/config/key.rs | invalid_submodule_ignore_values_are_intrinsically_classified | not applicable | Rust error classification API |
| tests/gix/config/key.rs | string_metadata_preserves_invalid_bytes_and_cause | not applicable | Rust config key error metadata |
| tests/gix/config/tree.rs | branch::merge | translated | `suite/where` branch merge |
| tests/gix/config/tree.rs | checkout::workers | translated | `suite/where` refused values: checkout.workers |
| tests/gix/config/tree.rs | compression::validate_and_convert | translated | `suite/where` refused values: core.compression, core.looseCompression, pack.compression |
| tests/gix/config/tree.rs | core::abbrev | translated | `suite/where` refused values: core.abbrev |
| tests/gix/config/tree.rs | core::autocrlf | translated | `suite/where` refused values: core.autocrlf |
| tests/gix/config/tree.rs | core::check_round_trip_encoding | not applicable | gitoxide Core::CHECK_ROUND_TRIP_ENCODING encoding list parser API |
| tests/gix/config/tree.rs | core::check_stat | translated | `suite/where` refused values: core.checkStat |
| tests/gix/config/tree.rs | core::delta_base_cache_limit | translated | `suite/where` refused values: core.deltaBaseCacheLimit |
| tests/gix/config/tree.rs | core::disambiguate | not applicable | gitoxide Core::DISAMBIGUATE object kind hint API; tested through `suite/rev` |
| tests/gix/config/tree.rs | core::eol | translated | `suite/where` refused values: core.eol |
| tests/gix/config/tree.rs | core::log_all_ref_updates | translated | `suite/where` refused values: core.logAllRefUpdates |
| tests/gix/config/tree.rs | core::log_all_ref_updates_preserves_other_errors | not applicable | Rust error propagation pattern |
| tests/gix/config/tree.rs | core::notes_ref_is_a_full_reference_or_empty | translated | `suite/where` refused values: core.notesRef |
| tests/gix/config/tree.rs | core::repository_format_version | translated | `suite/where` format versions: v0-plain, v1-plain |
| tests/gix/config/tree.rs | core::repository_format_version_rejects_unsupported_versions | translated | `suite/where` format versions: v2 (rejected as "Expected git repo version <= 1, found 2") |
| tests/gix/config/tree.rs | core::safecrlf | translated | `suite/where` refused values: core.safecrlf |
| tests/gix/config/tree.rs | core::shared_repository | translated | `suite/where` refused values: core.sharedRepository |
| tests/gix/config/tree.rs | core::timeouts | translated | `suite/where` refused values: core.packedRefsTimeout, core.filesRefLockTimeout |
| tests/gix/config/tree.rs | diff::algorithm | translated | `suite/where` refused values: diff.algorithm |
| tests/gix/config/tree.rs | diff::driver_binary | translated | `suite/where` refused values: diff.x.binary |
| tests/gix/config/tree.rs | diff::renames | translated | `suite/where` refused values: diff.renames |
| tests/gix/config/tree.rs | diff::renames_preserves_other_errors | not applicable | Rust error propagation pattern |
| tests/gix/config/tree.rs | extensions::object_format | translated | `suite/where` format versions: v1-sha256 |
| tests/gix/config/tree.rs | fetch::algorithm | translated | `suite/where` refused values: fetch.negotiationAlgorithm |
| tests/gix/config/tree.rs | fetch::recurse_submodule | translated | `suite/where` refused values: fetch.recurseSubmodules |
| tests/gix/config/tree.rs | gitoxide::allow::protocol_from_user | not applicable | gitoxide-specific config key |
| tests/gix/config/tree.rs | gitoxide::author::name_and_email_fallback | not applicable | gitoxide-specific config key |
| tests/gix/config/tree.rs | gitoxide::commit::author_and_committer_date | not applicable | gitoxide-specific config key |
| tests/gix/config/tree.rs | gitoxide::committer::name_and_email_fallback | not applicable | gitoxide-specific config key |
| tests/gix/config/tree.rs | gitoxide::http::connect_timeout | not applicable | gitoxide-specific config key |
| tests/gix/config/tree.rs | gitoxide::objects::refresh_after | not applicable | gitoxide-specific config key |
| tests/gix/config/tree.rs | gpg::format | translated | `suite/where` refused values: gpg.format |
| tests/gix/config/tree.rs | gpg::keys_and_subsections_are_registered | not applicable | gitoxide config tree section registration API |
| tests/gix/config/tree.rs | http::extra_header | not applicable | gitoxide Http::EXTRA_HEADER API; git and bgit give the same result for these values; the gitoxide validator tests the parsing API |
| tests/gix/config/tree.rs | http::follow_redirects | translated | `suite/where` refused values: http.followRedirects (without a server) |
| tests/gix/config/tree.rs | http::http_version | not applicable | gitoxide Http::VERSION API; git and bgit give the same result for these values; the gitoxide validator tests the parsing API |
| tests/gix/config/tree.rs | http::proxy_auth_method | not applicable | gitoxide Http::PROXY_AUTH_METHOD API; git and bgit give the same result for these values; the gitoxide validator tests the parsing API |
| tests/gix/config/tree.rs | http::ssl_version | not applicable | gitoxide Http::SSL_VERSION API; git and bgit give the same result for these values; the gitoxide validator tests the parsing API |
| tests/gix/config/tree.rs | index::threads | translated | `suite/where` refused values: index.threads |
| tests/gix/config/tree.rs | init::default_object_format | covered | `suite/init` (no sections): --object-format=sha1, --object-format=x |
| tests/gix/config/tree.rs | keys::any | not applicable | gitoxide config tree Rust API for section structure |
| tests/gix/config/tree.rs | keys::default_values | not applicable | gitoxide config tree Rust API default values |
| tests/gix/config/tree.rs | keys::integer_validation_preserves_parser_context | not applicable | Rust error metadata propagation |
| tests/gix/config/tree.rs | keys::missing_default_panics | not applicable | Rust panic for missing defaults |
| tests/gix/config/tree.rs | keys::remote_name | not applicable | gitoxide config tree Rust API validation |
| tests/gix/config/tree.rs | keys::string | not applicable | gitoxide config tree Rust API string validation |
| tests/gix/config/tree.rs | keys::unsigned_integer | not applicable | gitoxide config tree Rust validator API |
| tests/gix/config/tree.rs | keys::unsigned_integer_validator_rejects_negative_values | not applicable | Rust validator error metadata |
| tests/gix/config/tree.rs | keys::unsigned_integer_validator_rejects_suffix_overflow | not applicable | Rust validator error metadata |
| tests/gix/config/tree.rs | merge::conflict_style | translated | `suite/where` refused values: merge.conflictStyle |
| tests/gix/config/tree.rs | merge::directory_renames | translated | `suite/where` refused values: merge.directoryRenames |
| tests/gix/config/tree.rs | merge::directory_renames_preserves_other_errors | not applicable | Rust error propagation pattern |
| tests/gix/config/tree.rs | notes::display_ref_metadata | not applicable | Rust API metadata for key name and environment |
| tests/gix/config/tree.rs | notes::display_ref_parsing | translated | `suite/where` refused values: notes.displayRef |
| tests/gix/config/tree.rs | notes::display_ref_validation | translated | `suite/where` refused values: notes.displayRef |
| tests/gix/config/tree.rs | pack::index_version | translated | `suite/where` refused values: pack.indexVersion |
| tests/gix/config/tree.rs | protocol::allow | translated | `suite/where` refused values: protocol.allow, protocol.file.allow |
| tests/gix/config/tree.rs | protocol::version | translated | `suite/where` refused values: protocol.version |
| tests/gix/config/tree.rs | push::default | translated | `suite/where` refused values: push.default |
| tests/gix/config/tree.rs | remote::refspecs | translated | `suite/where` refused values: remote.r.fetch, remote.r.push |
| tests/gix/config/tree.rs | remote::tag_opt | translated | `suite/where` refused values: remote.r.tagOpt |
| tests/gix/config/tree.rs | remote::url_and_push_url | not applicable | gitoxide Remote::URL validator API; git and bgit give the same result for these values; the gitoxide validator tests the parsing API |
| tests/gix/config/tree.rs | ssh::variant | translated | `suite/where` refused values: ssh.variant (without a server) |
| tests/gix/config/tree.rs | status::default | translated | `suite/where` refused values: status.showUntrackedFiles |
| tests/gix/diff.rs | resource_cache | covered | `suite/diff` drivers: diff.conv.textconv, diff.mine.algorithm and the other settings of drivers |
| tests/gix/error.rs | clone_revision_classification_preserves_real_sources | not applicable | classification and wrapping of Rust error types in gitoxide |
| tests/gix/error.rs | generic_key_validation_preserves_unknown_callee_classification | not applicable | classification and wrapping of Rust error types in gitoxide |
| tests/gix/error.rs | intrinsic_input_and_capability_failures_remain_distinct | not applicable | classification and wrapping of Rust error types in gitoxide |
| tests/gix/error.rs | native_error_adapters_capture_their_call_site | not applicable | classification and wrapping of Rust error types in gitoxide |
| tests/gix/error.rs | opening_keeps_configuration_failure_classification_specific | not applicable | classification and wrapping of Rust error types in gitoxide |
| tests/gix/error.rs | public_results_preserve_recovery_types | not applicable | classification and wrapping of Rust error types in gitoxide |
| tests/gix/error.rs | worktree_and_branch_rejections_have_intrinsic_recovery_classes | not applicable | classification and wrapping of Rust error types in gitoxide |
| tests/gix/head.rs | indirect::symbolic_chains_match_git | translated | `suite/rev` gix, scene `indirect-committed`: `symbolic-ref HEAD` |
| tests/gix/head.rs | indirect::symbolic_cycles_are_not_unborn | translated | `suite/rev` gix, scene `head-cycle`: `rev-parse HEAD` |
| tests/gix/head.rs | into_remote::detached_is_none | not applicable | gitoxide head().into_remote() API — detached HEAD has no remote |
| tests/gix/head.rs | into_remote::unborn_is_none | not applicable | gitoxide head().into_remote() API — unborn HEAD has no remote |
| tests/gix/head.rs | peel::a_missing_detached_head_object_is_not_an_empty_tree | translated | `suite/rev` gix, scene `head-missing`: `rev-parse 'HEAD^{tree}'` |
| tests/gix/head.rs | peel::all_cases | translated | `suite/rev` gix, scene `detached-tag`: `rev-parse 'HEAD^{commit}'` |
| tests/gix/id.rs | ancestors::all | translated | `suite/rev` gix, scene `names`: `rev-list HEAD` |
| tests/gix/id.rs | ancestors::filtered | not applicable | a callback of the walk takes single commits out; no option of git does that |
| tests/gix/id.rs | ancestors::pre_epoch | translated | `suite/rev` reflog_edges: pre-epoch commit in log, rev-list and commit-graph |
| tests/gix/id.rs | ancestors::prune_with_auto_cutoff | translated | `suite/rev` gix, scene `walk`: `rev-list --topo-order tip ^main` |
| tests/gix/id.rs | compares_with_text | not applicable | Rust API: comparing Id with &str and BString |
| tests/gix/id.rs | display_and_debug | not applicable | Rust Display and Debug trait formatting |
| tests/gix/id.rs | prefix | translated | `suite/rev` gix, scene `names`: `-c core.abbrev=5 rev-parse --short HEAD` |
| tests/gix/id.rs | shortening_missing_object_is_not_found | translated | `suite/rev` gix, scene `empty`: `rev-parse --short $(git hash-object /dev/null \| sed 's/./0/g')` |
| tests/gix/init.rs | bare::init_into_empty_directory_uses_it_directly | covered | `suite/init` (no sections): --bare forms with empty dir |
| tests/gix/init.rs | bare::init_into_non_empty_directory_is_not_allowed | not applicable | gitoxide refuses bare init into non-empty dirs; git 2.98.0 accepts it (exit 0, "Initialized") |
| tests/gix/init.rs | bare::init_into_non_existing_directory_creates_it | covered | `suite/init` (no sections): --bare d, --bare x.git |
| tests/gix/init.rs | invalid_default_object_format_is_an_error_unless_explicitly_overridden | covered | `suite/init` (no sections): --object-format=x tests invalid format; git warns but continues (gitoxide rejects) |
| tests/gix/init.rs | non_bare::init_bare_rejects_reserved_branch_name | covered | `suite/init` (no sections): -b HEAD is accepted as git does (gitoxide rejects, git 2.98.0 creates refs/heads/HEAD) |
| tests/gix/init.rs | non_bare::init_bare_rejects_reserved_fully_qualified_branch_name | covered | `suite/init` (no sections): -b HEAD creates refs/heads/HEAD as git does; gitoxide differs |
| tests/gix/init.rs | non_bare::init_bare_with_custom_branch_name | covered | `suite/init` (no sections): -b and init.defaultBranch forms |
| tests/gix/init.rs | non_bare::init_bare_with_fully_qualified_custom_branch_name_is_not_prefixed_again | covered | `suite/init` (no sections): git DOES double-prefix refs/heads/special to refs/heads/refs/heads/special; the init suite follows git |
| tests/gix/init.rs | non_bare::init_into_empty_directory_creates_a_dot_git_dir | covered | `suite/init` (no sections): non-bare init forms |
| tests/gix/init.rs | non_bare::init_into_non_empty_directory_is_allowed_if_option_is_none_or_false | covered | `suite/init` (no sections): re-init and init with files present |
| tests/gix/init.rs | non_bare::init_into_non_empty_directory_is_not_allowed_if_option_is_true | not applicable | gitoxide-specific destination_must_be_empty option; git 2.98.0 accepts init (bare and non-bare) into non-empty dirs |
| tests/gix/object/commit.rs | decode | translated | `suite/rev` gix, scene `names`: `cat-file commit HEAD` |
| tests/gix/object/commit.rs | short_id | translated | `suite/rev` gix, scene `names`: `log -1 --format=%h` |
| tests/gix/object/commit.rs | tree | translated | `suite/rev` gix, scene `names`: `rev-parse '@^{tree}'` |
| tests/gix/object/mod.rs | failed_object_conversions_return_the_original_object | not applicable | Rust API: recovering moved object from type conversion error |
| tests/gix/object/mod.rs | object_ref_size_in_memory | not applicable | Rust memory size of ObjectRef |
| tests/gix/object/mod.rs | oid_size_in_memory | not applicable | Rust memory size of ObjectId references |
| tests/gix/object/mod.rs | public_errors_use_the_crate_result_and_preserve_diagnostics | translated | `suite/rev` gix, scene `bad`: `cat-file -p $(cat .git/bad-tree)` |
| tests/gix/object/tree/diff.rs | changes_against_tree_modified | translated | `suite/rev` gix, scene `diffs`: `diff-tree -r --raw HEAD~4 HEAD~3` |
| tests/gix/object/tree/diff.rs | histogram_line_counts_match_git_numstat | translated | `suite/rev` gix, scene `diffs`: `diff --histogram --numstat HEAD~4 HEAD~3` |
| tests/gix/object/tree/diff.rs | line_ending_edits_match_git_numstat_and_retain_blob_bytes | translated | `suite/rev` gix, scene `diffs`: `diff HEAD~4 HEAD~3 -- crlf-to-lf gain lose append` |
| tests/gix/object/tree/diff.rs | track_rewrites::jj_realistic_directory_rename | translated | `suite/rev` gix, scene `diffs`: `diff -M --raw HEAD~2 HEAD~1` |
| tests/gix/object/tree/diff.rs | track_rewrites::jj_realistic_renames | translated | `suite/rev` gix, scene `diffs`: `diff -M --summary HEAD~1 HEAD` |
| tests/gix/object/tree/diff.rs | tree_diff_only_loads_attributes_for_rewrites | not applicable | gitoxide internal attribute loading optimization for Rust |
| tests/gix/object/tree/mod.rs | decode_uses_the_tree_id_hash_kind | not applicable | a tree whose ids have another hash than its repository; git has no such thing |
| tests/gix/object/tree/mod.rs | displayed_entry_modes_match_git | translated | `suite/rev` gix, scene `modes`: `ls-tree $(cat .git/t140000)` |
| tests/gix/object/tree/mod.rs | find_entry | translated | `suite/rev` gix, scene `names`: `ls-tree HEAD file` |
| tests/gix/object/tree/mod.rs | lookup_entry_by_path | translated | `suite/rev` gix, scene `names`: `rev-parse HEAD:dir/c` |
| tests/gix/object/tree/mod.rs | peel_to_entry::by_path_has_the_same_tree_leaf_behavior | translated | `suite/rev` gix, scene `names`: `rev-parse HEAD:file/` |
| tests/gix/object/tree/mod.rs | peel_to_entry::missing_nested_entry_moves_to_the_last_seen_tree | translated | `suite/rev` reflog_edges: rev-parse HEAD:d/no |
| tests/gix/object/tree/mod.rs | peel_to_entry::missing_top_level_entry_keeps_the_current_tree | translated | `suite/rev` reflog_edges: rev-parse HEAD:no |
| tests/gix/object/tree/mod.rs | peel_to_entry::nested_file_moves_to_the_last_seen_tree | translated | `suite/rev` reflog_edges: rev-parse HEAD:d/g |
| tests/gix/object/tree/mod.rs | peel_to_entry::path_continuing_past_a_nested_file_keeps_the_last_seen_tree | translated | `suite/rev` reflog_edges: rev-parse HEAD:d/g/x |
| tests/gix/object/tree/mod.rs | peel_to_entry::path_continuing_past_a_top_level_file_keeps_the_current_tree | translated | `suite/rev` reflog_edges: rev-parse HEAD:f/x |
| tests/gix/object/tree/mod.rs | peel_to_entry::top_level_file_keeps_the_current_tree | translated | `suite/rev` gix, scene `names`: `rev-parse HEAD:file` |
| tests/gix/object/tree/mod.rs | peel_to_entry::tree_leaf_moves_to_the_returned_tree | translated | `suite/rev` gix, scene `names`: `rev-parse HEAD:link` |
| tests/gix/reference/mod.rs | compares_with_name_representations | not applicable | Rust API: comparing Reference with name types |
| tests/gix/reference/mod.rs | find::and_follow | translated | `suite/rev` gix, scene `refs`: `rev-parse refs/multi-link` |
| tests/gix/reference/mod.rs | find::and_peel | translated | `suite/rev` gix, scene `refs`: `rev-parse 'dt3^{}'` |
| tests/gix/reference/mod.rs | find::invalid_reference_names_are_classified | translated | `suite/rev` gix, scene `refs`: `update-ref refs//heads/x HEAD` |
| tests/gix/reference/mod.rs | find::missing_reference_is_classified | translated | `suite/rev` gix, scene `remotes`: `rev-parse does-not-exist` |
| tests/gix/reference/mod.rs | log::message | translated | `suite/rev` gix, scene `refs`: `update-ref -m 'reflog message' refs/heads/main HEAD~1` |
| tests/gix/reference/mod.rs | remote_name | translated | `suite/rev` gix, scene `remotes`: `branch --track n with/two/slashes/main` |
| tests/gix/reference/mod.rs | set_target_id | translated | `suite/rev` gix, scene `refs`: `update-ref -m 'reflog message' refs/heads/main HEAD~1` |
| tests/gix/reference/remote.rs | direct_urls_resolve_to_anonymous_remotes | translated | `suite/remote` odd remotes: "a path in place of a name", "a path with settings" |
| tests/gix/reference/remote.rs | dot_remote_does_not_connect_to_the_working_directory | translated | `suite/remote` odd remotes: "dot", "from another folder" |
| tests/gix/reference/remote.rs | dot_remote_rewrites_match_literal_dot | translated | `suite/remote` odd remotes: "dot that is rewritten" |
| tests/gix/reference/remote.rs | dot_remote_uses_configured_refspecs_and_explicit_urls | translated | `suite/remote` odd remotes: "dot with refspecs", "dot with a URL" |
| tests/gix/reference/remote.rs | dot_remote_without_a_section_resolves_to_the_repository_itself | translated | `suite/remote` odd remotes: "dot" |
| tests/gix/reference/remote.rs | not_configured | translated | `suite/remote` odd remotes: "none" |
| tests/gix/reference/remote.rs | push_defaults_to_fetch | covered | `suite/remote` config: push defaults |
| tests/gix/reference/remote.rs | separate_push_and_fetch | covered | `suite/remote` config: separate push and fetch |
| tests/gix/remote/connect.rs | blocking_io::protocol_allow::deny | covered | `suite/submodule` safety: protocol.file.allow=never |
| tests/gix/remote/connect.rs | blocking_io::protocol_allow::user | covered | `suite/remote` push: protocol.allow and protocol.file.allow with never/user/always/odd tested for push, fetch, ls-remote |
| tests/gix/remote/connect.rs | http_authentication::authtype_credentials_are_selected_with_or_without_a_challenge | translated | `suite/http` helpers: "token, good" and "token, wrong" after a 401; `suite/small` credential: capab-both without one |
| tests/gix/remote/connect.rs | http_authentication::cached_credentials_are_selected_without_prompting | covered | `suite/http` helpers: what each helper is told after a 401, with the lines `wwwauth[]`, is compared with git |
| tests/gix/remote/connect.rs | http_proxy::denied_http_environment_cannot_change_proxy_routing | not applicable | a permission of gix that hides the environment; git always reads it, and `suite/serve` proxy compares "setting wins", "no_proxy, setting" |
| tests/gix/remote/default_branch.rs | an_exact_source_identifies_a_branch_even_if_a_glob_produces_the_same_mapping | translated | `suite/remote` clones: "set-head with one and a pattern" |
| tests/gix/remote/default_branch.rs | fails_if_more_than_one_remote_reference_maps_to_the_remote_head_target | translated | `suite/remote` clones: "two refspecs to one place" |
| tests/gix/remote/default_branch.rs | is_unknown_without_a_symbolic_remote_head_that_fetch_refspecs_map | translated | `suite/remote` clones: "set-head with none that fits", "HEAD detached", "HEAD unborn" |
| tests/gix/remote/default_branch.rs | maps_the_remote_head_to_the_branch_on_the_remote | translated | `suite/remote` clones: "HEAD on a branch", "set-head with one that renames" |
| tests/gix/remote/default_branch.rs | preserves_fetch_sources_when_deriving_the_branch | translated | `suite/remote` clones: "set-head with a tag in its place", "set-head with elsewhere" |
| tests/gix/remote/fetch.rs | blocking_and_async_io::collate_fetch_error | not applicable | gix ResultExt::or_error() error API; the fetch itself is covered by suite/net |
| tests/gix/remote/fetch.rs | blocking_and_async_io::fetch_more_packs_than_can_be_handled | not applicable | gix object_store_slots(Slots::Limit(N)) API; git has no pack slot limit |
| tests/gix/remote/fetch.rs | blocking_and_async_io::fetch_uses_alternate_tips_only_for_canonical_objects_directories | translated | `suite/remote` clones: "refs of a lender" |
| tests/gix/remote/fetch.rs | blocking_and_async_io::shallow_file_sharing_matches_git | not applicable | bgit has no `core.sharedRepository` and says `unsupported:`, tested by `suite/remote` clones: "shared with group", "shared with 0640" |
| tests/gix/remote/fetch.rs | shallow::undo | translated | `suite/remote` clones: "shallow, fetch --unshallow", "shallow, fetch --depth=2147483647" |
| tests/gix/remote/mod.rs | name::compares_with_text_and_byte_strings | not applicable | Rust PartialEq trait implementations for Name type |
| tests/gix/remote/mod.rs | name::constructors_preserve_slashes_and_non_utf8_bytes | not applicable | Rust Name type constructor; remote names with slashes tested in suite/remote config |
| tests/gix/remote/mod.rs | name::constructors_reject_invalid_tracking_names | translated | `suite/remote` odd remotes: "remote a..b", "remote x.lock", "remote a//b" and the other names, for add and rename |
| tests/gix/remote/mod.rs | name::deserialization_validates_names | not applicable | Rust serde trait implementation |
| tests/gix/remote/save.rs | save_as_to::anonymous_remotes_cannot_be_saved_lacking_a_name | not applicable | gix Remote::save_to() API; no git command saves a remote without a name |
| tests/gix/remote/save.rs | save_as_to::inherited_urls_are_saved_with_reset_markers | translated | `suite/remote` odd remotes: "in the global file", "in both files" with `remote set-url`; the whole configuration is compared. git writes no markers |
| tests/gix/remote/save.rs | save_as_to::new_anonymous_remote_with_name | not applicable | gix Remote::save_as_to() API config serialization |
| tests/gix/remote/save.rs | save_as_to::new_remote_in_presence_of_global_section_writes_to_local_file | translated | `suite/remote` odd remotes: "in the global file: remote add up ../third" |
| tests/gix/remote/save.rs | save_as_to::renaming_preserves_a_destination_inferred_from_the_old_subsection | not applicable | gix Remote::save_as_to() API for URL-shaped remote names |
| tests/gix/remote/save.rs | save_as_to::reset_markers_follow_later_foreign_url_sections | translated | `suite/remote` odd remotes: "two sections", "in both files" with `remote set-url`; the whole configuration is compared. git writes no markers |
| tests/gix/remote/save.rs | save_as_to::saved_names_are_exact_symbolic_names | translated | `suite/remote` odd remotes: "remote a..b" and the other names |
| tests/gix/remote/save.rs | save_to::legacy_sections_are_cleared_before_saving | translated | `suite/remote` odd remotes: "old section" with `remote set-url` and `remote rename` |
| tests/gix/remote/save.rs | save_to::named_remotes_save_as_is | not applicable | gix Remote::save_to() API |
| tests/gix/repository/attributes.rs | global_paths_include_missing_files_without_loading_them | covered | `suite/configfile` places: core.attributesFile=/none |
| tests/gix/repository/attributes.rs | global_paths_preserve_strict_and_lenient_configuration_handling | not applicable | gitoxide strict/lenient configuration mode |
| tests/gix/repository/attributes.rs | relative_core_attributes_file_resolves_against_the_worktree_root | covered | `suite/configfile` own ways: relative core.attributesFile `at`, asked from the top and from sub |
| tests/gix/repository/blame.rs | simple | translated | `suite/rev` gix, scene `blamed`: `blame -p simple.txt HEAD` |
| tests/gix/repository/blame.rs | with_options | translated | `suite/rev` gix, scene `blamed`: `blame -p -L 1,2 simple.txt HEAD` |
| tests/gix/repository/branch.rs | deletes_a_batch_and_all_of_its_local_config_without_inspecting_commits | translated | `suite/rev` gix, scene `refs`: `branch -D d1` |
| tests/gix/repository/branch.rs | deleting_branch_configuration_preserves_its_permissions_like_git | translated | `suite/rev` gix, scene `sections`: `branch -D topic` |
| tests/gix/repository/branch.rs | expected_targets_delete_the_branch_and_its_config | translated | `suite/rev` gix, scene `refs`: `branch -D d1` |
| tests/gix/repository/branch.rs | expected_targets_prevent_deleting_a_branch_that_moved | translated | `suite/rev` gix, scene `sections`: `update-ref -d refs/heads/d1 $(git rev-parse HEAD)` |
| tests/gix/repository/branch.rs | linked_worktree_branches_are_protected_and_common_config_is_updated | translated | `suite/rev` gix, scene `refs`: `-C ../refs.w branch -D main` |
| tests/gix/repository/branch.rs | malformed_symbolic_referents_prevent_branch_deletion | translated | `suite/rev` gix, scene `indirect-malformed`: `branch -D main` |
| tests/gix/repository/branch.rs | missing_branches_are_successful_and_their_config_is_removed | translated | `suite/rev` gix, scene `sections`: `branch -D d1 does-not-exist HEAD` |
| tests/gix/repository/branch.rs | symbolic_head_chains_protect_every_referent | translated | `suite/rev` gix, scene `indirect-committed`: `branch -D alias` |
| tests/gix/repository/branch.rs | validation_failure_leaves_the_entire_batch_unchanged | translated | `suite/rev` gix, scene `refs`: `branch -D d1 main free` |
| tests/gix/repository/clean.rs | cleanup_collapses_directories_only_when_the_selected_ignored_kinds_allow_it | covered | `suite/attr` cleaning: -n -d with options |
| tests/gix/repository/clean.rs | cleanup_collapses_mixed_ignored_directories_when_both_kinds_are_selected | not applicable | parsePrecious is gitoxide's own |
| tests/gix/repository/clean.rs | cleanup_fails_when_a_missing_attribute_lookup_can_change_selection | not applicable | gitoxide strict mode: fail on missing attribute file |
| tests/gix/repository/clean.rs | cleanup_honors_exclusions_for_unspecified_attributes | translated | `suite/attr` cleaned: attribute not given |
| tests/gix/repository/clean.rs | cleanup_pathspecs_use_a_shared_traversal_root | translated | `suite/attr` cleaned: pattern for folders, folder with brackets |
| tests/gix/repository/clean.rs | cleanup_preserves_the_current_directory_inside_an_opaque_repository | translated | `suite/attr` cleaned: in a bare repository, deep in a bare repository; git empties it and keeps the folder alone |
| tests/gix/repository/clean.rs | cleanup_protects_an_alternate_index_and_its_existing_lock_in_an_ignored_directory | translated | `suite/attr` cleaned: another index; git removes it |
| tests/gix/repository/clean.rs | cleanup_protects_linked_worktrees_inside_opaque_repositories | translated | `suite/attr` cleaned: linked worktree in a repository; git removes it with `-f -f` |
| tests/gix/repository/clean.rs | cleanup_protects_the_active_git_directory | translated | `suite/attr` cleaned: own git directory; git removes it |
| tests/gix/repository/clean.rs | cleanup_protects_the_index_under_an_alternate_spelling_of_its_ancestor | not applicable | only on a file system that does not tell case apart; elsewhere the test ends at once |
| tests/gix/repository/clean.rs | cleanup_protects_the_main_worktree_inside_a_linked_checkout | translated | `suite/attr` cleaning: main inside |
| tests/gix/repository/clean.rs | cleanup_protects_the_resolved_location_of_linked_worktrees | translated | `suite/attr` cleaned: linked worktree by another name; git removes it with `-f -f` |
| tests/gix/repository/clean.rs | cleanup_protects_the_symlinks_that_reach_the_active_index | translated | `suite/attr` cleaned: another index through links; git removes them |
| tests/gix/repository/clean.rs | cleanup_uses_repository_case_rules_for_attributes | translated | `suite/attr` cleaned: attribute in another case, attribute without case |
| tests/gix/repository/clean.rs | default_cleanup_keeps_untracked_directories_outside_its_scope | covered | `suite/attr` cleaning: -n without -d |
| tests/gix/repository/clean.rs | directory_globs_do_not_inherit_through_tracked_directories | translated | `suite/attr` cleaned: pattern for folders |
| tests/gix/repository/clean.rs | execute::cancellation_and_callback_errors_stop_execution | not applicable | Rust cancellation callback |
| tests/gix/repository/clean.rs | execute::execute_protects_linked_worktrees_created_after_a_preview | not applicable | gitoxide two-step clean API: preview then execute |
| tests/gix/repository/clean.rs | execute::execute_selects_entries_using_the_current_index_and_ignore_rules | covered | `suite/attr` walked: rooms slash-in-sub and star-in-sub cleaned with -fd |
| tests/gix/repository/clean.rs | execute::preserves_non_utf8_paths_through_execution | translated | `suite/attr` cleaned: not UTF-8 |
| tests/gix/repository/clean.rs | execute::preserves_the_current_directory_during_selection_and_execution | not applicable | gitoxide two-step clean API: selection vs execution |
| tests/gix/repository/clean.rs | execute::rejects_bare_repositories | translated | `suite/attr` cleaning: clean refuses bare |
| tests/gix/repository/clean.rs | execute::removes_symlinks_without_following_links | covered | `suite/attr` cleaning: clean -f in trees with symlinks |
| tests/gix/repository/clean.rs | execute::reports_the_same_selection_in_preview_and_execution | covered | `suite/attr` cleaning: -n and -f same trees |
| tests/gix/repository/clean.rs | filtering_results_preserves_descendant_exclusions | covered | `suite/attr` cleaning and beside_exclusions: pathspec exclusions |
| tests/gix/repository/clean.rs | precious_protection_survives_nested_ignore_rules | not applicable | gitoxide precious pattern concept; no git equivalent |
| tests/gix/repository/clean.rs | rejects_sparse_indexes_before_previewing_or_removing_files | translated | `suite/attr` cleaned: sparse index; git cleans, bgit says `unsupported:` and removes nothing |
| tests/gix/repository/clean.rs | repository_cleanup_requires_the_whole_repository_to_be_selected | translated | `suite/attr` cleaned: part of a repository |
| tests/gix/repository/clean.rs | repository_cleanup_respects_ignored_descendants | not applicable | gitoxide parsePrecious option for repository cleanup |
| tests/gix/repository/clean.rs | special_files_prevent_directory_cleanup | translated | `suite/attr` cleaned: pipes; git removes them |
| tests/gix/repository/clean.rs | whole_ignored_directories_is_opt_in_and_respects_candidate_boundaries | covered | `suite/attr` walked: rooms nested-in-ignored, ignored-repository, worktree-hidden with clean -ffdx and -ffdX |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | any_url_calls_global | translated | `suite/small` credential: chosen, "https://hit-global.helper" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | baseline::ext_credential_matching_distinguishes_url_and_helper_spelling | translated | `suite/small` credential: chosen, "ext://host/repo", "ext::ext://host/repo" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | baseline::partial_credential_patterns_use_original_url_spelling | translated | `suite/small` credential: chosen, "https://Spelling.INVALID:443/repo" and the other spellings; random patterns and URLs |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | case_sensitive_host_matching | translated | `suite/small` credential: chosen, "https://EXAMPLE.com", "https://example.COM", "HTTPS://example.com" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | configured_username_preserves_whitespace_and_empty | translated | `suite/small` credential: chosen, "https://space.invalid", "https://nbsp.invalid", "https://@empty.invalid", "https://url-user@empty.invalid", also with "a name for all" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | core_askpass_interpolation_errors_are_not_ignored | translated | `suite/small` credential: chosen, "askpass with no home" with `core.askpass=~/askpass` |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | empty_core_askpass_is_ignored | translated | `suite/small` credential: chosen, "askpass with a home" with an empty `core.askpass` |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | empty_helper_clears_helper_list | translated | `suite/small` credential: chosen, "https://example.com:8080/clear", "https://blank.invalid" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | host_globs_match_as_well | translated | `suite/small` credential: chosen, "http://host" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | http_port_defaulting | translated | `suite/small` credential: chosen, "https://example.com", "https://example.com:443", both with a slash |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | http_urls_match_the_host_without_path_as_well | translated | `suite/small` credential: chosen, "http://example.com:8080/other/path", "http://example.com:80/" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | https_urls_match_the_host_without_path_as_well | translated | `suite/small` credential: chosen, "https://example.com:8080/other/path", "…/path", "…/PATH", "…/path/" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | invalid_urls_are_rejected_early | translated | `suite/small` credential: chosen, "ssh://host", "ssh://host:21", "git://host.org"; `credential fill` takes them in git and in bgit |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | legacy_credential_paths_are_canonical | translated | `suite/small` credential: chosen, "https://legacy", "https://LEGACY" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | protect_protocol_defaults_to_true_and_can_be_overridden_per_url | translated | `suite/small` credential: chosen, "protected" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | rejects_invalid_normalized_http_credential_urls | translated | `suite/small` credential: chosen, "HTTPS://host.xz/a%zz", "HtTp://host.xz/a%zz"; git takes them and so does bgit |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | scp_like_locations_keep_ssh_credential_matching | translated | `suite/small` credential: chosen, "user@host:/with-user"; for git it is no URL, and the two fail alike |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | ssh_credential_url_host_matching | translated | `suite/small` credential: chosen, "ssh://Mixed-Pattern.invalid/repo", "ssh://prod+blue.invalid/repo", "ssh://ProdBlue.encoded.invalid/repo" and the others |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | ssh_credential_url_paths_are_case_sensitive | translated | `suite/small` credential: chosen, "ssh://case-pattern.invalid/path" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | ssh_credential_url_scheme_matching_is_case_insensitive | translated | `suite/small` credential: chosen, "ssh://host/scheme" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | ssh_credential_url_wildcards_match_whole_host_labels | translated | `suite/small` credential: chosen, "ssh://builder.wildcard.invalid/repo" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | ssh_host_and_port_with_path_via_url_match | translated | `suite/small` credential: chosen, "ssh://host:21/path" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | ssh_host_with_path_via_url_match | translated | `suite/small` credential: chosen, "ssh://host/path", "…/PATH", "…/repo", "…/repo/sub", "…/repository" |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | subdomain_globs_match_on_their_level | translated | `suite/small` credential: chosen, "http://a.example.com", "http://a.a.example.com:80/path", "http://a.b.example.com/path" and the others |
| tests/gix/repository/config/config_snapshot/credential_helpers.rs | user_rules_only_match_urls_with_user | translated | `suite/small` credential: chosen, "https://user@example.com/with-user", "ssh://user@host/with-user", and both without a name |
| tests/gix/repository/config/config_snapshot/mod.rs | apply_cli_overrides | not applicable | gitoxide append_config(Source::Cli) API; -c overrides tested in `suite/configfile` and `suite/where` |
| tests/gix/repository/config/config_snapshot/mod.rs | changing_decode_limits_requires_reloading | not applicable | gitoxide reload_with() and gitoxide.objects.maxDecodeWorkspaceBytes |
| tests/gix/repository/config/config_snapshot/mod.rs | commit_auto_rollback | not applicable | gitoxide config_snapshot_mut().commit_auto_rollback() API |
| tests/gix/repository/config/config_snapshot/mod.rs | committing_loose_compression_requires_reopening_the_object_store | not applicable | gitoxide reload_with() and core.looseCompression API interaction |
| tests/gix/repository/config/config_snapshot/mod.rs | compression_levels | translated | `suite/where` refused values: core.compression, core.looseCompression, pack.compression |
| tests/gix/repository/config/config_snapshot/mod.rs | fsmonitor_daemon_options_from_config | not applicable | gitoxide fsmonitor_daemon_options() API; bgit has no fsmonitor daemon |
| tests/gix/repository/config/config_snapshot/mod.rs | fsmonitor_daemon_options_respect_the_configuration_filter | not applicable | gitoxide filter_config_section() + fsmonitor API; bgit has no fsmonitor daemon |
| tests/gix/repository/config/config_snapshot/mod.rs | interpolate_path::byte_paths | not applicable | gitoxide interpolate_path() API for non-UTF-8 byte paths |
| tests/gix/repository/config/config_snapshot/mod.rs | interpolate_path::home_directory_respects_permissions | not applicable | gitoxide interpolate_path() API with Permissions.env.home; ~ expansion tested in `suite/configfile` |
| tests/gix/repository/config/config_snapshot/mod.rs | interpolate_path::strings_and_config_paths | not applicable | gitoxide interpolate_path() API for %(prefix)/ and :(optional) prefixes |
| tests/gix/repository/config/config_snapshot/mod.rs | reload_discards_in_memory_only_changes | not applicable | gitoxide repo.reload() API discarding in-memory edits |
| tests/gix/repository/config/config_snapshot/mod.rs | reload_keeps_opening_overrides_and_discards_runtime_edits | not applicable | gitoxide repo.reload() API preserving open-time overrides |
| tests/gix/repository/config/config_snapshot/mod.rs | reload_reapplies_per_file_safe_directory_trust | not applicable | gitoxide repo.reload() API with safe.directory trust; tested in `suite/where` owner |
| tests/gix/repository/config/config_snapshot/mod.rs | reload_rebuilds_includes_even_when_the_file_was_empty_or_missing | not applicable | gitoxide repo.reload() API for include targets; git re-reads per invocation |
| tests/gix/repository/config/config_snapshot/mod.rs | reload_rebuilds_object_stores_for_a_new_object_format | not applicable | gitoxide repo.reload() API switching object hash at runtime |
| tests/gix/repository/config/config_snapshot/mod.rs | reload_reloads_on_disk_changes | not applicable | gitoxide repo.reload() API; the per-invocation re-read is inherent in bgit |
| tests/gix/repository/config/config_snapshot/mod.rs | reload_resolves_onbranch_includes_from_unnamespaced_head | not applicable | gitoxide repo.reload() with gitoxide.core.refsNamespace |
| tests/gix/repository/config/config_snapshot/mod.rs | set_value_in_subsection | not applicable | gitoxide config_snapshot_mut().set_value() API |
| tests/gix/repository/config/config_snapshot/mod.rs | shared_object_permissions_follow_configuration_and_repository_handles | not applicable | gitoxide shared repository permissions API for object handles |
| tests/gix/repository/config/config_snapshot/mod.rs | snapshot_mut_commit_and_forget | not applicable | gitoxide config_snapshot_mut() commit/forget API |
| tests/gix/repository/config/config_snapshot/mod.rs | trusted_path::optional_is_respected | not applicable | gitoxide trusted_path() API for :(optional) prefix |
| tests/gix/repository/config/config_snapshot/mod.rs | values_are_set_in_memory_only | not applicable | gitoxide config_snapshot_mut().set_raw_value() in-memory API |
| tests/gix/repository/config/editor.rs | dumb_terminals_require_an_explicit_non_visual_editor | translated | `suite/where` openings: editor of VISUAL, EDITOR with TERM=dumb |
| tests/gix/repository/config/editor.rs | follows_git_editor_precedence | translated | `suite/where` openings: editor of GIT_EDITOR core VISUAL EDITOR, and with one less each time |
| tests/gix/repository/config/editor.rs | generic_editor_environment_is_available_as_gitoxide_configuration | not applicable | gitoxide-specific gitoxide.term/visual/editor config keys |
| tests/gix/repository/config/identity.rs | author_and_committer_and_fallback | translated | `suite/where` openings: identity: all from the environment |
| tests/gix/repository/config/identity.rs | author_from_different_config_sections | translated | `suite/where` openings: identity: sections |
| tests/gix/repository/config/identity.rs | author_included_by_hasconfig | translated | `suite/where` openings: identity: from an include, from no include |
| tests/gix/repository/config/identity.rs | configured_identity_fallbacks_follow_user_identity | not applicable | gitoxide-specific gitoxide.committer/author.nameFallback keys |
| tests/gix/repository/config/identity.rs | custom_committer_fallback_is_only_installed_if_needed | not applicable | gitoxide committer_or_set_fallback() API with gitoxide.committer.nameFallback |
| tests/gix/repository/config/identity.rs | identity_configuration_respects_the_section_filter | not applicable | gitoxide filter_config_section() API; uses gitoxide.commit.authorDate |
| tests/gix/repository/config/mod.rs | big_file_threshold | translated | `suite/where` refused values: core.bigFileThreshold |
| tests/gix/repository/config/mod.rs | command_context_paths_use_the_captured_current_directory | not applicable | gitoxide command_context() API for subprocess spawning |
| tests/gix/repository/config/mod.rs | config_path_for_repository_sources_matches_git | not applicable | gitoxide config_path(Source) API matching git rev-parse --git-path; the rev-parse behavior is in `suite/where` |
| tests/gix/repository/config/mod.rs | config_section_filter_override_is_local_to_clone | not applicable | gitoxide with_config_section_filter() Repository clone API |
| tests/gix/repository/config/mod.rs | invalid_stat_boolean_is_validation_error | translated | `suite/where` refused values: core.trustCtime |
| tests/gix/repository/config/mod.rs | pathspec_defaults_use_only_trusted_configuration | not applicable | gitoxide-specific gitoxide.pathspec.* config keys |
| tests/gix/repository/config/mod.rs | reference_namespace_uses_only_trusted_configuration | not applicable | gitoxide-specific gitoxide.core.refsNamespace config key |
| tests/gix/repository/config/mod.rs | ssh_options::with_command_and_variant | not applicable | gitoxide ssh_connect_options() API; git and bgit give the same result for these values; the gitoxide validator tests the parsing API |
| tests/gix/repository/config/mod.rs | ssh_options::with_command_fallback_which_disallows_shell | not applicable | gitoxide ssh_connect_options() API; git and bgit give the same result for these values; the gitoxide validator tests the parsing API |
| tests/gix/repository/config/path_protection.rs | invalid_values_are_checked_only_in_eligible_sections | not applicable | gitoxide strict_config + filter_config_section interaction |
| tests/gix/repository/config/path_protection.rs | repository_sources_respect_the_section_filter | not applicable | gitoxide filter_config_section() API for path protection keys |
| tests/gix/repository/config/path_protection.rs | safe_directory_promotion_updates_reference_protection_and_sharing | not applicable | gitoxide opens a repository of someone else with less trust and then promotes it; git refuses it, or takes it whole by `safe.directory`, which `suite/where` owner has |
| tests/gix/repository/config/path_protection.rs | symlink_fallback_uses_the_effective_checkout | not applicable | gitoxide filesystem_options() API probing symlink capability |
| tests/gix/repository/config/remote.rs | branch_remote::fetch | translated | `suite/remote` followed: "plain", "a merge that is no ref" |
| tests/gix/repository/config/remote.rs | branch_remote::name::push | translated | `suite/remote` followed: "pushRemote", "remote.pushDefault", "both of them", "a URL to fetch and another to push" |
| tests/gix/repository/config/remote.rs | branch_remote::push_default | translated | `suite/remote` followed: "push.default simple, merge main", "push.default upstream, merge other" |
| tests/gix/repository/config/remote.rs | branch_remote::push_default_current | translated | `suite/remote` followed: "push.default current, merge main", "push.default current, merge other", "a push refspec that names one side" |
| tests/gix/repository/config/remote.rs | branch_remote::push_mapped | translated | `suite/remote` followed: "push refspecs" |
| tests/gix/repository/config/remote.rs | branch_remote::push_missing | translated | `suite/remote` followed: "a push refspec of another branch", "no remote at all" |
| tests/gix/repository/config/remote.rs | branch_remote::push_tracking_does_not_require_a_usable_remote_url | translated | `suite/remote` followed: "a push URL that makes no sense" |
| tests/gix/repository/config/remote.rs | branch_remote::remote_urls_respect_config_trust | not applicable | gix trusts single files of configuration; git refuses the whole repository of another owner (`safe.directory`) |
| tests/gix/repository/config/remote.rs | branch_remote::upstream_and_push_policy_respect_config_trust | not applicable | gix trusts single files of configuration; git refuses the whole repository of another owner (`safe.directory`) |
| tests/gix/repository/config/remote.rs | branch_remote::upstream_branch_and_remote_name_for_tracking_branch | translated | `suite/remote` followed: "a branch from with/two/main" and the other ones |
| tests/gix/repository/config/remote.rs | branch_remote::upstream_reverse_mapping_preserves_sources_and_matches_destinations_literally | translated | `suite/remote` followed: "a branch from heads/main to refs/remotes/origin/main" and the other ones |
| tests/gix/repository/config/remote.rs | legacy_names_can_be_used_for_lookup | translated | `suite/remote` odd remotes: "old section" |
| tests/gix/repository/config/remote.rs | remote_and_branch_names | translated | `suite/remote` odd remotes: "two sections", "with a slash", "bytes" |
| tests/gix/repository/config/remote.rs | remote_default_name | translated | `suite/remote` odd remotes: "one alone", "two, none is origin", "one that is not there" |
| tests/gix/repository/config/transport_options.rs | http::all_proxy_is_fallback | translated | `suite/serve` proxy: "setting before all" |
| tests/gix/repository/config/transport_options.rs | http::all_proxy_only | covered | `suite/serve` proxy: "all", "ALL, https" |
| tests/gix/repository/config/transport_options.rs | http::empty_proxy_string_turns_it_off | translated | `suite/serve` proxy: "an empty setting after one" |
| tests/gix/repository/config/transport_options.rs | http::env_http_proxy_is_fallback | covered | `suite/serve` proxy: "setting wins" |
| tests/gix/repository/config/transport_options.rs | http::env_http_proxy_only | translated | `suite/serve` proxy: "http", "http_proxy, https"; git does not take `http_proxy` for https |
| tests/gix/repository/config/transport_options.rs | http::environment_and_remote_overrides_keep_precedence_over_url_matches | translated | `suite/http` settings: "headers, the environment" (GIT_HTTP_USER_AGENT); `suite/serve` proxy: "of the remote, before the URL" |
| tests/gix/repository/config/transport_options.rs | http::environment_proxies_keep_credential_helpers | translated | `suite/serve` proxy: "a name alone, environment", "a name alone, https", "a name alone, a bad helper" |
| tests/gix/repository/config/transport_options.rs | http::environment_proxy_selection_is_left_to_the_backend | covered | `suite/serve` proxy: "http", "https", "other kind", "no_proxy" |
| tests/gix/repository/config/transport_options.rs | http::http_no_proxy | covered | `suite/serve` proxy: "no_proxy", "NO_PROXY", "no_proxy, setting"; the setting of gix stands for these variables |
| tests/gix/repository/config/transport_options.rs | http::http_proxy_with_username | translated | `suite/serve` proxy: "a name alone", "a name alone, no helper", "a helper for another proxy" |
| tests/gix/repository/config/transport_options.rs | http::http_ssl_cainfo_suppressed_by_ | not applicable | bgit does not choose the TLS version, turn off checks or read settings of Windows; it says `unsupported:`, tested by `suite/http` settings: "refused, schannelUseSSLCAInfo = false" |
| tests/gix/repository/config/transport_options.rs | http::http_ssl_version_default | not applicable | bgit does not choose the TLS version, turn off checks or read settings of Windows; it says `unsupported:`, tested by `suite/http` settings: "refused, sslVersion = default" |
| tests/gix/repository/config/transport_options.rs | http::http_ssl_version_empty_resets_prior_values | not applicable | bgit does not choose the TLS version, turn off checks or read settings of Windows; it says `unsupported:`, tested by `suite/http` settings: "refused, sslVersion = tlsv1.3" |
| tests/gix/repository/config/transport_options.rs | http::http_ssl_version_min_max_overrides_ssl_version | not applicable | bgit does not choose the TLS version, turn off checks or read settings of Windows; it says `unsupported:`, tested by `suite/http` settings: "refused, sslVersion = tlsv1.3" |
| tests/gix/repository/config/transport_options.rs | http::http_verbose | not applicable | a setting of gix for the messages of curl; git has GIT_CURL_VERBOSE, and bgit does not use curl |
| tests/gix/repository/config/transport_options.rs | http::https_specific_proxy_empty | translated | `suite/serve` proxy: "empty before all" |
| tests/gix/repository/config/transport_options.rs | http::https_specific_proxy_is_only_a_fallback | translated | `suite/serve` proxy: "setting, https", "setting before all" |
| tests/gix/repository/config/transport_options.rs | http::https_specific_proxy_only | covered | `suite/serve` proxy: "https", "HTTPS_PROXY", "other kind" |
| tests/gix/repository/config/transport_options.rs | http::proxy_without_protocol_is_defaulted_to_http | translated | `suite/serve` proxy: "setting without scheme" |
| tests/gix/repository/config/transport_options.rs | http::remote_overrides | translated | `suite/serve` proxy: "of the remote", "of the remote, empty", "of the remote, a way" |
| tests/gix/repository/config/transport_options.rs | http::remote_overrides_match_exact_subsection_bytes | translated | `suite/serve` proxy: "of another remote" |
| tests/gix/repository/config/transport_options.rs | http::simple_configuration | translated | `suite/http` settings: "headers, headers taken back", "user agent", "no redirects"; `lowSpeedLimit`, `version`, `sslVersion` and `schannelCheckRevoke` are `unsupported:`, "refused, …" there |
| tests/gix/repository/config/transport_options.rs | http::ssl_no_verify_takes_precedence | not applicable | bgit always checks certificates; GIT_SSL_NO_VERIFY is `unsupported:`, tested by `suite/http` https |
| tests/gix/repository/config/transport_options.rs | http::ssl_verify_disabled | not applicable | bgit always checks certificates; `http.sslVerify=false` is `unsupported:`, tested by `suite/http` https |
| tests/gix/repository/config/transport_options.rs | http::url_scoped_configuration_is_ranked_per_key | translated | `suite/http` settings: "headers, best for each" |
| tests/gix/repository/discard.rs | discard_removes_an_index_entry_below_a_non_directory_parent | translated | `suite/worktree` restored: file in place of the folder |
| tests/gix/repository/discard.rs | discard_uses_attributes_that_survive_untracked_cleanup | covered | `suite/attr` line_ends_out: .gitattributes only in the worktree |
| tests/gix/repository/discard.rs | discard_uses_the_lock_and_target_of_a_symlinked_index | not applicable | gitoxide.core.indexFile: symlinked alternate index |
| tests/gix/repository/discard.rs | discard_uses_worktree_attributes_for_unselected_attribute_files | translated | `suite/worktree` restored: rules changed, rules gone, rules new, rules of a folder |
| tests/gix/repository/discard.rs | discarding_another_path_preserves_resolve_undo | translated | `suite/worktree` restored: solved conflict |
| tests/gix/repository/discard.rs | discards_paths_outside_collapsed_directories_and_writes_the_expected_tree | translated | `suite/worktree` restored: index of folders, where bgit says `unsupported:`, and index of files |
| tests/gix/repository/discard.rs | keeps_racy_unselected_edits_visible_after_rewriting_the_index | translated | `suite/worktree` restored: edits as old as the index |
| tests/gix/repository/discard.rs | preserves_the_active_alternate_index_during_cleanup | not applicable | gitoxide.core.indexFile: alternate index during discard |
| tests/gix/repository/discard.rs | rejects_overlapping_sparse_paths_before_discarding_any_path | translated | `suite/worktree` restored: index of folders; bgit says `unsupported:` |
| tests/gix/repository/discard.rs | restoring_ignore_rules_protects_selected_untracked_files | translated | `suite/worktree` restored: rule of names to leave out comes back |
| tests/gix/repository/discard.rs | untracked_paths_are_literal_regardless_of_pathspec_configuration | translated | `suite/worktree` cleaned by words: signs of patterns, signs taken as they are |
| tests/gix/repository/discard.rs | validates_every_restore_before_replacing_files | covered | `suite/worktree` selected: eol rule only in the index, restore directory and paths: `d a/q`, `checkout -- a` |
| tests/gix/repository/excludes.rs | at_entry_infers_directories_only_without_a_mode | covered | `suite/worktree` rules: ignored, `sub/sub-Dir/` that is not there and `suite/attr` ignore files |
| tests/gix/repository/excludes.rs | empty_core_excludes | not applicable | gitoxide strict/lenient mode for empty core.excludesFile; git ignores it |
| tests/gix/repository/excludes.rs | missing_core_excludes_is_ignored | covered | `suite/configfile` places: core.excludesFile=/none |
| tests/gix/repository/excludes.rs | relative_core_excludes_file_resolves_against_the_worktree_root | covered | `suite/configfile` own ways: relative core.excludesFile `ign` asked from sub |
| tests/gix/repository/excludes.rs | worktree_info_exclude_from_common_dir | covered | `suite/status` scenarios: linked_worktree, `excl` by the common info/exclude |
| tests/gix/repository/filter.rs | conversion_safety_respects_configuration_trust | not applicable | gitoxide trust model for configuration section filtering |
| tests/gix/repository/filter.rs | encoding_feature_groups | covered | `suite/attr` contents encoded: encoding conversions |
| tests/gix/repository/filter.rs | legacy_driver_names_are_canonical | translated | `suite/worktree` drivers of old names |
| tests/gix/repository/filter.rs | pipeline_in_nonbare_repo_without_index | not applicable | gitoxide API: filter pipeline construction without an index |
| tests/gix/repository/filter.rs | pipeline_in_repo_without_special_options | not applicable | gitoxide API: filter pipeline construction |
| tests/gix/repository/filter.rs | pipeline_with_autocrlf | covered | `suite/attr` conversions and line_ends_out, contents converted |
| tests/gix/repository/filter.rs | pipeline_worktree_file_to_object | covered | `suite/write` repositories_inside_v2/_v4: embedded, hollow, through a link and `suite/attr` changed: pipes |
| tests/gix/repository/filter.rs | repo_local_filter_driver_configuration_overrides_global_configuration | covered | `suite/configfile` places: local over global for each key |
| tests/gix/repository/filter.rs | worktree_file_to_object_opens_submodules_after_path_options_were_consumed | not applicable | gitoxide API: submodule open ordering in filter pipeline |
| tests/gix/repository/filter.rs | worktree_file_to_object_recomputes_submodule_trust | not applicable | gitoxide trust model recomputation in filter pipeline |
| tests/gix/repository/fsmonitor.rs | async_repository_server_preserves_linked_worktree_context_and_shutdown | not applicable | gitoxide's built-in fsmonitor server with IPC; bgit has no fsmonitor daemon |
| tests/gix/repository/fsmonitor.rs | bare_repositories_cannot_start_a_worktree_monitor | not applicable | gitoxide's built-in fsmonitor server with IPC; bgit has no fsmonitor daemon |
| tests/gix/repository/fsmonitor.rs | daemon_commands_use_the_server_context | not applicable | gitoxide's built-in fsmonitor server with IPC; bgit has no fsmonitor daemon |
| tests/gix/repository/fsmonitor.rs | embedded_server_uses_linked_worktree_layout_and_idle_options | not applicable | gitoxide's built-in fsmonitor server with IPC; bgit has no fsmonitor daemon |
| tests/gix/repository/fsmonitor.rs | server_context_resolves_repository_paths_and_filesystem_options | not applicable | gitoxide's built-in fsmonitor server with IPC; bgit has no fsmonitor daemon |
| tests/gix/repository/location.rs | bare_repositories_and_missing_checkouts_do_not_require_canonicalization | not applicable | gitoxide Repository.make_paths_absolute() |
| tests/gix/repository/location.rs | linked_worktree_paths_are_anchored_independently | not applicable | gitoxide Repository.make_paths_absolute() |
| tests/gix/repository/location.rs | relative_paths_retain_runtime_state_and_the_selected_index_after_changing_cwd | not applicable | gitoxide Repository.make_paths_absolute() |
| tests/gix/repository/mailmap.rs | empty_when_no_mailmap_present | translated | `suite/rev` gix, scene `people`: `shortlog -se HEAD` |
| tests/gix/repository/mailmap.rs | reads_existing_mailmap_from_worktree_root | translated | `suite/rev` gix, scene `people-mapped`: `shortlog -se HEAD` |
| tests/gix/repository/mailmap.rs | worktree_symlinks_are_rejected_but_configured_mailmaps_may_follow_them | translated | `suite/rev` gix, scene `people-linked`: `-c mailmap.file=.mailmap shortlog -se HEAD` |
| tests/gix/repository/merge.rs | final_index_is_independent_of_mutable_tree_and_diagnostics | not applicable | what a caller changes in the result of a merge before it asks for the index; git writes the index itself, which scene `large` of `suite/rev` gix compares |
| tests/gix/repository/merge.rs | index_wrappers_reuse_existing_metadata_without_writing | not applicable | gitoxide index File wrapper memory reuse for Rust |
| tests/gix/repository/merge.rs | large_text_merges_ignore_the_diff_size_threshold | translated | `suite/rev` gix, scene `large`: `merge-tree -z --write-tree A C` |
| tests/gix/repository/merge.rs | tree_merge_options | translated | `suite/rev` gix, scene `moved`: `-c merge.renames=false merge side` |
| tests/gix/repository/merge.rs | tree_merge_options_directory_renames | translated | `suite/rev` gix, scene `moved-settings`: `-c merge.renames=false -c merge.directoryRenames=bogus merge side` |
| tests/gix/repository/mod.rs | dirwalk::basics | translated | `suite/rev` gix, scene `litter`: `status --porcelain` |
| tests/gix/repository/mod.rs | dirwalk::dirwalk_iter_does_not_collapse_a_file_glob_match | translated | `suite/rev` gix, scene `litter`: `ls-files -o --directory '*/empty-file'` |
| tests/gix/repository/mod.rs | dirwalk::dirwalk_iter_reports_a_worker_panic | not applicable | Rust panic propagation from a worker thread |
| tests/gix/repository/mod.rs | dirwalk::dirwalk_iter_reports_caller_cancellation | not applicable | Rust cancellation pattern with Cell<bool> |
| tests/gix/repository/mod.rs | dirwalk::dropping_dirwalk_leaves_its_caller_flag_clear | not applicable | Rust iterator drop behavior for AtomicBool |
| tests/gix/repository/mod.rs | format_version::already_v1_does_not_repeat_upgrade_validation | translated | `suite/cli` upgrades: already v1 |
| tests/gix/repository/mod.rs | format_version::upgrade_to_v1_accepts_grandfathered_extensions | translated | `suite/cli` upgrades: noop, preciousObjects, worktreeConfig, partialClone |
| tests/gix/repository/mod.rs | format_version::upgrade_to_v1_rejects_extension_subsections | translated | `suite/cli` upgrades: subsection |
| tests/gix/repository/mod.rs | format_version::upgrade_to_v1_rejects_unknown_and_v1_only_extensions | translated | `suite/cli` upgrades: unknown |
| tests/gix/repository/mod.rs | index::basics | translated | `suite/rev` gix, scene `empty`: `ls-files` |
| tests/gix/repository/mod.rs | index::checksum_verification_respects_configuration_trust | translated | `suite/rev` gix, scene `index-sum`: `-c index.skipHash=false ls-files -s` |
| tests/gix/repository/mod.rs | index::missing_shared_index_is_an_error | translated | `suite/rev` gix, scene `split`: `ls-files` |
| tests/gix/repository/mod.rs | repository_is_send | not applicable | Rust Send trait bounds |
| tests/gix/repository/mod.rs | size_in_memory | not applicable | Rust memory size of Repository struct |
| tests/gix/repository/mod.rs | thread_safe_repository_is_sync | not applicable | Rust Send+Sync trait bounds |
| tests/gix/repository/note.rs | add_to_an_exact_fully_qualified_reference | translated | `suite/rev` gix, scene `noted`: `notes --ref=refs/worktree/tix/notes add -m x HEAD` |
| tests/gix/repository/note.rs | custom_commit_message_is_used_for_mutations | not applicable | the message of the commit of notes is the caller's choice; git has its own fixed ones, which scene `notes` of `suite/rev` gix compares |
| tests/gix/repository/note.rs | mutations_follow_symbolic_references_to_their_direct_target | translated | `suite/rev` gix, scene `noted`: `notes --ref=outer-alias add -f -m second HEAD` |
| tests/gix/repository/note.rs | mutations_reject_non_commit_notes_ref_targets | translated | `suite/rev` gix, scene `noted`: `notes --ref=tree add -f -m replacement HEAD` |
| tests/gix/repository/note.rs | query_and_mutate_a_configured_notes_ref | translated | `suite/rev` gix, scene `notes`: `notes add -f -m second HEAD:f` |
| tests/gix/repository/note.rs | query_and_mutate_multiple_notes_refs | translated | `suite/rev` gix, scene `noted`: `log --notes='refs/notes/revie?' --notes='refs/notes/[s]ecurity'` |
| tests/gix/repository/notify/mod.rs | all_coverage_services_a_malformed_index_without_opening_a_repository | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_coverage_services_an_index_symlink_loop_without_opening_a_repository | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::deferred_registration_verifies_changes_between_discovery_and_installation | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::manual_refresh_invalidates_every_checkout | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::added_moved_and_removed_worktrees_reconcile_through_native_events | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::additional_paths_cover_missing_files_and_external_directory_descendants | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::additional_paths_work_without_builtin_coverage_and_survive_rescan | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::application_only_write_reports_its_id_and_statistics_without_git_changes | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::bare_main_covers_other_checkouts_with_all_and_ignore_aware_coverage | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::files_and_private_metadata_are_routed_from_main_and_linked_checkouts | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::linked_checkouts_filter_the_same_filename_with_their_own_rules | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::metadata_only_mode_keeps_private_operations_and_membership_live | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::reftable_metadata_only_shared_references_notify_through_native_events | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::reftable_private_heads_and_shared_references_are_routed_through_native_events | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::native::worktree_filter_reduces_native_coverage_and_skips_excluded_indexes | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::pooled_worktrees_verify_the_initial_inventory_without_invalidating_the_baseline | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | all_worktrees::startup_is_selected_only_by_default_and_all_worktrees_requires_metadata | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | application_writes_classify_rules_and_coalesce_literal_paths | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | async_service_readiness_and_shutdown_keep_the_shared_repository_behavior | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | ignore_aware_worktree_only_coverage_skips_ignored_subtrees | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | manual_monitor_refresh_invalidates_every_enabled_cache | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | merging_paths_cannot_narrow_an_unscoped_rule_change | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | metadata_layout_uses_native_windows_paths_including_missing_dependencies | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | monitor_defers_worktree_discovery_until_service | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | monitor_rejects_invalid_options | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | monitor_reports_recovery_during_quiet_backoff_until_coverage_is_repaired | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::default_file_exclusions_preserve_tracked_files_and_negations | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::external_ignore_edits_refresh_directory_coverage | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::ignore_and_index_events_refresh_coverage_without_publishing_metadata | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::index_backed_ignore_blob_changes_refresh_coverage | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::linked_worktree_inside_common_directory_publishes_classified_file_changes | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::pattern_dependencies_detect_creation_and_refresh_ignore_aware_coverage | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::pooled_external_ignore_symlink_target_edits_refresh_the_cache | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::raw_watcher_fences_unfiltered_events_and_replaces_registration | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::shared_repository_and_raw_watches_keep_independent_ignore_semantics | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::staging_an_ordinary_file_only_invalidates_the_index | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | native::tracked_ignored_file_events_survive_unicode_aliases | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | nested_repositories_are_discovered_during_ignore_aware_service | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | overflowing_scheduling_durations_are_rejected | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | pattern_dependencies_include_optional_candidates_and_selected_fallbacks | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | pattern_dependencies_report_only_errors_relevant_to_the_selected_coverage | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | pattern_dependencies_respect_permissions_and_watch_boundaries | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | standalone_changes_use_the_default_scope_limits | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/mod.rs | topology::removing_and_restoring_an_untracked_directory_keeps_status_incremental | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/processing.rs | cancelling_processing_keeps_active_work_and_unclaimed_results_on_workers | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/processing.rs | dropping_an_idle_owner_releases_state_off_the_executor | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/processing.rs | processing_failures_can_return_the_monitor_and_panics_report_task_errors | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/processing.rs | processing_uses_the_service_worker_and_retains_simultaneous_changes_and_errors | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/processing.rs | shutdown_batches_removals_from_monitor_and_state | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/processing.rs | status_handles_travel_with_the_monitor | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/recovery.rs | coverage_status_distinguishes_inactivity_retry_and_verification | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/recovery.rs | primary_git_directory_changes_retire_status_handles | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/recovery.rs | shared_metadata_does_not_prevent_linked_coverage_from_becoming_healthy | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/subscriptions.rs | a_bare_monitor_can_activate_application_dependencies_without_an_opener | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/subscriptions.rs | application_only_ids_survive_rescan_reassignment_and_removal | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/subscriptions.rs | application_updates_preserve_invalidations_and_release_the_final_watch | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/subscriptions.rs | checkout_coverage_switches_without_retiring_worktree_metadata | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/subscriptions.rs | failed_updates_keep_the_new_selection_and_can_be_corrected_in_place | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/subscriptions.rs | metadata_only_all_worktrees_retains_private_views_without_checkout_inventory | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/subscriptions.rs | selection_updates_retire_and_add_checkouts_without_replacing_the_primary | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/notify/subscriptions.rs | subscription_resolution_is_atomic_and_keeps_the_original_relative_base | not applicable | integration tests for gitoxide's RepositoryMonitor daemon; bgit has no daemon |
| tests/gix/repository/object.rs | commit::multi_line_commit_message_uses_first_line_in_ref_log_ref_nonexisting | translated | `suite/rev` gix, scene `unborn`: `commit -q -m 'hello there \r\n\nthe body'` |
| tests/gix/repository/object.rs | commit::parent_in_initial_commit_causes_failure | translated | `suite/rev` gix, scene `empty`: `commit-tree $(git hash-object -t tree /dev/null) -p $(git hash-object -t tree /dev/null) -m x` |
| tests/gix/repository/object.rs | commit::single_line_initial_commit_empty_tree_ref_nonexisting | translated | `suite/rev` gix, scene `empty`: `commit -q --allow-empty -m initial` |
| tests/gix/repository/object.rs | commit_as::specify_committer_and_author | translated | `suite/rev` gix, scene `authors`: `commit -q --allow-empty -m initial` |
| tests/gix/repository/object.rs | edit_tree::from_head_tree | translated | `suite/rev` gix, scene `trees`: `this/subdir/that && "$0" write-tree` |
| tests/gix/repository/object.rs | edit_tree::missing_objects_and_illformed_path_components_trigger_error | translated | `suite/rev` gix, scene `trees`: `MISSING,non-existing && "$0" write-tree` |
| tests/gix/repository/object.rs | edit_tree::remove_leaf_rejects_tree_entries | translated | `suite/rev` gix, scene `trees`: `rm --cached A` |
| tests/gix/repository/object.rs | edit_tree::submodules_are_not_checked_for_existence | translated | `suite/rev` gix, scene `trees`: `160000,MISSING,sub && "$0" write-tree` |
| tests/gix/repository/object.rs | empty_objects_are_always_present_but_not_in_plumbing | translated | `suite/rev` gix, scene `empty`: `cat-file -t $(git hash-object -t tree /dev/null)` |
| tests/gix/repository/object.rs | find::empty_blob | translated | `suite/rev` gix, scene `empty`: `cat-file -e $(git hash-object /dev/null)` |
| tests/gix/repository/object.rs | find::empty_blob_can_be_found_if_it_exists | translated | `suite/rev` gix, scene `empty`: `hash-object -w /dev/null` |
| tests/gix/repository/object.rs | find::empty_tree_can_always_be_found | translated | `suite/rev` gix, scene `empty`: `cat-file -p $(git hash-object -t tree /dev/null)` |
| tests/gix/repository/object.rs | find::find_and_try_find_with_and_without_object_cache | not applicable | gitoxide object cache toggling |
| tests/gix/repository/object.rs | new_commit | translated | `suite/rev` gix, scene `authors`: `commit-tree $(git hash-object -t tree /dev/null) -m initial` |
| tests/gix/repository/object.rs | new_commit_as | translated | `suite/rev` gix, scene `authors`: `commit-tree $(git hash-object -t tree /dev/null) -m message` |
| tests/gix/repository/object.rs | object_checks_preserve_index_load_errors_while_writes_stay_permissive | not applicable | gitoxide index-loading error propagation for Rust |
| tests/gix/repository/object.rs | object_database_impl::empty_tree_is_always_present | not applicable | Rust Find/Exists/FindHeader trait implementations |
| tests/gix/repository/object.rs | tag::simple | translated | `suite/rev` gix, scene `tags`: `tag -a -m 'a multi\nline message' v1.0.0` |
| tests/gix/repository/object.rs | write_blob::from_slice | translated | `suite/rev` gix, scene `empty`: `hash-object -w /dev/null` |
| tests/gix/repository/object.rs | write_blob::from_stream | translated | `suite/rev` gix, scene `empty`: `hash-object -w /dev/null` |
| tests/gix/repository/object.rs | write_object::blob_write_to_implementation | not applicable | Rust WriteTo trait implementation |
| tests/gix/repository/object.rs | write_object::commit_with_invalid_author | translated | `suite/rev` gix, scene `empty`: `-c user.name='1 < 0' commit-tree $(git hash-object -t tree /dev/null) -m x` |
| tests/gix/repository/object.rs | write_object::empty_tree | translated | `suite/rev` gix, scene `empty`: `mktree </dev/null` |
| tests/gix/repository/object.rs | writes_avoid_io_using_duplicate_check | not applicable | gitoxide ODB deduplication for Rust |
| tests/gix/repository/object.rs | writes_of_new_objects_do_not_refresh_the_object_database | not applicable | gitoxide internal ODB refresh avoidance for Rust |
| tests/gix/repository/open.rs | bare_repo_with_index | covered | `suite/where` places: r/bare-indexed.git |
| tests/gix/repository/open.rs | bare_with_worktree_is_still_bare | translated | `suite/where` openings: opening link |
| tests/gix/repository/open.rs | config_overrides_by_trust_take_precedence_and_rerun_on_reload | not applicable | gitoxide trust override + repo.reload() API |
| tests/gix/repository/open.rs | core_worktree_cli_override_does_not_override_bare | translated | `suite/where` openings: core.worktree from outside |
| tests/gix/repository/open.rs | core_worktree_paths_are_literal | covered | `suite/where` places: r/apart |
| tests/gix/repository/open.rs | discovery_checks_ownership_before_applying_open_trust | covered | `suite/where` owner: safe.directory |
| tests/gix/repository/open.rs | drive_relative_common_dir_is_rejected_during_opening | not applicable | Windows drive-relative path handling |
| tests/gix/repository/open.rs | drive_relative_index_is_rejected_during_opening | not applicable | Windows drive-relative path handling |
| tests/gix/repository/open.rs | enforced_full_trust_keeps_the_configured_checkout | not applicable | gitoxide with_enforced_trust(Trust::Full) API |
| tests/gix/repository/open.rs | enforced_reduced_trust_survives_safe_directory_and_reload | not applicable | gitoxide enforced trust + safe.directory + reload API |
| tests/gix/repository/open.rs | enforced_trust_is_local_to_the_opened_worktree | not applicable | gitoxide enforced trust scoping API |
| tests/gix/repository/open.rs | git_dir_environment_override_supplies_initial_trust | not applicable | gitoxide trust from GIT_DIR env var API |
| tests/gix/repository/open.rs | git_index_file_empty_is_invalid_even_with_lenient_config | not applicable | gitoxide index file validation with lenient_config API |
| tests/gix/repository/open.rs | git_index_file_missing_yields_no_index | not applicable | gitoxide index file missing handling API |
| tests/gix/repository/open.rs | git_index_file_overrides_the_index_in_the_git_dir | not applicable | gitoxide-specific gitoxide.core.indexFile |
| tests/gix/repository/open.rs | git_index_file_receives_writes_while_the_git_dir_index_is_locked | not applicable | gitoxide index override + concurrent locking API |
| tests/gix/repository/open.rs | index_paths_are_absolute_and_use_the_selected_values_base | not applicable | gitoxide-specific gitoxide.core.indexFile |
| tests/gix/repository/open.rs | late_worktree_demotion_applies_to_local_and_worktree_configuration | not applicable | gitoxide late worktree demotion + trust + strict_config API |
| tests/gix/repository/open.rs | missing_config_file::bare | covered | `suite/where` places: r/bare-no-config.git |
| tests/gix/repository/open.rs | missing_config_file::non_bare | covered | `suite/where` places: r/no-config |
| tests/gix/repository/open.rs | natively_bare_repo_itself_is_common | not applicable | gitoxide Repository::kind() enum value; the bare behavior is tested in `suite/where` places |
| tests/gix/repository/open.rs | non_bare_non_git_repo_without_worktree | covered | `suite/where` places: r/non-bare |
| tests/gix/repository/open.rs | non_bare_reftable | covered | `suite/refs` refusals: reftable unsupported |
| tests/gix/repository/open.rs | non_bare_repo_with_git_extension | covered | `suite/where` places: r/repo.git |
| tests/gix/repository/open.rs | non_bare_split_worktree | covered | `suite/where` places: r/apart |
| tests/gix/repository/open.rs | non_bare_split_worktree_invalid_worktree_path_boolean | translated | `suite/where` openings: opening no-value |
| tests/gix/repository/open.rs | non_bare_split_worktree_invalid_worktree_path_empty | translated | `suite/where` openings: opening empty |
| tests/gix/repository/open.rs | non_bare_turned_bare | translated | `suite/where` openings: opening turned, both |
| tests/gix/repository/open.rs | none_bare_repo_without_index | covered | `suite/where` places: r/no-index |
| tests/gix/repository/open.rs | not_a_repository::shows_proper_error | covered | `suite/where` places: r/non-repo |
| tests/gix/repository/open.rs | object_caches::default_git_and_custom_caches | not applicable | gitoxide's object and pack caching configuration for Rust |
| tests/gix/repository/open.rs | object_caches::disabled | not applicable | gitoxide's object cache disabled flag for Rust |
| tests/gix/repository/open.rs | object_caches::reduced_trust_preserves_small_and_disabled_caches | not applicable | gitoxide's object cache budget under reduced trust for Rust |
| tests/gix/repository/open.rs | object_format_extension::ignores_compat_object_format_without_repository_format_version | translated | `suite/where` format versions: v0-unversioned-ext |
| tests/gix/repository/open.rs | object_format_extension::rejects_alternate_object_storage | translated | `suite/where` format versions: v1-unknown-ext (unknown extensions rejected on v1) |
| tests/gix/repository/open.rs | object_format_extension::rejects_compat_object_format | translated | `suite/where` format versions: v0-compat; what v1 allows is `unsupported:` |
| tests/gix/repository/open.rs | object_format_extension::rejects_future_repository_format_versions | translated | `suite/where` format versions: v2 (rejected) |
| tests/gix/repository/open.rs | object_format_extension::rejects_object_format_on_v0_repo | translated | `suite/where` format versions: v0-objformat-sha1 (v1-only on v0 rejected) |
| tests/gix/repository/open.rs | object_format_extension::repository_extensions_follow_git_format_version | translated | `suite/where` format versions: v0-unknown-ext, v0-noop, v1-noop, v1-plain |
| tests/gix/repository/open.rs | object_refresh::cloning_preserves_runtime_refresh_overrides | not applicable | gitoxide's internal object refresh mode for Rust handles |
| tests/gix/repository/open.rs | object_refresh::defaults_to_a_configurable_freshness_window | not applicable | gitoxide's internal ODB refresh timing for Rust |
| tests/gix/repository/open.rs | object_refresh::rejected_refresh_configuration_preserves_object_cache_settings | not applicable | gitoxide's internal ODB refresh and cache interaction for Rust |
| tests/gix/repository/open.rs | object_refresh::unrelated_config_edits_preserve_runtime_refresh_overrides | not applicable | gitoxide's internal ODB refresh mode preservation for Rust |
| tests/gix/repository/open.rs | on_root_with_decomposed_unicode | not applicable | macOS-specific Unicode decomposition at filesystem root; Linux does not precompose |
| tests/gix/repository/open.rs | open_path_as_is::bare_repos_open_normally | not applicable | gitoxide open_path_as_is() API without discovery |
| tests/gix/repository/open.rs | open_path_as_is::git_dir_within_worktrees_open_normally | not applicable | gitoxide open_path_as_is() API |
| tests/gix/repository/open.rs | open_path_as_is::worktrees_cannot_be_opened | not applicable | gitoxide open_path_as_is() API rejection |
| tests/gix/repository/open.rs | open_permissions_is_isolated | not applicable | gitoxide's Permissions struct API |
| tests/gix/repository/open.rs | options_open_and_discover_honor_initial_and_enforced_trust | not applicable | gitoxide with_trust/with_enforced_trust/bail_if_untrusted API |
| tests/gix/repository/open.rs | reduced_trust_caps_worker_counts | not applicable | gitoxide thread limit |
| tests/gix/repository/open.rs | relative_worktrees_extension::requires_v1_and_a_valid_boolean | translated | `suite/where` format versions: v0-relwt (rejected as v1-only on v0) |
| tests/gix/repository/open.rs | reload_preserves_the_gitfile_checkout_as_a_fallback | not applicable | gitoxide repo.reload() API preserving gitfile-inferred worktree |
| tests/gix/repository/open.rs | safe_directory_matches_the_discovered_checkout_or_bare_git_directory | covered | `suite/where` owner: matches path |
| tests/gix/repository/open.rs | safe_directory_promotion_applies_to_worktree_and_namespace | translated | `suite/where` owner, folder `moved`: `rev-parse --show-toplevel` and `status -s` by `safe.directory`; the namespace by configuration is gitoxide's own, git has only GIT_NAMESPACE, which is `unsupported:` here |
| tests/gix/repository/open.rs | size_limits_accept_only_trusted_configuration | not applicable | gitoxide decode size limits under trust levels |
| tests/gix/repository/open.rs | submodules::by_their_worktree_checkout_and_git_modules_dir | covered | `suite/where` places: sub/with/m1 |
| tests/gix/repository/open.rs | worktree::with_worktree_configs | translated | `suite/where` openings: configuration of configs, one, two |
| tests/gix/repository/open.rs | worktree_of_bare_repo | covered | `suite/where` places: r/worktrees/from-bare/c |
| tests/gix/repository/open.rs | worktree_of_bare_repo_with_uppercase_admin_directory | not applicable | .GIT uppercase admin directory is not the same as .git on Linux; macOS/Windows specific |
| tests/gix/repository/open.rs | worktree_of_natively_bare_repo | covered | `suite/where` places: r/worktrees/from-bare/c (worktrees created from bare repos) |
| tests/gix/repository/pathspec.rs | cleanup_keeps_unselected_ignored_directories_opaque | translated | `suite/worktree` cleaned by words: folder left out |
| tests/gix/repository/pathspec.rs | defaults_are_taken_from_repo_config | not applicable | gitoxide-specific config key `gitoxide.pathspec.icase` |
| tests/gix/repository/pathspec.rs | filesystem_case_folding_is_opt_in | not applicable | gitoxide API: pathspec inherit_ignore_case option |
| tests/gix/repository/pathspec.rs | implicit_pathspecs_use_the_requested_prefix_scope | not applicable | gitoxide API: pathspec prefix scope |
| tests/gix/repository/pathspec.rs | index_entries_with_paths_selects_gitlinks_for_literal_directory_pathspecs | translated | `suite/worktree` cleaned by words: words with a slash at the end |
| tests/gix/repository/reference.rs | head::detached | translated | `suite/rev` gix, scene `detached`: `symbolic-ref HEAD` |
| tests/gix/repository/reference.rs | head::symbolic | translated | `suite/rev` gix, scene `names`: `symbolic-ref HEAD` |
| tests/gix/repository/reference.rs | head::symbolic_snapshot_prefers_cached_peeled_id | not applicable | gitoxide Reference snapshot caching for Rust |
| tests/gix/repository/reference.rs | head::unborn | translated | `suite/rev` gix, scene `unborn`: `symbolic-ref HEAD` |
| tests/gix/repository/reference.rs | iter_references::all | translated | `suite/rev` gix, scene `refs`: `for-each-ref` |
| tests/gix/repository/reference.rs | iter_references::prefixed | translated | `suite/rev` gix, scene `refs`: `for-each-ref refs/heads/ refs/remotes/origin/` |
| tests/gix/repository/reference.rs | iter_references::prefixed_and_peeled | translated | `suite/rev` gix, scene `refs`: `for-each-ref --format='%(refname) %(symref) %(*objectname)'` |
| tests/gix/repository/reference.rs | iter_references::tags | translated | `suite/rev` gix, scene `refs`: `for-each-ref refs/tags` |
| tests/gix/repository/reference.rs | reference_snapshot_comparison_matches_plumbing | not applicable | Rust snapshot equality and hashing |
| tests/gix/repository/reference.rs | set_namespace::affects_edits_and_iteration | not applicable | namespaces of refs are `unsupported:` in bgit (`--namespace` and GIT_NAMESPACE); without them git lists such refs by their whole names |
| tests/gix/repository/reference.rs | try_find_reference_with_existing_ref_as_path_prefix_returns_none | translated | `suite/rev` gix, scene `refs`: `rev-parse refs/heads/A/new` |
| tests/gix/repository/remote.rs | find_default_remote::works_on_detached_heads | translated | `suite/remote` odd remotes: "one alone, detached" |
| tests/gix/repository/remote.rs | find_fetch_remote::symbol_name | covered | `suite/remote` config: remote get-url origin |
| tests/gix/repository/remote.rs | find_fetch_remote::urls | covered | `suite/remote` fetch: `fetch ../up`, `fetch ../up side:got`, a URL in place of a name |
| tests/gix/repository/remote.rs | find_remote::bad_explicit_push_url_rewriting_is_reported_as_push_url | translated | `suite/remote` rewritten: "bad for the push URL" |
| tests/gix/repository/remote.rs | find_remote::bad_push_fallback_rewriting_does_not_break_fetch_remote | translated | `suite/remote` rewritten: "bad, and pushes follow" |
| tests/gix/repository/remote.rs | find_remote::bad_url_rewriting_can_be_handled_much_like_git | translated | `suite/remote` rewritten: "bad for pushes" |
| tests/gix/repository/remote.rs | find_remote::empty_url_values_reset_earlier_url_lists | translated | `suite/remote` rewritten: "emptied", "emptied at the end" |
| tests/gix/repository/remote.rs | find_remote::instead_of_url_rewriting | covered | `suite/remote` config: url.*.insteadOf, url.*.pushInsteadOf, remote -v compared |
| tests/gix/repository/remote.rs | find_remote::lookup_preserves_the_bytes_of_slash_separated_names | translated | `suite/remote` odd remotes: "bytes" |
| tests/gix/repository/remote.rs | find_remote::many_fetchspecs | covered | `suite/remote` config: set-branches --add, multiple fetch specs preserved |
| tests/gix/repository/remote.rs | find_remote::missing_fetch_urls_only_fall_back_to_url_shaped_remote_names | translated | `suite/remote` rewritten: "no URL", "a push URL alone", "names that are addresses" |
| tests/gix/repository/remote.rs | find_remote::multiple_url_rewriting_preserves_successful_rewrites_when_another_url_fails | translated | `suite/remote` rewritten: "bad for one of two" |
| tests/gix/repository/remote.rs | find_remote::multiple_urls_are_preserved_in_order_and_single_url_matches_git_first_url | translated | `suite/remote` rewritten: "several", "pushes of some" |
| tests/gix/repository/remote.rs | find_remote::push_url_and_push_specs | translated | `suite/remote` rewritten: "refspecs of a push" |
| tests/gix/repository/remote.rs | find_remote::tags_option | covered | `suite/remote` config: `remote add --tags tg`, `--no-tags ntg`, settings compared |
| tests/gix/repository/remote.rs | find_remote::typical | covered | `suite/remote` config: remote url and refspecs |
| tests/gix/repository/remote.rs | find_remote::url_rewrites_match_git_on_original_spelling_and_rule_order | translated | `suite/remote` rewritten: "by the letter", "as long as another" |
| tests/gix/repository/remote.rs | find_remote::url_shaped_subsection_supports_lookup_tracking_and_round_trip | translated | `suite/remote` rewritten: "names that are addresses" |
| tests/gix/repository/remote.rs | remote_at::anonymous_rewrites_and_saving_use_original_url_bytes | translated | `suite/remote` rewritten: "by the letter"; `suite/remote` addresses: what a clone writes down |
| tests/gix/repository/remote.rs | remote_at::legacy_url_rewrite_bases_are_canonical | translated | `suite/remote` rewritten: "old section of url", "old section of url, plain" |
| tests/gix/repository/remote.rs | remote_at::url_and_push_url | not applicable | an unnamed remote with a push URL of its own, made by calls in Rust; a URL on the command line of git has one address |
| tests/gix/repository/remote.rs | remote_at::url_rewrites_are_respected | translated | `suite/remote` rewritten: "plain" |
| tests/gix/repository/remote.rs | remote_at::url_rewrites_can_be_skipped | translated | `suite/remote` addresses: "a name", "all of it"; the configuration keeps the address as it was given |
| tests/gix/repository/remote.rs | remote_at::with_url_ignores_bad_push_fallback_rewrites | translated | `suite/remote` rewritten: "bad, and pushes follow" |
| tests/gix/repository/revision.rs | ahead_behind_counts_match_git | translated | `suite/rev` gix, scene `apart`: `rev-list --left-right --count HEAD...divergent` |
| tests/gix/repository/revision.rs | contains_matches_git_for_each_ref | translated | `suite/rev` gix, scene `apart`: `for-each-ref --contains=HEAD` |
| tests/gix/repository/revision.rs | corrupt_commit_graph_parents_retry_the_current_commit | translated | `suite/rev` gix, scene `graph-torn`: `rev-list HEAD` |
| tests/gix/repository/revision.rs | date | translated | `suite/rev` gix, scene `names`: `rev-parse 'HEAD@{2020-09-13 12:31:40 +0000}'` |
| tests/gix/repository/revision.rs | head_ahead_behind_counts_match_git_when_tracking_config_is_trusted | translated | `suite/rev` gix, scene `upstream-mapped`: `rev-list --left-right --count 'HEAD...@{upstream}' --` |
| tests/gix/repository/revision.rs | is_ancestor_follows_parents_like_git | translated | `suite/rev` gix, scene `apart`: `merge-base --is-ancestor` |
| tests/gix/repository/revision.rs | merge_base_variants_find_common_ancestors | translated | `suite/rev` gix, scene `apart`: `merge-base --all` |
| tests/gix/repository/revision.rs | missing_objects_info_does_not_prevent_merge_base | translated | `suite/rev` gix, scene `no-info`: `merge-base --all` |
| tests/gix/repository/revision.rs | nonmonotonic_corrected_dates_fall_back_to_topological_generations | translated | `suite/rev` gix, scene `dates-back`: `merge-base --is-ancestor future child` |
| tests/gix/repository/revision.rs | replacements_disable_automatic_commit_graphs_like_git | translated | `suite/rev` gix, scene `apart-replaced`: `merge-base --is-ancestor` |
| tests/gix/repository/revision.rs | shallow_boundaries_stop_ancestry_and_counting_like_git | translated | `suite/rev` gix, scene `apart-shallow`: `merge-base --is-ancestor` |
| tests/gix/repository/revision.rs | unrelated_histories_have_no_merge_base | translated | `suite/rev` gix, scene `apart`: `merge-base --octopus HEAD unrelated` |
| tests/gix/repository/revision.rs | unrelated_shallow_boundaries_are_not_decoded | translated | `suite/rev` gix, scene `shallow-unseen`: `rev-list HEAD` |
| tests/gix/repository/revision.rs | upstream_tracking_ref_names_match_git | translated | `suite/rev` gix, scene `upstream-several`: `rev-parse --symbolic-full-name --verify '@{upstream}'` |
| tests/gix/repository/shallow.rs | dev_null_overrides_a_shallow_boundary | not applicable | another file for the shallow boundaries is `unsupported:` in bgit (GIT_SHALLOW_FILE), and git has no documented option for it |
| tests/gix/repository/shallow.rs | no | translated | `suite/rev` gix, scene `shallow-none`: `rev-parse --is-shallow-repository` |
| tests/gix/repository/shallow.rs | shallow_records_match_git | translated | `suite/rev` gix, scene `shallow-trailing-data`: `rev-list HEAD` |
| tests/gix/repository/shallow.rs | traverse::boundary_is_detected_triggering_no_error | translated | `suite/rev` gix, scene `shallow-good`: `rev-list HEAD` |
| tests/gix/repository/shallow.rs | traverse::complex_graphs_can_be_iterated_despite_multiple_shallow_boundaries | translated | `suite/rev` gix, scene `shallow-cloned`: `rev-list HEAD` |
| tests/gix/repository/shallow.rs | yes | translated | `suite/rev` gix, scene `shallow-good`: `rev-parse --is-shallow-repository` |
| tests/gix/repository/state.rs | apply_mailbox | translated | `suite/cli` states: status during am |
| tests/gix/repository/state.rs | bisect | translated | `suite/cli` states: status during bisect |
| tests/gix/repository/state.rs | cherry_pick | translated | `suite/cli` states: status during cherry-pick |
| tests/gix/repository/state.rs | cherry_pick_sequence | translated | `suite/cli` states: status during cherry-pick sequence |
| tests/gix/repository/state.rs | merge | translated | `suite/cli` states: status during merge |
| tests/gix/repository/state.rs | rebase_interactive | translated | `suite/cli` states: status during rebase -i |
| tests/gix/repository/state.rs | revert | translated | `suite/cli` states: status during revert |
| tests/gix/repository/state.rs | revert_sequence | translated | `suite/cli` states: status during revert sequence |
| tests/gix/repository/submodule.rs | advisory::symlinked_gitmodules_are_rejected | covered | `suite/submodule` safety: symlinked .gitmodules |
| tests/gix/repository/submodule.rs | advisory::symlinked_gitmodules_fall_back_to_index_and_tree | not applicable | bgit refuses symlinked .gitmodules (safety, submodule/NOTES.md); git reads through it; gitoxide ignores it and falls back to index/tree |
| tests/gix/repository/submodule.rs | modules_file::is_read_from_index_if_not_in_worktree | covered | `suite/submodule` settings: modules_places from the index |
| tests/gix/repository/submodule.rs | modules_file::is_read_from_tree_if_not_in_index | covered | `suite/submodule` settings: modules_places from HEAD |
| tests/gix/repository/submodule.rs | modules_file::is_read_from_worktree | covered | `suite/submodule` settings: the normal case |
| tests/gix/repository/submodule.rs | modules_file::none_if_not_present | covered | `suite/small` name-rev: `submodule status` in a repository without submodules |
| tests/gix/repository/submodule.rs | modules_file::overrides_respect_section_trust_for_every_modules_source | not applicable | gitoxide trust model for .gitmodules configuration overrides |
| tests/gix/repository/submodule.rs | submodules::all_modules_are_active_by_default | covered | `suite/submodule` settings: no settings |
| tests/gix/repository/submodule.rs | submodules::try_path_distinguishes_missing_and_invalid_fields | covered | `suite/submodule` settings: path ..., no path |
| tests/gix/repository/submodule_merge.rs | required_submodule_discovery_and_ancestry_errors_match_git | covered | `suite/merge` links: "orphan" is the corrupt parent, and state "no lines of a configuration" the broken .gitmodules |
| tests/gix/repository/submodule_merge.rs | submodule_history_matches_git_trees_and_index_stages | covered | `suite/merge` links: nine commits with each other from nine bases, renamed, file or link before, two bases, and in every state of the repository, both ways round |
| tests/gix/repository/submodule_merge_provider.rs | configure_related_repository_skip_prevents_merge_fallback | not applicable | gitoxide configure_related_repository callback |
| tests/gix/repository/submodule_merge_provider.rs | corrupt_submodule_repository_is_an_error | translated | `suite/submodule` modules to merge: broken settings |
| tests/gix/repository/submodule_merge_provider.rs | local_submodule_history_respects_modified_graphs_and_linked_repositories | translated | `suite/submodule` modules to merge: shallow, replaced, linked from elsewhere, looked at from elsewhere |
| tests/gix/repository/worktree.rs | add::adds_a_worktree_from_a_bare_parent | translated | `suite/worktree` trees in disorder: from a bare one with settings |
| tests/gix/repository/worktree.rs | add::attached_and_detached_worktrees_are_checked_out_and_recognized_by_git | covered | `suite/worktree` worktree: `add ../w2 side` and `add -d ../w4 v1` |
| tests/gix/repository/worktree.rs | add::attached_worktrees_ignore_reference_namespaces_like_git | translated | `suite/worktree` worktrees to add: namespace foo, namespace foo/bar; bgit says `unsupported:` |
| tests/gix/repository/worktree.rs | add::bisect_and_rebase_reserve_branches_in_main_and_linked_worktrees | translated | `suite/worktree` worktrees to add: bisect, merge, apply, interactive in r and in l |
| tests/gix/repository/worktree.rs | add::common_attributes_are_applied_during_checkout | translated | `suite/worktree` worktrees to add: rules of all worktrees |
| tests/gix/repository/worktree.rs | add::configure_related_repository_skip_rolls_back_worktree_registration | not applicable | gitoxide configure_related_repository callback |
| tests/gix/repository/worktree.rs | add::failed_relative_config_update_rolls_back_worktree_addition | not applicable | gitoxide API: rollback on config update error |
| tests/gix/repository/worktree.rs | add::initial_head_reflog_respects_configuration_like_git | covered | `suite/worktree` adds: without logs |
| tests/gix/repository/worktree.rs | add::interruption_during_checkout_never_writes_an_index | not applicable | Rust cancellation during checkout |
| tests/gix/repository/worktree.rs | add::invalid_repository_format_versions_reject_relative_worktrees | translated | `suite/worktree` worktrees to add: format -1, 2, bogus, 0, 1 and relative paths; for -1 and 2 bgit says `unsupported:` |
| tests/gix/repository/worktree.rs | add::later_checkout_refuses_a_foreign_link | not applicable | gitoxide staged registration: deferred checkout validation |
| tests/gix/repository/worktree.rs | add::later_checkout_refuses_a_link_to_an_invalid_git_directory | not applicable | gitoxide staged registration: deferred checkout validation |
| tests/gix/repository/worktree.rs | add::later_checkout_refuses_existing_data_and_retains_persisted_registration | not applicable | gitoxide staged registration: deferred checkout validation |
| tests/gix/repository/worktree.rs | add::later_checkout_refuses_symlink_destinations_and_links | not applicable | gitoxide staged registration: deferred checkout validation |
| tests/gix/repository/worktree.rs | add::later_checkout_refuses_the_main_worktree | not applicable | gitoxide staged registration: deferred checkout validation |
| tests/gix/repository/worktree.rs | add::linked_worktree_cannot_check_out_a_branch_occupied_in_any_worktree | translated | `suite/worktree` trees in disorder: add a branch in use |
| tests/gix/repository/worktree.rs | add::lock_suffix_only_destination_names_match_git | covered | `suite/worktree` adds: names |
| tests/gix/repository/worktree.rs | add::mailbox_application_does_not_reserve_a_rebase_branch | translated | `suite/worktree` worktrees to add: mail in place of a rebase |
| tests/gix/repository/worktree.rs | add::registered_destinations_are_matched_through_symlinked_parents | translated | `suite/worktree` trees in disorder: add behind a link |
| tests/gix/repository/worktree.rs | add::registered_destinations_are_rejected_even_when_missing_or_empty | translated | `suite/worktree` trees in disorder: add in place of an empty one |
| tests/gix/repository/worktree.rs | add::relative_links_survive_moving_the_repository_and_worktrees_together | translated | `suite/worktree` trees in disorder: tied by relative paths |
| tests/gix/repository/worktree.rs | add::relative_worktrees_extension_does_not_enable_relative_links_by_itself | translated | `suite/worktree` worktrees to add: relative paths known |
| tests/gix/repository/worktree.rs | add::returned_repositories_and_preparation_have_absolute_paths | not applicable | gitoxide Rust API path absoluteness |
| tests/gix/repository/worktree.rs | add::separate_git_dir_preserves_main_worktree_and_its_occupied_branch | translated | `suite/worktree` worktrees to add: git folder elsewhere |
| tests/gix/repository/worktree.rs | add::shared_repository_permissions_match_git_with_shared_linking_files | translated | `suite/worktree` worktrees to add: modes, none, false, umask, own; for group and 0640 bgit says `unsupported:` |
| tests/gix/repository/worktree.rs | add::sparse_checkout_directory_patterns_include_gitlinks_on_every_host | translated | `suite/worktree` sparse worktrees: a submodule by a pattern of folders |
| tests/gix/repository/worktree.rs | add::sparse_checkout_empty_missing_disabled_and_custom_cone_patterns_match_git | translated | `suite/worktree` sparse worktrees: nothing changed, no patterns, empty, off, a folder, a file, parts |
| tests/gix/repository/worktree.rs | add::sparse_checkout_inherits_main_and_linked_patterns_like_git | covered | `suite/worktree` adds: patterns go along |
| tests/gix/repository/worktree.rs | add::sparse_checkout_pattern_copy_errors_roll_back | not applicable | gitoxide API: rollback on sparse pattern copy error |
| tests/gix/repository/worktree.rs | add::sparse_checkout_preparation_copies_patterns_and_deferred_checkout_reads_destination | not applicable | gitoxide staged registration: deferred checkout reads destination |
| tests/gix/repository/worktree.rs | add::staged_drop_and_failed_checkout_clean_unpersisted_roots | not applicable | Rust drop/cleanup for staged worktree registration |
| tests/gix/repository/worktree.rs | add::staged_registration_persists_without_checkout_and_checks_out_later | not applicable | gitoxide staged registration API |
| tests/gix/repository/worktree.rs | add::validation_failures_leave_the_destination_absent | covered | `suite/worktree` adds: occupied, taken back |
| tests/gix/repository/worktree.rs | add::worktree_config_is_inherited_before_checkout | translated | `suite/worktree` trees in disorder: settings of a worktree |
| tests/gix/repository/worktree.rs | add::worktree_config_is_optional_but_copy_errors_roll_back | not applicable | gitoxide API: rollback on config copy error |
| tests/gix/repository/worktree.rs | archive | not applicable | only checks the size of gitoxide's internal stream format (worktree.rs:2979) |
| tests/gix/repository/worktree.rs | configure_related_repository_applies_to_linked_and_main_opens | not applicable | gitoxide configure_related_repository callback |
| tests/gix/repository/worktree.rs | from_bare_parent_repo | covered | `suite/where` linked places and `suite/worktree` adds: from a bare one |
| tests/gix/repository/worktree.rs | from_nonbare_parent_repo | translated | `suite/worktree` trees in disorder: lock for a reason with |
| tests/gix/repository/worktree.rs | from_nonbare_parent_repo_set_workdir | not applicable | gitoxide Repository.set_workdir() API |
| tests/gix/repository/worktree.rs | linked_worktree_proxy_base_with_relative_linking_files | translated | `suite/worktree` worktrees to remove: tied by relative paths, from elsewhere |
| tests/gix/repository/worktree.rs | linked_worktree_proxy_base_with_symlinked_main_repo | translated | `suite/worktree` worktrees to remove: seen through a link |
| tests/gix/repository/worktree.rs | linked_worktree_removal_notifies_through_shared_metadata | not applicable | gitoxide RepositoryMonitor notification on worktree removal |
| tests/gix/repository/worktree.rs | lock::set_lock_rejects_the_main_worktree_without_changing_files | covered | `suite/worktree` locks: reasons |
| tests/gix/repository/worktree.rs | lock::set_lock_through_worktree_and_proxy_interoperates_with_git | covered | `suite/worktree` locks: reasons |
| tests/gix/repository/worktree.rs | relocate::moves_a_nested_linked_checkout_but_not_its_parent | translated | `suite/worktree` trees in disorder: one in the main worktree |
| tests/gix/repository/worktree.rs | relocate::moves_main_and_bare_repositories_and_reconnects_linked_checkouts | covered | `suite/worktree` moves: the first one: git refuses |
| tests/gix/repository/worktree.rs | relocate::refuses_a_separate_git_directory | translated | `suite/worktree` worktrees to add: git folder elsewhere |
| tests/gix/repository/worktree.rs | relocate::refuses_occupied_nested_and_missing_parent_destinations | covered | `suite/worktree` moves: a folder there, below nothing |
| tests/gix/repository/worktree.rs | remove::ambiguous_suffixes_can_be_disambiguated_with_an_exact_path | translated | `suite/worktree` trees in disorder: one of two names |
| tests/gix/repository/worktree.rs | remove::backlink_validation_is_never_forced_and_missing_checkouts_are_unregistered | translated | `suite/worktree` trees in disorder: remove with damaged HEAD, the folder above is a file |
| tests/gix/repository/worktree.rs | remove::canonical_paths_resolve_git_registered_worktrees | translated | `suite/worktree` worktrees to remove: another way to the place, through a folder that is not there, a link to it |
| tests/gix/repository/worktree.rs | remove::dirty_and_locked_worktrees_require_the_corresponding_force_level | covered | `suite/worktree` removes: changed, locked |
| tests/gix/repository/worktree.rs | remove::initialized_submodules_require_force | translated | `suite/worktree` trees in disorder: move and remove with empty modules |
| tests/gix/repository/worktree.rs | remove::late_writes_to_both_roots_require_and_succeed_with_default_retries | not applicable | gitoxide API: retry logic for concurrent writes during removal |
| tests/gix/repository/worktree.rs | remove::permits_removing_the_current_linked_worktree_but_not_the_main_worktree | translated | `suite/worktree` trees in disorder: remove from inside |
| tests/gix/repository/worktree.rs | remove::rejects_empty_targets | translated | `suite/worktree` removes: empty target |
| tests/gix/repository/worktree.rs | remove::removes_a_clean_worktree_by_suffix_without_deleting_its_branch | translated | `suite/worktree` trees in disorder: remove beside a damaged one |
| tests/gix/repository/worktree.rs | remove::removes_worktrees_from_a_repository_opened_with_a_relative_path | translated | `suite/worktree` worktrees to remove: repository by a relative path |
| tests/gix/repository/worktree.rs | remove::resolves_registered_paths_after_changing_current_directory | translated | `suite/worktree` worktrees to remove: two of one name |
| tests/gix/repository/worktree.rs | remove::submodule_safety_check_does_not_follow_symlinks | translated | `suite/worktree` worktrees to remove: a link where a submodule should be |
| tests/gix/repository/worktree.rs | remove::untracked_files_hidden_by_status_configuration_require_force | translated | `suite/worktree` worktrees to remove: new files hidden; git removes such a worktree without force, and so does bgit |
| tests/gix/repository/worktree.rs | stream | not applicable | gitoxide's own stream of entries (worktree.rs:2933) |
| tests/gix/repository/worktree.rs | stream_resolves_relative_attributes_file_like_git_archive | translated | `suite/worktree` attributes of archives |
| tests/gix/repository/worktree.rs | with_core_worktree_config::bare_relative | translated | `suite/worktree` worktree by the settings: bare and a worktree |
| tests/gix/repository/worktree.rs | with_core_worktree_config::non_existing_relative | translated | `suite/worktree` worktree by the settings: worktree gone |
| tests/gix/repository/worktree.rs | with_core_worktree_config::relative | covered | `suite/where` where: core.worktree relative and absolute and places |
| tests/gix/repository/worktree.rs | with_core_worktree_config::relative_file | translated | `suite/worktree` worktree by the settings: worktree a file |
| tests/gix/repository/worktree.rs | with_core_worktree_config::relative_from_symlinked_git_dir | translated | `suite/worktree` worktree by the settings: git folder behind a link |
| tests/gix/repository/worktree.rs | with_core_worktree_config::relative_through_symlinked_ancestor_keeps_callers_path_namespace | translated | `suite/worktree` worktree by the settings: repository behind a link |
| tests/gix/repository/worktree.rs | worktree_listing_errors_preserve_io_errors | not applicable | Rust IO error propagation |
| tests/gix/revision/replacements.rs | replacements_match_git_with_default_opening_and_raw_commit_graphs | translated | `suite/rev` gix, scene `replaced`: `--no-replace-objects rev-list HEAD` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | ambiguous_40hex_refs_are_ignored_and_we_prefer_the_object_of_the_same_name | translated | `suite/rev` gix, scene `hex`: `rev-parse $(git rev-parse HEAD~1)` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | ambiguous_short_refs_are_dereferenced | translated | `suite/rev` gix, scene `hex`: `rev-parse $(git rev-parse HEAD~1 \| cut -c1-9)` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | blob_and_tree_can_be_disambiguated_by_type | translated | `suite/rev` short_ids: `rev-parse --verify P^{tree}` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | commits_can_be_disambiguated_with_commit_specific_transformations | translated | `suite/rev` short_ids: `rev-parse --verify P^{commit}` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | dangling_references_do_not_win_revision_lookup | translated | `suite/rev` gix, scene `dangling`: `rev-parse main` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | duplicates_are_deduplicated_across_all_odb_types | translated | `suite/rev` reflog_edges: disambig with loose+packed same object |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | fully_failed_disambiguation_still_yields_an_ambiguity_error | translated | `suite/rev` short_ids: `rev-parse --verify P^{tree}` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | malformed_commit_and_tag_candidates_retain_decode_errors | not applicable | gitoxide error retention during disambiguation for Rust |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | missing_references_survive_other_endpoint_ambiguity | translated | `suite/rev` gix, scene `names`: `rev-parse HEAD..alias` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | prefix | translated | `suite/rev` short_ids: `rev-parse P` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | ranges_are_auto_disambiguated_by_committish | translated | `suite/rev` short_ids: `log --format=%H P..HEAD` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | reference_collisions_retain_multiple_object_candidates | translated | `suite/rev` reflog_edges: disambig with a branch named like a short id |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | repository_local_disambiguation_hints_are_overridden_by_specific_ones | translated | `suite/rev` short_ids: `rev-parse --verify P^{tree}` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | repository_local_disambiguation_hints_disambiguate | translated | `suite/rev` short_ids: `rev-parse P` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | resolved_ambiguity_does_not_hide_a_missing_symbolic_referent | translated | `suite/rev` gix, scene `names`: `rev-parse 'alias^{/wip}'` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | tags_can_be_disambiguated_with_commit_specific_transformations | translated | `suite/rev` short_ids: `rev-parse --verify P^{commit}` |
| tests/gix/revision/spec/from_bytes/ambiguous.rs | trees_can_be_disambiguated_by_blob_access | translated | `suite/rev` short_ids: `rev-parse --verify P:x` |
| tests/gix/revision/spec/from_bytes/mod.rs | access_blob_through_tree | translated | `suite/rev` gix, scene `names`: `rev-parse 'HEAD^{tree}:file'` |
| tests/gix/revision/spec/from_bytes/mod.rs | bad_objects_are_valid_until_they_are_actually_read_from_the_odb | translated | `suite/rev` gix, scene `bad`: `rev-parse cafea` |
| tests/gix/revision/spec/from_bytes/mod.rs | both_missing_symbolic_referents_are_retained | translated | `suite/rev` gix, scene `names`: `rev-parse first..second` |
| tests/gix/revision/spec/from_bytes/mod.rs | empty_tree_as_full_name | translated | `suite/rev` gix, scene `empty`: `rev-parse $(git hash-object -t tree /dev/null)` |
| tests/gix/revision/spec/from_bytes/mod.rs | index::at_stage | translated | `suite/rev` gix, scene `names`: `rev-parse :1:file` |
| tests/gix/revision/spec/from_bytes/mod.rs | invalid_head | translated | `suite/rev` gix, scene `head-missing`: `rev-parse 'HEAD^{commit}'` |
| tests/gix/revision/spec/from_bytes/mod.rs | missing_objects_are_classified_without_a_missing_reference | translated | `suite/rev` gix, scene `hex`: `rev-parse 'missing-object^{object}'` |
| tests/gix/revision/spec/from_bytes/mod.rs | missing_revision_keeps_reference_lookup_error_available_for_path_fallback | translated | `suite/rev` gix, scene `names`: `log -1 --format=%H file` |
| tests/gix/revision/spec/from_bytes/mod.rs | missing_symbolic_referents_keep_their_name | translated | `suite/rev` gix, scene `names`: `rev-parse alias` |
| tests/gix/revision/spec/from_bytes/mod.rs | missing_tree_and_index_paths_are_not_missing_references | translated | `suite/rev` gix, scene `names`: `rev-parse :missing` |
| tests/gix/revision/spec/from_bytes/mod.rs | names_are_made_available_via_references | not applicable | gitoxide Spec::first_reference() API accessor |
| tests/gix/revision/spec/from_bytes/mod.rs | non_utf8_missing_reference_names_are_preserved | translated | `suite/rev` gix, scene `names`: `rev-parse odd` |
| tests/gix/revision/spec/from_bytes/mod.rs | sibling_branch::explicit_head_uses_the_current_branch | translated | `suite/rev` gix, scene `names`: `rev-parse 'HEAD@{upstream}'` |
| tests/gix/revision/spec/from_bytes/mod.rs | sibling_branch::hex_named_branch_selectors_match_git | translated | `suite/rev` reflog_edges: deadbeef@{upstream} and deadbeef@{u} |
| tests/gix/revision/spec/from_bytes/mod.rs | sibling_branch::missing_tracking_references_are_classified | translated | `suite/rev` gix, scene `upstream-gone`: `rev-parse '@{upstream}'` |
| tests/gix/revision/spec/from_bytes/mod.rs | sibling_branch::push_and_upstream | translated | `suite/rev` gix, scene `names`: `rev-parse 'topic@{u}'`; `@{push}` is `unsupported:` |
| tests/gix/revision/spec/from_bytes/mod.rs | sibling_branch::push_to_mirror_matches_git | not applicable | unsupported in bgit, rev/NOTES.md: @{push} |
| tests/gix/revision/spec/from_bytes/mod.rs | sibling_branch::push_with_separate_upstream_remote_matches_git | not applicable | unsupported in bgit, rev/NOTES.md: @{push} |
| tests/gix/revision/spec/from_bytes/mod.rs | sibling_branch::push_without_branch_remote_matches_git | not applicable | unsupported in bgit, rev/NOTES.md: @{push} |
| tests/gix/revision/spec/from_bytes/mod.rs | sibling_branch::tracking_branch_reflog_matches_git | translated | `suite/rev` reflog_edges: deadbeef@{u}@{0} |
| tests/gix/revision/spec/from_bytes/peel.rs | peel_to_object | translated | `suite/rev` gix, scene `names`: `rev-parse 'b-tag^{object}'` |
| tests/gix/revision/spec/from_bytes/peel.rs | trailing_colon_is_equivalent_to_peel_to_tree | translated | `suite/rev` gix, scene `names`: `rev-parse @:` |
| tests/gix/revision/spec/from_bytes/peel.rs | tree_paths_preserve_git_components | translated | `suite/rev` gix, scene `names`: `rev-parse HEAD:dir/../file` |
| tests/gix/revision/spec/from_bytes/reflog.rs | by_date | translated | `suite/rev` gix, scene `names`: `rev-parse 'main@{1600000150 +0000}'` |
| tests/gix/revision/spec/from_bytes/reflog.rs | by_index | translated | `suite/rev` gix, scene `names`: `rev-parse 'HEAD@{5}'` |
| tests/gix/revision/spec/from_bytes/reflog.rs | by_index_unborn_head | translated | `suite/rev` reflog_edges: @{N} on unborn HEAD |
| tests/gix/revision/spec/from_bytes/reflog.rs | nth_prior_checkout | translated | `suite/rev` gix, scene `names`: `rev-parse '@{-1}'` |
| tests/gix/revision/spec/from_bytes/reflog.rs | nth_prior_checkout_preserves_annotated_tag_matches_git | translated | `suite/rev` reflog_edges: @{-1} with annotated tag |
| tests/gix/revision/spec/from_bytes/reflog.rs | nth_prior_checkout_to_deleted_branch_fails_like_git | translated | `suite/rev` reflog_edges: @{-1} with deleted branch |
| tests/gix/revision/spec/from_bytes/reflog.rs | nth_prior_checkout_to_deleted_branch_named_like_object_matches_git | translated | `suite/rev` reflog_edges: @{-1} after deleting hex-named branch |
| tests/gix/revision/spec/from_bytes/reflog.rs | reflog_dangling_ref_matches_git | translated | `suite/rev` reflog_edges: dang@{0} with hand-written reflog |
| tests/gix/revision/spec/from_bytes/reflog.rs | reflog_deletion_matches_git | translated | `suite/rev` reflog_edges: gone@{0} after branch -D |
| tests/gix/revision/spec/from_bytes/reflog.rs | reflog_expired_history_matches_git | translated | `suite/rev` reflog_edges: @{N} after reflog expire |
| tests/gix/revision/spec/from_bytes/reflog.rs | reflog_stale_symbolic_log_matches_git | translated | `suite/rev` reflog_edges: refs/sym@{0} without own log |
| tests/gix/revision/spec/from_bytes/reflog.rs | symbolic_references_use_their_own_log_or_the_final_targets | translated | `suite/rev` reflog_edges: symbolic ref without own log |
| tests/gix/revision/spec/from_bytes/regex.rs | empty_pattern::matches_everything_and_peels_to_a_commit | translated | `suite/rev` gix, scene `names`: `rev-parse 'b-tag^{/}'` |
| tests/gix/revision/spec/from_bytes/regex.rs | find_youngest_matching_commit::contained_string_matches | translated | `suite/rev` gix, scene `names`: `rev-parse :/message` |
| tests/gix/revision/spec/from_bytes/regex.rs | find_youngest_matching_commit::regex_matches | translated | `suite/rev` gix, scene `names`: `rev-parse :/mes.age` |
| tests/gix/revision/spec/from_bytes/regex.rs | unresolved_anchors_do_not_search_other_refs | translated | `suite/rev` gix, scene `names`: `rev-parse 'cycle^{/wip}'` |
| tests/gix/revision/spec/from_bytes/regex.rs | with_known_revision::contained_string_matches_in_unanchored_regex_and_disambiguates_automatically | translated | `suite/rev` gix, scene `names`: `rev-parse 'main^{/c[12]}'` |
| tests/gix/revision/spec/from_bytes/regex.rs | with_known_revision::contained_string_matches_in_unanchored_regex_and_disambiguates_automatically | translated | `suite/rev` gix, scene `names`: `rev-parse '@^{/c2}'` |
| tests/gix/revision/spec/from_bytes/traverse.rs | ancestors | translated | `suite/rev` gix, scene `names`: `rev-parse @~1` |
| tests/gix/revision/spec/from_bytes/traverse.rs | complex | translated | `suite/rev` gix, scene `names`: `rev-parse '@^^2~1^{tree}'` |
| tests/gix/revision/spec/from_bytes/traverse.rs | freestanding_double_or_triple_dot_defaults_to_head_refs | translated | `suite/rev` gix, scene `names`: `rev-parse ..` |
| tests/gix/revision/spec/from_bytes/traverse.rs | freestanding_negation_yields_descriptive_error | translated | `suite/rev` gix, scene `names`: `rev-parse ^` |
| tests/gix/revision/spec/from_bytes/traverse.rs | parent | translated | `suite/rev` gix, scene `names`: `rev-parse @~1^2` |
| tests/gix/revision/spec/from_bytes/traverse.rs | tags_navigate_from_their_commit | translated | `suite/rev` gix, scene `names`: `rev-parse b-tag~1` |
| tests/gix/revision/walk.rs | empty_rejected_and_missing_tips | translated | `suite/rev` gix, scene `empty`: `rev-list $(git hash-object /dev/null \| sed 's/./0/g')` |
| tests/gix/revision/walk.rs | graph_controls_are_shared_with_simple_walks | not applicable | gitoxide revision graph handle sharing for Rust |
| tests/gix/revision/walk.rs | hidden_walk_cache_is_bound_to_its_creating_handle | not applicable | gitoxide walk cache handle binding for Rust |
| tests/gix/revision/walk.rs | hidden_walk_cache_matches_stock_across_tips_and_bases | translated | `suite/rev` gix, scene `walk-graph`: `rev-list --topo-order tip ^main` |
| tests/gix/revision/walk.rs | hidden_walk_cache_preserves_date_cutoff_with_preloaded_ancestry | not applicable | the walk ends early by dates, and git then shows a commit that is excluded (`rev/NOTES.md`, Differences); bgit gives what is really left, proven against the whole history by `rev_hidden` |
| tests/gix/revision/walk.rs | hidden_walk_cache_preserves_selection_and_can_be_cleared | not applicable | gitoxide walk cache selection for Rust |
| tests/gix/revision/walk.rs | hidden_walk_cache_respects_commit_graph_overrides | not applicable | gitoxide walk cache commit-graph override for Rust |
| tests/gix/revision/walk.rs | predicates_and_boundaries_prune_paths | not applicable | a callback of the walk takes single commits out and closes paths; no option of git does that |
| tests/gix/revision/walk.rs | shallow_walks_skip_automatic_graphs_but_use_supplied_ones | translated | `suite/rev` gix, scene `walk-shallow-graph`: `rev-list tip ^main` |
| tests/gix/revision/walk.rs | shared_commit_graph_keeps_the_snapshot_alive_for_a_walk | not applicable | gitoxide SharedCommitGraph lifetime for Rust |
| tests/gix/revision/walk.rs | topological_info_is_attached_and_respects_first_parent | translated | `suite/rev` gix, scene `walk`: `rev-list --topo-order --first-parent --parents tip` |
| tests/gix/revision/walk.rs | topological_sorting_matches_git | translated | `suite/rev` gix, scene `walk`: `rev-list --topo-order main side main ^root` |
| tests/gix/status.rs | default_thread_limit | not applicable | thread count option in Rust; the suites test with several thread counts |
| tests/gix/status.rs | index_worktree::iter::early_drop_for_is_dirty_emulation | not applicable | Rust iterator early-drop for is_dirty emulation |
| tests/gix/status.rs | index_worktree::iter::item_size | not applicable | Rust memory size of status iterator items |
| tests/gix/status.rs | index_worktree::iter::status_reads_only_required_attribute_and_ignore_files | not applicable | internal optimization: lazy attribute file reading |
| tests/gix/status.rs | index_worktree::iter::submodule_modification | covered | `suite/status` scenarios: submodule_modified |
| tests/gix/status.rs | index_worktree::iter::tracked_entries_under_a_symlinked_directory_are_reported_as_removed | covered | `suite/attr` changed: room dir-is-link |
| tests/gix/status.rs | index_worktree::iter::untracked_files_collapse_by_default | covered | `suite/status` scenarios: untracked_dirs |
| tests/gix/status.rs | index_worktree::iter::untracked_files_settings_none_can_be_overridden | covered | `suite/report` random_states: showUntrackedFiles=no with -uall and -unormal |
| tests/gix/status.rs | into_iter::added_unborn | covered | `suite/status` scenarios: no_commit_staged |
| tests/gix/status.rs | into_iter::an_unrepresentable_name_and_its_replacement_are_distinct | not applicable | Windows-only |
| tests/gix/status.rs | into_iter::clean_filter_failure_takes_precedence_over_executable_change | translated | `suite/submodule` states hard to read: filter that fails on a new mode |
| tests/gix/status.rs | into_iter::conflict_paths_are_reported_once_like_git | covered | `suite/status` scenarios: unmerged_all_stages and `suite/attr` changed: both-deleted |
| tests/gix/status.rs | into_iter::core_use_nanosec | not applicable | counts gitoxide's own reads of files |
| tests/gix/status.rs | into_iter::emoji_with_decomposed_unicode_matches_git | not applicable | precomposition happens only on macOS |
| tests/gix/status.rs | into_iter::error_during_tree_traversal_causes_failure | not applicable | gitoxide API: invalid tree ID for error propagation |
| tests/gix/status.rs | into_iter::filter_failure_during_similarity_scoring_only_skips_the_candidate | not applicable | gitoxide rewrite detection with filter failures; bgit status uses --no-renames |
| tests/gix/status.rs | into_iter::gitfile_dot_dot_target_configured_worktree_matches_git | translated | `suite/submodule` git files of modules: place by the settings; bgit says `unsupported:` |
| tests/gix/status.rs | into_iter::gitfile_dot_dot_target_empty_worktree_config_is_reported | translated | `suite/submodule` git files of modules: empty place; bgit says `unsupported:` |
| tests/gix/status.rs | into_iter::gitlinks_below_a_junction_match_git | not applicable | Windows junctions |
| tests/gix/status.rs | into_iter::gitlinks_without_matching_modules_configuration_match_git | translated | `suite/status` scenarios: submodule_no_modules |
| tests/gix/status.rs | into_iter::inaccessible_tracked_entries_leave_siblings_observable | translated | `suite/submodule` states hard to read: secret, same, attrs/.gitattributes, rules/.gitignore cannot be read |
| tests/gix/status.rs | into_iter::index_writes_respect_checksum_configuration_trust | not applicable | gitoxide trust model for index checksum writes |
| tests/gix/status.rs | into_iter::item_size | not applicable | Rust memory size of status iterator items |
| tests/gix/status.rs | into_iter::pre_interrupted_status_returns_cancellation | not applicable | Rust pre-set cancellation flag |
| tests/gix/status.rs | into_iter::serial_status_cancels_before_filtering_queued_rewrites | not applicable | Rust cancellation timing in serial status |
| tests/gix/status.rs | into_iter::serial_status_preserves_results_when_interrupted_after_the_scan | not applicable | Rust cancellation after scan phase |
| tests/gix/status.rs | into_iter::serial_status_reports_cancellation_during_into_iter | not applicable | Rust cancellation during iterator conversion |
| tests/gix/status.rs | into_iter::status_cancels_during_a_clean_filter | not applicable | Rust cancellation timing during clean filter execution |
| tests/gix/status.rs | into_iter::status_completes_while_worktree_progress_is_dropping | not applicable | Rust drop ordering during parallel status computation |
| tests/gix/status.rs | into_iter::status_does_not_write_to_the_worktree | covered | `suite/status` scenarios: repository unchanged after status |
| tests/gix/status.rs | into_iter::status_reports_the_tracked_file_worker_panic_during_cancellation | not applicable | Rust worker panic propagation during status |
| tests/gix/status.rs | into_iter::status_respects_deletion_mode | not applicable | gitoxide API: dirwalk for_deletion option; `git clean` covers the same |
| tests/gix/status.rs | into_iter::status_walks_junctions_for_untracked_entries | not applicable | Windows junctions |
| tests/gix/status.rs | into_iter::stopping_status_preserves_caller_flags | not applicable | Rust AtomicBool preservation during status cancellation |
| tests/gix/status.rs | into_iter::submodule_assume_unchanged_replaced_with_symlink_is_ignored | translated | `suite/status` scenarios: submodule_assume_symlink |
| tests/gix/status.rs | into_iter::submodule_discovery_skips_missing_paths_but_propagates_invalid_ones | covered | `suite/submodule` settings: `path`, `path =`, `/outside`, `../outside` |
| tests/gix/status.rs | into_iter::submodule_fully_ignored_by_configuration | covered | `suite/status` scenarios: submodule_ignore |
| tests/gix/status.rs | into_iter::submodule_fully_ignored_by_override | covered | `suite/attr` changed from submodules: --ignore-submodules=all |
| tests/gix/status.rs | into_iter::submodule_status_preserves_missing_configured_worktree | not applicable | gitoxide API: missing configured worktree handling |
| tests/gix/status.rs | into_iter::submodule_status_preserves_parent_namespace_without_inheriting_it_in_children | translated | `suite/submodule` states hard to read: namespace of the repository above, namespace by an option; bgit says `unsupported:` |
| tests/gix/status.rs | into_iter::submodule_status_preserves_worktree_overrides | not applicable | gitoxide Repository.set_workdir() API |
| tests/gix/status.rs | into_iter::submodule_status_uses_the_git_directory_selected_by_the_gitfile | translated | `suite/submodule` git files of modules: new commit, place by the file |
| tests/gix/status.rs | into_iter::submodule_tree_index_modification | covered | `suite/status` scenarios: submodule_staged, submodule_modified |
| tests/gix/status.rs | into_iter::tree_index_modification_worktree_modification_racy_git | covered | `suite/attr` changed in time |
| tests/gix/status.rs | into_iter::unavailable_clean_filters_are_reported_per_entry | covered | `suite/attr` changed and filtered: none, failing and missing program, required or not, rename candidates |
| tests/gix/status.rs | into_iter::unconfigured_submodule_status_rejects_symlinks | covered | `suite/attr` changed from submodules: a link, a link above |
| tests/gix/status.rs | into_iter::uninitialized_submodule_with_files_is_clean | translated | `suite/status` scenarios: submodule_uninit_files |
| tests/gix/status.rs | into_iter::untracked_added | covered | `suite/status` scenarios: no_commit_staged |
| tests/gix/status.rs | into_iter::untracked_unborn | covered | `suite/status` scenarios: no_commit_untracked |
| tests/gix/status.rs | into_iter::writing_stat_updates_honors_shared_repository_permissions | translated | `suite/submodule` states hard to read: index written anew; by `update-index`, as `status` of bgit does not write the index; for group and 0640 it says `unsupported:` |
| tests/gix/status.rs | is_dirty::added_files_in_unborn_head_are_dirty | covered | `suite/status` scenarios: no_commit_staged |
| tests/gix/status.rs | is_dirty::index_changed | covered | `suite/status` scenarios: staged_add_delete_mod, staged_and_unstaged |
| tests/gix/status.rs | is_dirty::submodule_changes_are_picked_up | covered | `suite/status` scenarios: submodule_modified |
| tests/gix/status.rs | is_dirty::unborn_head_is_not_an_error | covered | `suite/status` scenarios: no_commit_untracked |
| tests/gix/status.rs | is_dirty::untracked_files_are_excluded | covered | `suite/options` describe: `w u u`, `describe --dirty` |
| tests/gix/status.rs | is_dirty::various_changes_positive | covered | `suite/status` scenarios: modified_size, deleted, staged_and_unstaged |
| tests/gix/status_monitor/delta.rs | clean_idle_refresh_has_no_delta | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/delta.rs | file_directory_transitions_preserve_both_worktree_items_at_the_same_path | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/delta.rs | initial_snapshot_reports_every_owned_item_as_an_addition | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/delta.rs | locations_follow_a_changed_rename_source_and_staging | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/delta.rs | one_refresh_reports_additions_deletions_and_modifications | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/delta.rs | rename_coverage_ignores_unrelated_tracked_modifications | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/delta.rs | repeated_modified_classifications_keep_coverage_without_an_item_delta | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/delta.rs | staging_a_path_deletes_the_worktree_item_and_adds_the_staged_item | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/delta.rs | stat_metadata_changes_report_exact_previous_and_current_items | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | amending_a_detached_head_does_not_rescan_checkouts | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | asynchronous::cancelled_processing_tears_down_unclaimed_results_on_workers | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | asynchronous::handle_waits_for_its_project_and_processes_status_on_a_worker | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | asynchronous::settled_submodules_wake_on_native_events_without_periodic_polling | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | bare_project_coordinator_can_select_a_linked_checkout | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | bare_status_monitor_collects_staged_changes | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | cached_refresh_rejects_a_different_worktree | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | cached_snapshot_retains_its_committed_head_until_successful_refresh | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | cancellation_preserves_the_previous_index_baseline_for_retry | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | combined_service_reports_a_linked_checkouts_submodule_at_its_gitlink | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | conflict_stage_changes_preserve_current_entries | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | dropping_a_clean_status_handle_keeps_submodule_head_changes_observable | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | earlier_index_insertions_and_removals_rebind_retained_rows | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | failed_clean_filter_recovers_on_a_scoped_refresh | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | full_status_monitor_requires_metadata_notifications | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | handles_track_linked_checkouts_independently_and_release_their_snapshots | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | intent_to_add_transitions_refresh_the_affected_path | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | live_options_preserve_pending_work_and_only_reset_retries_for_status_changes | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | live_submodule_policy_updates_invalidate_the_same_target | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | live_subscriptions_preserve_snapshots_pending_refresh_and_failed_updates | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | partial_snapshots_keep_readable_siblings_and_entry_errors | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | partial_snapshots_replace_projection_errors_when_rehashing_candidates | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | pending_refreshes_obey_notification_scope_limits | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | pooled_worktree_subscription_changes_refresh_status_without_recovery_backoff | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | publication_respects_project_changes_during_collection | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | refresh_coverage_remembers_case_and_directory_boundaries | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | refresh_owns_the_published_snapshot_even_after_closure | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | staged_rename_tracking_can_override_repository_configuration | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | staged_rename_tracking_recomputes_cross_path_pairs | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | staging_one_path_keeps_unrelated_worktree_rows | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | stat_only_index_changes_do_not_recompute_staged_status | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | status_flags_refresh_the_affected_path | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | status_retries_without_new_input_and_preserves_the_last_snapshot | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | submodule_verification_keeps_the_checkout_inferred_from_its_gitfile | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | the_same_checkout_has_independent_baselines_in_different_namespaces | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | trackedness_changes_replace_collapsed_untracked_directories | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | unchanged_index_invalidations_do_not_recompute_status | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | unicode_worktree_aliases_refresh_tracked_files_and_parent_directories | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | worktree_rewrites_follow_source_and_destination_index_transitions | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | worktree_rewrites_keep_new_file_creation_and_removal_path_scoped | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | worktree_rewrites_keep_stat_only_copy_sources_in_the_raw_cache | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | worktree_rewrites_preserve_retained_candidates_after_cancelled_and_failed_refreshes | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | worktree_rewrites_publish_and_recover_from_retained_candidate_projection_errors | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | worktree_rewrites_recompute_copies_from_retained_modified_sources | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/mod.rs | worktree_rewrites_recompute_cross_directory_pairs_from_retained_entries | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | gitmodules_changes_refresh_submodule_rows_with_all_worktree_coverage | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | nested_indexed_attribute_fallback_changes_refresh_the_parent | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | nested_indexed_ignore_fallback_changes_refresh_the_parent | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | nested_worktree_attribute_changes_refresh_the_parent | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | nested_worktree_ignore_changes_refresh_the_parent | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | root_and_global_rule_changes_keep_full_fallbacks | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | scoped_refresh_prunes_ignored_directories_with_unreadable_rules | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | staging_an_existing_worktree_attribute_file_keeps_the_rule_policy | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/rules.rs | staging_an_existing_worktree_ignore_file_keeps_the_rule_policy | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/subscriptions.rs | a_linked_primary_keeps_separate_baselines_and_retires_deselected_handles | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/subscriptions.rs | failures_before_and_after_acquiring_a_handle_deliver_one_retry | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/status_monitor/subscriptions.rs | subscriptions_do_not_reuse_handles_from_another_monitor | not applicable | integration tests for gitoxide's incremental status monitor; bgit computes status on demand |
| tests/gix/submodule.rs | advisory::traversal_names_do_not_escape_the_modules_directory | covered | `suite/submodule` safety: names that lead out |
| tests/gix/submodule.rs | advisory::update_commands_from_gitmodules_are_rejected_after_init | covered | `suite/submodule` settings: "a command in the file" with submodule.module.url set already, so after init |
| tests/gix/submodule.rs | nul_in_submodule_name_fails_at_git_dir_lookup | covered | `suite/names`: submodule names with NUL bytes |
| tests/gix/submodule.rs | open::absolute_looking_names_remain_below_the_modules_directory | covered | `suite/names` modules: `/a` in init, update and add --name |
| tests/gix/submodule.rs | open::bare_submodule_retains_inferred_checkout_without_changing_config | not applicable | gitoxide API: inferred checkout for bare submodule |
| tests/gix/submodule.rs | open::bare_superproject_does_not_inspect_the_current_directory | not applicable | gitoxide API: bare superproject submodule discovery |
| tests/gix/submodule.rs | open::broken_gitlink_target_is_reported | translated | `suite/submodule` modules in disorder: its repository is not there |
| tests/gix/submodule.rs | open::configure_related_repository_can_modify_or_skip_submodule_opens | not applicable | gitoxide configure_related_repository callback |
| tests/gix/submodule.rs | open::configured_paths_reject_symlinks | covered | `suite/submodule` safety: symlink in paths |
| tests/gix/submodule.rs | open::empty_worktree_config_is_not_an_uninitialized_submodule | not applicable | gitoxide API: empty core.worktree interpretation |
| tests/gix/submodule.rs | open::gitfile_dot_dot_target_preserves_configured_worktree | translated | `suite/submodule` git files of modules: place by the settings; bgit says `unsupported:` |
| tests/gix/submodule.rs | open::gitfile_dot_dot_target_rejects_empty_worktree_config | translated | `suite/submodule` git files of modules: empty place; bgit says `unsupported:` |
| tests/gix/submodule.rs | open::gitlink_target_takes_precedence_over_name_in_git_dir_resolution | translated | `suite/submodule` modules in disorder: its repository is elsewhere |
| tests/gix/submodule.rs | open::in_unborn | translated | `suite/submodule` remotes: before the first commit |
| tests/gix/submodule.rs | open::keeps_callers_path_namespace_when_opened_through_symlinked_ancestor | not applicable | gitoxide API: caller path namespace preservation |
| tests/gix/submodule.rs | open::linked_superproject_submodule_repositories_are_private | translated | `suite/submodule` modules in disorder: linked, as added, with its module, without it again |
| tests/gix/submodule.rs | open::list_submodule_worktrees | translated | `suite/submodule` modules in disorder: worktrees of a submodule |
| tests/gix/submodule.rs | open::long_gitdir_paths_support_open_discovery_and_status | not applicable | Windows-only |
| tests/gix/submodule.rs | open::malformed_gitlink_target_is_ignored_by_ignore_all_status | translated | `suite/status` scenarios: submodule_bad_gitlink |
| tests/gix/submodule.rs | open::non_directory_path_prefix_allows_repository_fallback | not applicable | gitoxide API: submodule open fallback for non-directory prefix |
| tests/gix/submodule.rs | open::not_a_submodule | covered | `suite/submodule` settings: "a file in its place": a tracked plain file where .gitmodules names a submodule |
| tests/gix/submodule.rs | open::old_form | covered | `suite/submodule` add: clone then add then absorbgitdirs |
| tests/gix/submodule.rs | open::status::changed_head_compared_to_superproject_index | covered | `suite/submodule` diff: moved |
| tests/gix/submodule.rs | open::status::changed_head_empty_worktree | translated | `suite/submodule` modules in disorder: empty worktree after another commit |
| tests/gix/submodule.rs | open::status::is_dirty_skips_expensive_checks | not applicable | gitoxide API: is_dirty() fast path |
| tests/gix/submodule.rs | open::status::modified_and_untracked | covered | `suite/submodule` diff: changed and untracked |
| tests/gix/submodule.rs | open::status::modified_in_index_only | translated | `suite/status` scenarios: submodule_index_only |
| tests/gix/submodule.rs | open::status_uses_detached_worktree_from_symlinked_git_dir | translated | `suite/submodule` modules in disorder: git folder behind a link |
| tests/gix/submodule.rs | open::submodule_worktrees | translated | `suite/submodule` modules in disorder: worktrees of a submodule |
| tests/gix/submodule.rs | open::trust_is_recomputed_for_opened_submodules | not applicable | gitoxide trust model recomputation |
| tests/gix/submodule.rs | open::various | covered | `suite/submodule` add and update: submodule status in various states |
| tests/gix/submodule.rs | resolved_branch_matches_git_submodule_update_remote | translated | `suite/submodule` remotes: branch of the same name |
| tests/gix/submodule.rs | url::local_urls_preserve_non_utf8_paths | translated | `suite/submodule` modules in disorder: address that is no UTF-8 |
| tests/gix/submodule.rs | url::native_relative_urls_match_git | not applicable | Windows-only |
| tests/gix/submodule.rs | url::own_upstream_accepts_verbatim_repository_paths | not applicable | Windows-only |
| tests/gix/submodule.rs | url::remote_selection_and_overrides_match_git | translated | `suite/submodule` remotes: remote of the branch, one remote of another name, two remotes |
| tests/gix/submodule.rs | url::resolved_urls_match_git_submodule_init | translated | `suite/submodule` relative urls |
| tests/gix/submodule.rs | url::unborn_and_bare_superprojects_resolve_urls | translated | `suite/submodule` modules in disorder: before the first commit, with a remote, without a remote; not the bare one, where git has no `submodule` |
| tests/interrupt.rs | iterator_errors_accept_exceptions_and_preserve_retry_classification | not applicable | Rust signal handling and interrupt registration |
| tests/interrupt.rs | iterator_errors_use_the_crate_result | not applicable | Rust signal handling and interrupt registration |
| tests/interrupt.rs | needs_feature::default_handler_triggers_shared_interrupt | not applicable | Rust signal handling and interrupt registration |
| tests/interrupt.rs | needs_feature::multi_registration | not applicable | Rust signal handling and interrupt registration |
| tests/repository.rs | absolute_paths_outside_the_repository_are_rejected | not applicable | gitoxide normalize_path() API rejection; bgit uses -C for directory changes |
| tests/repository.rs | config_file_paths_follow_a_precomposed_opening_cwd | not applicable | macOS-only; gitoxide config_file_mut() API with Unicode precomposition |
| tests/repository.rs | config_file_paths_use_the_cwd_captured_while_opening | not applicable | gitoxide config_file_mut() API with CWD capture |
| tests/repository.rs | config_path_uses_repository_options_for_global_sources | not applicable | gitoxide config_path(Source) API |
| tests/repository.rs | config_paths_use_the_opening_cwd | not applicable | gitoxide config_path(Source) with CWD API |
| tests/repository.rs | is_dirty_sees_index_changes_outside_the_current_working_directory | covered | `suite/status` scenarios: status from subdirectories sees all changes |
| tests/repository.rs | open_options_preset_system_config_paths_avoid_running_git | not applicable | gitoxide preset config path API to avoid running git binary |
| tests/repository.rs | paths_cannot_leave_the_repository | not applicable | gitoxide normalize_path() API rejection |
| tests/repository.rs | relative_paths_use_the_cwd_captured_when_opening | not applicable | gitoxide normalize_path() API; the rev-parse CWD behavior is in `suite/where` rev-parse |
| tests/repository.rs | revspec_paths_starting_with_a_dot_are_relative_to_the_current_directory | covered | `suite/where` rev-parse: HEAD:./x from a subdirectory |
| tests/repository.rs | revspec_paths_starting_with_a_dot_need_a_worktree_to_stay_within | translated | `suite/where` openings: above the top |
| tests/submodule_open.rs | on_nested_symlink | translated | `suite/where` openings: submodule, from a link |
