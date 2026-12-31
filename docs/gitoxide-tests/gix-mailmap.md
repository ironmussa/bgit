# Tests of gix-mailmap

The tests of the crate `gix-mailmap` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/snapshot/util.rs | tests::basic_ascii_case_folding | translated | `suite/history` mailmaps: bytes above ASCII, and typical for letters of other sizes |
| src/snapshot/util.rs | tests::no_advanced_unicode_folding | translated | `suite/history` mailmaps: bytes above ASCII, and typical for letters of other sizes |
| src/snapshot/util.rs | tests::non_utf8_keys_use_the_same_case_folding | translated | `suite/history` mailmaps: bytes above ASCII, and typical for letters of other sizes |
| tests/mailmap/parse.rs | a_typical_mailmap | translated | `suite/history` mailmaps: typical |
| tests/mailmap/parse.rs | empty_lines_and_comments_are_ignored | translated | `suite/history` mailmaps: line N |
| tests/mailmap/parse.rs | error_if_email_is_empty | translated | `suite/history` mailmaps: line N; git passes over such lines and says nothing |
| tests/mailmap/parse.rs | error_if_there_is_just_a_name | translated | `suite/history` mailmaps: line N; git passes over such lines and says nothing |
| tests/mailmap/parse.rs | error_if_there_is_just_an_email | translated | `suite/history` mailmaps: line N; git passes over such lines and says nothing |
| tests/mailmap/parse.rs | line_numbers_are_counted_correctly_in_errors | translated | `suite/history` mailmaps: wrong lines; git passes over them and says nothing |
| tests/mailmap/parse.rs | malformed_second_emails_are_ignored | translated | `suite/history` mailmaps: line N |
| tests/mailmap/parse.rs | names_lose_only_the_whitespace_git_trims_at_their_edges | translated | `suite/history` mailmaps: line N |
| tests/mailmap/parse.rs | the_second_email_may_be_empty | translated | `suite/history` mailmaps: line N |
| tests/mailmap/parse.rs | trailing_content_after_a_complete_mapping_is_ignored | translated | `suite/history` mailmaps: line N |
| tests/mailmap/parse.rs | valid_entries | translated | `suite/history` mailmaps: line N |
| tests/mailmap/parse.rs | windows_and_unix_line_endings_are_supported | translated | `suite/history` mailmaps: line N |
| tests/mailmap/snapshot.rs | case_folding_with_non_utf8_keys_matches_git | translated | `suite/history` mailmaps: bytes above ASCII |
| tests/mailmap/snapshot.rs | empty_emails_can_be_mapped | translated | `suite/history` mailmaps: line N |
| tests/mailmap/snapshot.rs | invalid_entries_are_ignored | translated | `suite/history` mailmaps: line N |
| tests/mailmap/snapshot.rs | large_reverse_ordered_mailmaps | translated | `suite/history` mailmaps: 100000 names, 100000 addresses |
| tests/mailmap/snapshot.rs | non_name_and_name_mappings_will_not_clash | translated | `suite/history` mailmaps: line N |
| tests/mailmap/snapshot.rs | overwrite_entries | translated | `suite/history` mailmaps: later lines |
| tests/mailmap/snapshot.rs | partial_updates_match_git | translated | `suite/history` mailmaps: changes in part |
| tests/mailmap/snapshot.rs | try_resolve | translated | `suite/history` mailmaps: typical |
| tests/mailmap/snapshot.rs | whitespace_git_keeps_in_names_matches_git | translated | `suite/history` mailmaps: blanks that stay |
