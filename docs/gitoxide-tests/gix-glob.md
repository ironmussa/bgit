# Tests of gix-glob

The tests of the crate `gix-glob` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/glob/parse.rs | absence_of_sub_directories_are_marked | translated | `suite/attr` globs, globs one by one: `/absolute`, `a/b`, `ab`, `dir/`, `dir///` |
| tests/glob/parse.rs | backslashes_are_part_of_the_pattern_if_not_in_specific_positions | translated | `suite/attr` ignore files, globs: the same lines and patterns |
| tests/glob/parse.rs | backslashes_before_hashes_are_considered_an_escape_sequence | translated | `suite/attr` ignore files, globs: the same lines and patterns |
| tests/glob/parse.rs | hash_symbols_are_not_special | translated | `suite/attr` ignore files, globs: the same lines and patterns |
| tests/glob/parse.rs | leading_exclamation_mark_negates_pattern | translated | `suite/attr` ignore files, globs: the same lines and patterns |
| tests/glob/parse.rs | leading_exclamation_marks_can_be_escaped_with_backslash | translated | `suite/attr` ignore files, globs: the same lines and patterns |
| tests/glob/parse.rs | leading_slashes_mark_patterns_as_absolute | translated | `suite/attr` globs, globs one by one: `/absolute`, `a/b`, `ab`, `dir/`, `dir///` |
| tests/glob/parse.rs | mark_ends_with_pattern_specifically | translated | `suite/attr` globs: `*literal` and the others beside it; the mark itself is not shown |
| tests/glob/parse.rs | only_empty_patterns_are_ignored | translated | `suite/attr` ignore files, globs: the same lines and patterns |
| tests/glob/parse.rs | trailing_slashes_are_marked_and_removed | translated | `suite/attr` globs, globs one by one: `/absolute`, `a/b`, `ab`, `dir/`, `dir///` |
| tests/glob/parse.rs | trailing_spaces_are_taken_literally | translated | `suite/attr` ignore files, globs: the same lines and patterns |
| tests/glob/parse.rs | trailing_spaces_can_be_escaped_to_be_literal | translated | `suite/attr` ignore files, globs: the same lines and patterns |
| tests/glob/pattern/matching.rs | absolute_basename_glob_and_literal_is_ends_with_in_basenames | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | absolute_basename_glob_and_literal_is_glob_in_paths | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | absolute_basename_matches_only_from_beginning | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | absolute_path_matches_only_from_beginning | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | absolute_path_with_recursive_glob_can_do_case_insensitive_prefix_search | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | absolute_path_with_recursive_glob_detects_mismatches_quickly | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | basename_glob_and_literal_is_ends_with | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | basename_matches_from_end | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | compare_baseline_with_ours | translated | `suite/attr` globs one by one: each pair, with and without regard to case |
| tests/glob/pattern/matching.rs | compare_whitespace_baseline_with_ours | translated | `suite/attr` globs one by one: spaces |
| tests/glob/pattern/matching.rs | directory_patterns_do_not_match_files_within_a_directory_as_well_like_slash_star_star | translated | `suite/attr` globs one by one: folders, and what is below a pattern |
| tests/glob/pattern/matching.rs | fuzzed_exponential_runaway_denial_of_service | translated | `suite/attr` globs: stars, many stars end soon, bytes |
| tests/glob/pattern/matching.rs | many_recursive_globs_fail_without_exponential_runtime | translated | `suite/attr` globs: stars, many stars end soon, bytes |
| tests/glob/pattern/matching.rs | matches_of_absolute_paths_work | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | names_do_not_automatically_match_entire_directories | translated | `suite/attr` globs one by one: folders, and what is below a pattern |
| tests/glob/pattern/matching.rs | negated_patterns_are_handled_by_caller | translated | `suite/attr` globs one by one: folders, and what is below a pattern |
| tests/glob/pattern/matching.rs | non_dirs_for_must_be_dir_patterns_are_ignored | translated | `suite/attr` globs one by one: folders, and what is below a pattern |
| tests/glob/pattern/matching.rs | pathological_recursive_globstar_matches_at_various_depths | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | relative_path_does_not_match_from_end | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | shortcuts_agree_with_wildmatch | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | single_paths_match_anywhere | translated | `suite/attr` globs one by one: folders, and what is below a pattern |
| tests/glob/pattern/matching.rs | special_cases_from_corpus | translated | `suite/attr` globs, globs one by one: the same patterns and paths |
| tests/glob/pattern/matching.rs | star_literal_scan_propagates_abort_to_avoid_pathological_retry | translated | `suite/attr` globs: stars, many stars end soon, bytes |
| tests/glob/pattern/mod.rs | display | not applicable | a pattern written back from its parts; bgit keeps the line as it was read |
| tests/glob/pattern/mod.rs | wildcard_detection_distinguishes_escapes_from_wildcard_operators | translated | `suite/attr` globs in pathspecs: with and without wildcards; the flag itself is not shown |
| tests/glob/search/pattern.rs | list::a_source_without_a_parent_returns_an_error | not applicable | an error of the Rust interface; a file of rules always has a folder |
| tests/glob/search/pattern.rs | list::from_bytes_base | translated | `suite/attr` ignore files, attribute files: ruled, rules (rules of a folder see the path below it, also without regard to case) |
| tests/glob/search/pattern.rs | list::from_file_that_does_not_exist | translated | `suite/attr` ignore files: a folder for rules, no file for rules |
| tests/glob/search/pattern.rs | list::from_file_that_is_a_directory | translated | `suite/attr` ignore files: a folder for rules, no file for rules |
| tests/glob/search/pattern.rs | list::strip_base_handle_recompute_basename_pos | translated | `suite/attr` ignore files, attribute files: ruled, rules (rules of a folder see the path below it, also without regard to case) |
| tests/glob/wildmatch.rs | brackets | translated | `suite/attr` globs (a star stops at a slash), globs in pathspecs (it does not): each pattern on each text, with and without regard to case |
| tests/glob/wildmatch.rs | corpus | translated | `suite/attr` globs (a star stops at a slash), globs in pathspecs (it does not): each pattern on each text, with and without regard to case |
| tests/glob/wildmatch.rs | empty_pattern | not applicable | no file of rules can have an empty pattern; an empty pathspec is an error in both (`suite/attr` magic) |
| tests/glob/wildmatch.rs | recursive_globs_and_literal_suffixes | translated | `suite/attr` globs (a star stops at a slash), globs in pathspecs (it does not): each pattern on each text, with and without regard to case |
