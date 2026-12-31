# Tests of gix-traverse

The tests of the crate `gix-traverse` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/commit/simple.rs | tests::hidden_paint_stops_at_the_fork_point_above_unrelated_history | translated | `suite/rev` hidden: unrelated; how far the marks go is not shown |
| tests/traverse/commit/simple/adjusted_dates.rs | date_order_with_cutoff_is_applied_to_starting_position | translated | `suite/rev` hidden: years, `--max-age` |
| tests/traverse/commit/simple/adjusted_dates.rs | head_breadth_first | translated | `suite/rev` hidden: years. git has no order by breadth nor with the oldest first; its own orders are compared |
| tests/traverse/commit/simple/adjusted_dates.rs | head_date_order | translated | `suite/rev` hidden: years. git has no order by breadth nor with the oldest first; its own orders are compared |
| tests/traverse/commit/simple/adjusted_dates.rs | head_date_order_first_parent_only | translated | `suite/rev` hidden: years. git has no order by breadth nor with the oldest first; its own orders are compared |
| tests/traverse/commit/simple/adjusted_dates.rs | head_date_order_with_cutoff | translated | `suite/rev` hidden: years, `--max-age` |
| tests/traverse/commit/simple/adjusted_dates.rs | head_date_order_with_cutoff_disabled | translated | `suite/rev` hidden: years, `--max-age` |
| tests/traverse/commit/simple/corrected_dates.rs | corrupt_corrected_dates_are_errors | translated | `suite/graph` dates: far, damaged corrected dates |
| tests/traverse/commit/simple/corrected_dates.rs | direct_walks_report_graph_metadata_without_changing_order | translated | `suite/rev` ordered: long line, with each kind of graph |
| tests/traverse/commit/simple/different_date.rs | head_breadth_first | translated | `suite/rev` hidden: simple, in the orders that git has |
| tests/traverse/commit/simple/different_date.rs | head_date_order | translated | `suite/rev` hidden: simple, in the orders that git has |
| tests/traverse/commit/simple/different_date_intermixed.rs | head_breadth_first | translated | `suite/rev` hidden: intermixed, in the orders that git has |
| tests/traverse/commit/simple/different_date_intermixed.rs | head_date_order | translated | `suite/rev` hidden: intermixed, in the orders that git has |
| tests/traverse/commit/simple/hide.rs | all_hidden | translated | `suite/rev` hidden: disjoint |
| tests/traverse/commit/simple/hide.rs | already_hidden_tips_do_not_walk_their_ancestry | translated | `suite/rev` hidden: skewed |
| tests/traverse/commit/simple/hide.rs | commit_graph_reduces_odb_lookups_when_hidden_tips_cover_visible_tips | translated | `suite/rev` hidden: simple, with and without a graph |
| tests/traverse/commit/simple/hide.rs | corrected_dates_avoid_expanding_older_hidden_history | translated | `suite/rev` ordered: long line, `past ^future ^m19` |
| tests/traverse/commit/simple/hide.rs | criss_cross_merges_match_git | translated | `suite/rev` hidden: criss-cross |
| tests/traverse/commit/simple/hide.rs | disjoint_hidden_and_interesting | translated | `suite/rev` hidden: disjoint |
| tests/traverse/commit/simple/hide.rs | hidden_commits_missing_from_the_object_database_match_git | translated | `suite/rev` unread: only the graph has it |
| tests/traverse/commit/simple/hide.rs | hidden_tip_with_longer_path_to_shared_ancestor | translated | `suite/rev` hidden: long-paths |
| tests/traverse/commit/simple/hide.rs | hide_and_commit_graph_call_order_do_not_matter | not applicable | about the order of calls of the crate |
| tests/traverse/commit/simple/hide.rs | interesting_tip_with_longer_path_to_shared_ancestor | translated | `suite/rev` hidden: long-paths |
| tests/traverse/commit/simple/hide.rs | merged_visible_range_stops_near_hidden_boundaries | translated | `suite/rev` hidden: diamonds; how many commits are read is not shown |
| tests/traverse/commit/simple/hide.rs | short_visible_range_does_not_walk_shared_history_without_commit_graph | translated | `suite/rev` unread: short range, where the commits far behind the border are gone |
| tests/traverse/commit/simple/hide.rs | skewed_commits_outside_the_commit_graph_match_git | translated | `suite/rev` hidden: partial graph |
| tests/traverse/commit/simple/hide.rs | skewed_dates_do_not_expose_hidden_ancestors | translated | `suite/rev` hidden: skewed |
| tests/traverse/commit/simple/hide.rs | skewed_hidden_boundaries_match_git | translated | `suite/rev` hidden: skewed-merge, lookahead, crossed-borders |
| tests/traverse/commit/simple/hide.rs | some_hidden_and_all_hidden | translated | `suite/rev` hidden: simple, with and without a graph |
| tests/traverse/commit/simple/hide.rs | uncomputed_generations_in_the_commit_graph_match_git | translated | `suite/rev` unlevelled: one without a level |
| tests/traverse/commit/simple/hide.rs | unrelated_history_on_either_side_matches_git | translated | `suite/rev` hidden: unrelated, unrelated-same-date |
| tests/traverse/commit/simple/hide.rs | unseen_uncomputed_generation_in_a_split_graph_matches_git | translated | `suite/rev` unlevelled: short chain |
| tests/traverse/commit/simple/hide.rs | without_commit_graph_still_hides_single_visible_tip_correctly | translated | `suite/rev` hidden: simple, with and without a graph |
| tests/traverse/commit/simple/same_date.rs | c4_breadth_first | translated | `suite/rev` hidden: same-date, in the orders that git has |
| tests/traverse/commit/simple/same_date.rs | filtered_commit_does_not_block_ancestors_reachable_from_another_commit | not applicable | about a function that the caller of the crate gives to a walk |
| tests/traverse/commit/simple/same_date.rs | head_breadth_first | translated | `suite/rev` hidden: same-date, in the orders that git has |
| tests/traverse/commit/simple/same_date.rs | head_c4_breadth_first | translated | `suite/rev` hidden: same-date, in the orders that git has |
| tests/traverse/commit/simple/same_date.rs | head_date_order | translated | `suite/rev` hidden: same-date, in the orders that git has |
| tests/traverse/commit/simple/same_date.rs | head_first_parent_only_breadth_first | translated | `suite/rev` hidden: same-date, in the orders that git has |
| tests/traverse/commit/simple/same_date.rs | predicate_only_called_once_even_if_fork_point | not applicable | about a function that the caller of the crate gives to a walk |
| tests/traverse/commit/topo.rs | basic::duplicate_tips_are_ignored | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | basic::empty_range | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | basic::end_along_first_parent | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | basic::one_end | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | basic::predicate_prunes_ancestry | not applicable | about a function that the caller of the crate gives to a walk |
| tests/traverse/commit/topo.rs | basic::simple | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | basic::two_tips_two_ends | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | corrected_commit_dates::all_kinds_of_commit_graphs_match_git | translated | `suite/rev` ordered: long line, with each kind of graph |
| tests/traverse/commit/topo.rs | corrected_commit_dates::corrupt_dates_are_errors | translated | `suite/graph` dates: far, damaged corrected dates |
| tests/traverse/commit/topo.rs | corrected_commit_dates::dropping_the_graph_mid_walk_preserves_topological_order | translated | `suite/rev` ordered: bad edge |
| tests/traverse/commit/topo.rs | corrected_commit_dates::recent_commits_do_not_walk_old_history | translated | `suite/rev` ordered: long line, with each kind of graph |
| tests/traverse/commit/topo.rs | corrupt_commit_graph_parents_are_read_from_the_odb | translated | `suite/rev` ordered: bad edge |
| tests/traverse/commit/topo.rs | date_order::with_ends | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | empty_and_short_ranges_do_not_walk_shared_history | translated | `suite/rev` unread: short range |
| tests/traverse/commit/topo.rs | first_parent::basic | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | first_parent::end_is_second_parent | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | first_parent::with_end | translated | `suite/rev` ordered: topo |
| tests/traverse/commit/topo.rs | first_parent_metadata_matches_the_traversed_edges | translated | `suite/rev` ordered: `--first-parent --parents`; git names all parents there |
| tests/traverse/commit/topo.rs | hidden_ancestry_ignores_the_visible_predicate | not applicable | about a function that the caller of the crate gives to a walk |
| tests/traverse/commit/topo.rs | hidden_ends_exclude_tips_and_all_their_ancestors | translated | `suite/rev` hidden: hidden-ends |
| tests/traverse/commit/topo.rs | hidden_lookahead_paints_loaded_ancestors | translated | `suite/rev` hidden: lookahead |
| tests/traverse/commit/topo.rs | late_hidden_marks_revisit_previously_explored_commits | translated | `suite/rev` hidden: late-marks |
| tests/traverse/commit/topo.rs | merged_visible_ranges_stop_near_hidden_boundaries | translated | `suite/rev` hidden: diamonds; how many commits are read is not shown |
| tests/traverse/commit/topo.rs | octopus_merges_and_partial_commit_graphs_match_git | translated | `suite/rev` ordered: octopuses |
| tests/traverse/commit/topo.rs | predicates_prune_paths_and_run_once_per_visible_commit | not applicable | about a function that the caller of the crate gives to a walk |
| tests/traverse/commit/topo.rs | rejected_tips_and_parents_are_not_looked_up | not applicable | about a function that the caller of the crate gives to a walk |
| tests/traverse/commit/topo.rs | unseen_uncomputed_generation_hides_deep_ancestors_like_git | translated | `suite/rev` unlevelled: short and long chain |
| tests/traverse/commit/topo.rs | unseen_uncomputed_generation_orders_multiple_tips_like_git | translated | `suite/rev` unlevelled: short and long chain |
| tests/traverse/tree.rs | breadthfirst::delegate_cancellation_is_classified | not applicable | about an interface of the crate |
| tests/traverse/tree.rs | breadthfirst::filename_only | translated | `suite/rev` tree walks: `ls-tree -r -t`; git has no walk by breadth |
| tests/traverse/tree.rs | breadthfirst::full_path | translated | `suite/rev` tree walks: `ls-tree -r -t`; git has no walk by breadth |
| tests/traverse/tree.rs | breadthfirst::no_location | translated | `suite/rev` tree walks: `ls-tree -r -t`; git has no walk by breadth |
| tests/traverse/tree.rs | depthfirst::full_path_and_filename | translated | `suite/rev` tree walks: `ls-tree -r -t`; git has no walk by breadth |
| tests/traverse/tree.rs | depthfirst::more_difficult_fixture | translated | `suite/rev` tree walks: `ls-tree -r -t`; git has no walk by breadth |

Where git and gitoxide differ, or git is no model:

- Orders by breadth, and with the oldest commit first, are not in git. The same histories are walked in the eight orders that it has.
- An edge of a merge in the commit-graph that leads nowhere, and levels that were not computed in a file in the middle of a chain: git may lose commits or fail. There the cases compare with what git says without the graph.
- Commits that only the graph has: where git fails, bgit has to fail too, and what it showed before is the beginning of what git showed.
