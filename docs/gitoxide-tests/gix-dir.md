# Tests of gix-dir

The tests of the crate `gix-dir` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

Where git and gitoxide differ, git is right:
- Precious files (`$name`) are not in git: the dollar is a letter of the name.
- git takes a folder for another repository also where a rule excludes it, and tells and removes such a one only for a pathspec that means the folder itself.
- `status` of git stops at a submodule that is a link now; see `write/NOTES.md`.

`bin/suite attr "walked" "walked by pathspec" "walked in conflicts" "walked and refused"` has the cases, in `suite/walks.blood`. Each room there is one of the fixtures; `status`, `clean`, `ls-files` and `add` are asked in it with many options and pathspecs, and `clean` also removes for real.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/walk/readdir.rs | tests::directory_read_failures_follow_deletion_policy | not applicable | errors in Rust; folders that can't be read are in `suite/attr` walked and refused |
| tests/dir/walk.rs | assume_unchanged_submodule_replaced_with_symlink_is_hidden | translated | `suite/attr` walked: linked submodule, with `--assume-unchanged` |
| tests/dir/walk.rs | cancel_with_collection_does_not_fail | not applicable | a walk that is broken off by the caller, in Rust |
| tests/dir/walk.rs | collapse_respects_pathspec_directory_selection | translated | `suite/attr` walked by pathspec: the same table |
| tests/dir/walk.rs | complex_empty | translated | `suite/attr` walked: complex-empty |
| tests/dir/walk.rs | conflict_children_with_different_casing_stay_tracked_like_git | translated | `suite/attr` walked in conflicts, with `core.ignoreCase` |
| tests/dir/walk.rs | conflict_paths_at_any_stage_stay_tracked_like_git | translated | `suite/attr` walked in conflicts |
| tests/dir/walk.rs | decomposed_unicode_in_directory_is_returned_precomposed | not applicable | `core.precomposeUnicode` counts on macOS only |
| tests/dir/walk.rs | decomposed_unicode_in_root_is_returned_precomposed | not applicable | `core.precomposeUnicode` counts on macOS only |
| tests/dir/walk.rs | delegate_can_interrupt_a_walk_before_or_during_emission | not applicable | a walk that is broken off by the caller, in Rust |
| tests/dir/walk.rs | deletion_never_offers_a_directory_skipped_by_the_delegate | not applicable | a caller in Rust that keeps folders |
| tests/dir/walk.rs | deletion_precomposes_protected_paths_component_by_component | not applicable | `core.precomposeUnicode` counts on macOS only |
| tests/dir/walk.rs | deletion_preflight_errors_preserve_the_native_path | not applicable | errors in Rust; a path through a file is in `suite/attr` walked and refused |
| tests/dir/walk.rs | deletion_protects_explicit_paths_from_collapsed_and_opaque_candidates | not applicable | a caller in Rust that protects paths; the fixture is in `suite/attr` walked: deleted-dir |
| tests/dir/walk.rs | deletion_summaries_preserve_ignored_children | translated | `suite/attr` walked: deleted-dir, also with real deletion |
| tests/dir/walk.rs | deletion_uses_the_observed_type_of_a_cached_directory | translated | `suite/attr` walked: cached-link |
| tests/dir/walk.rs | emitting_pruned_entries_does_not_change_directory_summaries | not applicable | entries for diagnosis in gitoxide; the pathspec is in `suite/attr` walked by pathspec |
| tests/dir/walk.rs | empty_and_nested_untracked | translated | `suite/attr` walked: empty-and-untracked |
| tests/dir/walk.rs | empty_root | translated | `suite/attr` walked: empty |
| tests/dir/walk.rs | expendable_and_precious | translated | `suite/attr` walked: expendable, mixed-with-empty; git has no precious files |
| tests/dir/walk.rs | expendable_and_precious_in_ignored_dir_with_pathspec | translated | `suite/attr` walked: nested-in-ignored; git has no precious files |
| tests/dir/walk.rs | fifo_in_traversal | translated | `suite/attr` walked: pipes |
| tests/dir/walk.rs | file_root_is_shown_if_pathspec_matches_exactly | translated | `suite/attr` walked: dir-with-file, dir/file |
| tests/dir/walk.rs | ignored_collapse_respects_empty_directory_emission | translated | `suite/attr` walked: ignored-only-empty |
| tests/dir/walk.rs | ignored_dir_with_cwd_handling | translated | `suite/attr` walked: to-collapse from ignored, subdir-and-ignored from d/d/generated |
| tests/dir/walk.rs | ignored_entries_dont_make_a_collapsed_directory_of_empty_ones_untracked | translated | `suite/attr` walked: ignored-and-empty, ignored-and-empty-spec |
| tests/dir/walk.rs | ignored_nested_repository_counts_as_content_for_collapse | translated | `suite/attr` walked: ignored-repository |
| tests/dir/walk.rs | ignored_sub_repo | translated | `suite/attr` walked: with-sub-repo |
| tests/dir/walk.rs | ignored_with_cwd_handling | translated | `suite/attr` walked: ignored-with-empty from target, target/empty and target/debug |
| tests/dir/walk.rs | ignored_with_prefix_pathspec_collapses_just_like_untracked | translated | `suite/attr` walked: to-collapse, by its folders |
| tests/dir/walk.rs | in_repo_hidden_worktree | translated | `suite/attr` walked: worktree-hidden |
| tests/dir/walk.rs | in_repo_worktree | translated | `suite/attr` walked: worktree-inside |
| tests/dir/walk.rs | inferred_root_through_a_symlink_selects_nothing | translated | `suite/attr` walked: through-link, cached-link |
| tests/dir/walk.rs | invalid_directory_names_return_errors_for_entries_and_traversal_roots | not applicable | names that Rust can't turn into bytes; a name that is no text is in `suite/attr` walked and refused |
| tests/dir/walk.rs | nested_bare_repos_in_ignored_directories | translated | `suite/attr` walked: ignored-dir-bare, almost-bare, ignored-bare, hidden-bare |
| tests/dir/walk.rs | nested_ignored_dirs_for_deletion_nonmatching_wildcard_spec | translated | `suite/attr` walked: almost-bare; walked by pathspec |
| tests/dir/walk.rs | nested_precious_repo_respects_wildcards | translated | `suite/attr` walked: precious; git has no precious files, for it `$` is a letter |
| tests/dir/walk.rs | nested_repos_in_ignored_directories | translated | `suite/attr` walked: ignored-dir-nested, nests |
| tests/dir/walk.rs | nested_repos_in_untracked_directories | translated | `suite/attr` walked: nested-repository, nests |
| tests/dir/walk.rs | one_ignored_submodule | translated | `suite/attr` walked: ignored-submodule |
| tests/dir/walk.rs | one_top_level_fifo | translated | `suite/attr` walked: pipes, top |
| tests/dir/walk.rs | only_untracked | translated | `suite/attr` walked: only-untracked |
| tests/dir/walk.rs | only_untracked_explicit_pathspec_selection | translated | `suite/attr` walked: only-untracked, d/a, d/*, :(glob)*/a |
| tests/dir/walk.rs | only_untracked_from_subdir | translated | `suite/attr` walked: only-untracked from d and d/d |
| tests/dir/walk.rs | only_untracked_with_cwd_handling | translated | `suite/attr` walked: only-untracked from d, also with ../d/ |
| tests/dir/walk.rs | only_untracked_with_pathspec | translated | `suite/attr` walked: only-untracked, d/ |
| tests/dir/walk.rs | only_untracked_with_prefix_deletion | translated | `suite/attr` walked: only-untracked, d and d/, clean |
| tests/dir/walk.rs | opaque_ignored_directories_only_skip_inspection_when_fully_selected | translated | `suite/attr` walked: deleted-dir, :(exclude)hidden/keep |
| tests/dir/walk.rs | partial_checkout_cone_and_non_one | translated | `suite/attr` walked: cone, no-cone; an index with folders (`--sparse-index`) is refused with `unsupported:` |
| tests/dir/walk.rs | precious_are_not_expendable | translated | `suite/attr` walked: precious; git has no precious files, for it `$` is a letter |
| tests/dir/walk.rs | precompose_unicode_preserves_noncanonical_combining_mark_order | not applicable | `core.precomposeUnicode` counts on macOS only |
| tests/dir/walk.rs | precompose_unicode_preserves_untracked_noncanonical_combining_mark_order | not applicable | `core.precomposeUnicode` counts on macOS only |
| tests/dir/walk.rs | root_at_submodule_repository_allows_walk | translated | `suite/attr` walked: submodules-with-files from submodule |
| tests/dir/walk.rs | root_can_be_pruned_early_with_pathspec | translated | `suite/attr` walked: dir-with-tracked-file, nope |
| tests/dir/walk.rs | root_cannot_pass_through_case_altered_capital_dot_git_if_case_insensitive | translated | `suite/attr` walked: nested-capital-dot-git |
| tests/dir/walk.rs | root_enters_directory_with_dot_git_in_reconfigured_worktree_tracked | translated | `suite/attr` walked: strange-worktree |
| tests/dir/walk.rs | root_enters_directory_with_dot_git_in_reconfigured_worktree_untracked | translated | `suite/attr` walked: strange-worktree, and without its index |
| tests/dir/walk.rs | root_in_submodule_from_superproject_repository_allows_walk | not applicable | a caller in Rust that enters a submodule from outside; for git a path in one is an error: walked: repo-with-submodule |
| tests/dir/walk.rs | root_in_submodule_repository_allows_walk | translated | `suite/attr` walked: submodules-with-files from submodule |
| tests/dir/walk.rs | root_is_fifo | not applicable | a pipe in place of the worktree, in Rust |
| tests/dir/walk.rs | root_may_be_a_symlink_if_it_is_the_worktree | translated | `suite/attr` walked: seeming |
| tests/dir/walk.rs | root_may_not_go_through_dot_git | translated | `suite/attr` walked: nested-dot-git, dir/.git/config; walked and refused: .git/config |
| tests/dir/walk.rs | root_may_not_go_through_nested_repository_unless_enabled | translated | `suite/attr` walked: nested-repository, nested/file |
| tests/dir/walk.rs | root_may_not_go_through_submodule | translated | `suite/attr` walked: repo-with-submodule, submodule/untracked |
| tests/dir/walk.rs | root_may_not_lead_through_symlinks | translated | `suite/attr` walked: breakout, hide/breakout/x |
| tests/dir/walk.rs | root_that_is_ignored_is_listed_for_files_and_directories | translated | `suite/attr` walked: ignored-dir, dir/file |
| tests/dir/walk.rs | root_that_is_tracked_and_ignored_is_considered_tracked | translated | `suite/attr` walked: tracked-is-ignored, dir/file |
| tests/dir/walk.rs | root_that_is_tracked_file_is_returned | translated | `suite/attr` walked: dir-with-tracked-file, dir/file |
| tests/dir/walk.rs | root_that_is_untracked_file_is_returned | translated | `suite/attr` walked: dir-with-file, dir/file |
| tests/dir/walk.rs | root_with_dir_that_is_tracked_and_ignored | translated | `suite/attr` walked: tracked-is-ignored, dir |
| tests/dir/walk.rs | should_interrupt_works_even_in_empty_directories | not applicable | a walk that is broken off by the caller, in Rust |
| tests/dir/walk.rs | subdir_slash_with_negations | translated | `suite/attr` walked: slash-in-sub, star-in-sub |
| tests/dir/walk.rs | subdir_untracked | translated | `suite/attr` walked: subdir-untracked |
| tests/dir/walk.rs | submodule_replaced_with_symlink_without_assume_unchanged_stays_tracked | translated | `suite/attr` walked: linked submodule; `status` of git stops there, that of bgit tells the change of kind |
| tests/dir/walk.rs | submodules | translated | `suite/attr` walked: submodules |
| tests/dir/walk.rs | symlink_to_dir_can_be_excluded | translated | `suite/attr` walked: excluded-links |
| tests/dir/walk.rs | top_level_root_that_is_a_file | not applicable | a file in place of the worktree, in Rust |
| tests/dir/walk.rs | top_level_slash_with_negations | translated | `suite/attr` walked: slash-and-negated, star-and-negated |
| tests/dir/walk.rs | tracked_directory_with_missing_file_keeps_ignored_children_visible | translated | `suite/attr` walked: tracked-and-empty |
| tests/dir/walk.rs | traversal_root_setup_errors_preserve_the_native_path | not applicable | errors in Rust; paths that lead out are in `suite/attr` walked and refused |
| tests/dir/walk.rs | type_mismatch | translated | `suite/attr` walked: type-mismatch |
| tests/dir/walk.rs | type_mismatch_ignore_case | translated | `suite/attr` walked: letters file |
| tests/dir/walk.rs | type_mismatch_ignore_case_clash_dir_is_file | translated | `suite/attr` walked: letters clash |
| tests/dir/walk.rs | type_mismatch_ignore_case_clash_file_is_dir | translated | `suite/attr` walked: letters clash-folder |
| tests/dir/walk.rs | uninitialized_submodules_with_files_remain_tracked | translated | `suite/attr` walked: submodules-with-files |
| tests/dir/walk.rs | untracked_and_ignored | translated | `suite/attr` walked: subdir-and-ignored |
| tests/dir/walk.rs | untracked_and_ignored_collapse_handling_for_deletion_mixed | translated | `suite/attr` walked: subdir-and-ignored, d/d, clean |
| tests/dir/walk.rs | untracked_and_ignored_collapse_handling_for_deletion_with_prefix_wildcards | translated | `suite/attr` walked: subdir-and-ignored, *generated*, clean |
| tests/dir/walk.rs | untracked_and_ignored_collapse_handling_for_deletion_with_wildcards | translated | `suite/attr` walked: subdir-and-ignored, *.o, clean |
| tests/dir/walk.rs | untracked_and_ignored_collapse_handling_mixed | translated | `suite/attr` walked: subdir-and-ignored, d/d/a.o |
| tests/dir/walk.rs | untracked_and_ignored_collapse_handling_mixed_with_prefix | translated | `suite/attr` walked: subdir-and-ignored, d/d |
| tests/dir/walk.rs | untracked_and_ignored_collapse_mix | translated | `suite/attr` walked: to-collapse |
| tests/dir/walk.rs | untracked_and_ignored_for_deletion_negative_wildcard_spec | translated | `suite/attr` walked: subdir-and-ignored, :(exclude)*.o |
| tests/dir/walk.rs | untracked_and_ignored_for_deletion_nonmatching_wildcard_spec | translated | `suite/attr` walked: dir-with-tracked-file, nope; walked by pathspec |
| tests/dir/walk.rs | untracked_and_ignored_for_deletion_positive_wildcard_spec | translated | `suite/attr` walked: subdir-and-ignored, *generated* |
| tests/dir/walk.rs | untracked_and_ignored_pathspec_guidance | translated | `suite/attr` walked: subdir-and-ignored, d/d/generated |
| tests/dir/walk.rs | walk_with_submodule | translated | `suite/attr` walked: repo-with-submodule |
| tests/dir/walk.rs | walks_honor_the_selected_junction_mode_even_for_deletion | not applicable | links between folders of Windows |
| tests/dir/walk.rs | worktree_root_can_be_symlink | translated | `suite/attr` walked: seeming |
| tests/dir/walk_errors.rs | delegates_control_recovery_from_walk_errors_except_during_deletion | not applicable | a caller in Rust that goes on after errors; `suite/attr` walked and refused has what git does |
| tests/dir/walk_errors.rs | unencodable_names_can_be_skipped_without_aliasing_or_collapsing | not applicable | names that Rust can't turn into bytes |
| tests/dir/walk_races.rs | directories_removed_or_replaced_before_reading_follow_deletion_policy | not applicable | a folder that goes away in the middle, made to happen by a caller in Rust |
| tests/dir/walk_races.rs | skipped_ignored_directory_removed_before_inspection_prevents_collapse | not applicable | a folder that goes away in the middle, made to happen by a caller in Rust |
| tests/dir/walk_races.rs | unreadable_directories_are_skipped_only_for_non_deletion_walks | translated | `suite/attr` walked and refused: unreadable parent/blocked |
| tests/dir_cwd.rs | prefixes_work_as_expected | translated | `suite/attr` walked: only-untracked from d, ../d/ |
