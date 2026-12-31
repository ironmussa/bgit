# Tests of gix-status

The tests of the crate `gix-status` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

Where git and gitoxide differ, git is right:
- git finds renames in the worktree only among files that the index knows, so that a new file needs `add -N` first.
- For git a pipe in place of a tracked file is a changed file; its content can't be asked for.
- `diff-files` and `diff-index` go by the stat data alone where they differ.

`bin/suite attr changed "changed and filtered" "changed in time" "changed through links"` has the cases, in `suite/changed.blood`. Each room there is one of the fixtures; `status`, `diff`, `diff-files`, `diff-index`, `ls-files`, `add -n` and `rm -n` are asked in it with many settings, and what writes the index runs for real on copies.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/fscache.rs | tests::cached_metadata_matches_live | not applicable | the cache of folders of Windows |
| src/fscache.rs | tests::differently_cased_names_miss_the_cache | not applicable | the cache of folders of Windows |
| src/fscache.rs | tests::full_size_is_preserved_beyond_the_index_limit | not applicable | the cache of folders of Windows |
| src/fscache.rs | tests::missing_entries_and_failed_enumerations_still_allow_live_metadata | not applicable | the cache of folders of Windows |
| src/fscache.rs | tests::unrepresentable_metadata_and_names_are_skipped | not applicable | the cache of folders of Windows |
| src/index_as_worktree/traits.rs | read_data::tests::a_worktree_read_failure_retains_its_kind_through_hashing | not applicable | kinds of errors in Rust; files that can't be read are the rooms `closed` |
| src/index_as_worktree_with_renames/mod.rs | function::tests::existing_cancellation_remains_the_root_with_its_causes | not applicable | cancelling from a caller in Rust |
| src/index_as_worktree_with_renames/mod.rs | function::tests::simultaneous_scan_errors_are_all_retained | not applicable | errors in Rust |
| tests/status/index_as_worktree.rs | clean_filter_receives_worktree_relative_path_from_worktree_root | translated | `suite/attr` changed and filtered: path, from the top and from below |
| tests/status/index_as_worktree.rs | conflict | translated | `suite/attr` changed: conflict |
| tests/status/index_as_worktree.rs | conflict_added_by_them_does_not_skip_following_dirty_path_when_chunked | translated | `suite/attr` changed: both-deleted-and-dirty |
| tests/status/index_as_worktree.rs | conflict_both_added_and_deleted_by_them | translated | `suite/attr` changed: both-added |
| tests/status/index_as_worktree.rs | conflict_both_deleted_and_added_by_them_and_added_by_us | translated | `suite/attr` changed: both-deleted |
| tests/status/index_as_worktree.rs | conflict_detailed_single | translated | `suite/attr` changed: deleted-by-us, deleted-by-them, conflict; the entries with `ls-files -u` and `status --porcelain=v2` |
| tests/status/index_as_worktree.rs | conflict_try_from_entry_skip_count_is_consecutive_same_path_stages | translated | `suite/attr` changed: the rooms with conflicts; every combination of stages is in walked in conflicts |
| tests/status/index_as_worktree.rs | default_thread_limit | not applicable | an option in Rust; `suite/status` asks with 1, 2 and 5 threads |
| tests/status/index_as_worktree.rs | entry_errors_are_recoverable_only_if_the_visitor_continues | translated | `suite/attr` changed: closed; what the caller in Rust decides has no counterpart |
| tests/status/index_as_worktree.rs | executable_changed_to_non_file_matches_git | translated | `suite/attr` changed: pipe-for-executable |
| tests/status/index_as_worktree.rs | file_shrinking_while_read_is_modified | not applicable | the test changes the file from a hook inside of the reading |
| tests/status/index_as_worktree.rs | hash_errors_preserve_io_kinds | not applicable | kinds of errors in Rust |
| tests/status/index_as_worktree.rs | hash_errors_without_io_causes_preserve_hashing_failure | not applicable | kinds of errors in Rust |
| tests/status/index_as_worktree.rs | intent_to_add | translated | `suite/attr` changed: intent, intent-gone, intent-renamed |
| tests/status/index_as_worktree.rs | modified | translated | `suite/attr` changed: changed |
| tests/status/index_as_worktree.rs | modified_with_symlinks_disabled | translated | `suite/attr` changed: changed, with `core.symlinks=false` and both values of `core.fileMode` |
| tests/status/index_as_worktree.rs | nonfile_untracked_are_not_visible | translated | `suite/attr` changed: pipe-untracked |
| tests/status/index_as_worktree.rs | racy_git | translated | `suite/attr` changed in time |
| tests/status/index_as_worktree.rs | refresh | translated | `suite/attr` changed: each room without times |
| tests/status/index_as_worktree.rs | removed | translated | `suite/attr` changed: removed |
| tests/status/index_as_worktree.rs | removed_if_a_tracked_directory_is_replaced_with_a_symlink | translated | `suite/attr` changed: dir-is-link, dir-is-link-to-same |
| tests/status/index_as_worktree.rs | replace_dir_with_file | translated | `suite/attr` changed: file-for-dir |
| tests/status/index_as_worktree.rs | submodule_conflict | translated | `suite/attr` changed: submodule-conflict |
| tests/status/index_as_worktree.rs | subomdule_deleted_dir | translated | `suite/attr` changed: submodule-gone |
| tests/status/index_as_worktree.rs | subomdule_empty_dir_no_change | translated | `suite/attr` changed: submodule-is-empty |
| tests/status/index_as_worktree.rs | subomdule_empty_dir_no_change_is_passed_to_submodule_handler | translated | `suite/attr` changed: submodule-is-empty, submodule-unborn |
| tests/status/index_as_worktree.rs | subomdule_nochange | translated | `suite/attr` changed: submodule |
| tests/status/index_as_worktree.rs | subomdule_typechange | translated | `suite/attr` changed: submodule-is-file, submodule-is-pipe |
| tests/status/index_as_worktree.rs | tracked_changed_to_non_file | translated | `suite/attr` changed: pipe-for-file, pipe-for-link |
| tests/status/index_as_worktree.rs | unchanged | translated | `suite/attr` changed: unchanged, unchanged-and-touched |
| tests/status/index_as_worktree.rs | unchanged_despite_filter | translated | `suite/attr` changed: line-ends, line-ends-touched |
| tests/status/index_as_worktree.rs | unchanged_symlinks_present_but_deactivated | translated | `suite/attr` changed: unchanged with `core.symlinks=false`, links-as-files |
| tests/status/index_as_worktree.rs | windows::fscache_preserves_live_status_on_misses | not applicable | Windows |
| tests/status/index_as_worktree.rs | windows::fscache_preserves_stat_and_mode_status | not applicable | Windows |
| tests/status/index_as_worktree.rs | windows::fscache_preserves_timestamp_errors_and_early_returns | not applicable | Windows |
| tests/status/index_as_worktree.rs | windows::status_follows_windows_junction_ancestors | not applicable | junctions of Windows |
| tests/status/index_as_worktree.rs | windows::status_treats_windows_junction_leaves_as_directories | not applicable | junctions of Windows |
| tests/status/index_as_worktree_with_renames.rs | cached_rewrites_use_the_same_clean_filter_as_streaming | translated | `suite/attr` changed and filtered: demo-known |
| tests/status/index_as_worktree_with_renames.rs | cancellation_retains_in_flight_clean_filter_failure | not applicable | cancelling from a caller in Rust |
| tests/status/index_as_worktree_with_renames.rs | changed_and_untracked | translated | `suite/attr` changed: changed-and-untracked |
| tests/status/index_as_worktree_with_renames.rs | changed_and_untracked_and_renamed | translated | `suite/attr` changed: renamed, renamed-and-known, renamed-and-staged; git finds renames only among files that it knows |
| tests/status/index_as_worktree_with_renames.rs | comparison_errors_are_local_unless_cancelled | translated | `suite/attr` changed: closed, closed-and-renamed; cancelling has no counterpart |
| tests/status/index_as_worktree_with_renames.rs | entry_errors_reach_the_visitor_with_or_without_rewrites | translated | `suite/attr` changed: closed, closed-and-renamed, with and without `status.renames` |
| tests/status/index_as_worktree_with_renames.rs | gitlink_type_changes_are_not_also_untracked | translated | `suite/attr` changed: submodule-is-file, gitlink-is-file; the link in walked: linked submodule |
| tests/status/index_as_worktree_with_renames.rs | nonfile_untracked_are_not_visible | translated | `suite/attr` changed: pipe-untracked |
| tests/status/index_as_worktree_with_renames.rs | strict_clean_filters_control_tracked_comparison_and_rewrite_candidates | translated | `suite/attr` changed and filtered: demo, demo-known |
| tests/status/index_as_worktree_with_renames.rs | tracked_changed_to_non_file | translated | `suite/attr` changed: pipe-for-file, pipe-for-link |
| tests/status/index_as_worktree_with_renames.rs | unreadable_untracked | translated | `suite/attr` changed: closed-untracked |
| tests/status/index_as_worktree_with_renames.rs | untracked_file_removed_after_open | not applicable | the test needs the file to change between opening and reading |
| tests/status/index_as_worktree_with_renames.rs | untracked_file_replaced_after_open | not applicable | the test needs the file to change between opening and reading |
| tests/status/index_as_worktree_with_renames.rs | visitor_can_stop_streamed_and_sorted_emission | not applicable | a visitor in Rust |
| tests/status/index_as_worktree_with_renames.rs | windows_device_names_stay_untracked_with_renames | translated | `suite/attr` changed: odd-names; on Linux they are names like others |
| tests/status/stack.rs | intermediate_directories_have_to_exist_or_not_found_error | translated | `suite/attr` changed through links: base/missing/file, missing/deep/file |
| tests/status/stack.rs | leaf_file_does_not_have_to_exist | translated | `suite/attr` changed through links: base/missing, base/dir/missing |
| tests/status/stack.rs | paths_leading_through_symlinks_are_rejected | translated | `suite/attr` changed through links: base/root-dirlink/file-in-dir, symlink-base/file |
| tests/status/stack.rs | paths_not_going_through_symlink_directories_are_ok_and_point_to_correct_item | translated | `suite/attr` changed through links: base/dir/file-in-dir, base/dir/filelink, base/root-dirlink |
| tests/status/stack.rs | windows_junction_traversal_is_configurable | not applicable | junctions of Windows |
