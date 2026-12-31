# Tests of gix-note

The tests of the crate `gix-note` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/note.rs | edit_lifecycle_handles_empty_trees_replacements_and_no_op_removals | translated | `suite/notes` trees by hand: a note that is a tree, empty; steps |
| tests/note.rs | edits_support_sha256_notes_trees | translated | `suite/notes --sha256` |
| tests/note.rs | ignores_entries_that_are_not_notes | translated | `suite/notes` trees by hand: a folder in its place |
| tests/note.rs | mutation_fanout_matches_git_at_bucket_count_boundaries | translated | `suite/notes` trees by hand: one more, one less |
| tests/note.rs | mutations_create_and_collapse_mixed_deep_fanout | translated | `suite/notes` trees by hand: deep |
| tests/note.rs | mutations_preserve_non_notes_at_root_and_below_hex_trees | translated | `suite/notes` trees by hand: beside all kinds |
| tests/note.rs | mutations_rebalance_when_each_nibble_bucket_has_multiple_notes_and_preserve_non_notes | translated | `suite/notes` trees by hand: one more, folders, one less; with other files |
| tests/note.rs | mutations_reject_duplicate_mappings_across_layouts | translated | `suite/notes` trees by hand: two alike, two that differ; git joins the two texts |
| tests/note.rs | mutations_reject_mixed_hash_kinds | translated | `suite/notes` trees by hand: another hash |
| tests/note.rs | reads_notes_with_one_fanout_level | translated | `suite/notes` trees by hand: 0 to 3 folders |
| tests/note.rs | reads_notes_with_three_fanout_levels | translated | `suite/notes` trees by hand: 0 to 3 folders |
| tests/note.rs | reads_notes_with_two_fanout_levels | translated | `suite/notes` trees by hand: 0 to 3 folders |
| tests/note.rs | reads_notes_without_fanout | translated | `suite/notes` trees by hand: 0 to 3 folders |
| tests/note.rs | replacing_a_note_does_not_read_untouched_fanout_subtrees | translated | `suite/notes` trees by hand: 1 folders; what stays is seen by the ids, not by counting reads |
| tests/note.rs | staged_edits_reuse_state_without_writing_trees | not applicable | about a state of the crate that stays in memory from one change to the next; each command of bgit starts anew |
| tests/note.rs | state_recovers_after_failed_operations | not applicable | about a state of the crate that stays in memory from one change to the next; each command of bgit starts anew |
| tests/note.rs | state_reuses_materialized_trees_across_operations | not applicable | about a state of the crate that stays in memory from one change to the next; each command of bgit starts anew |
