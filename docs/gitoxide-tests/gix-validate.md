# Tests of gix-validate

The tests of the crate `gix-validate` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/validate/main.rs | invalid_names_retain_their_classification | translated | `suite/names` refs, branches, parts, modules |
| tests/validate/path.rs | component::invalid::apostrophe (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::asterisk (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::aux_mixed (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::aux_with_extension (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::backslashes_on_windows (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::colon_inbetween (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::com_lower (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::com_upper_with_extension (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::con (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::con_mixed_with_middle (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::con_with_extension (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::con_with_middle (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::conin_mixed (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::conout_mixed_with_extension (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_dot (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_dot_no_opts (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_lower (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_lower_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_mixed (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_mixed_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_mixed_hfs_simple (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_mixed_ntfs_8_3 (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_ntfs_8_3_numbers_only (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_ntfs_8_3_numbers_only_too (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_upper (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_upper_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_git_upper_ntfs_8_3 (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_gitmodules_lower_ntfs_stream (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_gitmodules_lower_ntfs_stream_default_implicit (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_gitmodules_mixed (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_gitmodules_mixed_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_gitmodules_mixed_ntfs_8_3 (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::dot_gitmodules_mixed_ntfs_stream (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::drive_letters (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::empty (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::left_arrow (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::lpt_mixed_with_number (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::not_gitmodules_trailing_space (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::not_gitmodules_trailing_stream (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::ntfs_gitmodules | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::ntfs_stream_default_implicit (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::ntfs_stream_explicit (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::nul_mixed (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::path_separator_backslash_between (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::path_separator_backslash_leading (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::path_separator_backslash_trailing (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::path_separator_slash_between (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::path_separator_slash_leading (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::path_separator_slash_only (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::path_separator_slash_trailing (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::pipe (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::prn_mixed_with_extension (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::questionmark (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::right_arrow (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::single_dot (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::single_dot_no_opts (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::slashes_on_windows (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::starts_with_dot_git_with_backslashes_on_windows (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::trailing_dot (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::trailing_dot_dot (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::trailing_space (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::unc_device_path (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::unc_net_path (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::unc_nt_obj_path (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::unc_path (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::invalid::virtual_drive_letters (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::also_not_con (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::ascii (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::backslashes_on_unix (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::com_0_lower (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::com_without_number_0_lower (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::con_after_space (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::con_after_space_mixed (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::con_as_middle (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::conin_without_dollar (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::conin_without_dollar_with_extension (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::conout_without_dollar_with_extension (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::dot_gitmodules_as_file (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::dot_gitmodules_as_file_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::dot_gitmodules_ntfs_8_3_disabled (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::drive_letters_on_unix (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_con (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_git_longer (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_git_longer_all (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_git_longer_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_git_longer_ntfs_8_3 (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_git_shorter (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_git_shorter_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_git_shorter_ntfs_8_3 (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_git_shorter_ntfs_8_3_disabled (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_gitmodules_longer (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_gitmodules_longer_all (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_gitmodules_longer_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_gitmodules_shorter (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_gitmodules_shorter_all (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_dot_gitmodules_shorter_hfs (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::not_nul (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::starts_with_dot_git_with_backslashes_on_linux (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::unc_path_on_unix (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::unicode (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component::valid::virtual_drive_letters_on_unix (macro) | translated | `suite/names` parts |
| tests/validate/path.rs | component_is_windows_device | translated | `suite/names` parts: on Linux git takes them all |
| tests/validate/path.rs | windows_path_without_drive | translated | `suite/names` parts: on Linux git has its own rules for them |
| tests/validate/reference.rs | branch_name::invalid::invalid_refname_is_wrapped | translated | `suite/names` branches, refs |
| tests/validate/reference.rs | branch_name::invalid::refs_heads_head_is_reserved | translated | `suite/names` branches, refs |
| tests/validate/reference.rs | branch_name::valid::refs_heads_head_different_case | translated | `suite/names` branches, refs |
| tests/validate/reference.rs | branch_name::valid::refs_heads_main | translated | `suite/names` branches, refs |
| tests/validate/reference.rs | name::invalid::a_lone_at_sign (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::a_path_with_duplicate_slashes (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::a_path_with_duplicate_slashes_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::any_path_starts_with_slash (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::any_path_starts_with_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::capitalized_name_without_path (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::capitalized_name_without_path_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name::invalid::empty_path (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::ends_with_slash (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::ends_with_slash_multiple (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::ends_with_slash_multiple_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::ends_with_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::lowercase_name_without_path (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::lowercase_name_without_path_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name::invalid::refs_name_special_case_upload_pack (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_name_special_case_upload_pack_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name::invalid::refs_path_component_is_singular_dot (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_component_is_singular_dot_an (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_double_dot (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_double_dot_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_name_ends_with_dot_in_name (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_name_ends_with_dot_in_name_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_name_starts_with_dot (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_name_starts_with_dot_in_name (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_name_starts_with_dot_in_name_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_path_name_starts_with_dot_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_starts_with_slash (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::invalid::refs_starts_with_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::all_uppercase (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::all_uppercase_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name::valid::all_uppercase_with_underscore (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::all_uppercase_with_underscore_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name::valid::an_at_sign_as_its_own_component (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::an_at_sign_beside_other_characters (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::an_at_sign_within_a_component (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::chinese_utf8 (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::chinese_utf8_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::dot_in_directory_component (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::dot_in_directory_component_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::main_worktree_pseudo_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::main_worktree_pseudo_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::main_worktree_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::main_worktree_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::other_worktree_pseudo_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::other_worktree_pseudo_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::other_worktree_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::other_worktree_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::refs_path (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::refs_path_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::refs_path_underscores_and_dashes (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::refs_path_underscores_and_dashes_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::refs_path_with_file_extension (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::refs_path_with_file_extension_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::relative_path (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::relative_path_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name::valid::worktree_private_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name::valid::worktree_private_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::a_lone_at_sign (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::a_lone_at_sign_leading_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::a_lone_at_sign_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name_partial::invalid::a_lone_at_sign_surrounded_by_slashes_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::a_lone_at_sign_trailing_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::any_path_starts_with_slash (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::any_path_starts_with_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::empty_path (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::ends_with_slash (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::ends_with_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::path_with_backslashes (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::path_with_backslashes_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::path_with_duplicate_slashes (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::path_with_duplicate_slashes_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::path_with_spaces (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::path_with_spaces_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_path_component_is_singular_dot (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_path_component_is_singular_dot_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_path_double_dot (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_path_double_dot_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_path_name_starts_with_dot (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_path_name_starts_with_dot_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_path_name_starts_with_multi_dot (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_path_name_starts_with_multi_dot_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_starts_with_slash (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::invalid::refs_starts_with_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::all_uppercase (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::all_uppercase_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name_partial::valid::all_uppercase_with_underscore (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::all_uppercase_with_underscore_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name_partial::valid::an_at_sign_as_its_own_component (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::an_at_sign_as_its_own_component_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::an_at_sign_beside_other_characters (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::an_at_sign_beside_other_characters_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name_partial::valid::an_at_sign_within_a_component (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::an_at_sign_within_a_component_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::chinese_utf8 (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::chinese_utf8_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::main_worktree_pseudo_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::main_worktree_pseudo_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::main_worktree_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::main_worktree_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::other_worktree_pseudo_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::other_worktree_pseudo_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::other_worktree_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::other_worktree_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::parentheses_special_case_upload_pack (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::parentheses_special_case_upload_pack_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name_partial::valid::partial_name_lowercase (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::partial_name_lowercase_san (macro) | translated | `suite/names` places |
| tests/validate/reference.rs | name_partial::valid::refs_path (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::refs_path_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::refs_path_underscores_and_dashes (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::refs_path_underscores_and_dashes_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::refs_path_with_file_extension (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::refs_path_with_file_extension_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::relative_path (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::relative_path_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::worktree_private_ref (macro) | translated | `suite/names` refs |
| tests/validate/reference.rs | name_partial::valid::worktree_private_ref_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` refs |
| tests/validate/reference.rs | sanitization_preserves_non_empty_names | translated | `suite/names` places, for the names without a slash |
| tests/validate/reference.rs | sanitization_uses_a_fallback_when_no_name_remains | not applicable | no folder has an empty name |
| tests/validate/submodule.rs | invalid::backslash_traversal_after_a_benign_double_dot_is_rejected | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::empty (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::ends_with_parent_component (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::ends_with_parent_component_backslash (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::nul_byte (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::only_parent_component (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::parent_component_in_middle (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::parent_component_in_middle_backslash (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::starts_with_parent_component (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::starts_with_parent_component_backslash (macro) | translated | `suite/names` modules |
| tests/validate/submodule.rs | invalid::traversal_after_a_benign_double_dot_is_rejected | translated | `suite/names` modules |
| tests/validate/submodule.rs | valid | translated | `suite/names` modules |
| tests/validate/tag.rs | name::invalid::contains_asterisk (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_asterisk_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_backslash (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_backslash_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_backspace (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_backspace_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_bell (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_bell_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_carriage_return (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_carriage_return_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_circumflex (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_circumflex_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_colon (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_colon_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_ctrl_z (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_ctrl_z_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_double_dot (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_double_dot_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_esc (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_esc_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_form_feed (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_form_feed_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_newline (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_newline_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_null (macro) | translated | no argument has a null byte; `refs/refs_tests`: a null byte is in no name |
| tests/validate/tag.rs | name::invalid::contains_null_san (macro) | not applicable | no name of a folder has a null byte |
| tests/validate/tag.rs | name::invalid::contains_open_bracket (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_open_bracket_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_questionmark (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_questionmark_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_ref_log_portion (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_ref_log_portion_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_space (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_space_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_tab (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_tab_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_tilde (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_tilde_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::contains_vertical_tab (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::contains_vertical_tab_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::dot_lock_in_component (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::dot_lock_in_component_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |
| tests/validate/tag.rs | name::invalid::dot_lock_in_each_component_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |
| tests/validate/tag.rs | name::invalid::dot_lock_in_each_component_special_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |
| tests/validate/tag.rs | name::invalid::empty (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::empty_component (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::empty_component_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |
| tests/validate/tag.rs | name::invalid::ends_with_asterisk (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::ends_with_asterisk_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::ends_with_dot (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::ends_with_dot_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::ends_with_double_dot (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::ends_with_double_dot_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::ends_with_slash (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::ends_with_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |
| tests/validate/tag.rs | name::invalid::is_dot_lock (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::is_dot_lock_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::multiple_dot_lock_in_each_component_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |
| tests/validate/tag.rs | name::invalid::starts_with_asterisk (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::starts_with_asterisk_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::starts_with_dot (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::starts_with_dot_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::starts_with_double_dot (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::starts_with_double_dot_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::starts_with_slash (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::starts_with_slash_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |
| tests/validate/tag.rs | name::invalid::suffix_is_dot_lock (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::suffix_is_dot_lock_multiple (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::suffix_is_dot_lock_multiple_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::suffix_is_dot_lock_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::invalid::too_many_dots (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::invalid::too_many_dots_and_slashes_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |
| tests/validate/tag.rs | name::invalid::too_many_dots_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::an_at_sign (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::an_at_sign_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::chinese_utf8 (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::chinese_utf8_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::contains_an_at (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::contains_an_at_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::contains_brackets (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::contains_brackets_and_at (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::contains_brackets_and_at_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::contains_brackets_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::contains_dot_lock (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::contains_dot_lock_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::dot_in_the_middle (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::dot_in_the_middle_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::non_text (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::non_text_san (macro) | translated | `suite/names` places |
| tests/validate/tag.rs | name::valid::slash_inbetween (macro) | translated | `suite/names` branches |
| tests/validate/tag.rs | name::valid::slash_inbetween_san (macro) | not applicable | git makes a valid name only for the id of a worktree, and that comes from one folder, without slashes. The name as it is: `suite/names` branches |

Where git and gitoxide differ, or git is no model:

- gitoxide turns any text into a valid name of a ref. git does this only for the id of a new worktree, and otherwise: it keeps the dot at the end of `with-dot.`, because more text may follow. Section places compares with git.
- A worktree in a folder `@` gets the id `-` from git, which then ends with 255 because it looks for a worktree `@`. bgit goes on; the case looks at the id only.
- For parts of paths gitoxide has three switches. That for Windows (`CON`, `a?b`, blanks at the end) does nothing in git on Linux: git and bgit take those names. bgit always works as with `core.protectNTFS=true`, git's default;
  where git takes a name because it is `false`, bgit says `unsupported:`. `core.protectHFS=true` is `unsupported:` as well.
- A submodule whose name ends with a slash is a valid name for git, which then can't make its folder. bgit fails in the same way.
