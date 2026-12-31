# Tests of gix-url

The tests of the crate `gix-url` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/lib.rs | serde_tests::legacy_encoded_public_path_is_migrated | not applicable | how a Rust type is stored by serde |
| src/simple_url.rs | tests::git_schemes_allow_unbracketed_ipv6 | translated | `suite/urls` reading |
| src/simple_url.rs | tests::invalid_port_keeps_parse_error | translated | `suite/urls` requests, reading |
| src/simple_url.rs | tests::malformed_authorities_are_rejected | translated | `suite/urls` requests, reading |
| src/simple_url.rs | tests::malformed_schemes_and_percent_escapes_are_rejected | translated | `suite/urls` requests, reading |
| src/simple_url.rs | tests::simple_url | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_ipv6 | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_ipv6_and_port | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_newline_in_host_is_rejected | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_percent_encoded_password | translated | `suite/urls` requests, logins |
| src/simple_url.rs | tests::url_with_percent_encoded_path | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_percent_encoded_username | translated | `suite/urls` requests, logins |
| src/simple_url.rs | tests::url_with_percent_encoded_username_and_password | translated | `suite/urls` requests, logins |
| src/simple_url.rs | tests::url_with_port | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_space_in_host_is_rejected | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_special_chars_in_password | translated | `suite/urls` requests, logins |
| src/simple_url.rs | tests::url_with_special_chars_in_username | translated | `suite/urls` requests, logins |
| src/simple_url.rs | tests::url_with_tab_in_host_is_rejected | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_user | translated | `suite/urls` requests |
| src/simple_url.rs | tests::url_with_user_and_password | translated | `suite/urls` requests |
| src/simple_url.rs | tests::utf8_user_information_is_accepted | translated | `suite/urls` requests, logins |
| tests/url/access.rs | all_argument_safety_not_safe | translated | `suite/urls` ssh |
| tests/url/access.rs | all_argument_safety_safe | translated | `suite/urls` ssh |
| tests/url/access.rs | canonicalized::absolute_file_url_does_nothing | not applicable | a function of the Rust library that makes paths absolute; no command shows it. Relative paths: `suite/urls` paths |
| tests/url/access.rs | canonicalized::file_that_is_current_dir_is_absolutized | not applicable | a function of the Rust library that makes paths absolute; no command shows it. Relative paths: `suite/urls` paths |
| tests/url/access.rs | canonicalized::non_file_scheme_is_noop | not applicable | a function of the Rust library that makes paths absolute; no command shows it. Relative paths: `suite/urls` paths |
| tests/url/access.rs | display | covered | `suite/http` logins, where nothing said may hold the password |
| tests/url/access.rs | from_bytes_roundtrip | not applicable | bgit keeps the bytes of a URL and never builds them again |
| tests/url/access.rs | from_bytes_with_non_utf8_path | covered | `suite/net` source path that is not UTF-8 |
| tests/url/access.rs | host_argument_safety | translated | `suite/urls` ssh |
| tests/url/access.rs | host_argument_safety_uses_the_unbracketed_host | translated | `suite/urls` ssh |
| tests/url/access.rs | host_unbracketed | translated | `suite/urls` ssh, requests |
| tests/url/access.rs | host_unbracketed_does_not_validate_mutated_hosts | not applicable | a host that a caller sets in Rust |
| tests/url/access.rs | mutation_roundtrip | not applicable | URLs that a caller changes in Rust |
| tests/url/access.rs | native_paths_with_unpaired_surrogates_return_encoding_errors | not applicable | only for Windows |
| tests/url/access.rs | password | translated | `suite/urls` requests, logins |
| tests/url/access.rs | path_argument_safety | translated | `suite/urls` ssh |
| tests/url/access.rs | path_query_fragment::constructed_and_mutated_components_keep_literal_percent_escapes | not applicable | URLs that a caller builds or changes in Rust, not read from text |
| tests/url/access.rs | path_query_fragment::constructed_and_mutated_http_paths_are_already_decoded | not applicable | URLs that a caller builds or changes in Rust, not read from text |
| tests/url/access.rs | path_query_fragment::empty_and_absent_components_remain_distinct | translated | `suite/urls` requests, matching |
| tests/url/access.rs | path_query_fragment::http_delimiters_are_recognized_before_decoding | translated | `suite/urls` requests, matching |
| tests/url/access.rs | path_query_fragment::mutation_keeps_paths_byte_oriented_and_uses_the_current_scheme | not applicable | URLs that a caller builds or changes in Rust, not read from text |
| tests/url/access.rs | path_query_fragment::other_schemes_keep_their_stored_paths | translated | `suite/urls` reading |
| tests/url/access.rs | path_query_fragment::query_pairs_and_fragments_are_split_before_decoding | not applicable | splits a query into pairs; git has no such thing, and bgit refuses http URLs with a query: `suite/urls` requests |
| tests/url/access.rs | path_query_fragment::serde_preserves_component_boundaries | not applicable | URLs that a caller builds or changes in Rust, not read from text |
| tests/url/access.rs | repository_basename | translated | `suite/urls` folder names |
| tests/url/access.rs | repository_basename_never_falls_back_to_the_host | translated | `suite/urls` folder names |
| tests/url/access.rs | user | translated | `suite/urls` requests, logins |
| tests/url/access.rs | user_argument_safety | translated | `suite/urls` ssh |
| tests/url/baseline.rs | bracketed_scp_deviations_from_git | translated | `suite/urls` reading, ssh, paths |
| tests/url/baseline.rs | match_urls_like_git_config | translated | `suite/urls` matching |
| tests/url/baseline.rs | matching_urls_require_literal_unescaped_hosts | translated | `suite/urls` matching |
| tests/url/baseline.rs | normalize_http_host_case_like_git_url_matching | translated | `suite/urls` matching |
| tests/url/baseline.rs | parse_and_compare_baseline_urls | translated | `suite/urls` reading |
| tests/url/baseline.rs | parse_remote_helpers_like_git | translated | `suite/urls` helpers |
| tests/url/baseline.rs | rank_url_matches_like_git_config | translated | `suite/urls` best |
| tests/url/expand_path.rs | missing_home_is_not_found | translated | `suite/urls` homes |
| tests/url/expand_path.rs | with_username | translated | `suite/urls` homes |
| tests/url/expand_path.rs | without_username | translated | `suite/urls` homes |
| tests/url/fuzzed.rs | fuzzed | translated | `suite/urls` reading |
| tests/url/parse/file.rs | file_path_with_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | file_path_with_whitespace | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | file_path_without_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | file_to_root | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | interior_relative_file_path_without_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | no_relative_paths_if_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | no_username_expansion_for_file_paths_with_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | no_username_expansion_for_file_paths_without_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | non_utf8_file_path_without_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | relative_file_path_without_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | shortest_possible_absolute_path | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | shortest_possible_relative_path | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | unix::file_path_with_backslashes_without_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | unix::file_path_with_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | unix::file_path_without_protocol | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | unix::file_url_with_ipv6 | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | unix::file_url_with_ipv6_and_user | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | unix::url_from_absolute_path | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | url_from_relative_path_with_colon_in_name | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | virtual_drive_paths | translated | `suite/urls` reading, paths |
| tests/url/parse/file.rs | windows::drive_paths_with_bracketed_directory_names_stay_local | not applicable | only for Windows |
| tests/url/parse/file.rs | windows::file_path_with_backslashes_without_protocol | not applicable | only for Windows |
| tests/url/parse/file.rs | windows::file_path_with_protocol | not applicable | only for Windows |
| tests/url/parse/file.rs | windows::file_path_without_protocol | not applicable | only for Windows |
| tests/url/parse/file.rs | windows::reproduce_1063 | not applicable | only for Windows |
| tests/url/parse/file.rs | windows::url_from_absolute_path | not applicable | only for Windows |
| tests/url/parse/file.rs | windows::virtual_drives_with_protocol | not applicable | only for Windows |
| tests/url/parse/http.rs | authority_length_limit_excludes_the_scheme_separator | not applicable | a limit of gitoxide; git has none for http |
| tests/url/parse/http.rs | colon_in_password_roundtrips | translated | `suite/urls` requests, logins |
| tests/url/parse/http.rs | colon_in_username_roundtrips | translated | `suite/urls` requests, logins |
| tests/url/parse/http.rs | empty_user_roundtrips_and_differs_from_no_user | translated | `suite/urls` requests, matching |
| tests/url/parse/http.rs | http_missing_path | translated | `suite/urls` requests |
| tests/url/parse/http.rs | http_with_ipv6 | translated | `suite/urls` requests |
| tests/url/parse/http.rs | http_with_ipv6_and_port | translated | `suite/urls` requests |
| tests/url/parse/http.rs | https_with_ipv6_user_and_port | translated | `suite/urls` requests |
| tests/url/parse/http.rs | literal_percent_escape_text_from_parts_is_encoded | not applicable | URLs that a caller builds in Rust |
| tests/url/parse/http.rs | mixed_case_host_is_lowercased_like_git_http | translated | `suite/urls` requests, matching |
| tests/url/parse/http.rs | mixed_case_ipv6_host_is_lowercased_like_git_http | translated | `suite/urls` requests, matching |
| tests/url/parse/http.rs | only_password | translated | `suite/urls` requests |
| tests/url/parse/http.rs | original_path_preserves_exact_spelling | translated | `suite/urls` requests, logins |
| tests/url/parse/http.rs | password_with_dot_is_not_percent_encoded | translated | `suite/urls` requests |
| tests/url/parse/http.rs | percent_encoded_international_path | translated | `suite/urls` requests |
| tests/url/parse/http.rs | percent_encoded_path | translated | `suite/urls` requests |
| tests/url/parse/http.rs | percent_encoded_path_roundtrips_in_lossless_serialization | translated | `suite/urls` requests |
| tests/url/parse/http.rs | query_and_fragment_delimiters_end_the_authority | translated | `suite/urls` requests, logins |
| tests/url/parse/http.rs | query_and_fragment_delimiters_in_path_roundtrip | translated | `suite/urls` requests, logins |
| tests/url/parse/http.rs | reserved_percent_encoded_path_octets_remain_lossless | translated | `suite/urls` requests, logins |
| tests/url/parse/http.rs | secure | translated | `suite/urls` requests |
| tests/url/parse/http.rs | username_and_empty_password | translated | `suite/urls` requests |
| tests/url/parse/http.rs | username_and_password | translated | `suite/urls` requests |
| tests/url/parse/http.rs | username_and_password_and_port | translated | `suite/urls` requests |
| tests/url/parse/http.rs | username_and_password_with_dots_are_not_percent_encoded | translated | `suite/urls` requests |
| tests/url/parse/http.rs | username_and_password_with_spaces_and_port | translated | `suite/urls` requests |
| tests/url/parse/http.rs | username_expansion_is_unsupported | translated | `suite/urls` requests |
| tests/url/parse/http.rs | username_with_dot_is_not_percent_encoded | translated | `suite/urls` requests |
| tests/url/parse/invalid.rs | empty_input | translated | `suite/urls` paths |
| tests/url/parse/invalid.rs | file_missing_host_path_separator | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | file_missing_path | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | git_missing_path | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | host_with_space | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | missing_port_despite_indication | translated | `suite/urls` requests, reading |
| tests/url/parse/invalid.rs | port_zero_is_accepted_for_git_compatibility | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | relative_path_due_to_double_colon | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | scp_like_target_cannot_produce_an_ssh_port | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | scp_missing_path | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | ssh_missing_path | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | textual_and_overflowing_ssh_and_git_ports_are_rejected_despite_git | translated | `suite/urls` reading |
| tests/url/parse/invalid.rs | url_with_newline_in_path | translated | `suite/urls` requests |
| tests/url/parse/invalid.rs | url_with_space_in_password | translated | `suite/urls` requests |
| tests/url/parse/invalid.rs | url_with_space_in_path | translated | `suite/urls` requests |
| tests/url/parse/invalid.rs | url_with_space_in_username | translated | `suite/urls` requests |
| tests/url/parse/invalid.rs | url_with_tab_in_password | translated | `suite/urls` requests |
| tests/url/parse/invalid.rs | url_with_tab_in_path | translated | `suite/urls` requests |
| tests/url/parse/invalid.rs | url_with_tab_in_username | translated | `suite/urls` requests |
| tests/url/parse/invalid.rs | whitespace_in_ssh_and_git_hosts | translated | `suite/urls` reading |
| tests/url/parse/mod.rs | git::default_port_is_9418 | not applicable | bgit refuses git:// and so needs no port for it: `suite/net` url |
| tests/url/parse/mod.rs | git::git_with_explicit_port | translated | `suite/urls` reading |
| tests/url/parse/mod.rs | git::username_expansion_with_username | translated | `suite/urls` reading |
| tests/url/parse/mod.rs | git::whitespace_in_path_is_kept_like_git | translated | `suite/urls` reading |
| tests/url/parse/mod.rs | ports::max_valid_port | translated | `suite/urls` reading |
| tests/url/parse/mod.rs | ports::port_one | translated | `suite/urls` reading |
| tests/url/parse/mod.rs | radicle::basic | translated | `suite/urls` helpers |
| tests/url/parse/mod.rs | scp::bracketed_host_search_respects_local_paths | translated | `suite/urls` reading, ssh |
| tests/url/parse/mod.rs | scp::bracketed_host_without_a_separator_needs_a_path | translated | `suite/urls` reading, ssh |
| tests/url/parse/mod.rs | unknown::any_protocol_is_supported_via_a_remote_helper_url | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | a_single_letter_name_is_not_a_dos_drive_letter | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | address_is_not_interpreted | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | address_may_be_an_arbitrary_command_line | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | address_may_be_empty_or_contain_more_separators | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | address_may_contain_a_url | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | addresses_may_contain_arbitrary_bytes | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | ext_commands_are_normalized_and_distinguishable_from_other_helpers | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | from_parts_rejects_invalid_helper_names | not applicable | URLs that a caller builds in Rust |
| tests/url/parse/remote_helper.rs | helper_form_is_always_retained | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | helper_names_are_case_sensitive | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | helper_names_may_contain_special_characters_and_start_with_a_digit | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | helper_names_shadow_built_in_schemes | translated | `suite/urls` helpers |
| tests/url/parse/remote_helper.rs | not_a_remote_helper::a_single_colon_does_not_start_an_address | translated | `suite/urls` reading, ssh |
| tests/url/parse/remote_helper.rs | not_a_remote_helper::names_that_do_not_start_with_an_alphanumeric_character | translated | `suite/urls` reading, ssh |
| tests/url/parse/remote_helper.rs | not_a_remote_helper::names_with_characters_git_does_not_accept | translated | `suite/urls` reading, ssh |
| tests/url/parse/remote_helper.rs | transport_form_and_url_form_are_distinguishable | translated | `suite/urls` helpers |
| tests/url/parse/ssh.rs | authority_length_limit_counts_userinfo_whitespace | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | bad_alternative_form_with_password | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | bad_alternative_form_with_port | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | bracketed_host_alternate_form_falls_back_to_canonical_for_decoded_delimiters | not applicable | writes a URL in its other form; git and bgit never do. The hosts themselves: `suite/urls` reading |
| tests/url/parse/ssh.rs | bracketed_host_alternate_form_preserves_representable_hosts | not applicable | writes a URL in its other form; git and bgit never do. The hosts themselves: `suite/urls` reading |
| tests/url/parse/ssh.rs | bracketed_host_alternate_form_rejects_relative_paths_with_decoded_delimiters | not applicable | writes a URL in its other form; git and bgit never do. The hosts themselves: `suite/urls` reading |
| tests/url/parse/ssh.rs | bracketed_host_is_percent_decoded_once | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | canonical_form_is_used_only_if_it_preserves_scp_path_semantics | not applicable | writes a URL in its other form; git and bgit never do. The paths themselves: `suite/urls` reading |
| tests/url/parse/ssh.rs | default_port_is_22 | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | empty_port_is_removed_without_changing_the_host | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | escaped_authority_delimiters_remain_host_data | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | host_is_ipv4 | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | ipv6_address_scp_like | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | ipv6_address_scp_like_with_user | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | ipv6_address_with_port | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | ipv6_address_with_user | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | ipv6_address_with_user_and_port | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | ipv6_address_without_port | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | ipv6_full_address | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | mixed_case_host_is_kept_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | mixed_case_host_with_port_survives_a_canonical_roundtrip | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | mixed_case_ipv6_host_is_kept_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | mixed_case_ipv6_host_with_port_is_kept_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | percent_decoded_host_keeps_its_case_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | percent_encoded_paths_are_decoded_and_the_original_is_retained | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scoped_ipv6_address | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scoped_ipv6_address_with_empty_port | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_mixed_case_host_is_kept_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_scoped_ipv6_address_uses_a_raw_zone_separator | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_username_with_colon_is_not_mistaken_for_a_password | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_with_absolute_path | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_with_absolute_path_with_whitespace | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_with_non_alphanumeric_username | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_with_ssh_host_alias | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_with_user_and_relative_path_keep_relative_path | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_with_username_including_at | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_with_windows_path | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_with_windows_path_and_port_thinks_port_is_part_of_path | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_without_user | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_without_user_and_username_expansion_with_username | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | scp_like_without_user_and_username_expansion_without_username | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | ssh_alias_without_username | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | strange_scp_like_with_host_named_file | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | undecodable_percent_escapes_in_paths_are_kept_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | undecodable_percent_escapes_in_ssh_hosts_are_kept_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | unencoded_ipv6_zone_identifier_is_kept_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | username_expansion_with_username | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | username_expansion_without_username | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | username_with_dot_is_not_percent_encoded | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | whitespace_in_user_and_path_is_kept_like_git | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | with_user_and_port_and_absolute_path | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | with_user_and_without_port | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | without_user_and_with_port | translated | `suite/urls` reading, ssh |
| tests/url/parse/ssh.rs | without_user_and_without_port | translated | `suite/urls` reading, ssh |
