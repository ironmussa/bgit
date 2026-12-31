# Tests of gix-pathspec

The tests of the crate `gix-pathspec` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

Where git and gitoxide differ, git is right:
- `:(attr:builtin_objectmode)` is "unsupported:" in bgit, and so are attributes in `submodule.active` and behind `submodule status --`.
- `*/b/` in `submodule.active` does not mean `dir/b` for git; gitoxide takes it.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/pathspec/defaults.rs | glob_and_noglob_cause_error | translated | `suite/attr` magic: the same variables |
| tests/pathspec/defaults.rs | glob_works | translated | `suite/attr` magic: the same variables |
| tests/pathspec/defaults.rs | invalid_values_retain_the_config_validation_error | translated | `suite/attr` magic: the same variables |
| tests/pathspec/defaults.rs | literal_only_combines_with_icase | translated | `suite/attr` magic: the same variables |
| tests/pathspec/defaults.rs | noglob_works | translated | `suite/attr` magic: the same variables |
| tests/pathspec/defaults.rs | nothing_is_set_then_it_is_like_the_default_impl | translated | `suite/attr` magic: the same variables |
| tests/pathspec/normalize.rs | absolute_path_breaks_out_of_working_tree | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/normalize.rs | absolute_path_escapes_worktree | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/normalize.rs | absolute_path_made_relative | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/normalize.rs | absolute_top_patterns_ignore_the_prefix_but_are_made_relative | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/normalize.rs | consuming_the_entire_prefix_does_not_lead_to_a_single_dot | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/normalize.rs | relative_path_breaks_out_of_working_tree | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/normalize.rs | relative_top_patterns_ignore_the_prefix | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/normalize.rs | removes_relative_path_components | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/normalize.rs | single_dot_is_special_and_directory_is_implied_without_trailing_slash | translated | `suite/attr` files by pathspec: normal |
| tests/pathspec/parse/invalid.rs | attribute_values_are_not_split_on_non_space_blanks | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | empty_attribute_specification | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | empty_input | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | escape_character_at_end_of_attribute_value | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | glob_and_literal_keywords_present | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | invalid_attribute_values | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | invalid_attributes | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | invalid_keywords | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | invalid_short_signatures | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | missing_parentheses | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/invalid.rs | multiple_attribute_specifications | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/mod.rs | baseline | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | attributes_in_signature | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | attributes_with_escape_chars_in_state_values | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | defaults_are_used | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | empty_keywords_are_ignored | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | empty_signatures | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | glob_from_defaults_is_overridden_by_element_glob | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | glob_negations_are_always_literal | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | literal_default_prevents_parsing | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | literal_from_defaults_is_overridden_by_element_glob | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | repeated_matcher_keywords | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | short_signatures | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | signatures_and_searchmodes | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | there_is_no_pathspec_pathspec | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | trailing_slash_is_turned_into_magic_signature_and_removed | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/parse/valid.rs | whitespace_in_pathspec | translated | `suite/attr` magic: the same pathspecs, from the top and from a folder |
| tests/pathspec/search.rs | common_prefix | translated | `suite/attr` files by pathspec: together; what is shared is not shown |
| tests/pathspec/search.rs | directories | translated | `suite/attr` submodules by pathspec: active |
| tests/pathspec/search.rs | directory_matching_uses_a_trailing_slash | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | directory_only_globs_match_slash_terminated_paths | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | empty_dir_always_matches | translated | `suite/attr` files by pathspec: together; what is shared is not shown |
| tests/pathspec/search.rs | failed_attribute_lookups_only_abort_undecided_matches | translated | `suite/attr` files by pathspec: together; what is shared is not shown |
| tests/pathspec/search.rs | files | translated | `suite/attr` files by pathspec: files |
| tests/pathspec/search.rs | included_directory_and_excluded_subdir_top_level_with_prefix | translated | `suite/attr` files by pathspec: together; what is shared is not shown |
| tests/pathspec/search.rs | index_entry_matching_distinguishes_gitlinks_from_files_and_directories | translated | `suite/attr` files by pathspec: `module/` and the others |
| tests/pathspec/search.rs | init_with_exclude | translated | `suite/attr` files by pathspec: together; what is shared is not shown |
| tests/pathspec/search.rs | longest_common_directory_no_prefix | translated | `suite/attr` files by pathspec: together; what is shared is not shown |
| tests/pathspec/search.rs | longest_common_directory_with_prefix | translated | `suite/attr` files by pathspec: together; what is shared is not shown |
| tests/pathspec/search.rs | no_pathspecs_match_everything | translated | `suite/attr` files by pathspec: none |
| tests/pathspec/search.rs | no_pathspecs_respect_prefix | translated | `suite/attr` files by pathspec: none |
| tests/pathspec/search.rs | prefixes_are_always_case_sensitive | translated | `suite/attr` files by pathspec: files in `FOO`, `fOo`, `F` |
| tests/pathspec/search.rs | simplified_search_handles_nil | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | simplified_search_respects_all_excluded | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | simplified_search_respects_ignore_case | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | simplified_search_respects_must_be_dir | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | simplified_search_wildcards | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | simplified_search_wildcards_simple | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | starts_with | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | traversal_attributes_receive_the_path_without_a_slash | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | traversal_prefixes_end_at_shared_directory_boundaries | translated | `suite/attr` files by pathspec: folders; how far a walk goes is not shown, what it finds is |
| tests/pathspec/search.rs | working_directory_prefixes_are_literal_in_globs | translated | `suite/attr` files by pathspec: together; what is shared is not shown |
| tests/threaded.rs | is_send_with_parallel_enabled | not applicable | types of Rust that threads may share |
