# Tests of gix-config

The tests of the crate `gix-config` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/file/tests.rs | try_from::empty | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| src/file/tests.rs | try_from::multiple_duplicate_sections | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| src/file/tests.rs | try_from::multiple_sections | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| src/file/tests.rs | try_from::plain_and_subsection_ids_have_one_direct_lookup | not applicable | the tables that gitoxide looks sections up in, by their number |
| src/file/tests.rs | try_from::single_section | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| src/file/tests.rs | try_from::single_subsection | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| src/parse/from_bytes/tests.rs | comment::multiple_markers | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| src/parse/from_bytes/tests.rs | comment::octothorpe | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| src/parse/from_bytes/tests.rs | comment::semicolon | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| src/parse/from_bytes/tests.rs | config::comments_do_not_consume_the_carriage_return_of_crlf | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | config::key_value_before_first_section_is_accepted | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | config_name::cannot_be_empty | covered | `config/values_tests`: names of variables; `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | config_name::just_name | covered | `config/values_tests`: names of variables; `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | config_name::must_start_with_alphabetic | covered | `config/values_tests`: names of variables; `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | config_name::only_a_subset_of_characters_is_allowed | covered | `config/values_tests`: names of variables; `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | input_size_is_limited_by_span_representation | not applicable | the width of the positions that gitoxide keeps in a text |
| src/parse/from_bytes/tests.rs | key_value_pair::nonascii_is_allowed_for_values_but_not_for_keys | covered | `config/values_tests`: texts that git reads; `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | key_value_pair::whitespace_is_not_ambiguous | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::complex_continuation | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::empty_section | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::empty_value_with_windows_newlines | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::implicit_value_cannot_be_followed_by_a_comment | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section::quote_split_over_two_lines | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::section_implicit_value | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::section_very_commented | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::section_with_empty_value | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::section_with_empty_value_simplified | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::simple_section | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section::simple_value_with_windows_newlines | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::backslashes_in_subsections_do_not_escape_newlines_or_tabs | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::deprecated_subsection | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::empty_legacy_subsection_name | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::empty_modern_subsection_name | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::empty_section_name_with_quoted_subsection_is_accepted | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::empty_section_name_without_quoted_subsection_is_rejected | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::eof_after_escape_in_sub_section | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::escaped_newline_in_sub_section | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::escaped_subsection | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::invalid_characters_in_legacy_sub_section | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::invalid_characters_in_section | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::missing_closing_bracket_after_quoted_subsection | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::modern_subsection | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::newline_in_header | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::newline_in_sub_section | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::no_subsection | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::null_byte_in_header | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::null_byte_in_sub_section | translated | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::quoted_section_name_without_leading_space_is_rejected | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | section_headers::right_brace_in_subsection_name | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | section_headers::whitespace_before_closing_bracket_after_quoted_subsection | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | sub_section::escapes_are_unescaped | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | sub_section::simple | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::allowed_escapes_remain_part_of_the_value | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::backslash_cr_crlf_is_rejected | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | value::backslash_cr_without_lf_is_rejected | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | value::backslash_crlf_continuation_is_allowed | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::backslash_lf_continuation_is_allowed | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::continuation_into_an_empty_line_completes_the_value | translated | `suite/config` blanks |
| src/parse/from_bytes/tests.rs | value::continuations_keep_quote_state | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::empty_value | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::newline_without_backslash_is_not_a_continuation | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::quoted_comment_markers_remain_part_of_the_value | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::trailing_backslash_is_accepted_as_continuation_to_eof | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::trailing_git_whitespace_is_trimmed_but_other_ascii_whitespace_is_not | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::unquoted_comment_markers_end_the_value | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value::unsupported_escapes_are_rejected | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | value::unterminated_quote_is_rejected | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | value_continuation::complex_continuation_with_leftover_comment | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_continuation::continuation_with_whitespace | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_continuation::indentation_is_insignificant_until_the_value_has_content | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_continuation::indentation_of_the_line_a_value_starts_on_is_insignificant | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_continuation::quote_split_over_multiple_lines_with_surrounding_quotes | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_continuation::quote_split_over_multiple_lines_without_surrounding_quotes_but_inner_quotes | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_continuation::quote_split_over_two_lines_with_leftover_comment | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_continuation::simple_continuation | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::complex_test | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::garbage_after_continuation_is_err | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | value_no_continuation::incomplete_escape | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | value_no_continuation::incomplete_quote | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | value_no_continuation::invalid_escape | covered | `config/values_tests`: texts that git refuses |
| src/parse/from_bytes/tests.rs | value_no_continuation::no_comment | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::no_comment_newline | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::octothorpe_comment_not_consumed | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::semicolon_comment_not_consumed | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::trans_escaped_comment_marker_not_consumed | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::values_with_extraneous_whitespace_before_comment | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::values_with_extraneous_whitespace_without_comment | covered | `config/values_tests`: texts that git reads |
| src/parse/from_bytes/tests.rs | value_no_continuation::windows_newline | covered | `config/values_tests`: texts that git reads |
| src/parse/section/header.rs | tests::empty_header_names_are_legal | covered | `config/values_tests`: texts that git reads; `config/values_tests`: a new value finds its place |
| src/parse/section/header.rs | tests::empty_header_sub_names_are_legal | covered | `config/values_tests`: texts that git reads; `config/values_tests`: a new value finds its place |
| src/parse/section/header.rs | tests::invalid_names_retain_validation_and_input | covered | `config/values_tests`: names of variables; `config/values_tests`: several values and whole sections |
| src/parse/section/header.rs | tests::legacy_subsection_names_are_lower_case | covered | `config/values_tests`: texts that git reads |
| src/parse/section/header.rs | tests::modern_subsection_names_are_borrowed | not applicable | whether a name of Rust is a copy |
| src/parse/section/mod.rs | tests::value_names_are_case_insensitive | covered | `config/values_tests`: names of variables; `suite/config` typed |
| src/parse/section/mod.rs | tests::value_names_reject_invalid_formats | covered | `config/values_tests`: names of variables |
| src/parse/tests.rs | event::write_to::empty_section_name_with_quoted_subsection | covered | `config/values_tests`: texts that git reads; `config/values_tests`: a new value finds its place (`[ "b"]`) |
| src/parse/tests.rs | event::write_to::key_value_before_first_section | covered | `config/values_tests`: a new value finds its place |
| src/parse/tests.rs | event::write_to::legacy_subsection_format_does_not_use_escapes | covered | `config/values_tests`: a new value finds its place |
| src/parse/tests.rs | event::write_to::nul_byte_in_quoted_subsection | translated | `config/values_tests`: texts that git reads |
| src/parse/tests.rs | event::write_to::subsections_escape_two_characters_only | covered | `config/values_tests`: a new value finds its place; `config/values_tests`: several values and whole sections |
| src/parse/tests.rs | event::write_to::value_with_trailing_backslash_at_eof | covered | `config/values_tests`: texts that git reads; `config/values_tests`: a new value finds its place |
| src/parse/tests.rs | section::header::unvalidated::section_name_and_subsection | covered | `config/values_tests`: names of variables |
| src/parse/tests.rs | section::header::unvalidated::section_name_and_subsection_with_separators | covered | `config/values_tests`: names of variables |
| src/parse/tests.rs | section::header::unvalidated::section_name_only | covered | `config/values_tests`: names of variables |
| src/parse/tests.rs | section::size_of_events | not applicable | the size of a type in memory |
| src/parse/tests.rs | span::reports_range_and_rebase_overflow | not applicable | the positions that gitoxide keeps in a text |
| tests/config/file/access/mutate.rs | append::appended_unsectioned_continuations_end_before_the_next_item | not applicable | joins the texts of two files in memory; git changes one file by one value or section at a time |
| tests/config/file/access/mutate.rs | append::appended_unsectioned_keys_stay_at_file_scope | not applicable | joins the texts of two files in memory; git changes one file by one value or section at a time |
| tests/config/file/access/mutate.rs | append::appends_after_existing_comments_when_trailing_sections_were_removed | not applicable | joins the texts of two files in memory; git changes one file by one value or section at a time |
| tests/config/file/access/mutate.rs | append::extends_file_frontmatter_after_removing_all_sections | not applicable | joins the texts of two files in memory; git changes one file by one value or section at a time |
| tests/config/file/access/mutate.rs | new_section::accepts_a_borrowed_subsection_name | covered | `config/values_tests`: a new value finds its place |
| tests/config/file/access/mutate.rs | new_section::owned_sections_accept_a_borrowed_subsection_name | not applicable | a section that is in no file |
| tests/config/file/access/mutate.rs | new_section_with_meta::invalid_names_leave_the_file_unchanged | translated | `suite/config` changes |
| tests/config/file/access/mutate.rs | new_section_with_meta::metadata_is_specific_to_the_new_section | not applicable | what gitoxide notes for a section in memory; that a variable is told with its file and scope is in `suite/config` places |
| tests/config/file/access/mutate.rs | remove_section::removal_is_complete_and_sections_can_be_read | covered | `config/values_tests`: several values and whole sections; `suite/config` writing |
| tests/config/file/access/mutate.rs | remove_section::removal_of_all_sections_programmatically_with_sections_and_ids | not applicable | goes through sections by their number in memory |
| tests/config/file/access/mutate.rs | remove_section::removal_of_all_sections_programmatically_with_sections_and_ids_by_name | not applicable | goes through sections by their number in memory |
| tests/config/file/access/mutate.rs | remove_section::removed_sections_can_be_mutated_and_reinserted | not applicable | puts a section that was taken out back in, in memory |
| tests/config/file/access/mutate.rs | remove_section::removing_lookup_buckets_preserves_siblings_and_drops_the_final_name | translated | `suite/config` changes |
| tests/config/file/access/mutate.rs | remove_section_filter::removal_of_section_is_complete | not applicable | removes a section that a function of Rust chooses |
| tests/config/file/access/mutate.rs | rename_section::accepts_borrowed_new_subsection_names | translated | `suite/config` changes |
| tests/config/file/access/mutate.rs | rename_section::all_matching_sections_are_renamed_and_target_collisions_are_preserved | covered | `config/values_tests`: several values and whole sections |
| tests/config/file/access/mutate.rs | rename_section::an_empty_lookup_bucket_is_reported_as_missing | covered | `config/values_tests`: several values and whole sections; `suite/config` writing |
| tests/config/file/access/mutate.rs | rename_section::filter_renames_every_accepted_section | not applicable | renames the sections that a function of Rust chooses |
| tests/config/file/access/mutate.rs | rename_section::renaming_to_the_same_identity_updates_all_headers | translated | `suite/config` changes |
| tests/config/file/access/mutate.rs | rename_section::section_renaming_validates_new_name | covered | `config/values_tests`: several values and whole sections |
| tests/config/file/access/mutate.rs | set_meta::affects_newly_added_sections | not applicable | what gitoxide notes for a section in memory |
| tests/config/file/access/raw/raw_multi_value.rs | key_not_found | translated | `suite/config` values |
| tests/config/file/access/raw/raw_multi_value.rs | multi_value_across_sections | translated | `suite/config` values |
| tests/config/file/access/raw/raw_multi_value.rs | multi_value_in_section | translated | `suite/config` values |
| tests/config/file/access/raw/raw_multi_value.rs | non_relevant_subsection_is_ignored | translated | `suite/config` values |
| tests/config/file/access/raw/raw_multi_value.rs | section_not_found | translated | `suite/config` values |
| tests/config/file/access/raw/raw_multi_value.rs | single_value_is_identical_to_single_value_query | translated | `suite/config` values |
| tests/config/file/access/raw/raw_multi_value.rs | subsection_must_be_respected | translated | `suite/config` values |
| tests/config/file/access/raw/raw_multi_value.rs | subsection_not_found | translated | `suite/config` values |
| tests/config/file/access/raw/raw_multi_value.rs | values_with_sections_filter_returns_values_from_accepted_sections | not applicable | gives the sections of a file as values of Rust; that `--get-all` keeps the order of the file is in `suite/config` typed |
| tests/config/file/access/raw/raw_multi_value.rs | values_with_sections_identify_each_values_section_in_file_order | not applicable | gives the sections of a file as values of Rust; that `--get-all` keeps the order of the file is in `suite/config` typed |
| tests/config/file/access/raw/raw_value.rs | global_property_uses_empty_section_name | covered | `config/values_tests`: texts that git reads (`a = b`) |
| tests/config/file/access/raw/raw_value.rs | invalid_value_names_are_reported_by_mutable_lookups | translated | `suite/config` values, changes |
| tests/config/file/access/raw/raw_value.rs | key_not_found | translated | `suite/config` values |
| tests/config/file/access/raw/raw_value.rs | last_one_wins_respected_across_section | translated | `suite/config` values |
| tests/config/file/access/raw/raw_value.rs | last_one_wins_respected_in_section | translated | `suite/config` values |
| tests/config/file/access/raw/raw_value.rs | mutable_value_filters_have_key_and_component_variants | not applicable | the forms of a function of Rust |
| tests/config/file/access/raw/raw_value.rs | section_not_found | translated | `suite/config` values |
| tests/config/file/access/raw/raw_value.rs | single_section | translated | `suite/config` values |
| tests/config/file/access/raw/raw_value.rs | subsection_must_be_respected | translated | `suite/config` values |
| tests/config/file/access/raw/raw_value.rs | subsection_not_found | translated | `suite/config` values |
| tests/config/file/access/raw/raw_value.rs | value_with_section_filter_identifies_the_section_containing_the_resolved_value | not applicable | gives the section of a value in memory; that a value is told with its file is in `suite/config` places |
| tests/config/file/access/raw/raw_value.rs | value_with_section_identifies_the_section_containing_the_resolved_value | not applicable | gives the section of a value in memory; that a value is told with its file is in `suite/config` places |
| tests/config/file/access/raw/set_existing_raw_value.rs | comment_included | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_existing_raw_value.rs | ends_with_whitespace | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_existing_raw_value.rs | global_property_uses_empty_section_name | not applicable | sets a value in front of all sections; git has no name for one |
| tests/config/file/access/raw/set_existing_raw_value.rs | multi_line | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_existing_raw_value.rs | non_existing_values_cannot_be_set | not applicable | a function that only changes what is there; git adds the value |
| tests/config/file/access/raw/set_existing_raw_value.rs | quotes_and_backslashes | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_existing_raw_value.rs | single_line | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_existing_raw_value.rs | starts_with_whitespace | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_raw_value.rs | accepts_short_lived_keys | not applicable | how long a name lives in Rust |
| tests/config/file/access/raw/set_raw_value.rs | comment_included | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_raw_value.rs | ends_with_whitespace | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_raw_value.rs | invalid_value_names_fail_without_creating_a_section | translated | `suite/config` changes |
| tests/config/file/access/raw/set_raw_value.rs | multi_line | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_raw_value.rs | non_existing_values_cannot_be_set | covered | `config/values_tests`: a new value finds its place |
| tests/config/file/access/raw/set_raw_value.rs | quotes_and_backslashes | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_raw_value.rs | single_line | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/raw/set_raw_value.rs | starts_with_whitespace | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/access/read_only.rs | complex_quoted_values | covered | `config/values_tests`: texts that git reads |
| tests/config/file/access/read_only.rs | get_value_for_all_provided_values | translated | `suite/config` values |
| tests/config/file/access/read_only.rs | get_value_looks_up_all_sections_before_failing | translated | `suite/config` values |
| tests/config/file/access/read_only.rs | implicit_booleans_may_be_followed_by_whitespace | translated | `suite/config` values |
| tests/config/file/access/read_only.rs | implicit_strings_filter_section_metadata | not applicable | what gitoxide notes for a section in memory |
| tests/config/file/access/read_only.rs | integer_accessors_apply_suffixes | covered | `config/values_tests`: a value as a number and as yes or no |
| tests/config/file/access/read_only.rs | integer_accessors_retain_classification_and_input | not applicable | types of errors in Rust; which numbers are refused is in `suite/config` values |
| tests/config/file/access/read_only.rs | interpreted_values_can_be_returned_with_their_sections | not applicable | gives the section of a value in memory |
| tests/config/file/access/read_only.rs | legacy_subsection_is_looked_up_in_lower_case | covered | `suite/config` typed |
| tests/config/file/access/read_only.rs | multi_line_value_outer_quotes_escaped_inner_quotes | covered | `config/values_tests`: texts that git reads |
| tests/config/file/access/read_only.rs | multi_line_value_outer_quotes_unescaped_inner_quotes | covered | `config/values_tests`: texts that git reads |
| tests/config/file/access/read_only.rs | multi_line_value_plain | covered | `config/values_tests`: texts that git reads |
| tests/config/file/access/read_only.rs | multi_line_value_starting_on_a_continuation_line_is_not_indented | translated | `suite/config` blanks |
| tests/config/file/access/read_only.rs | multi_line_value_with_empty_continuation_line | translated | `suite/config` blanks |
| tests/config/file/access/read_only.rs | overrides_with_implicit_booleans_work_across_sections | translated | `suite/config` values |
| tests/config/file/access/read_only.rs | overrides_with_implicit_booleans_work_in_single_section | translated | `suite/config` values |
| tests/config/file/access/read_only.rs | parsed_section_header_legacy_check_uses_backing_buffer | not applicable | whether a text in memory is shared |
| tests/config/file/access/read_only.rs | section_names_are_case_insensitive | covered | `suite/config` typed |
| tests/config/file/access/read_only.rs | section_value_access_is_case_insensitive | covered | `suite/config` typed |
| tests/config/file/access/read_only.rs | sections_by_name | not applicable | gives the sections of a file as values of Rust |
| tests/config/file/access/read_only.rs | sections_by_name_ignores_subsections_and_preserves_file_order | not applicable | gives the sections of a file as values of Rust |
| tests/config/file/access/read_only.rs | single_section | not applicable | gives a section of a file as a value of Rust |
| tests/config/file/access/read_only.rs | string_implicit_distinguishes_missing_implicit_and_explicit_values | covered | `config/values_tests`: texts that git reads (`core.value`); `suite/config` typed |
| tests/config/file/access/read_only.rs | string_implicit_respects_precedence_and_subsections | covered | `config/values_tests`: texts that git reads (`core.value`); `suite/config` typed |
| tests/config/file/access/read_only.rs | strings_implicit_preserves_occurrences_in_order | covered | `config/values_tests`: texts that git reads (`core.value`); `suite/config` typed |
| tests/config/file/access/read_only.rs | subsection_names_distinguish_lookup_keys_from_original_spelling | covered | `config/values_tests`: names of variables; `config/values_tests`: a new value finds its place |
| tests/config/file/access/read_only.rs | typed_lookup_errors_can_be_erased | not applicable | types of errors in Rust |
| tests/config/file/access/read_only.rs | unknown_section | covered | `suite/config` typed (`t.none`) |
| tests/config/file/access/read_only.rs | value_names_are_case_insensitive | covered | `suite/config` typed |
| tests/config/file/impls.rs | can_reconstruct_configs_with_implicit_values | covered | `config/values_tests`: a new value finds its place: what is not changed keeps its bytes; `config/config_tests`: any text parses or names a line, and its pieces cover it |
| tests/config/file/impls.rs | can_reconstruct_configs_without_whitespace_in_middle | covered | `config/values_tests`: a new value finds its place: what is not changed keeps its bytes; `config/config_tests`: any text parses or names a line, and its pieces cover it |
| tests/config/file/impls.rs | can_reconstruct_empty_config | covered | `config/values_tests`: a new value finds its place: what is not changed keeps its bytes; `config/config_tests`: any text parses or names a line, and its pieces cover it |
| tests/config/file/impls.rs | can_reconstruct_non_empty_config | covered | `config/values_tests`: a new value finds its place: what is not changed keeps its bytes; `config/config_tests`: any text parses or names a line, and its pieces cover it |
| tests/config/file/impls.rs | equality_ignores_section_and_value_name_case_but_not_subsection_case | not applicable | compares two files in memory |
| tests/config/file/impls.rs | equality_uses_canonical_legacy_subsection_names | not applicable | compares two files in memory |
| tests/config/file/init/comfort.rs | from_environment_overrides | translated | `suite/config` places |
| tests/config/file/init/comfort.rs | from_git_dir | translated | `suite/config` places |
| tests/config/file/init/comfort.rs | from_git_dir_with_worktree_extension | translated | `suite/config` places |
| tests/config/file/init/comfort.rs | from_globals | translated | `suite/config` places |
| tests/config/file/init/comfort.rs | global_hostname_includes_are_resolved_once | translated | `suite/config` include files |
| tests/config/file/init/from_env.rs | empty_without_relevant_environment | covered | `config/include_tests`: variables from the environment |
| tests/config/file/init/from_env.rs | error_on_relative_paths_in_include_paths | covered | `config/include_tests`: variables from the environment |
| tests/config/file/init/from_env.rs | follow_include_paths | translated | `suite/config` include files |
| tests/config/file/init/from_env.rs | ignore_pairs_with_zero_or_empty_count | covered | `config/include_tests`: variables from the environment |
| tests/config/file/init/from_env.rs | multiple_key_value_pairs | covered | `config/include_tests`: variables from the environment |
| tests/config/file/init/from_env.rs | parse_error_with_invalid_count | covered | `config/include_tests`: variables from the environment |
| tests/config/file/init/from_env.rs | single_key_value_pair | covered | `config/include_tests`: variables from the environment |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | absolute_git_dir_with_os_separators_match | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | absolute_worktree_dir_with_os_separators_does_not_match_if_trailing_slash_is_missing | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | absolute_worktree_dir_with_os_separators_matches_with_trailing_glob | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | case_insensitive_matches_any_case | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | dot_dot_slash_prefixes_are_not_special_and_are_not_what_you_want | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | dot_path_matching_symlink_with_icase | covered | `config/include_tests`: includeIf gitdir through a link |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | dot_path_with_symlink | covered | `config/include_tests`: includeIf gitdir through a link |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | dot_slash_from_environment_causes_error | covered | `config/include_tests`: variables from the environment |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | dot_slash_path_is_replaced_with_directory_containing_the_including_config_file | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | dot_slash_path_with_dot_git_suffix_matches | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | double_slash_does_not_match | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | explicit_star_star_prefix_and_suffix_match_zero_or_more_path_components | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | failed_user_expansion_matches_the_literal_pattern | translated | `suite/config` folders |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | globbing_and_wildcards | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | leading_dots_are_not_special | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | pattern_with_backslash | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | pattern_with_escaped_backslash | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | relative_path_matching_symlink | covered | `config/include_tests`: includeIf gitdir through a link |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | relative_path_with_trailing_slash_matches_like_star_star | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | relative_path_without_trailing_slash_and_dot_git_suffix_matches | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | relative_path_without_trailing_slash_does_not_match | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | resolves_gitdir_before_trying_the_supplied_spelling | translated | `suite/config` folders |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | resolves_gitdir_through_a_missing_detour | translated | `suite/config` folders |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | resolves_relative_gitdir_against_the_supplied_current_dir | translated | `suite/config` folders |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | star_star_in_the_middle | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | tilde_alone_does_not_match_even_if_home_is_git_directory | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | tilde_expansion_with_symlink | covered | `config/include_tests`: includeIf gitdir through a link |
| tests/config/file/init/from_paths/includes/conditional/gitdir/mod.rs | tilde_slash_expands_the_current_user_home | covered | `config/include_tests`: includeIf gitdir |
| tests/config/file/init/from_paths/includes/conditional/hasconfig.rs | cycle_breaker | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/conditional/hasconfig.rs | globs | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/conditional/hasconfig.rs | inclusion_order | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/conditional/hasconfig.rs | no_cycle | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/conditional/hasconfig.rs | simple | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/conditional/mod.rs | include_and_includeif_correct_inclusion_order_and_delayed_resolve_include | covered | `config/include_tests`: files are read where they are included |
| tests/config/file/init/from_paths/includes/conditional/mod.rs | include_section_and_key_names_ignore_case_but_conditions_do_not | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/conditional/onbranch.rs | double_star_globs_cross_component_boundaries | covered | `config/include_tests`: includeIf onbranch |
| tests/config/file/init/from_paths/includes/conditional/onbranch.rs | full_ref_names_do_not_match | covered | `config/include_tests`: includeIf onbranch |
| tests/config/file/init/from_paths/includes/conditional/onbranch.rs | literal_branch_names_match | covered | `config/include_tests`: includeIf onbranch |
| tests/config/file/init/from_paths/includes/conditional/onbranch.rs | non_branches_never_match | covered | `config/include_tests`: includeIf onbranch |
| tests/config/file/init/from_paths/includes/conditional/onbranch.rs | patterns_ending_with_slash_match_subdirectories_recursively | covered | `config/include_tests`: includeIf onbranch |
| tests/config/file/init/from_paths/includes/conditional/onbranch.rs | simple_glob_patterns | covered | `config/include_tests`: includeIf onbranch |
| tests/config/file/init/from_paths/includes/conditional/onbranch.rs | simple_globs_do_not_cross_component_boundary | covered | `config/include_tests`: includeIf onbranch |
| tests/config/file/init/from_paths/includes/unconditional.rs | cycle_detection | covered | `config/include_tests`: files are read where they are included |
| tests/config/file/init/from_paths/includes/unconditional.rs | eof_continuations_end_before_the_next_include | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/unconditional.rs | multiple | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/unconditional.rs | multiple_paths_in_one_section | translated | `suite/config` include files |
| tests/config/file/init/from_paths/includes/unconditional.rs | nested | covered | `suite/config` includes |
| tests/config/file/init/from_paths/includes/unconditional.rs | respect_max_depth | translated | `suite/config` include files: files deep. That the limit can be set is of gitoxide alone |
| tests/config/file/init/from_paths/includes/unconditional.rs | rooted_include_uses_the_current_drive_without_an_including_file | not applicable | drives of Windows |
| tests/config/file/init/from_paths/includes/unconditional.rs | simple | translated | `suite/config` include files |
| tests/config/file/init/from_paths/mod.rs | from_path_no_includes::file_not_found | covered | `suite/options` config (`-f nope`) |
| tests/config/file/init/from_paths/mod.rs | from_path_no_includes::single_path | covered | `suite/options` config (`-f f`) |
| tests/config/file/init/from_paths/mod.rs | frontmatter_is_maintained_in_multiple_files | not applicable | writes several files as one text |
| tests/config/file/init/from_paths/mod.rs | multiple_paths_multi_value_and_filter | translated | `suite/config` places |
| tests/config/file/init/from_paths/mod.rs | multiple_paths_single_value | translated | `suite/config` places |
| tests/config/file/init/from_str.rs | empty_yields_default_file | covered | `suite/config` lexing, writing |
| tests/config/file/init/from_str.rs | whitespace_without_section_contains_front_matter | covered | `suite/config` lexing, writing |
| tests/config/file/mod.rs | fuzz_file_artifacts_can_be_parsed_without_panicking | translated | `suite/config` blanks: the short files, and long texts of the same kinds |
| tests/config/file/mod.rs | fuzzed_long_runtime_is_invalid | translated | `suite/config` blanks: the short files, and long texts of the same kinds |
| tests/config/file/mod.rs | fuzzed_stackoverflow | translated | `suite/config` blanks: the short files, and long texts of the same kinds |
| tests/config/file/mod.rs | open::parse_config_with_windows_line_endings_successfully | translated | `suite/config` blanks |
| tests/config/file/mod.rs | size_in_memory | not applicable | the size of a type in memory |
| tests/config/file/mutable/multi_value.rs | access::non_empty_sizes | not applicable | counts the values that an object of Rust holds |
| tests/config/file/mutable/multi_value.rs | delete::all | translated | `suite/config` changes |
| tests/config/file/mutable/multi_value.rs | delete::single_at_start_and_end | translated | `suite/config` changes |
| tests/config/file/mutable/multi_value.rs | get::multi_line | covered | `config/values_tests`: texts that git reads |
| tests/config/file/mutable/multi_value.rs | get::single_lines | covered | `suite/config` typed |
| tests/config/file/mutable/multi_value.rs | get::value_names_are_case_insensitive | covered | `suite/config` typed |
| tests/config/file/mutable/multi_value.rs | set::all | translated | `suite/config` changes |
| tests/config/file/mutable/multi_value.rs | set::all_empty | translated | `suite/config` changes |
| tests/config/file/mutable/multi_value.rs | set::single_at_end | not applicable | sets one of several values by its number; git does it by the old value, which is in `suite/config` writing |
| tests/config/file/mutable/multi_value.rs | set::single_at_start | not applicable | sets one of several values by its number; git does it by the old value, which is in `suite/config` writing |
| tests/config/file/mutable/multi_value.rs | set::values_are_escaped | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/section.rs | pop::all | not applicable | takes the last value of a section out in memory |
| tests/config/file/mutable/section.rs | push::none_as_value_omits_the_key_value_separator | not applicable | adds a name without a value; `git config` always writes one |
| tests/config/file/mutable/section.rs | push::values_are_escaped | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/section.rs | push::whitespace_is_derived_from_whitespace_before_first_value | covered | `config/values_tests`: a new value finds its place: git always begins with a tab |
| tests/config/file/mutable/section.rs | push_with_comment::implicit_values_roundtrip | translated | `suite/config` changes: comment |
| tests/config/file/mutable/section.rs | push_with_comment::various_comments_and_escaping | translated | `suite/config` changes: comment |
| tests/config/file/mutable/section.rs | remove::all | not applicable | takes values out of a section in memory; unset is in `suite/config` changes |
| tests/config/file/mutable/section.rs | rename::attached_sections_are_renamed_unambiguously_and_update_lookups | translated | `suite/config` changes |
| tests/config/file/mutable/section.rs | rename::detached_sections_can_be_renamed | not applicable | a section that is in no file |
| tests/config/file/mutable/section.rs | rename::invalid_names_leave_attached_sections_unchanged | translated | `suite/config` changes |
| tests/config/file/mutable/section.rs | section_mut_by_id | not applicable | finds a section as an object of Rust |
| tests/config/file/mutable/section.rs | section_mut_must_exist_as_section_is_not_created_automatically | not applicable | finds a section as an object of Rust |
| tests/config/file/mutable/section.rs | section_mut_or_create_new_filter_may_reject_existing_sections | not applicable | finds a section as an object of Rust |
| tests/config/file/mutable/section.rs | section_mut_or_create_new_is_infallible | covered | `config/values_tests`: a new value finds its place |
| tests/config/file/mutable/section.rs | set::various_escapes_onto_various_kinds_of_values | covered | `config/values_tests`: a new value is quoted as git does it; `suite/config` changes |
| tests/config/file/mutable/section.rs | set_leading_whitespace::any_whitespace_is_ok | not applicable | chooses the blanks before a name; git always writes a tab |
| tests/config/file/mutable/section.rs | set_leading_whitespace::panics_if_non_whitespace_is_used | not applicable | chooses the blanks before a name; git always writes a tab |
| tests/config/file/mutable/section.rs | value_name_validation::mutations_validate_names_and_leave_the_section_unchanged_on_error | translated | `suite/config` changes |
| tests/config/file/mutable/section.rs | value_name_validation::names_returned_by_public_apis_are_strings | not applicable | types of names in Rust |
| tests/config/file/mutable/value.rs | delete::get_value_after_deleted | translated | `suite/config` changes |
| tests/config/file/mutable/value.rs | delete::idempotency | translated | `suite/config` changes |
| tests/config/file/mutable/value.rs | delete::multi_line_value | translated | `suite/config` changes |
| tests/config/file/mutable/value.rs | delete::set_string_after_deleted | translated | `suite/config` changes |
| tests/config/file/mutable/value.rs | delete::single_line_value | translated | `suite/config` changes |
| tests/config/file/mutable/value.rs | get::empty | covered | `config/values_tests`: texts that git reads |
| tests/config/file/mutable/value.rs | get::multi_line_before_comment | covered | `config/values_tests`: texts that git reads |
| tests/config/file/mutable/value.rs | get::quoted_single_line_before_comment | covered | `config/values_tests`: texts that git reads |
| tests/config/file/mutable/value.rs | get::single_line_before_comment | covered | `config/values_tests`: texts that git reads |
| tests/config/file/mutable/value.rs | get::value_is_correct | covered | `config/values_tests`: texts that git reads |
| tests/config/file/mutable/value.rs | get::value_names_are_case_insensitive | covered | `suite/config` typed |
| tests/config/file/mutable/value.rs | set_string::comment_included | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::empty | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::ends_with_whitespace | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::just_whitespace | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::leading_whitespace_causes_double_quotes | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::multi_line | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::quoted_comment_markers_in_continued_values_are_value_content | covered | `config/values_tests`: a new value finds its place |
| tests/config/file/mutable/value.rs | set_string::quotes_and_backslashes | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::simple_value_and_empty_string | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::single_line | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::starts_with_whitespace | covered | `config/values_tests`: a new value is quoted as git does it |
| tests/config/file/mutable/value.rs | set_string::unquoted_comments_end_continued_values_and_survive_replacement | covered | `config/values_tests`: a new value finds its place |
| tests/config/file/resolve_includes.rs | hostname_conditions_use_the_supplied_hostname | translated | `suite/config` include files |
| tests/config/file/resolve_includes.rs | hostname_conditions_work_without_repository_context | translated | `suite/config` include files |
| tests/config/file/resolve_includes.rs | hostname_lookup_is_lazy_and_shared_with_nested_includes | not applicable | how often a function of Rust is called; the condition is in `suite/config` include files |
| tests/config/file/resolve_includes.rs | missing_includes_are_ignored_by_default | translated | `suite/config` include files |
| tests/config/file/resolve_includes.rs | observer_reports_active_missing_empty_and_nested_includes | not applicable | tells a function of Rust which files were looked at |
| tests/config/file/resolve_includes.rs | observer_respects_disabled_resolution_and_missing_interpolation | not applicable | tells a function of Rust which files were looked at |
| tests/config/file/write.rs | complex_lossless_roundtrip | covered | `config/values_tests`: a new value finds its place: what is not changed keeps its bytes |
| tests/config/file/write.rs | crlf_after_a_comment_is_detected_and_used_for_insertions | covered | `config/values_tests`: a new value finds its place: git writes LF |
| tests/config/file/write.rs | decoded_subsection_names_keep_their_raw_spelling | covered | `config/values_tests`: a new value finds its place: what is not changed keeps its bytes |
| tests/config/file/write.rs | empty_sections_roundtrip | covered | `config/values_tests`: a new value finds its place: what is not changed keeps its bytes |
| tests/config/file/write.rs | empty_sections_with_comments_roundtrip | covered | `config/values_tests`: a new value finds its place: what is not changed keeps its bytes |
| tests/config/file/write.rs | inserted_newlines_use_each_sections_newline_style | covered | `config/values_tests`: a new value finds its place: git puts nothing between a header and what follows it |
| tests/config/file/write.rs | to_filter::allows_only_selected_sections | not applicable | writes the sections that a function of Rust chooses |
| tests/config/file/write.rs | to_filter::filters_once_in_file_order_after_unterminated_frontmatter | not applicable | writes the sections that a function of Rust chooses |
| tests/config/format.rs | blank_lines_collapsed_when_requested | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | blank_lines_left_alone_by_default | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | comments_are_preserved | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | crlf_is_detected_and_normalized_without_accumulating_carriage_returns | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | default_policy_is_git_compatible | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | force_crlf_newline | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | force_lf_newline | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | forced_newlines_apply_inside_continued_values | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | idempotent | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | implicit_boolean_key_keeps_no_separator | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | leading_blank_line_cap_has_boundaries_and_is_independent | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | line_continuation_value_is_untouched | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | meaning_is_preserved | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | quoted_subsection_and_value_verbatim | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | root_and_section_comment_indentation_are_independent | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | spaces_around_separator_can_be_disabled | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | tabs_indentation_option | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | trailing_backslash_at_eof | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | whitespace_only_blank_lines_are_counted_in_the_same_run | not applicable | lays a file out anew, which git does not do |
| tests/config/format.rs | zero_tabs_or_spaces_mean_no_indentation | not applicable | lays a file out anew, which git does not do |
| tests/config/key.rs | _ref::missing_dot_is_invalid | covered | `config/values_tests`: names of variables |
| tests/config/key.rs | _ref::section_name_and_key | covered | `config/values_tests`: names of variables |
| tests/config/key.rs | _ref::section_name_subsection_and_key | covered | `config/values_tests`: names of variables |
| tests/config/key.rs | valid_and_invalid | covered | `config/values_tests`: names of variables |
| tests/config/parse/error.rs | line_no_is_one_indexed | covered | `config/values_tests`: texts that git refuses |
| tests/config/parse/error.rs | malformed_input_retains_validation_and_bad_tokens | not applicable | the words of an error of gitoxide; the line that git names is in `config/values_tests`: texts that git refuses |
| tests/config/parse/error.rs | to_string | not applicable | the words of an error of gitoxide; the line that git names is in `config/values_tests`: texts that git refuses |
| tests/config/parse/error.rs | to_string_truncates_extra_values | not applicable | the words of an error of gitoxide; the line that git names is in `config/values_tests`: texts that git refuses |
| tests/config/parse/format.rs | blank_lines_collapsed_when_requested | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | blank_lines_left_alone_by_default | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | comments_are_preserved | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | crlf_comments_do_not_accumulate_carriage_returns | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | crlf_is_detected_and_normalized | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | default_policy_basic | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | force_crlf_newline | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | force_lf_newline | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | forced_newlines_apply_inside_continued_values | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | idempotent | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | implicit_boolean_key_keeps_no_separator | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | line_continuation_value_is_untouched | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | meaning_is_preserved | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | no_indentation_option | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | quoted_subsection_and_value_verbatim | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | spaces_around_separator_can_be_disabled | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | tab_indentation_option | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | trailing_backslash_at_eof | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/format.rs | whitespace_only_blank_lines_are_counted_in_the_same_run | not applicable | lays a file out anew, which git does not do |
| tests/config/parse/from_bytes.rs | complex | covered | `config/values_tests`: texts that git reads |
| tests/config/parse/from_bytes.rs | filters_receive_event_refs_for_content_access | not applicable | chooses events of the parser by a function of Rust |
| tests/config/parse/from_bytes.rs | fuzz | covered | `config/values_tests`: texts that git refuses (`[]A=`) |
| tests/config/parse/from_bytes.rs | legacy_header_spelling_is_preserved | covered | `config/values_tests`: a new value finds its place |
| tests/config/parse/from_bytes.rs | skips_bom | covered | `config/values_tests`: texts that git reads; `suite/config` lexing |
| tests/config/parse/from_bytes.rs | value_syntax_matches_git | translated | `suite/config` blanks; most were in `config/values_tests`: texts that git reads and `config/values_tests`: texts that git refuses |
| tests/config/parse/mod.rs | consecutive_newlines | covered | `suite/config` lexing, writing |
| tests/config/parse/mod.rs | empty | covered | `suite/config` lexing, writing |
| tests/config/parse/mod.rs | newlines_with_spaces | covered | `suite/config` lexing, writing |
| tests/config/parse/mod.rs | size_in_memory | not applicable | the size of a type in memory |
| tests/config/parse/section.rs | header::new::names_must_be_mostly_ascii | covered | `config/values_tests`: several values and whole sections |
| tests/config/parse/section.rs | header::new::subsections_with_newlines_and_null_bytes_are_rejected | translated | `suite/config` changes |
| tests/config/parse/section.rs | header::write_to::everything_is_allowed | covered | `config/values_tests`: a new value finds its place; `config/values_tests`: several values and whole sections |
| tests/config/parse/section.rs | header::write_to::subsection_backslashes_and_quotes_are_escaped | covered | `config/values_tests`: a new value finds its place; `config/values_tests`: several values and whole sections |
| tests/config/parse/section.rs | name::alphanum_and_dash_are_valid | covered | `config/values_tests`: several values and whole sections; `config/values_tests`: names of variables |
| tests/config/parse/section.rs | name::case_insensitive_eq | covered | `config/values_tests`: names of variables |
| tests/config/parse/section.rs | name::conversion_errors_retain_validation_and_input | not applicable | types of errors in Rust; which names are refused is in `config/values_tests`: names of variables |
| tests/config/parse/section.rs | name::rejects_invalid_format | covered | `config/values_tests`: several values and whole sections; `config/values_tests`: names of variables |
| tests/config/source.rs | git_config_global | translated | `suite/config` places |
| tests/config/source.rs | git_config_no_system | translated | `suite/config` places |
| tests/config/source.rs | git_config_system | translated | `suite/config` places |
| tests/config/value/normalize.rs | all_quoted_is_unquoted | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | an_escaped_trailing_quote_is_preserved | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | embedded_quotes_are_removed | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | empty_quotes_are_empty | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | empty_string | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | escaped_quotes_are_kept | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | input_without_quotes_or_escapes_is_unchanged | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | newline_tab_and_backspace_escapes_are_interpreted | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | quotes_are_removed_from_partially_quoted_values | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | quotes_right_next_to_each_other | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | tabs_are_not_resolved_to_spaces_unlike_what_git_does | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | unquoted_whitespace_after_empty_quotes_is_ignored | covered | `config/values_tests`: texts that git reads |
| tests/config/value/normalize.rs | unsupported_escapes_drop_the_backslash | covered | `config/values_tests`: texts that git reads |
| tests/mem.rs | usage | not applicable | the memory that gitoxide takes |
