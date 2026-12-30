# Tests of gix-object

The tests of the crate `gix-object` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/commit/message/body.rs | test_parse_trailer::folded_value_is_unfolded | translated | `suite/objects` trailers |
| src/commit/message/body.rs | test_parse_trailer::invalid_token_is_not_a_trailer | translated | `suite/objects` trailers |
| src/commit/message/body.rs | test_parse_trailer::simple_newline | translated | `suite/objects` trailers |
| src/commit/message/body.rs | test_parse_trailer::simple_newline_windows | translated | `suite/objects` trailers |
| src/commit/message/body.rs | test_parse_trailer::trailing_whitespace_after_value_is_trimmed | translated | `suite/objects` trailers |
| src/commit/message/body.rs | test_parse_trailer::whitespace_around_separator_is_normalized | translated | `suite/objects` trailers |
| src/data.rs | tests::size_of_object | not applicable | the size of a Rust type in memory |
| src/signature/sign.rs | tests::missing_signing_program_is_reported_only_in_metadata | covered | `suite/sign` programs: `nope`, `/no/such` |
| src/signature/sign.rs | tests::programs_with_spaces_are_invoked_directly | covered | `suite/sign` programs: `gpg --batch` is one name, with `commit -S` and `tag -s` |
| src/signature/verify.rs | tests::commit_time_keeps_the_formatting_error | not applicable | how the error of a Rust library for dates is passed on |
| src/signature/verify.rs | tests::parses_gpg_status | covered | `suite/sign` status |
| src/signature/verify.rs | tests::parses_signature_formats_and_trust_levels | covered | `suite/sign` verify: `gpg.minTrustLevel`; the marks: `suite/objects` tags |
| src/signature/verify.rs | tests::parses_ssh_output | covered | `suite/sign` ssh: the stand-in `fssh` |
| src/signature/verify.rs | tests::programs_with_spaces_are_invoked_directly | covered | `suite/sign` programs: `gpg --batch` is one name, with `verify-commit` |
| src/signature/verify.rs | tests::rejects_good_ssh_output_from_a_failed_verifier | covered | `sign/sign_tests.blood`: "ssh-keygen is believed only after a check against a principal"; `suite/sign` ssh |
| src/signature/verify.rs | tests::rejects_unsupported_and_mismatched_formats_before_running_a_program | covered | `suite/sign` verify: the header `BEGIN ODD` |
| src/tag/write.rs | tests::validated_name::invalid::leading_dash | translated | `suite/objects` tags: names that `git tag` takes |
| src/tag/write.rs | tests::validated_name::invalid::only_dash | translated | `suite/objects` tags: names that `git tag` takes |
| src/tag/write.rs | tests::validated_name::valid::version | translated | `suite/objects` tags: names that `git tag` takes |
| tests/allocations.rs | message_lookup_skips_single_line_and_multiline_headers_without_allocating | not applicable | counts what the Rust library allocates |
| tests/object/commit/from_bytes.rs | bogus_multi_gpgsig_header_sha1 | translated | `suite/objects` commits: signed in many lines of gpgsig |
| tests/object/commit/from_bytes.rs | double_dash_special_time_offset | translated | `suite/objects` commits: two dashes |
| tests/object/commit/from_bytes.rs | invalid_email_of_committer | translated | `suite/objects` commits: mail in name |
| tests/object/commit/from_bytes.rs | invalid_timestsamp | translated | `suite/objects` commits: long zone |
| tests/object/commit/from_bytes.rs | merge | translated | `suite/objects` commits: merged tag |
| tests/object/commit/from_bytes.rs | mergetag | translated | `suite/objects` commits: merged tag, signed |
| tests/object/commit/from_bytes.rs | newline_right_after_signature_multiline_header_sha1 | translated | `suite/objects` commits: signed, blank line at its end |
| tests/object/commit/from_bytes.rs | pre_epoch | translated | `suite/objects` commits: before 1970 |
| tests/object/commit/from_bytes.rs | sha256_commits_use_their_own_signature_header | translated | `suite/objects` commits: signed for the other hash, signed for both |
| tests/object/commit/from_bytes.rs | sha256_with_all_fields_and_signature | translated | `suite/objects` commits: signed, with `--sha256` |
| tests/object/commit/from_bytes.rs | signed | translated | `suite/objects` commits: signed |
| tests/object/commit/from_bytes.rs | signed_singleline | translated | `suite/objects` commits: signed in one line |
| tests/object/commit/from_bytes.rs | signed_with_encoding | translated | `suite/objects` commits: signed with encoding |
| tests/object/commit/from_bytes.rs | unsigned | translated | `suite/objects` commits: no line end |
| tests/object/commit/from_bytes.rs | uppercase_tree_id | translated | `suite/objects` commits: upper case |
| tests/object/commit/from_bytes.rs | whitespace | translated | `suite/objects` commits: indented |
| tests/object/commit/from_bytes.rs | with_encoding | translated | `suite/objects` commits: encoding |
| tests/object/commit/from_bytes.rs | with_trailer | translated | `suite/objects` trailers |
| tests/object/commit/iter.rs | error_handling | translated | `suite/objects` commits: tree too short, no author, no committer, cut at N |
| tests/object/commit/iter.rs | mergetag | translated | `suite/objects` commits: merged tag, signed |
| tests/object/commit/iter.rs | message_preserves_extra_header_validation | translated | `suite/objects` commits: line cut off, upper case in an unknown line |
| tests/object/commit/iter.rs | method::signature::msg_footer | covered | `suite/sign` verify: headers of odd shape (`show` prints what is signed) |
| tests/object/commit/iter.rs | method::signature::signed | covered | `suite/sign` verify: headers of odd shape (`show` prints what is signed) |
| tests/object/commit/iter.rs | method::signature::signed_payload_retains_ignored_header_lines | covered | `suite/sign` verify: headers of odd shape (`show` prints what is signed) |
| tests/object/commit/iter.rs | method::signature::single_line | covered | `suite/sign` verify: headers of odd shape (`show` prints what is signed) |
| tests/object/commit/iter.rs | method::signature::whitespace | covered | `suite/sign` verify: headers of odd shape (`show` prints what is signed) |
| tests/object/commit/iter.rs | method::signature::with_encoding | covered | `suite/sign` verify: headers of odd shape (`show` prints what is signed) |
| tests/object/commit/iter.rs | method::signatures | translated | `suite/objects` commits: merged tag, signed |
| tests/object/commit/iter.rs | method::tree_id | translated | `suite/objects` commits: every case asks `rev-parse ID^{tree}` |
| tests/object/commit/iter.rs | newline_right_after_signature_multiline_header | translated | `suite/objects` commits: signed, blank line at its end |
| tests/object/commit/iter.rs | signed_singleline | translated | `suite/objects` commits: signed in one line |
| tests/object/commit/iter.rs | signed_with_encoding | translated | `suite/objects` commits: signed with encoding |
| tests/object/commit/iter.rs | unsigned | translated | `suite/objects` commits: no line end |
| tests/object/commit/iter.rs | whitespace | translated | `suite/objects` commits: indented |
| tests/object/commit/message.rs | body::body_text_then_generic_trailer_without_blank_line_is_not_a_trailer | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::body_text_then_recognized_trailer_without_blank_line_is_a_trailer_block | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::conflicts_below_trailers_are_neither_trailers_nor_body | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::conflicts_without_trailers_remain_in_the_body | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::created_manually_is_the_same_as_through_message_ref | not applicable | only how the Rust library hands the parts out; git has no command that shows it |
| tests/object/commit/message.rs | body::folded_trailer_after_body_paragraph | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::generic_trailers_mixed_with_prose_after_a_few_paragraphs_are_not_a_trailer_block | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::message_blocks_find_embedded_generic_trailers_without_a_footer | not applicable | git tells the trailers of the last paragraph only, no command splits a message into blocks |
| tests/object/commit/message.rs | body::message_blocks_follow_git_trailer_rules_for_each_paragraph | not applicable | git tells the trailers of the last paragraph only, no command splits a message into blocks |
| tests/object/commit/message.rs | body::message_blocks_preserve_raw_messages_and_group_contiguous_trailers | not applicable | git tells the trailers of the last paragraph only, no command splits a message into blocks |
| tests/object/commit/message.rs | body::message_blocks_use_the_whole_message_cutoff_for_the_footer | not applicable | git tells the trailers of the last paragraph only, no command splits a message into blocks |
| tests/object/commit/message.rs | body::mixed_footer_with_only_generic_trailers_and_prose_is_not_a_trailer_block | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::mixed_footer_with_recognized_prefix_and_prose_is_a_trailer_block | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::no_trailer | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::no_trailer_after_a_few_paragraphs | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::no_trailer_after_a_few_paragraphs_empty_last_block | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::no_trailer_after_a_few_paragraphs_empty_last_block_windows | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::no_trailer_after_a_paragraph_windows | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::recognized_prefix_footer_at_exactly_twenty_five_percent_is_a_trailer_block | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::recognized_prefix_footer_below_twenty_five_percent_is_not_a_trailer_block | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::single_trailer_after_a_few_paragraphs | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::trailer_as_sole_body_content | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::trailer_as_sole_body_content_with_folded_value | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::trailer_as_sole_body_content_with_folded_value_windows | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::trailer_as_sole_body_content_with_space_before_separator | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | body::trailer_like_first_line_followed_by_prose_is_not_a_trailer | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | folded_trailer_as_sole_body_content_via_message_ref | translated | `suite/objects` trailers |
| tests/object/commit/message.rs | leading_blank_lines_are_not_part_of_the_title_or_body | translated | `suite/objects` messages |
| tests/object/commit/message.rs | only_title_no_trailing_newline | translated | `suite/objects` messages |
| tests/object/commit/message.rs | only_title_preserves_bytes_other_than_the_final_newline | translated | `suite/objects` messages |
| tests/object/commit/message.rs | only_title_trailing_newline_is_removed | translated | `suite/objects` messages |
| tests/object/commit/message.rs | only_title_trailing_windows_newline_is_removed | translated | `suite/objects` messages |
| tests/object/commit/message.rs | subjects_bodies_and_trailers_match_git | translated | `suite/objects` messages, trailers |
| tests/object/commit/message.rs | summary::lines_separated_by_double_newlines_are_subjects | translated | `suite/objects` messages |
| tests/object/commit/message.rs | summary::no_newline_yields_the_message_itself | translated | `suite/objects` messages |
| tests/object/commit/message.rs | summary::prefixed_newlines_and_whitespace_are_trimmed | translated | `suite/objects` messages |
| tests/object/commit/message.rs | summary::trailing_newlines_and_whitespace_are_trimmed | translated | `suite/objects` messages |
| tests/object/commit/message.rs | summary::whitespace_up_to_a_newline_is_collapsed_into_a_space | translated | `suite/objects` messages |
| tests/object/commit/message.rs | summary::whitespace_without_newlines_is_ignored_except_for_leading_and_trailing_whitespace | translated | `suite/objects` messages |
| tests/object/commit/message.rs | title_and_body | translated | `suite/objects` messages |
| tests/object/commit/message.rs | title_and_body_inconsistent_newlines | translated | `suite/objects` messages |
| tests/object/commit/message.rs | title_with_more_whitespace_and_body | translated | `suite/objects` messages |
| tests/object/commit/message.rs | title_with_separator_and_empty_body | translated | `suite/objects` messages |
| tests/object/commit/message.rs | title_with_whitespace_and_body | translated | `suite/objects` messages |
| tests/object/commit/message.rs | title_with_whitespace_and_body_windows_lineending | translated | `suite/objects` messages |
| tests/object/commit/message.rs | title_with_windows_separator_and_empty_body | translated | `suite/objects` messages |
| tests/object/commit/message.rs | trailer_as_sole_body_content | translated | `suite/objects` trailers |
| tests/object/commit/mod.rs | fuzz_artifact_inputs_can_be_parsed_without_panicking | translated | `suite/objects` commits: tree 00000066 |
| tests/object/commit/mod.rs | invalid | translated | `suite/objects` commits: cut at N |
| tests/object/commit/mod.rs | invalid_tree_ids | translated | `suite/objects` commits: tree too short, tree too long, tree with a g |
| tests/object/commit/mod.rs | method::author_and_committer_trims_signature | translated | `suite/objects` commits: blanks around |
| tests/object/commit/mod.rs | method::tree | translated | `suite/objects` commits: every case asks `rev-parse ID^{tree}` |
| tests/object/commit/signature.rs | openpgp | covered | `suite/sign` commit, verify |
| tests/object/commit/signature.rs | replaces_the_active_signature | covered | `suite/sign` commit: `-S --amend` |
| tests/object/commit/signature.rs | sha256_uses_its_git_signature_header | covered | `suite/sign` commit, with `--sha256` |
| tests/object/commit/signature.rs | ssh | covered | `suite/sign` ssh |
| tests/object/commit/signature.rs | x509 | covered | `suite/sign` commit, verify |
| tests/object/encode.rs | blob::round_trip | covered | `suite/write`: `hash-object` |
| tests/object/encode.rs | commit::nul_is_rejected_in_headers_and_written_in_messages | translated | `suite/objects` commits: null byte in a line, null byte in a name; `suite/objects` messages |
| tests/object/encode.rs | commit::round_trip_empty_or_folded_encodings | translated | `suite/objects` commits: empty encoding, folded encoding |
| tests/object/encode.rs | loose_header::round_trip | translated | `suite/objects` headers: right, empty |
| tests/object/encode.rs | round_trip | translated | `suite/objects` commits, tags, trees: each is written with `hash-object` and read back with `cat-file` |
| tests/object/encode.rs | tag::newline_only_message_survives_skipped_tag_headers | translated | `suite/objects` tags: another line, then only line ends |
| tests/object/encode.rs | tree::write_to_does_not_allow_separator | not applicable | a name with a null byte cannot be given to git, whose arguments and input end there |
| tests/object/encode.rs | tree::write_to_does_not_validate | translated | `suite/objects` trees: names with line ends, id of zeros; `suite/objects` edits: the empty name is refused |
| tests/object/header_boundaries.rs | commit_encoding_after_ignored_lines_matches_git | translated | `suite/objects` commits: lines nobody knows, empty encoding behind another, folded encoding |
| tests/object/header_boundaries.rs | commits_use_gits_message_boundary | translated | `suite/objects` commits: line of CR, line cut off, ends behind the header |
| tests/object/header_boundaries.rs | tags_use_gits_message_boundary | translated | `suite/objects` tags: line of a tab, line of a blank, another line |
| tests/object/identity_date.rs | trailing_fields_preserve_the_first_date_and_timezone | translated | `suite/objects` commits, tags: more dates |
| tests/object/main.rs | compute_hash | covered | `core/core_tests.blood`: "ids of known objects", "ids with SHA-256" |
| tests/object/main.rs | compute_stream_hash | covered | `core/core_tests.blood`: "ids of known objects", "ids with SHA-256" |
| tests/object/main.rs | never_fail_always_panics_on_all_object_access | not applicable | a store of the Rust library that is made to fail |
| tests/object/main.rs | never_writes_to_nowhere_and_finds_nothing | not applicable | a store of the Rust library that is made to fail |
| tests/object/main.rs | size_in_memory | not applicable | the size of a Rust type in memory |
| tests/object/object_ref.rs | from_loose::shorter_than_advertised | translated | `suite/objects` headers: shorter than it says |
| tests/object/signature_format.rs | parse | translated | `suite/objects` formats |
| tests/object/signature_format.rs | parse_invalid | translated | `suite/objects` formats |
| tests/object/tag/mod.rs | from_bytes::empty | translated | `suite/objects` tags: empty |
| tests/object/tag/mod.rs | from_bytes::empty_missing_nl | translated | `suite/objects` tags: empty, no blank line |
| tests/object/tag/mod.rs | from_bytes::no_tagger | translated | `suite/objects` tags: no tagger |
| tests/object/tag/mod.rs | from_bytes::pgp_begin_marker_at_body_start_is_signature | translated | `suite/objects` tags: signature alone |
| tests/object/tag/mod.rs | from_bytes::pgp_begin_marker_not_at_line_start_is_message | translated | `suite/objects` tags: mark within a line |
| tests/object/tag/mod.rs | from_bytes::pgp_begin_marker_without_end_marker_starts_signature | translated | `suite/objects` tags: signature without an end |
| tests/object/tag/mod.rs | from_bytes::signed | translated | `suite/objects` tags: signed |
| tests/object/tag/mod.rs | from_bytes::tagger_without_timestamp | translated | `suite/objects` tags: no date |
| tests/object/tag/mod.rs | from_bytes::trailing_text_after_pgp_end_marker_is_signature | translated | `suite/objects` tags: text behind the signature |
| tests/object/tag/mod.rs | from_bytes::whitespace | translated | `suite/objects` tags: blanks |
| tests/object/tag/mod.rs | from_bytes::with_newlines | translated | `suite/objects` tags: no line end |
| tests/object/tag/mod.rs | invalid | translated | `suite/objects` tags: cut at N |
| tests/object/tag/mod.rs | invalid_extra_header | translated | `suite/objects` tags: another line cut off |
| tests/object/tag/mod.rs | invalid_target_id_length | translated | `suite/objects` tags: id too short, id 00000066 |
| tests/object/tag/mod.rs | iter::empty | translated | `suite/objects` tags: empty |
| tests/object/tag/mod.rs | iter::error_handling | translated | `suite/objects` tags: cut at N, unknown kind, no kind |
| tests/object/tag/mod.rs | iter::no_tagger | translated | `suite/objects` tags: no tagger |
| tests/object/tag/mod.rs | iter::pgp_begin_marker_not_at_line_start_is_message | translated | `suite/objects` tags: mark within a line |
| tests/object/tag/mod.rs | iter::whitespace | translated | `suite/objects` tags: blanks |
| tests/object/tag/mod.rs | recognizes_all_git_armor_markers_only_at_line_boundaries | translated | `suite/objects` tags: each mark, at the end and within |
| tests/object/tag/mod.rs | sha256_with_all_fields_and_signature | translated | `suite/objects` tags: signed, with `--sha256` |
| tests/object/tag/mod.rs | signature_extraction_preserves_raw_payload_and_matches_gits_last_marker_choice | translated | `suite/objects` tags: the last mark counts |
| tests/object/tag/mod.rs | tagger | translated | `suite/objects` tags: blank in mail |
| tests/object/tag/mod.rs | target | translated | `suite/objects` tags: every case asks `rev-parse ID^{}` |
| tests/object/tag/mod.rs | uppercase_target_id | translated | `suite/objects` tags: upper case |
| tests/object/tag/signature.rs | native_sha256_has_one_in_body_signature_and_no_compatibility_header | covered | `suite/sign` tag, with `--sha256` |
| tests/object/tag/signature.rs | openpgp | covered | `suite/sign` tag |
| tests/object/tag/signature.rs | replaces_the_active_signature_and_tampering_is_invalid | covered | `suite/sign` tag: `tag -f -s` of a signed tag; damaged copies |
| tests/object/tag/signature.rs | ssh_and_tag_ref_api | covered | `suite/sign` tag |
| tests/object/tag/signature.rs | x509 | covered | `suite/sign` tag |
| tests/object/tree/editor.rs | from_empty_add | translated | `suite/objects` edits |
| tests/object/tree/editor.rs | from_empty_cursor | not applicable | a cursor within the editor of the Rust library; what it writes is in the cases for adding and removing |
| tests/object/tree/editor.rs | from_empty_invalid_write | translated | `suite/objects` edits: `fine//x`, a name that is a line end, the empty name |
| tests/object/tree/editor.rs | from_empty_removal | translated | `suite/objects` edits |
| tests/object/tree/editor.rs | from_empty_remove_accepts_empty_segments_after_unreachable_paths | not applicable | git takes no path with an empty part, so none can be removed; that it refuses them is in `suite/objects` edits |
| tests/object/tree/editor.rs | from_empty_remove_leaf_rejects_tree_entries | translated | `suite/objects` edits |
| tests/object/tree/editor.rs | from_existing_add | translated | `suite/objects` edits |
| tests/object/tree/editor.rs | from_existing_cursor | not applicable | a cursor within the editor of the Rust library; what it writes is in the cases for adding and removing |
| tests/object/tree/editor.rs | from_existing_remove | translated | `suite/objects` edits |
| tests/object/tree/editor.rs | remove_if_leaf_preserves_trees_and_removes_files | translated | `suite/objects` edits |
| tests/object/tree/entries.rs | name_order_accounts_for_the_implicit_tree_separator | translated | `suite/objects` trees: folder before its like, folder behind its like; `suite/objects` edits: `mktree` |
| tests/object/tree/entries.rs | sort_order_is_correct | translated | `suite/objects` trees: folder before its like, folder behind its like; `suite/objects` edits: `mktree` |
| tests/object/tree/entry_mode.rs | as_bytes | translated | `suite/objects` trees: folder of N, file of N, link of N, module of N |
| tests/object/tree/entry_mode.rs | is_methods | translated | `suite/objects` trees: 100644 and N, with `diff-tree --summary` |
| tests/object/tree/entry_mode.rs | normalized | translated | `suite/objects` trees: folder of N, file of N, link of N, module of N |
| tests/object/tree/entry_mode.rs | size_in_bytes | not applicable | the size of a Rust type in memory |
| tests/object/tree/from_bytes.rs | empty | translated | `suite/objects` trees: empty |
| tests/object/tree/from_bytes.rs | everything | translated | `suite/objects` trees: everything |
| tests/object/tree/from_bytes.rs | fuzz_artifact_inputs_can_be_parsed_without_panicking | translated | `suite/objects` trees: a digit |
| tests/object/tree/from_bytes.rs | fuzzed | translated | `suite/objects` trees: cut at N, mode [] |
| tests/object/tree/from_bytes.rs | invalid | translated | `suite/objects` trees: cut at N, mode [] |
| tests/object/tree/from_bytes.rs | noncanonical_modes_match_git_without_losing_their_encoding | translated | `suite/objects` trees: folder of N, file of N, link of N, module of N |
| tests/object/tree/from_bytes.rs | special_trees | translated | `suite/objects` trees: old folders among files |
| tests/object/tree/iter.rs | empty | translated | `suite/objects` trees: empty |
| tests/object/tree/iter.rs | error_handling | translated | `suite/objects` trees: cut at N |
| tests/object/tree/iter.rs | everything | translated | `suite/objects` trees: everything |
| tests/object/tree/iter.rs | leading_space_in_tree_name | translated | `suite/objects` trees: leading blank |
| tests/object/tree/iter.rs | lookup_entry::nested_file | translated | `suite/objects` lookup |
| tests/object/tree/iter.rs | lookup_entry::non_existing_nested_file | translated | `suite/objects` lookup |
| tests/object/tree/iter.rs | lookup_entry::top_level_directory | translated | `suite/objects` lookup |
| tests/object/tree/iter.rs | offset_to_next_entry | not applicable | only how the Rust library hands the parts out; git has no command that shows it |
| tests/object/encode.rs | commit::round_trip (macro) | translated | `suite/objects` commits, tags, trees: each is written with `hash-object` and read back with `cat-file` |
| tests/object/encode.rs | tag::round_trip (macro) | translated | `suite/objects` commits, tags, trees: each is written with `hash-object` and read back with `cat-file` |
| tests/object/encode.rs | tree::round_trip (macro) | translated | `suite/objects` commits, tags, trees: each is written with `hash-object` and read back with `cat-file` |

Not all that these inputs lead git to do is a model. The list `OBJECTS_APART` of `suite/objects` has the cases, for these reasons:

- git shows bytes that are left in its memory: `log --format` of a commit that ends within its header or has a line of CR before the message, and of one with a null byte in the name of its encoding. bgit shows nothing there.
- git takes the message of a parent from what it has read before in the same process: a commit whose parent is a tree fails or not depending on what was asked first. bgit does not look at the parent.
- git takes a mode of more digits than fit, and uses the rest that is left after the overflow. bgit refuses the tree.
- git reads a tree in a wrong order, or with a name twice, into the index, and leaves out or moves entries. bgit refuses it.
- git tells kind and size of a loose object from its header, even if the content has another size, and with `-p` it gives the content that is there and asks for as much memory as the header says. bgit reads the object first, and refuses it.
- git shows the entries of a tree that is cut off before it fails; bgit reads the whole tree first and shows none. Both end with 128.
- git writes a tree with an empty name (`mktree`). bgit refuses it, as for all names that no checkout can have.
- git shows a text in an encoding that iconv does not know as it is stored; bgit knows which sets it lacks, but not which do not exist, and says `unsupported:`.
