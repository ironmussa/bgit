# Tests of gix-revwalk

The tests of the crate `gix-revwalk` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/lib.rs | tests::full_reset_releases_dirty_id_storage | not applicable | about what a graph of the crate keeps between two walks; each command of bgit starts anew |
| tests/revwalk.rs | graph::commit::size_of_commit | not applicable | about the size of a type of the crate |
| tests/revwalk.rs | graph::reset_commit_data::all_commits_are_reset_if_too_many_may_have_changed | not applicable | about what a graph of the crate keeps between two walks; each command of bgit starts anew |
| tests/revwalk.rs | graph::reset_commit_data::an_interrupted_reset_does_not_forget_the_remaining_changes | not applicable | about what a graph of the crate keeps between two walks; each command of bgit starts anew |
| tests/revwalk.rs | graph::reset_commit_data::changes_are_reset_even_if_the_changing_method_fails | not applicable | about what a graph of the crate keeps between two walks; each command of bgit starts anew |
| tests/revwalk.rs | graph::reset_commit_data::changes_by_each_mutating_method_are_reset_selectively | not applicable | about what a graph of the crate keeps between two walks; each command of bgit starts anew |
