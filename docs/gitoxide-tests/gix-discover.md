# Tests of gix-discover

The tests of the crate `gix-discover` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

Where git and gitoxide differ, git is right:
- git ends the search at a `.git` that is a file or something else than a folder, also if it leads nowhere. Only an unfit folder `.git`, or a link to nothing, lets it look further up.
- A `core.worktree` that is a whole path and whose last part is missing does not hinder what needs no files.

bgit asks who owns a repository only where it serves one (`net/NOTES.md`), so the tests about trust have no case.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/repository.rs | trust_tests::known_candidate_trust_skips_only_identical_git_directory_spellings | not applicable | the trust model of gitoxide; bgit asks who owns a repository only in `upload-pack` and `receive-pack` (`cli/NOTES.md`, `net/NOTES.md`) |
| src/repository.rs | trust_tests::resolved_paths_constrain_trust_without_upgrading_the_candidate | not applicable | the trust model of gitoxide, as above |
| src/upwards/mod.rs | function::tests::ownership_checks_skip_identical_candidate_and_git_directory | not applicable | the trust model of gitoxide, as above |
| src/upwards/mod.rs | function::tests::ownership_of_every_linked_repository_path_limits_trust | not applicable | the trust model of gitoxide, as above |
| src/upwards/types.rs | tests::parse_ceiling_dirs_from_environment_format | translated | `suite/where` places: ceiling, lists with an empty entry and a relative one |
| src/upwards/types.rs | tests::parse_ceiling_dirs_from_environment_format | not applicable | the form for Windows |
| src/upwards/util.rs | tests::shorten_repository_paths_relative_to_cwd_when_beneficial | not applicable | a choice of gitoxide's interface; how git writes the path is in `suite/where` places, every folder |
| tests/discover/is_git.rs | bare_repo_with_index_file_looks_still_looks_like_bare | translated | `suite/where` places: r/bare-indexed.git |
| tests/discover/is_git.rs | bare_repo_with_index_file_looks_still_looks_like_bare_if_it_was_renamed | translated | `suite/where` places: r/bare-indexed, r/bare-indexed-no-config |
| tests/discover/is_git.rs | missing_configuration_file_is_not_a_dealbreaker_in_bare_repo | translated | `suite/where` places: r/bare-no-config.git, r/bare-indexed-no-config |
| tests/discover/is_git.rs | missing_configuration_file_is_not_a_dealbreaker_in_nonbare_repo | translated | `suite/where` places: r/no-config |
| tests/discover/is_git.rs | no_bare_repo_without_index_file_looks_like_worktree | translated | `suite/where` places: r/no-index |
| tests/discover/is_git.rs | non_bare_repo_with_git_extension_is_not_a_worktree | translated | `suite/where` places: r/repo.git |
| tests/discover/is_git.rs | non_bare_repo_without_workdir | translated | `suite/where` places: r/non-bare |
| tests/discover/is_git.rs | non_bare_repo_without_workdir_with_index | translated | `suite/where` places: r/non-bare-indexed |
| tests/discover/is_git.rs | reftable | covered | `suite/refs` refusals: refs in tables are refused with `unsupported:` |
| tests/discover/is_git.rs | repo_with_detached_head_is_discovered_as_worktree | translated | `suite/where` places: r/detached |
| tests/discover/is_git.rs | split_worktree_using_configuration | translated | `suite/where` places: r/apart; missing places: relative, absolute, empty and missing `core.worktree` |
| tests/discover/is_git.rs | verify_on_exfat | not applicable | a file system of macOS |
| tests/discover/parse.rs | invalid | translated | `suite/where` place files: file N, the same texts |
| tests/discover/parse.rs | valid | translated | `suite/where` place files: file N, the same texts |
| tests/discover/path.rs | from_git_dir_file::absolute_path_unix | translated | `suite/where` place files: file N with the whole path |
| tests/discover/path.rs | from_git_dir_file::absolute_path_windows | not applicable | paths of Windows |
| tests/discover/path.rs | from_git_dir_file::relative_path_is_made_absolute_relative_to_containing_dir | translated | `suite/where` place files: file N below, file N named |
| tests/discover/path.rs | from_plain_file::commondir_strips_only_trailing_cr_and_lf | translated | `suite/where` place files: common |
| tests/discover/path.rs | from_plain_file::empty_path_is_invalid | translated | `suite/where` place files: common, the empty file and one of line ends |
| tests/discover/path.rs | from_plain_file_relative_to_file::empty_or_whitespace_only_path_is_invalid | translated | `suite/where` linked places: back, blanks alone; git takes them for the folder of the worktree in the repository |
| tests/discover/path.rs | from_plain_file_relative_to_file::relative_path_is_made_absolute_relative_to_containing_dir | translated | `suite/where` linked places: back, relative paths |
| tests/discover/path.rs | from_plain_file_relative_to_file::trailing_whitespace_in_worktree_backlinks_matches_git | translated | `suite/where` linked places: back, the same endings |
| tests/discover/path.rs | repository_kind | translated | `suite/where` places: `--git-dir` and `--is-bare-repository` from every folder |
| tests/discover/upwards/ceiling_dirs.rs | ceiling_dir_is_ignored_if_we_are_standing_on_the_ceiling_and_no_match_is_required | translated | `suite/where` places: ceiling, the folder itself |
| tests/discover/upwards/ceiling_dirs.rs | ceiling_dir_limits_are_respected_and_prevent_discovery | translated | `suite/where` places: ceiling |
| tests/discover/upwards/ceiling_dirs.rs | ceiling_dirs_limit_the_physical_symlink_target | translated | `suite/where` places: ceiling and links |
| tests/discover/upwards/ceiling_dirs.rs | ceilings_are_adjusted_to_match_search_dir | translated | `suite/where` places: ceiling, forms with `..`, `.` and `//` |
| tests/discover/upwards/ceiling_dirs.rs | discovery_fails_if_we_require_a_matching_ceiling_dir_but_are_standing_on_it | not applicable | an option of gitoxide; git never asks for a ceiling that fits |
| tests/discover/upwards/ceiling_dirs.rs | git_dir_candidate_within_ceiling_allows_discovery | translated | `suite/where` places: ceiling |
| tests/discover/upwards/ceiling_dirs.rs | more_restrictive_ceiling_dirs_overrule_less_restrictive_ones | translated | `suite/where` places: ceiling, lists |
| tests/discover/upwards/ceiling_dirs.rs | no_matching_ceiling_dir_error_can_be_suppressed | translated | `suite/where` places: ceiling, one that does not fit |
| tests/discover/upwards/ceiling_dirs.rs | no_matching_ceiling_dirs_errors_by_default | not applicable | an option of gitoxide; git never asks for a ceiling that fits |
| tests/discover/upwards/ceiling_dirs.rs | nonmatching_relative_ceiling_is_ignored_after_resolving_start_path | translated | `suite/where` places: ceiling, `some`, `.` and `..` |
| tests/discover/upwards/mod.rs | an_invalid_dot_git_directory_does_not_skip_ancestors | translated | `suite/where` places: r/non-repo; place files: dir f/.git |
| tests/discover/upwards/mod.rs | can_override_computed_trust | not applicable | the trust model of gitoxide |
| tests/discover/upwards/mod.rs | cross_fs | covered | `suite/where` where: GIT_DISCOVERY_ACROSS_FILESYSTEM is read; two file systems would need rights that the suite has not |
| tests/discover/upwards/mod.rs | discovery_error_variants_are_intrinsically_classified | not applicable | classes of errors in Rust |
| tests/discover/upwards/mod.rs | discovery_errors_preserve_non_utf8_paths | not applicable | errors in Rust; that such a folder does not hinder is in `suite/where` places: not text |
| tests/discover/upwards/mod.rs | do_not_shorten_absolute_paths | not applicable | a choice of gitoxide's interface |
| tests/discover/upwards/mod.rs | dot_git_only::bare_repos_are_ignored | not applicable | an option of gitoxide |
| tests/discover/upwards/mod.rs | dot_git_only::succeeds_from_within_dot_git_dir | translated | `suite/where` places: r/.git |
| tests/discover/upwards/mod.rs | dot_git_only::succeeds_in_worktree_dir | translated | `suite/where` places: r |
| tests/discover/upwards/mod.rs | from_bare_git_dir | translated | `suite/where` places: r/bare.git |
| tests/discover/upwards/mod.rs | from_bare_git_dir_without_config_file | translated | `suite/where` places: r/bare-no-config.git |
| tests/discover/upwards/mod.rs | from_bare_with_index | translated | `suite/where` places: r/bare-indexed.git, r/bare-indexed |
| tests/discover/upwards/mod.rs | from_dir_with_dot_dot | translated | `suite/where` places: way |
| tests/discover/upwards/mod.rs | from_existing_worktree | translated | `suite/where` places: r/worktrees/a, r/worktrees/from-bare/c |
| tests/discover/upwards/mod.rs | from_existing_worktree_inside_dot_git | translated | `suite/where` places: r/.git/worktrees/a |
| tests/discover/upwards/mod.rs | from_existing_worktree_with_relative_linking_files | translated | `suite/where` places: linked/linked |
| tests/discover/upwards/mod.rs | from_git_dir | translated | `suite/where` places: r/.git |
| tests/discover/upwards/mod.rs | from_inside_bare_git_dir | translated | `suite/where` places: sl/seeming/bare.git/objects |
| tests/discover/upwards/mod.rs | from_nested_dir | translated | `suite/where` places: r/some/very/deeply/nested/subdir |
| tests/discover/upwards/mod.rs | from_nested_dir_inside_a_git_dir | translated | `suite/where` places: sl/seeming/repo/.git/objects |
| tests/discover/upwards/mod.rs | from_non_bare_repo_with_git_extension | translated | `suite/where` places: r/repo.git |
| tests/discover/upwards/mod.rs | from_non_bare_without_index | translated | `suite/where` places: r/no-index |
| tests/discover/upwards/mod.rs | from_non_existing_worktree | translated | `suite/where` places: r/worktrees/no-private-dir |
| tests/discover/upwards/mod.rs | from_non_existing_worktree_inside_dot_git | translated | `suite/where` places: r/.git/worktrees/gone |
| tests/discover/upwards/mod.rs | from_symlinked_nested_dir_follows_target_ancestors | translated | `suite/where` places: sl/lexical/link/real-dir |
| tests/discover/upwards/mod.rs | from_symlinked_worktree_with_relative_linking_files | translated | `suite/where` places: linked/seeming, linked/seeming/in |
| tests/discover/upwards/mod.rs | from_working_dir | translated | `suite/where` places: r |
| tests/discover/upwards/mod.rs | from_working_dir_no_config | translated | `suite/where` places: r/no-config |
| tests/discover/upwards/mod.rs | optional_repository_recovery_excludes_io_and_untrusted_candidates | not applicable | classes of errors in Rust |
| tests/discover/upwards/mod.rs | preserves_symlinked_ancestor_of_absolute_paths | translated | `suite/where` places: way, sl/seeming; git writes the path without links |
| tests/discover/upwards/mod.rs | relative_symlinks_use_the_configured_current_dir | translated | `suite/where` places: way, links with `-C` |
| tests/discover/upwards/mod.rs | submodules::by_their_module_git_dir | translated | `suite/where` places: sub/with/.git/modules |
| tests/discover/upwards/mod.rs | submodules::by_their_worktree_checkout | translated | `suite/where` places: sub/with/m1, sub/with/dir/m1 |
| tests/discover/upwards/mod.rs | symlink_is_resolved_before_parent_component | translated | `suite/where` places: way, `link/..` |
| tests/isolated.rs | in_cwd_upwards_bare_repo_without_index | translated | `suite/where` places: r/bare.git |
| tests/isolated.rs | in_cwd_upwards_from_nested_dir | translated | `suite/where` places: r/some/very/deeply/nested/subdir |
| tests/isolated.rs | in_cwd_upwards_nonbare_repo_without_index | translated | `suite/where` places: r/no-index |
| tests/isolated.rs | relative_paths_retain_a_symlinked_ancestor | translated | `suite/where` places: way, sl/seeming/repo/nested/.. |
| tests/isolated.rs | unc_paths_are_handled_on_windows | not applicable | paths of Windows |
| tests/isolated.rs | upwards_bare_repo_with_index | translated | `suite/where` places: r/bare-indexed.git |
| tests/isolated.rs | upwards_from_relative_symlink_paths | translated | `suite/where` places: sl/lexical/link |
| tests/isolated.rs | upwards_with_relative_directories_and_optional_ceiling | translated | `suite/where` places: ceiling |
