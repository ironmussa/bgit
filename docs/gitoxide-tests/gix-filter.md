# Tests of gix-filter

The tests of the crate `gix-filter` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

Where git and gitoxide differ, git is right:
- A program that answers with a capability that nobody offered, or with a length that is none (`0003`, `zzzz`, more than 65516 bytes), ends git even if the filter is not required. `0001` and `0002` end a list as `0000` does.
- A required filter without any command is no obstacle on the way out, only on the way in. With one command, even an empty one, the other way fails.
- The text of another program in `$Id: ... $` stays, and its last dollar can begin the next `$Id$`.
- A file that is nothing but a mark (BOM) does not survive the check of the way back.

`bin/suite attr "contents converted" "contents encoded" "filter programs" "filter protocol"` has the cases, in `suite/filtered.blood`. The names of these four sections stand for them below. The first puts the contents of all tests through 14 kinds of attributes and 10 configurations, into the repository and out of it.

`tests/encoding/git_baseline.rs` of `gix-encoding` (`conversions_match_git`) is part of `contents encoded` too: its inputs are there, and what bgit has no table for has to be refused with `unsupported:`. The other tests of that crate are about tables and streams, see `README.md`.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/driver/mod.rs | tests::each_f_parameter_is_replaced_with_the_quoted_path | translated | `filter programs`, `%f`, `%%f` and a name with blank and quote |
| tests/filter/driver.rs | apply::a_crashing_process_can_restart_it | translated | `filter protocol`, talks that end early, with two files |
| tests/filter/driver.rs | apply::a_process_that_truncates_its_output_restarts_for_the_next_file | translated | `filter protocol`, `status=success` and content without an end, with two files |
| tests/filter/driver.rs | apply::absolute_repository_context_survives_worktree_cwd | translated | `filter programs`, `from -C sub` and the others with `--git-dir` |
| tests/filter/driver.rs | apply::delaying_without_permission_is_corruption | translated | `filter protocol`, `status=delayed` |
| tests/filter/driver.rs | apply::large_file_with_cat_filter_does_not_hang | translated | `filter programs`, `big.f` through `cat` |
| tests/filter/driver.rs | apply::large_file_with_cat_filter_early_drop | not applicable | a stream in Rust that its reader drops; programs that stop reading: `filter programs`, `head -c 1` |
| tests/filter/driver.rs | apply::missing_driver_means_no_filter_is_applied | translated | `filter programs`, without settings |
| tests/filter/driver.rs | apply::process_status_abort_disables_capability | translated | `filter protocol`, `status=abort` and then a success that nobody may ask for |
| tests/filter/driver.rs | apply::process_status_strange_shuts_down_process | translated | `filter protocol`, `status=strange` |
| tests/filter/driver.rs | apply::smudge_and_clean_delayed | not applicable | bgit does not offer `delay`, as git allows, so that no program can use it (attr/NOTES.md) |
| tests/filter/driver.rs | apply::smudge_and_clean_failure_falls_back_to_input_if_required_is_false | translated | `filter programs`, `exit 1` with `required` unset and false |
| tests/filter/driver.rs | apply::smudge_and_clean_failure_is_translated_to_observable_error_for_required_drivers | translated | `filter programs`, `exit 1` with `required` true |
| tests/filter/driver.rs | apply::smudge_and_clean_series | translated | `filter protocol`, talks with two files; many files through one process are in the section `filters` |
| tests/filter/driver.rs | apply::spawn_failure_retains_command_metadata_and_io_cause | translated | `filter programs`, `no-such-program`; the classes of errors are of Rust |
| tests/filter/driver.rs | apply::successful_non_required_driver_can_close_stdin_early | translated | `filter programs`, `exec <&-; echo done` |
| tests/filter/driver.rs | baseline::our_implementation_used_by_git | not applicable | gitoxide's own server as a filter of git; bgit has no server side |
| tests/filter/driver.rs | process::client_handshake_failures_are_classified_by_meaning | translated | `filter protocol`, bad greetings; the classes are of Rust |
| tests/filter/driver.rs | process::server_failures_are_classified_by_meaning | not applicable | the server side of the protocol |
| tests/filter/driver.rs | process::server_request_strips_only_one_final_lf | not applicable | the server side of the protocol |
| tests/filter/driver.rs | shutdown::drop_waits_for_processes | not applicable | when an object of Rust ends its programs; bgit ends them with the command |
| tests/filter/driver.rs | shutdown::explicit_shutdown_waits_for_processes | not applicable | the same |
| tests/filter/driver.rs | shutdown::unsuccessful_process_exit_can_be_turned_into_an_error | translated | `filter protocol`, talks with `exit 3` at the end (not with `--quick`) |
| tests/filter/eol/convert_to_git.rs | a_null_byte_makes_auto_text_binary_but_does_not_prevent_forced_conversion | translated | `contents converted`, `text` and `text=auto` |
| tests/filter/eol/convert_to_git.rs | converts_crlf_to_lf | translated | `contents converted` |
| tests/filter/eol/convert_to_git.rs | converts_short_and_long_lines_preserving_lone_cr | translated | `contents converted`, pairs of CR LF of 1 to 20000 bytes |
| tests/filter/eol/convert_to_git.rs | crlf_in_index_prevents_conversion_to_lf | translated | `contents converted`, `over raw blobs` |
| tests/filter/eol/convert_to_git.rs | index_object_errors_keep_their_native_cause | not applicable | errors of a callback in Rust |
| tests/filter/eol/convert_to_git.rs | no_crlf_means_no_work | translated | `contents converted`; that no memory is used is of Rust |
| tests/filter/eol/convert_to_git.rs | round_trip_check | translated | `contents converted`, `core.safecrlf` |
| tests/filter/eol/convert_to_git.rs | round_trip_check_without_carriage_returns | translated | `contents converted`, `core.safecrlf` |
| tests/filter/eol/convert_to_git.rs | trailing_dos_eof_marker_is_not_detected_as_binary | translated | `contents converted`, contents that end in `\x1a` |
| tests/filter/eol/convert_to_git.rs | with_binary_attribute_is_never_converted | translated | `contents converted`, `-text` |
| tests/filter/eol/convert_to_worktree.rs | each_nl_is_replaced_with_crnl | translated | `contents converted`, `out` |
| tests/filter/eol/convert_to_worktree.rs | existing_crnl_are_not_replaced_for_safety_nor_are_lone_cr | translated | `contents converted`, `out` |
| tests/filter/eol/convert_to_worktree.rs | no_conversion_if_attribute_digest_does_not_allow_it | translated | `contents converted`, `out` with `-text` and `text eol=lf` |
| tests/filter/eol/convert_to_worktree.rs | no_conversion_if_configuration_does_not_allow_it | translated | `contents converted`, `out` with ten configurations |
| tests/filter/eol/convert_to_worktree.rs | no_conversion_if_nothing_to_do | translated | `contents converted`, `out` |
| tests/filter/eol/convert_to_worktree.rs | trailing_dos_eof_marker_is_not_detected_as_binary | translated | `contents converted`, `out` |
| tests/filter/eol/mod.rs | stats::from_bytes::all | translated | `contents converted`, `ls-files --eol` |
| tests/filter/eol/mod.rs | stats::from_bytes::all_byte_values | translated | `contents converted`, the bytes 0 to 255 up and down |
| tests/filter/eol/mod.rs | stats::from_bytes::few_control_characters | translated | `contents converted`, one and two odd bytes in about 128 |
| tests/filter/eol/mod.rs | stats::from_bytes::line_endings_at_any_position_in_inputs_of_various_lengths | translated | `contents converted`, pairs of CR LF from the CR or the LF on |
| tests/filter/eol/mod.rs | stats::from_bytes::trailing_dos_eof_marker_is_not_counted_as_non_printable | translated | `contents converted`, contents that end in `\x1a` |
| tests/filter/ident.rs | apply::no_change | translated | `contents converted`, `ident`, `out` |
| tests/filter/ident.rs | apply::round_trips | translated | `contents converted`, `ident` |
| tests/filter/ident.rs | apply::simple | translated | `contents converted`, `ident`, `out` |
| tests/filter/ident.rs | undo::anything_between_dollar_id_dollar | translated | `contents converted`, `ident` |
| tests/filter/ident.rs | undo::empty | translated | `contents converted`, `ident` |
| tests/filter/ident.rs | undo::multiple | translated | `contents converted`, `ident` |
| tests/filter/ident.rs | undo::no_id_changes_nothing | translated | `contents converted`, `ident` |
| tests/filter/ident.rs | undo::nothing_if_it_is_not_id | translated | `contents converted`, `ident` |
| tests/filter/ident.rs | undo::nothing_if_newline_between_dollars | translated | `contents converted`, `ident` |
| tests/filter/pipeline/convert_to_git.rs | absent_clean_commands_are_skipped_but_unresolved_drivers_fail_in_strict_mode | translated | `filter programs`, `smudge=cat` alone and no command, each required and not |
| tests/filter/pipeline/convert_to_git.rs | all_stages_mean_streaming_is_impossible | translated | `filter programs`, `stages`; streams are of Rust |
| tests/filter/pipeline/convert_to_git.rs | no_driver_but_filter_with_autocrlf | translated | `filter programs`, `stages` |
| tests/filter/pipeline/convert_to_git.rs | no_filter_means_reader_is_returned_unchanged | translated | `contents converted`, without attributes |
| tests/filter/pipeline/convert_to_git.rs | only_driver_means_streaming_is_possible | translated | `filter programs`; streams are of Rust |
| tests/filter/pipeline/convert_to_git.rs | process_without_clean_is_inactive_even_in_strict_mode | translated | `filter protocol`, a program with the capability `smudge` alone, required and not |
| tests/filter/pipeline/convert_to_git.rs | strict_clean_filter_can_close_stdin_early_on_success | translated | `filter programs`, `exec <&-; echo done`, required |
| tests/filter/pipeline/convert_to_git.rs | strict_clean_filter_reports_an_aborted_capability_on_subsequent_paths | translated | `filter protocol`, `status=abort`, required, with two files |
| tests/filter/pipeline/convert_to_worktree.rs | all_stages | translated | `filter programs`, `stages` |
| tests/filter/pipeline/convert_to_worktree.rs | all_stages_no_filter | translated | `contents encoded` with `ident` and `text eol=crlf` |
| tests/filter/pipeline/convert_to_worktree.rs | encoding_failure_can_be_an_error | translated | `contents encoded`, bytes that are no UTF-8 |
| tests/filter/pipeline/convert_to_worktree.rs | encoding_failure_is_ignored_after_other_conversions | translated | `contents encoded`, bytes that are no UTF-8 with `text eol=crlf` and `ident` |
| tests/filter/pipeline/convert_to_worktree.rs | no_filter | translated | `contents converted`, `out` |
| tests/filter/pipeline/convert_to_worktree.rs | unknown_encoding_can_be_an_error | translated | `contents encoded`, `not-an-encoding` |
| tests/filter/pipeline/convert_to_worktree.rs | unknown_encoding_is_ignored_after_other_conversions | not applicable | bgit refuses an encoding without a table (`unsupported:`), also after other conversions; `contents encoded` checks the refusal |
| tests/filter/pipeline/mod.rs | default_options | not applicable | the default values of a struct in Rust |
| tests/filter/pipeline/mod.rs | encoding_attributes_preserve_utf8_bytes_and_latin1_controls | translated | `contents encoded`, `UTF-8` and the names of Latin-1 |
| tests/filter/pipeline/mod.rs | roundtrip_selection_matches_attribute_spelling_not_encoding_identity | translated | `contents encoded`, three values of `core.checkRoundtripEncoding` |
| tests/filter/worktree.rs | empty_worktree_files_do_not_gain_a_bom | translated | `contents encoded`, the empty content |
| tests/filter/worktree.rs | encode_to_git::reuses_large_buffer_for_small_inputs | not applicable | buffers of Rust |
| tests/filter/worktree.rs | encode_to_git::simple | translated | `contents encoded` |
| tests/filter/worktree.rs | encode_to_worktree::shift_jis | translated | `contents encoded`; bgit has no table and has to say so |
| tests/filter/worktree.rs | encode_to_worktree::utf16_preserves_explicit_byte_order_and_surrogate_pairs | translated | `contents encoded` |
| tests/filter/worktree.rs | encoding::for_label | translated | `contents encoded`, 26 names out of the repository |
| tests/filter/worktree.rs | git_worktree_bom_and_roundtrip_baseline | translated | `contents encoded`, the same table |
| tests/filter/worktree.rs | utf16_bom_policy_is_independent_of_roundtrip_checks | translated | `contents encoded`, each mark checked and not |
| tests/threaded.rs | is_send_with_parallel_enabled | not applicable | a trait of Rust |
