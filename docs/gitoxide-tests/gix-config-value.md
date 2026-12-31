# Tests of gix-config-value

The tests of the crate `gix-config-value` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/value/boolean.rs | from_str_err | covered | `config/values_tests`: a value as a number and as yes or no |
| tests/value/boolean.rs | from_str_false | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/boolean.rs | from_str_true | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/boolean.rs | from_text_only_accepts_boolean_words_and_empty_input | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/boolean.rs | from_utf8_str | not applicable | a type of Rust; the words are in `config/values_tests`: a value as a number and as yes or no |
| tests/value/boolean.rs | ignores_case | translated | `suite/config` values |
| tests/value/boolean.rs | numbers_are_parsed_as_integers | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/boolean.rs | numbers_outside_i64_are_rejected | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/color.rs | attribute::invalid | covered | `pretty/color_tests` |
| tests/value/color.rs | attribute::inverted_dashed | covered | `pretty/color_tests` |
| tests/value/color.rs | attribute::inverted_no_dash | covered | `pretty/color_tests` |
| tests/value/color.rs | attribute::non_inverted | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::at_most_two_colors | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::attribute_before_color_name | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::attribute_fg_bg | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::color_name_before_attribute | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::color_names_ignore_case | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::default_can_combine_with_attributes | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::empty | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::fg_bg_attribute | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::long_color_spec | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::multiple_attributes | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::normal_default_can_clear_backgrounds | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::reset | covered | `pretty/color_tests` |
| tests/value/color.rs | from_git::reset_then_multiple_attributes | covered | `pretty/color_tests` |
| tests/value/color.rs | from_utf8_str | covered | `pretty/color_tests` |
| tests/value/color.rs | name::ansi | covered | `pretty/color_tests` |
| tests/value/color.rs | name::any_case | covered | `pretty/color_tests` |
| tests/value/color.rs | name::bright | covered | `pretty/color_tests` |
| tests/value/color.rs | name::bright_only_applies_to_standard_colors | covered | `pretty/color_tests` |
| tests/value/color.rs | name::hex | covered | `pretty/color_tests` |
| tests/value/color.rs | name::hex_shorthand_doubles_each_digit | translated | `suite/config` values; `pretty/color_tests` |
| tests/value/color.rs | name::invalid | covered | `pretty/color_tests` |
| tests/value/color.rs | name::non_bright | covered | `pretty/color_tests` |
| tests/value/integer.rs | as_decimal | covered | `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | bases_match_git | covered | `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | from_bytes_accepts_common_inputs | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | from_bytes_applies_suffixes_before_converting_to_the_target | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | from_bytes_classifies_parse_and_suffix_errors | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | from_bytes_classifies_target_range_errors | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | from_str_no_suffix | covered | `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | from_str_with_suffix | covered | `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | from_utf8_str | not applicable | a type of Rust; the numbers are in `config/values_tests`: a value as a number and as yes or no |
| tests/value/integer.rs | invalid_from_str | translated | `suite/config` values; most were in `config/values_tests`: a value as a number and as yes or no |
| tests/value/path.rs | interpolate::backslash_is_not_special_and_they_are_not_escaping_anything | translated | `suite/config` values |
| tests/value/path.rs | interpolate::empty_path_is_error | translated | `suite/config` values |
| tests/value/path.rs | interpolate::malformed_usernames_are_validation_errors_with_the_utf8_cause | translated | `suite/config` values |
| tests/value/path.rs | interpolate::prefix_substitutes_git_install_dir | translated | `suite/config` values |
| tests/value/path.rs | interpolate::prefix_substitution_skipped_with_dot_slash | translated | `suite/config` values |
| tests/value/path.rs | interpolate::tilde_alone_substitutes_current_user | translated | `suite/config` values |
| tests/value/path.rs | interpolate::tilde_slash_substitutes_current_user | translated | `suite/config` values |
| tests/value/path.rs | interpolate::tilde_with_given_user | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::cow_inputs_become_owned_paths | not applicable | whether a value of Rust is a copy |
| tests/value/path.rs | optional_prefix::optional_prefix_case_sensitive | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::optional_prefix_followed_by_empty_path | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::optional_prefix_with_prefix_substitution | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::optional_prefix_with_relative_path | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::optional_prefix_with_spaces | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::optional_prefix_with_tilde_expansion | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::optional_prefix_with_windows_path | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::owned_path_strips_optional_prefix_in_place | not applicable | whether a value of Rust is a copy; the prefix is in `suite/config` values |
| tests/value/path.rs | optional_prefix::partial_optional_string_is_not_treated_as_prefix | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::path_with_optional_prefix_is_optional | translated | `suite/config` values |
| tests/value/path.rs | optional_prefix::path_without_optional_prefix_is_not_optional | translated | `suite/config` values |
