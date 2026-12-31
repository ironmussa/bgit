# Tests of gix-refspec

The tests of the crate `gix-refspec` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/refspec/impls.rs | cmp | not applicable | equality, order and hash of a Rust type; bgit compares no refspecs |
| tests/refspec/impls.rs | eq | not applicable | equality, order and hash of a Rust type; bgit compares no refspecs |
| tests/refspec/impls.rs | hash | not applicable | equality, order and hash of a Rust type; bgit compares no refspecs |
| tests/refspec/match_group.rs | multiple::fetch_and_update_and_negations | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | multiple::fetch_and_update_head_to_head_never_updates_actual_head_ref | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | multiple::fetch_and_update_head_with_empty_rhs | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | multiple::fetch_and_update_multiple_destinations | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | multiple::fetch_and_update_with_conflicts | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | multiple::fetch_and_update_with_empty_lhs | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | multiple::fetch_and_update_with_fixes | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | multiple::fetch_only | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | multiple::glob_prefix_and_suffix_cannot_overlap_in_either_direction | translated | `suite/urls` fetching (`refs/heads/ma*ain`, `refs/heads/f1*f1`), and tracking for the other direction |
| tests/refspec/match_group.rs | multiple::negative_sources_are_matched_literally_in_both_directions | translated | `suite/urls` fetching (`^main`, `^f1`, `^refs/heads/F1`) and pruning |
| tests/refspec/match_group.rs | multiple::reverse_fetch_mapping_honors_negative_source_patterns | translated | `suite/urls` tracking and pruning |
| tests/refspec/match_group.rs | multiple::reverse_fetch_mapping_preserves_sources_for_negation_and_deduplication | translated | `suite/urls` tracking and pruning |
| tests/refspec/match_group.rs | optional_target_preserves_item_size | not applicable | the size of a Rust type |
| tests/refspec/match_group.rs | single::fetch_and_update | translated | `suite/urls` fetching |
| tests/refspec/match_group.rs | single::fetch_only | translated | `suite/urls` fetching |
| tests/refspec/parse/fetch.rs | ampersand_is_resolved_to_head | translated | `suite/urls` refspecs, and fetching (`:`, `@:f1`, `:x`) |
| tests/refspec/parse/fetch.rs | ampersand_on_left_hand_side_is_head | translated | `suite/urls` refspecs, and fetching (`:`, `@:f1`, `:x`) |
| tests/refspec/parse/fetch.rs | colon_alone_is_for_fetching_head_into_fetchhead | translated | `suite/urls` refspecs, and fetching (`:`, `@:f1`, `:x`) |
| tests/refspec/parse/fetch.rs | empty_lhs_colon_rhs_fetches_head_to_destination | translated | `suite/urls` refspecs, and fetching (`:`, `@:f1`, `:x`) |
| tests/refspec/parse/fetch.rs | empty_refspec_is_enough_for_fetching_head_into_fetchhead | translated | `suite/urls` refspecs, and fetching (`:`, `@:f1`, `:x`) |
| tests/refspec/parse/fetch.rs | exclude | translated | `suite/urls` refspecs, and fetching (`^refs/heads/f1`) |
| tests/refspec/parse/fetch.rs | glob_patterns_need_a_destination | translated | `suite/urls` refspecs |
| tests/refspec/parse/fetch.rs | lhs_colon_empty_fetches_only | translated | `suite/urls` refspecs, and fetching |
| tests/refspec/parse/fetch.rs | lhs_colon_rhs_updates_single_ref | translated | `suite/urls` refspecs, and fetching |
| tests/refspec/parse/fetch.rs | negative_must_not_be_empty | translated | `suite/urls` refspecs |
| tests/refspec/parse/fetch.rs | negative_must_not_be_object_hash | translated | `suite/urls` refspecs, and fetching (the ids) |
| tests/refspec/parse/fetch.rs | negative_with_destination | translated | `suite/urls` refspecs |
| tests/refspec/parse/fetch.rs | object_hash_as_source | translated | `suite/urls` refspecs, and fetching (the ids) |
| tests/refspec/parse/fetch.rs | object_hash_destination_are_valid_as_they_might_be_a_strange_partial_branch_name | translated | `suite/urls` refspecs, and fetching (the ids) |
| tests/refspec/parse/fetch.rs | patterns_with_multiple_asterisks_are_rejected | translated | `suite/urls` refspecs |
| tests/refspec/parse/fetch.rs | revspecs_are_disallowed | translated | `suite/urls` refspecs |
| tests/refspec/parse/invalid.rs | both_sides_need_pattern_if_one_uses_it | translated | `suite/urls` refspecs |
| tests/refspec/parse/invalid.rs | destination_cannot_be_a_lone_at_sign | translated | `suite/urls` refspecs |
| tests/refspec/parse/invalid.rs | empty | translated | `suite/urls` refspecs |
| tests/refspec/parse/invalid.rs | empty_component | translated | `suite/urls` refspecs |
| tests/refspec/parse/invalid.rs | fuzzed | translated | `suite/urls` refspecs, those put together at random |
| tests/refspec/parse/invalid.rs | one_sided_push_patterns_still_use_refspec_pattern_syntax | translated | `suite/urls` refspecs |
| tests/refspec/parse/invalid.rs | patterns_may_contain_only_one_asterisk | translated | `suite/urls` refspecs |
| tests/refspec/parse/invalid.rs | push_to_empty | translated | `suite/urls` refspecs |
| tests/refspec/parse/invalid.rs | whitespace | translated | `suite/urls` refspecs |
| tests/refspec/parse/mod.rs | baseline | translated | `suite/urls` refspecs |
| tests/refspec/parse/mod.rs | local_and_remote | covered | `suite/urls` fetching (`f1:x`); for a push `net/net_tests` "which places a push means" |
| tests/refspec/parse/push.rs | ampersand_is_resolved_to_head | translated | `suite/urls` refspecs |
| tests/refspec/parse/push.rs | colon_alone_is_for_pushing_matching_refs | covered | `suite/urls` refspecs; that `:` pushes what both have: `net/net_tests` "which places a push means" |
| tests/refspec/parse/push.rs | delete | covered | `suite/urls` refspecs; that `:b` deletes: `net/net_tests` "which places a push means" |
| tests/refspec/parse/push.rs | destinations_must_be_ref_names | translated | `suite/urls` refspecs |
| tests/refspec/parse/push.rs | exclude | translated | `suite/urls` refspecs |
| tests/refspec/parse/push.rs | lhs_colon_rhs_pushes_single_ref | covered | `suite/urls` refspecs; what goes where: `net/net_tests` "which places a push means" |
| tests/refspec/parse/push.rs | negative_must_not_be_empty | translated | `suite/urls` refspecs |
| tests/refspec/parse/push.rs | negative_must_not_be_object_hash | translated | `suite/urls` refspecs |
| tests/refspec/parse/push.rs | negative_with_destination | translated | `suite/urls` refspecs |
| tests/refspec/parse/push.rs | one_sided_pattern_matches_the_same_remote_refs | translated | `suite/urls` refspecs |
| tests/refspec/parse/push.rs | revspecs_with_ref_name_destination | translated | `suite/urls` refspecs |
| tests/refspec/parse/push.rs | single_refs_must_be_refnames | translated | `suite/urls` refspecs |
| tests/refspec/reverse.rs | exact_destinations_match_names_not_abbreviations_or_object_ids | translated | `suite/urls` tracking |
| tests/refspec/reverse.rs | exact_sources_preserve_their_parsed_spelling | translated | `suite/urls` tracking |
| tests/refspec/reverse.rs | glob_sources_substitute_only_the_captured_bytes | translated | `suite/urls` tracking |
| tests/refspec/reverse.rs | hexadecimal_sources_preserve_bytes_without_matching_the_target | translated | `suite/urls` tracking |
| tests/refspec/spec.rs | expand_prefixes::full_names_expand_to_their_prefix | translated | `suite/urls` asked |
| tests/refspec/spec.rs | expand_prefixes::head_is_specifically_known | translated | `suite/urls` asked |
| tests/refspec/spec.rs | expand_prefixes::negative_specs_have_no_prefix | translated | `suite/urls` asked |
| tests/refspec/spec.rs | expand_prefixes::object_names_expand_to_nothing | translated | `suite/urls` asked |
| tests/refspec/spec.rs | expand_prefixes::partial_refs_have_many_prefixes | translated | `suite/urls` asked |
| tests/refspec/spec.rs | expand_prefixes::patterns_without_a_useful_fixed_prefix_expand_to_nothing | translated | `suite/urls` asked |
| tests/refspec/spec.rs | expand_prefixes::push_specs_use_the_destination | not applicable | a push asks the server for all its refs: the protocol for pushing has no prefixes |
| tests/refspec/spec.rs | expand_prefixes::short_absolute_refs_expand_to_themselves | translated | `suite/urls` asked |
| tests/refspec/spec.rs | prefix::full_names_have_a_prefix | translated | `suite/urls` asked |
| tests/refspec/spec.rs | prefix::head_is_specifically_known | translated | `suite/urls` asked |
| tests/refspec/spec.rs | prefix::negative_specs_have_no_prefix | translated | `suite/urls` asked |
| tests/refspec/spec.rs | prefix::object_names_have_no_prefix | translated | `suite/urls` asked |
| tests/refspec/spec.rs | prefix::partial_refs_have_no_prefix | translated | `suite/urls` asked |
| tests/refspec/spec.rs | prefix::patterns_without_a_useful_fixed_prefix_have_none | translated | `suite/urls` asked |
| tests/refspec/spec.rs | prefix::push_specs_use_the_destination | not applicable | a push asks the server for all its refs: the protocol for pushing has no prefixes |
| tests/refspec/spec.rs | prefix::short_absolute_refs_even_if_unusual_count_as_prefix | translated | `suite/urls` asked |
| tests/refspec/write.rs | fetch::and_update | not applicable | writes a parsed refspec as text again; bgit keeps the text of the configuration and never makes it from a parsed one |
| tests/refspec/write.rs | fetch::exclude | not applicable | writes a parsed refspec as text again; bgit keeps the text of the configuration and never makes it from a parsed one |
| tests/refspec/write.rs | fetch::only | not applicable | writes a parsed refspec as text again; bgit keeps the text of the configuration and never makes it from a parsed one |
| tests/refspec/write.rs | push::all_matching_branches | not applicable | writes a parsed refspec as text again; bgit keeps the text of the configuration and never makes it from a parsed one |
| tests/refspec/write.rs | push::delete | not applicable | writes a parsed refspec as text again; bgit keeps the text of the configuration and never makes it from a parsed one |
| tests/refspec/write.rs | push::matching | not applicable | writes a parsed refspec as text again; bgit keeps the text of the configuration and never makes it from a parsed one |
