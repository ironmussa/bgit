# Tests of gix-worktree

The tests of the crate `gix-worktree` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

`adds`, `locks`, `moves`, `removes` are sections of `suite/worktree` in `suite/worktree_trees.blood`; `cones` and `obstacles` are in `suite/worktree_state.blood`, `rules` in `suite/worktree_rules.blood`.
Each case has a repository of its own, and all files that are left behind are compared, those in `.git` too.

An ignore file that is only in the index (its entry has skip-worktree, as in a sparse checkout, and on the disk there is none or a link) is a matter of `bgit.attr` and all its users
(`status`, `ls-files -o`, `clean`, `add`, `check-ignore`): `bin/suite attr "ignored from the index"`, in `suite/unread.blood`.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/links.rs | tests::relative_links_across_filesystem_roots_remain_absolute | not applicable | drives and shares of Windows; elsewhere all paths have one root. Relative links: `suite/worktree` adds: relative links |
| src/remove.rs | tests::default_options_and_thread_limit_resolution | not applicable | threads and pauses of gitoxide's own way to delete |
| src/remove.rs | tests::filesystem_root_aliases_are_not_traversed | not applicable | a guard in gitoxide for the root of the disk as a worktree. git and bgit remove only what a `.git` file ties to the repository: `suite/worktree` removes: none of ours, replaced by a repository |
| src/remove.rs | tests::leaf_deletion_honors_thread_limits | not applicable | the number of threads that delete |
| src/remove.rs | tests::leaf_errors_do_not_stop_other_deletions | translated | `suite/worktree` removes: a folder that may not be written, an unreadable full folder. git stops at the first file that stays, and so does bgit |
| src/remove.rs | tests::mount_boundaries_are_checked_without_traversal_metadata | not applicable | gitoxide stays on one disk when it deletes; git does not ask for it |
| src/remove.rs | tests::normalized_roots_keep_their_containing_device | not applicable | part of the same guard |
| src/remove.rs | tests::retries_when_a_bounded_writer_replaces_deleted_entries | not applicable | gitoxide tries again when another program writes into the folder; git tries once and says "Directory not empty" |
| src/remove.rs | tests::retries_when_an_entry_appears_after_scanning | not applicable | as above |
| src/remove.rs | tests::stops_after_the_configured_number_of_deletion_passes | not applicable | as above |
| src/sparse.rs | tests::directory_decisions_reuse_only_complete_shared_ancestors | translated | `suite/worktree` cones: names in another order, out of order. The cache itself is gitoxide's own |
| tests/worktree/add.rs | copies_sparse_patterns_from_the_source_private_git_directory | translated | `suite/worktree` adds: patterns go along, patterns of the worktree it runs in |
| tests/worktree/add.rs | creates_deep_destination_parents | translated | `suite/worktree` adds: deep |
| tests/worktree/add.rs | empty_source_sparse_pattern_file_is_copied | translated | `suite/worktree` adds: empty patterns |
| tests/worktree/add.rs | explicit_rollback_attempts_both_directories_even_if_one_fails | translated | `suite/worktree` adds: taken back, nothing may be written. git has no call to take back what was made without a fault |
| tests/worktree/add.rs | explicit_rollback_removes_new_directories_but_preserves_their_parents | translated | `suite/worktree` adds: taken back (../p/w2 leaves ../p) |
| tests/worktree/add.rs | invalid_source_sparse_pattern_file_rolls_back_new_and_caller_owned_destinations | translated | `suite/worktree` adds: taken back. Patterns that cannot be read stop bgit; git goes on without them (`worktree/NOTES.md`) |
| tests/worktree/add.rs | linking_paths_preserve_backslashes_in_unix_filenames | translated | `suite/worktree` adds: backslash |
| tests/worktree/add.rs | linking_paths_resolve_symlinked_parent_directories | translated | `suite/worktree` adds: behind a link, all behind a link |
| tests/worktree/add.rs | missing_source_sparse_patterns_are_skipped | translated | `suite/worktree` adds: no patterns |
| tests/worktree/add.rs | no_source_git_directory_disables_sparse_pattern_inheritance | translated | `suite/worktree` adds: patterns that are off. Not to name a source is a choice of gitoxide's function |
| tests/worktree/add.rs | prepares_git_compatible_links_and_unique_sanitized_names | translated | `suite/worktree` adds: names, names again, relative links |
| tests/worktree/add.rs | rejects_occupied_destinations | translated | `suite/worktree` adds: occupied |
| tests/worktree/add.rs | relative_input_paths_are_made_absolute_with_default_options | translated | `suite/worktree` adds: relative word |
| tests/worktree/add.rs | rollback_preserves_a_caller_owned_empty_directory | translated | `suite/worktree` adds: taken back (../w is there before) |
| tests/worktree/add.rs | rollback_removes_directory_symlinks_without_touching_their_target | translated | `suite/worktree` adds: taken back, behind a link |
| tests/worktree/add.rs | shared_permissions_include_linking_files_but_preserve_existing_directories | not applicable | `core.sharedRepository` is refused as `unsupported:` |
| tests/worktree/lock.rs | lock_and_unlock_preserve_errors_other_than_missing_files | translated | `suite/worktree` locks: locked is a folder, no folder for the lock, nothing may be locked |
| tests/worktree/lock.rs | lock_does_not_write_through_symlinks_and_unlock_removes_only_the_link | translated | `suite/worktree` locks: locked is a link, a link to nothing, a link to itself. Of a link git says that it is locked, or writes where a dangling one leads |
| tests/worktree/lock.rs | locking_a_fifo_fails_without_waiting_for_a_reader | not applicable | git opens a pipe named `locked` and waits for a reader or writer; there is no result to compare |
| tests/worktree/lock.rs | locks_updates_and_unlocks_with_byte_oriented_reasons | translated | `suite/worktree` locks: reason ..., reasons |
| tests/worktree/lock.rs | missing_administrative_directories_are_not_created | translated | `suite/worktree` locks: no folder for the lock |
| tests/worktree/relocate.rs | failed_rename_restores_links_and_allows_retry | translated | `suite/worktree` moves: a folder that may not be written |
| tests/worktree/relocate.rs | nested_checkout_prevents_a_move | translated | `suite/worktree` moves: with a submodule. A linked worktree inside does not stop git: with one in it |
| tests/worktree/relocate.rs | only_registered_unlocked_linked_checkouts_can_move | translated | `suite/worktree` moves: the first one, none of ours, locked, gone, replaced |
| tests/worktree/remove.rs | administrative_data_is_removed_after_checkout_removal_fails | translated | `suite/worktree` removes: an unreadable full folder, above it nothing may be written |
| tests/worktree/remove.rs | missing_roots_are_already_removed | translated | `suite/worktree` removes: gone |
| tests/worktree/remove.rs | only_the_conventional_empty_worktrees_parent_is_removed | translated | `suite/worktree` removes: both, a file beside |
| tests/worktree/remove.rs | readonly_files_do_not_prevent_removal | translated | `suite/worktree` removes: read-only files |
| tests/worktree/remove.rs | relative_roots_are_rejected_before_either_root_is_removed | not applicable | a rule for the arguments of a function; the paths of a command may be relative |
| tests/worktree/remove.rs | removes_both_roots_and_does_not_follow_symlinks | translated | `suite/worktree` removes: both, links inside, more in its folder |
| tests/worktree/remove.rs | removes_both_roots_with_configured_thread_limits_without_retries | not applicable | the number of threads; that both folders go: `suite/worktree` removes: both |
| tests/worktree/remove.rs | symlink_roots_with_or_without_a_trailing_separator_are_unlinked | translated | `suite/worktree` removes: a link in its place, a link in its place, slash |
| tests/worktree/remove.rs | unreadable_directories_match_git | translated | `suite/worktree` removes: an unreadable empty folder, an unreadable full folder |
| tests/worktree/sparse.rs | apply_patterns::cone_cache_resets_at_directory_boundaries_and_on_out_of_order_paths | translated | `suite/worktree` cones: out of order |
| tests/worktree/sparse.rs | apply_patterns::explicit_non_cone_file_matches_do_not_poison_cached_ancestors | translated | `suite/worktree` cones: in and out again |
| tests/worktree/sparse.rs | apply_patterns::folded_cone_cache_handles_byte_sorted_paths_with_different_folded_order | not applicable | `core.ignoreCase` is refused as `unsupported:`. Without it: `suite/worktree` cones: other case |
| tests/worktree/sparse.rs | apply_patterns::full_cone_fast_path_requires_valid_cone_patterns_and_preserves_flags | translated | `suite/worktree` cones: all of a cone, one folder less, with marks |
| tests/worktree/sparse.rs | apply_patterns::non_cone_directory_patterns_include_gitlinks_on_every_host | translated | `suite/worktree` cones: submodules are folders, all but a submodule |
| tests/worktree/sparse.rs | apply_patterns::non_cone_nearest_ancestor_wins_even_if_its_pattern_is_earlier | translated | `suite/worktree` cones: the nearest folder |
| tests/worktree/sparse.rs | patterns_match_git_baseline | translated | `suite/worktree` cones: escaped, kinds of entries, made by hand, all at the end, other case, the same twice, empty, the last one wins, folders above and the others |
| tests/worktree/stack/attributes.rs | baseline | translated | `suite/worktree` rules: attributes; the patterns themselves in `suite/patterns` |
| tests/worktree/stack/attributes.rs | info_attributes_override_per_directory_files | translated | `suite/worktree` rules: attributes |
| tests/worktree/stack/attributes.rs | selected_attribute_files_use_only_index_mappings | translated | `suite/worktree` rules: attributes, index and worktree; line ends, where a checkout takes them from the version it brings |
| tests/worktree/stack/attributes.rs | unreadable_info_attributes_fall_back_to_other_sources | translated | `suite/worktree` rules: attributes, one unreadable |
| tests/worktree/stack/create_directory.rs | cached_directory_returned_as_terminal_is_revalidated_before_descending | translated | `suite/worktree` obstacles: a linked folder, a linked folder inside, chains of links. That the folder changes in the middle of the work is a trick with the cache of gitoxide |
| tests/worktree/stack/create_directory.rs | cached_terminal_is_revalidated_when_mode_changes | not applicable | a cache inside of gitoxide. That `.gitmodules` may not be a link: `suite/write` |
| tests/worktree/stack/create_directory.rs | directory_paths_are_created_in_full | translated | `suite/worktree` obstacles: a file for a folder, a submodule |
| tests/worktree/stack/create_directory.rs | existing_directories_are_fine | translated | `suite/worktree` obstacles: a file for a folder and all others with folders |
| tests/worktree/stack/create_directory.rs | root_is_assumed_to_exist_and_files_in_root_do_not_create_directory | not applicable | when gitoxide makes the top folder; git makes it itself, as `checkout-index --prefix=out/` in `suite/worktree` obstacles does |
| tests/worktree/stack/create_directory.rs | symlink_cached_as_file_is_revalidated_before_use_as_directory | translated | `suite/worktree` obstacles: links beside what they name, chains of links |
| tests/worktree/stack/create_directory.rs | symlink_cached_as_file_is_unlinked_before_use_as_directory_when_forced | translated | `suite/worktree` obstacles: a linked folder, with `checkout -f` and `checkout-index -f` |
| tests/worktree/stack/create_directory.rs | symlinks_or_files_in_path_are_forbidden_or_unlinked_when_forced | translated | `suite/worktree` obstacles: a file for a folder, a linked folder, with and without `-f` |
| tests/worktree/stack/create_directory.rs | terminal_symlinks_are_forbidden_without_force | translated | `suite/worktree` obstacles: a link to a file, a link to nothing |
| tests/worktree/stack/create_directory.rs | validation_to_each_component | translated | `suite/worktree` obstacles: x/.git/y, .GIT/hooks/pre-commit and the other paths that no command puts into an index |
| tests/worktree/stack/ignore.rs | check_against_baseline | translated | `suite/worktree` rules: ignored. Only in the index: `suite/attr` ignored from the index |
| tests/worktree/stack/ignore.rs | exclude_by_dir_is_handled_just_like_git | translated | `suite/worktree` rules: ignored folder |
| tests/worktree/stack/ignore.rs | index_backed_ignore_paths_and_patterns_match_git_case_rules | not applicable | `core.ignoreCase` is refused as `unsupported:` where a worktree is read. Without it: `suite/attr` ignored from the index |
| tests/worktree/stack/ignore.rs | symlinked_ignore_files_are_skipped_with_index_fallback | translated | `suite/worktree` rules: ignore file is a link. The version in the index in its place: `suite/attr` ignored from the index: left out, a link there |
| tests/worktree/stack/recovery.rs | combined_stack_recovers_from_either_pattern_read_failure | not applicable | that a stack of gitoxide can be used again after a failure; in git an unreadable file is told and the next question goes on: `suite/worktree` rules: ignore file is a folder |
| tests/worktree/stack/recovery.rs | failed_ignore_load_does_not_leave_an_excluded_ancestor | not applicable | as above |
| tests/worktree/stack/recovery.rs | failed_info_attributes_load_leaves_root_unregistered | not applicable | as above; an unreadable `info/attributes`: `suite/worktree` rules: attributes, one unreadable |
