# Tests of gix-attributes

The tests of the crate `gix-attributes` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

Where git and gitoxide differ, git is right:
- A bad name or a pattern with `!` is an error for gitoxide's strict reading; git warns and goes on. bgit goes on without the warning.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/attributes/assignment.rs | conversion_errors_retain_validation_and_input | translated | `suite/attr` attribute lines: name |
| tests/attributes/assignment.rs | deserialize_rejects_empty_names | not applicable | serde, only Rust |
| tests/attributes/assignment.rs | display | translated | `suite/attr` attribute lines: `check-attr` names each state; the short form is only Rust's |
| tests/attributes/assignment.rs | names_must_not_be_empty_but_may_use_the_builtin_namespace | translated | `suite/attr` attribute lines: name |
| tests/attributes/parse.rs | attribute_names_must_not_be_empty | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | attribute_names_must_not_begin_with_dash_and_must_be_ascii_only | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | attribute_names_must_not_use_the_reserved_builtin_prefix | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | attributes_are_parsed_behind_various_whitespace_characters | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | attributes_can_have_illformed_utf8 | translated | `suite/attr` attribute lines: line of bytes |
| tests/attributes/parse.rs | attributes_can_have_values | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | attributes_come_in_different_flavors_due_to_prefixes | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | attributes_see_state_adjustments_over_value_assignments | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | broken_quoting_falls_back_to_the_raw_text | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | byte_order_marks_are_no_patterns | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | comment_can_be_escaped_like_gitignore_or_quoted | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | comment_lines_are_ignored_as_well_as_empty_ones | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | custom_macros_can_be_differentiated | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | custom_macros_must_be_valid_attribute_names | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | exclamation_marks_must_be_escaped_or_error_unlike_gitignore | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | invalid_names_retain_line_context_and_the_validation_cause | translated | `suite/attr` attribute lines: `p a 你好`, `[attr]你好 a`; the message is not shown (attr/NOTES.md) |
| tests/attributes/parse.rs | leading_whitespace_is_ignored | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | line_endings_can_be_windows_or_unix | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | line_numbers_are_counted_correctly | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | macros_can_be_empty | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | only_ascii_blanks_separate_attributes | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | parsing_continues_even_in_the_face_of_invalid_lines_when_using_leniency | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | quotes_separate_attributes_even_without_whitespace | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | the_macro_prefix_without_a_name_is_a_pattern | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | trailing_whitespace_in_attributes_is_ignored | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/parse.rs | whitespace_around_patterns_can_be_quoted | translated | `suite/attr` attribute lines: line N, the same lines |
| tests/attributes/search.rs | all_attributes_are_listed_in_declaration_order | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | attribute_tokenisation_matches_git | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | baseline | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | copied_outcome_can_be_reinitialized_after_collection_grows | not applicable | the copy of a Rust value between two searches; a program of bgit makes one search |
| tests/attributes/search.rs | given_attributes_are_made_available_in_given_order | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | macro_attributes_expand_only_when_macro_is_set | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | macro_redefinition_updates_existing_outcome_without_new_attribute_names | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | reusing_an_outcome_across_collections_refreshes_macros_and_selected_ids | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | size_of_outcome | not applicable | the size of a Rust type |
| tests/attributes/search.rs | specials::dir_slash_double_star_matches_recursively | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | specials::dir_slash_never_matches_but_dir_slah_double_star_does | translated | `suite/attr` attribute files: rules |
| tests/attributes/search.rs | specials::global_and_local_prefixes_respect_case_sensitivity | translated | `suite/attr` attribute files: rules |
| tests/attributes/source.rs | system_attributes_with_mingw64 | not applicable | where Git for Windows has its system file |
| tests/attributes/source.rs | system_attributes_with_mixed_prefixes_and_mingw64_active | not applicable | where Git for Windows has its system file |
| tests/attributes/source.rs | system_attributes_with_mixed_prefixes_and_ucrt64_active | not applicable | where Git for Windows has its system file |
| tests/attributes/source.rs | system_attributes_with_ucrt64 | not applicable | where Git for Windows has its system file |
| tests/attributes/state.rs | from_value | translated | `suite/attr` attribute lines: line of bytes |
| tests/attributes/state.rs | value::from_bytes | translated | `suite/attr` attribute lines: line of bytes |
