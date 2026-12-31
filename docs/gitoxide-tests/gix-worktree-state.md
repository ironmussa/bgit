# Tests of gix-worktree-state

The tests of the crate `gix-worktree-state` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

`obstacles` and `selected` are sections of `suite/worktree` in `suite/worktree_state.blood`. Each case of `obstacles` runs with ten commands that write files, from `checkout -f` to `restore .`, and what is left on the disk is compared.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/checkout/entry.rs | tests::forced_operations_never_receive_terminal_symlinks | translated | `suite/worktree` obstacles: a link to a file, with `-f`: what it names stays as it is |
| src/checkout/entry.rs | tests::let_readers_execute | translated | `suite/worktree` obstacles: modes both ways, umask ... The bits follow from the umask, as git makes the file anew |
| src/checkout/entry.rs | tests::let_readers_execute_panics_on_directory | not applicable | a panic for a wrong argument in Rust |
| src/checkout/entry.rs | tests::let_readers_execute_should_panic_on_symlink | not applicable | as above |
| src/checkout/entry.rs | tests::no_one_executes | translated | `suite/worktree` obstacles: modes both ways |
| src/checkout/entry.rs | tests::nonexclusive_open_defers_truncation_until_handle_validation | not applicable | how Windows opens a file; git and bgit make the file anew. The content: `suite/worktree` obstacles: a longer file |
| src/checkout/entry.rs | tests::terminal_symlinks_created_after_precheck_are_rejected_or_replaced | not applicable | a link that another program makes between two calls of the system; there is no result of git to compare. With the link there before: `suite/worktree` obstacles: a link to a file |
| tests/worktree-state/checkout.rs | accidental_writes_through_symlinks_are_prevented_if_overwriting_is_forbidden | translated | `suite/worktree` obstacles: links beside what they name |
| tests/worktree-state/checkout.rs | allow_or_disallow_symlinks | translated | `suite/worktree` obstacles: links beside what they name, without links |
| tests/worktree-state/checkout.rs | checkout_does_not_follow_terminal_symlinks | translated | `suite/worktree` obstacles: a link to a file, a link to a folder, a link to nothing, each with and without `-f` |
| tests/worktree-state/checkout.rs | checkout_truncates_existing_longer_files | translated | `suite/worktree` obstacles: a longer file |
| tests/worktree-state/checkout.rs | collisions_are_detected_on_a_case_insensitive_filesystem_even_with_delayed_filters | not applicable | a disk that does not tell upper from lower case; `core.ignoreCase` is refused as `unsupported:` |
| tests/worktree-state/checkout.rs | dangling_symlinks_can_be_created | translated | `suite/worktree` obstacles: links beside what they name, chains of links |
| tests/worktree-state/checkout.rs | deferred_symlink_overwrites_preserve_existing_links_until_ready | not applicable | the order in which gitoxide writes links that lead to links, for Windows. The result: `suite/worktree` obstacles: chains of links |
| tests/worktree-state/checkout.rs | delayed_driver_process | covered | `suite/worktree` content: `restore`, `checkout` and `reset` with a filter that runs on. bgit does not offer `capability=delay`, so that a filter answers at once; the files are the same (`worktree/NOTES.md`) |
| tests/worktree-state/checkout.rs | delayed_driver_process_removes_obsolete_executable_bits | translated | `suite/worktree` obstacles: modes both ways; filters answer at once, see above |
| tests/worktree-state/checkout.rs | delayed_symlinks_do_not_reuse_replaced_directory_prefixes | translated | `suite/worktree` obstacles: chains of links, a linked folder |
| tests/worktree-state/checkout.rs | filter_process_failure_during_shutdown_is_ignored | covered | `suite/worktree` content: a filter that runs on. How a filter ends after its last answer is not asked, as in git |
| tests/worktree-state/checkout.rs | filter_spawn_errors_are_not_collisions | translated | `suite/worktree` obstacles: a filter that is not there |
| tests/worktree-state/checkout.rs | forgotten_delayed_path_is_a_corruption_error | not applicable | `capability=delay` is not offered, so nothing is delayed |
| tests/worktree-state/checkout.rs | keep_going_collects_results | translated | `suite/worktree` obstacles: a file is missing, a link is missing |
| tests/worktree-state/checkout.rs | no_case_related_collisions_on_case_sensitive_filesystem | translated | `suite/worktree` obstacles: names that differ in case |
| tests/worktree-state/checkout.rs | nonexclusive_checkout_adjusts_executable_bits_in_both_directions | translated | `suite/worktree` obstacles: modes both ways |
| tests/worktree-state/checkout.rs | overwriting_files_and_lone_directories_works | translated | `suite/worktree` obstacles: an empty folder, a full folder, empty folders in a folder, a folder for a link, a longer file |
| tests/worktree-state/checkout.rs | safety_checks_dotdot_trees | translated | `suite/worktree` obstacles: ../outside, .., a/../../x |
| tests/worktree-state/checkout.rs | safety_checks_dotgit_ntfs_stream | translated | `suite/worktree` obstacles: .git::$INDEX_ALLOCATION/x |
| tests/worktree-state/checkout.rs | safety_checks_dotgit_trees | translated | `suite/worktree` obstacles: .git/hooks/pre-commit, .GIT/hooks/pre-commit, git~1/hooks/x |
| tests/worktree-state/checkout.rs | submodules_are_instantiated_as_directories | translated | `suite/worktree` obstacles: a submodule, a file for a submodule, a link for a submodule |
| tests/worktree-state/checkout.rs | symlink_chains_match_git | translated | `suite/worktree` obstacles: chains of links |
| tests/worktree-state/checkout.rs | symlinks_become_files_if_disabled | translated | `suite/worktree` obstacles: without links; a link to nothing, without links |
| tests/worktree-state/checkout.rs | symlinks_to_directories_are_usable | translated | `suite/worktree` obstacles: a link to its folder |
| tests/worktree-state/checkout.rs | unresolved_symlink_collisions_are_reported_once | translated | `suite/worktree` obstacles: a folder for a link, with `checkout-index -a` |
| tests/worktree-state/checkout.rs | writes_through_symlinks_are_prevented_even_if_overwriting_is_allowed | translated | `suite/worktree` obstacles: links beside what they name, with `-f` |
| tests/worktree-state/discard.rs | invalid_selections_fail_before_restoring_or_removing_files | translated | `suite/worktree` selected: restore conflicted, checkout -- conflicted, clean -f directory |
| tests/worktree-state/discard.rs | replacement_uses_the_indexed_executable_mode_and_umask | translated | `suite/worktree` obstacles: umask ...: restore a x d |
| tests/worktree-state/discard.rs | restores_and_removes_only_selected_paths | translated | `suite/worktree` selected: restore restore, checkout -- restore, clean -f drop[1] |
| tests/worktree-state/discard.rs | sparse_index_paths_are_checked_before_discarding | not applicable | a sparse index is refused as `unsupported:` |
