# Tests of gix-revision

The tests of the crate `gix-revision` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/revision/describe/format.rs | exact_match_with_dirty_and_long | translated | `suite/rev` described: `--long`, `--dirty`, `--always` and their mixtures |
| tests/revision/describe/format.rs | show_abbrev_hash_if_no_name_is_known | translated | `suite/rev` described: `--long`, `--dirty`, `--always` and their mixtures |
| tests/revision/describe/mod.rs | fallback_if_configured_in_options_and_max_candidates_zero | translated | `suite/rev` described: no tag at all, one after the other, `--candidates`, `--first-parent`, with and without a graph |
| tests/revision/describe/mod.rs | fallback_if_configured_in_options_but_no_candidate_or_names | translated | `suite/rev` described: no tag at all, one after the other, `--candidates`, `--first-parent`, with and without a graph |
| tests/revision/describe/mod.rs | not_enough_candidates | translated | `suite/rev` described: no tag at all, one after the other, `--candidates`, `--first-parent`, with and without a graph |
| tests/revision/describe/mod.rs | option_none_if_no_tag_found | translated | `suite/rev` described: no tag at all, one after the other, `--candidates`, `--first-parent`, with and without a graph |
| tests/revision/describe/mod.rs | shallow_yields_no_result_if_provided_refs_are_in_truncated_part_of_history | translated | `suite/rev` described: clones of depth 1, 2 and 3 |
| tests/revision/describe/mod.rs | shallow_yields_result_if_refs_are_available | translated | `suite/rev` described: clones of depth 1, 2 and 3 |
| tests/revision/describe/mod.rs | typical_usecases | translated | `suite/rev` described: no tag at all, one after the other, `--candidates`, `--first-parent`, with and without a graph |
| tests/revision/merge_base/ahead_behind_counts.rs | counts_both_sides_after_one_side_is_exhausted | translated | `suite/rev` bases: `rev-list --left-right --count`, `%(ahead-behind)` |
| tests/revision/merge_base/ahead_behind_counts.rs | counts_match_git | translated | `suite/rev` bases: `rev-list --left-right --count`, `%(ahead-behind)` |
| tests/revision/merge_base/ahead_behind_counts.rs | invalid_inputs_are_errors_even_when_equal | translated | `suite/rev` bases: what is no commit |
| tests/revision/merge_base/ahead_behind_counts.rs | missing_parents_end_history_but_lookup_failures_are_errors | translated | `suite/rev` ancestors: git ends with an error, where gitoxide counts what is there; the time-out of a lookup is about the crate |
| tests/revision/merge_base/ahead_behind_counts.rs | tips_outside_the_commit_graph_restore_pruning_at_parents_in_it | translated | `suite/rev` bases: commit NEW above the graph; how many commits are read is not shown |
| tests/revision/merge_base/ahead_behind_counts.rs | unreliable_generations_do_not_double_count | translated | `suite/rev` bases: graph uncomputed |
| tests/revision/merge_base/contains.rs | errors_leave_the_query_reusable | translated | `suite/rev` ancestors: `for-each-ref --contains`; that a query can be used again, and a circle of commits, which ids forbid, are about the crate |
| tests/revision/merge_base/contains.rs | generations_prune_history_below_the_target | translated | `suite/rev` bases: `--contains`, `--merged` and their opposites for all tags |
| tests/revision/merge_base/contains.rs | many_tips_match_git_across_queries_on_one_graph | translated | `suite/rev` bases: `--contains`, `--merged` and their opposites for all tags |
| tests/revision/merge_base/corrected_dates.rs | all_kinds_of_commit_graphs_match_git | translated | `suite/rev` bases: corrected, with each kind of graph; how many commits are read is not shown |
| tests/revision/merge_base/corrected_dates.rs | an_uncomputed_layer_disables_topological_cutoffs_even_for_computed_tips | translated | `suite/rev` bases: graph uncomputed |
| tests/revision/merge_base/corrected_dates.rs | missing_corrected_dates_are_ignored | translated | `suite/rev` bases: graph mixed, where only some commits have such dates |
| tests/revision/merge_base/corrected_dates.rs | reaching_the_ancestor_ends_the_walk | translated | `suite/rev` bases: corrected, with each kind of graph; how many commits are read is not shown |
| tests/revision/merge_base/corrected_dates.rs | recent_commits_do_not_walk_old_history | translated | `suite/rev` bases: corrected, with each kind of graph; how many commits are read is not shown |
| tests/revision/merge_base/is_ancestor.rs | commits_outside_the_commit_graph_are_not_ancestors_of_commits_inside | translated | `suite/rev` bases: graph partial, commit NEW |
| tests/revision/merge_base/is_ancestor.rs | missing_parents_are_errors_unless_the_graph_represents_a_shallow_boundary | translated | `suite/rev` ancestors |
| tests/revision/merge_base/is_ancestor.rs | reliable_generations_limit_traversal | translated | `suite/rev` bases: `merge-base --is-ancestor`; how many commits are read is not shown |
| tests/revision/merge_base/is_ancestor.rs | unreliable_generations_are_ignored | translated | `suite/rev` bases: graphs none and uncomputed |
| tests/revision/merge_base/is_ancestor.rs | validate | translated | `suite/rev` bases: `merge-base --is-ancestor`; how many commits are read is not shown |
| tests/revision/merge_base/mod.rs | exhausted_side_skips_unrelated_history | translated | `suite/rev` bases: `merge-base --all` in histories with misleading dates; how many commits are read is not shown |
| tests/revision/merge_base/mod.rs | independent_uncached_bases_skip_shared_history | translated | `suite/rev` bases: skewed, equal, crossed |
| tests/revision/merge_base/mod.rs | lookup_failures_retain_their_causes | not applicable | about the kinds of errors of the crate |
| tests/revision/merge_base/mod.rs | redundant_candidates_are_removed_through_any_parent | translated | `suite/rev` bases: skewed, equal, crossed |
| tests/revision/merge_base/mod.rs | unreliable_generations_do_not_allow_side_exhaustion | translated | `suite/rev` bases: G and H without a graph, and graph uncomputed |
| tests/revision/merge_base/mod.rs | validate | translated | `suite/rev` bases: `merge-base --all` in histories with misleading dates; how many commits are read is not shown |
| tests/revision/merge_base/octopus.rs | three_forked_commits | translated | `suite/rev` bases: three in a line, beside, forks |
| tests/revision/merge_base/octopus.rs | three_parallel_commits | translated | `suite/rev` bases: three in a line, beside, forks |
| tests/revision/merge_base/octopus.rs | three_sequential_commits | translated | `suite/rev` bases: three in a line, beside, forks |
| tests/revision/spec/display.rs | exclude | not applicable | about how a type of the crate prints itself; what `rev-parse` prints is in `suite/rev` spelled |
| tests/revision/spec/display.rs | exclude_parents | not applicable | about how a type of the crate prints itself; what `rev-parse` prints is in `suite/rev` spelled |
| tests/revision/spec/display.rs | include | not applicable | about how a type of the crate prints itself; what `rev-parse` prints is in `suite/rev` spelled |
| tests/revision/spec/display.rs | include_parents | not applicable | about how a type of the crate prints itself; what `rev-parse` prints is in `suite/rev` spelled |
| tests/revision/spec/display.rs | merge | not applicable | about how a type of the crate prints itself; what `rev-parse` prints is in `suite/rev` spelled |
| tests/revision/spec/display.rs | range | not applicable | about how a type of the crate prints itself; what `rev-parse` prints is in `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | braces_must_be_closed | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | fuzzed | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | nth_checked_out_branch | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | nth_checked_out_branch_for_refname_is_invalid | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | numbers_within_braces_can_be_positive_zero | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | numbers_within_braces_cannot_be_negative_zero | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | reflog_by_date_for_current_branch | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | reflog_by_date_for_given_ref_name | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | reflog_by_date_for_hex_named_ref | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | reflog_by_date_with_date_parse_failure | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | reflog_by_entry_for_current_branch | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | reflog_by_entry_for_given_ref_name | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | reflog_by_entry_for_hex_named_ref | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | reflog_by_unix_timestamp_for_current_branch | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/at_symbol.rs | sibling_branch_current_branch | translated | `suite/rev` spelled: `@{u}` in all its forms; `@{push}` is refused |
| tests/revision/spec/parse/anchor/at_symbol.rs | sibling_branch_for_branch_name | translated | `suite/rev` spelled: `@{u}` in all its forms; `@{push}` is refused |
| tests/revision/spec/parse/anchor/at_symbol.rs | sibling_branch_for_hex_named_ref | translated | `suite/rev` spelled: `@{u}` in all its forms; `@{push}` is refused |
| tests/revision/spec/parse/anchor/at_symbol.rs | sibling_branch_then_reflog | translated | `suite/rev` spelled: `@{u}` in all its forms; `@{push}` is refused |
| tests/revision/spec/parse/anchor/colon_symbol.rs | empty_top_level_regex_are_invalid | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | index_lookups_ignores_ranges_as_opposed_to_git | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | invalid_index_stage_is_part_of_path | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | needs_suffix | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | regex_do_not_get_any_backslash_processing | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | regex_parsing_ignores_ranges_as_opposed_to_git | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | regex_with_empty_exclamation_mark_prefix_is_invalid | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | various_forms_of_regex | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | various_valid_index_lookups_by_path | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/colon_symbol.rs | various_valid_index_lookups_by_path_and_stage | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/describe.rs | any_hash_without_suffix_and_prefix_g_is_assumed_to_be_describe_output | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/describe.rs | full_format_lookalikes_fallback_to_ref | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/describe.rs | full_format_parses_hash_portion_as_prefix | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/describe.rs | full_format_with_dirty_suffix_is_recognized | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/describe.rs | partial_format_lookalikes_are_never_considered | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/describe.rs | partial_format_with_dirty_suffix_is_recognized | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/describe.rs | partial_format_with_dirty_suffix_lookalikes_are_treated_as_refs | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/hash.rs | hex_literals_that_are_too_long_are_resolved_as_refs | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/hash.rs | short_hex_literals_are_considered_prefixes | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/hash.rs | unresolvable_hex_literals_are_resolved_as_refs | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/refnames.rs | at_by_itself_is_shortcut_for_head | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/refnames.rs | at_in_ranges_is_allowed | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/refnames.rs | at_is_allowed | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/refnames.rs | full_head_ref_name | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/refnames.rs | refname_head | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/refnames.rs | refname_tag | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/refnames.rs | refname_with_head_prefix | translated | `suite/rev` spelled |
| tests/revision/spec/parse/anchor/refnames.rs | strange_revspecs_do_not_panic | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | cannot_declare_ranges_multiple_times | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | delegate_can_refuse_spec_kinds | not applicable | about an interface of the crate |
| tests/revision/spec/parse/kind.rs | exclude_parents::freestanding | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | exclude_parents::trailing_caret_exclamation_mark | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | exclude_parents::trailing_caret_exclamation_mark_must_end_the_input | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | exclusive::freestanding | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | exclusive::leading_caret | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | include_parents::trailing_caret_at_symbol | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | include_parents::trailing_caret_exclamation_mark_must_end_the_input | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | mergebase::freestanding_dot_dot_dot | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | mergebase::leading_dot_dot_dot | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | mergebase::middle_dot_dot_dot | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | mergebase::trailing_dot_dot_dot | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::freestanding_dot_dot | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::leading_dot_dot | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::middle_dot_dot | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::minus_with_n | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::minus_with_n_has_to_end_there | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::minus_with_n_has_to_end_there_and_handle_range_suffix | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::minus_with_n_omitted | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::minus_with_n_omitted_has_to_end_there | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::minus_with_n_omitted_has_to_end_there_and_handle_range_suffix | translated | `suite/rev` spelled |
| tests/revision/spec/parse/kind.rs | range::trailing_dot_dot | translated | `suite/rev` spelled |
| tests/revision/spec/parse/mod.rs | all_characters_are_taken_verbatim_which_includes_whitespace | translated | `suite/rev` spelled |
| tests/revision/spec/parse/mod.rs | empty_specs_are_valid | translated | `suite/rev` spelled |
| tests/revision/spec/parse/mod.rs | fuzz::failures | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | bad_escapes_can_cause_brace_mismatch | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | empty_braces_deref_a_tag | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | empty_regex_is_passed_to_the_delegate | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | explicit_parent_number | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | explicitly_positive_numbers_are_invalid | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | followed_by_zero_is_peeling_to_commit | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | incomplete_escaped_braces_in_regex_are_invalid | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | invalid_caret_without_previous_refname | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | invalid_object_type | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | multiple_calls_stack | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | peel_to_object_type | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | regex_backslash_rules | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | regex_with_empty_exclamation_mark_prefix_is_invalid | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | regex_with_revision_starting_point_and_negation | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/caret_symbol.rs | single_is_first_parent | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/colon_symbol.rs | empty_paths_refer_to_the_root_tree | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/colon_symbol.rs | paths_consume_all_remaining_input_as_they_refer_to_blobs | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/colon_symbol.rs | paths_have_to_be_last_but_stack_with_other_navigation | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/tilde_symbol.rs | followed_by_zero_is_forwarded_to_the_delegate | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/tilde_symbol.rs | multiple_calls_stack | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/tilde_symbol.rs | single_is_first_ancestor | translated | `suite/rev` spelled |
| tests/revision/spec/parse/navigate/tilde_symbol.rs | without_anchor_is_invalid | translated | `suite/rev` spelled |

Where git and gitoxide differ, or git is no model:

- `NAME@{1}^{tag}` and the like, where the suffix leads nowhere: git reads all between the outer braces as a date and gives some commit. bgit refuses it, and the case asks for that.
- `@{push}` and `@{p}` are not supported by bgit; the case asks for `unsupported:` or git's answer.
- A parent that is not there: git answers `rev-list tip..base` and `for-each-ref --merged` without it, which may be wrong. bgit has to answer the same or name the commit that it lacks.
- git takes an id with zeros behind it, up to 64 digits, for the id; bgit does the same.
