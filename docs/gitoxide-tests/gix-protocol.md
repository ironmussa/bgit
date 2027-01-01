# Tests of gix-protocol

The tests of the crate `gix-protocol` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/fetch/response/io.rs | tests::line_reader_io_preserves_classification | not applicable | Rust error classification: retry policy on wrapped I/O errors |
| src/handshake/function.rs | tests::nested_authentication_payload_is_verified_without_losing_sources | not applicable | Rust error chain: downcast_any_ref for nested AuthenticationRequired |
| src/handshake/function.rs | tests::permission_denied_requires_a_typed_signal_to_classify_as_authentication | not applicable | Rust error classification: distinguishing PermissionDenied from authentication via typed marker |
| src/handshake/refs/shared.rs | tests::from_capabilities_extracts_symbolic_references | covered | `net_tests.blood: "a version 2 server"` checks `t.advert.feature("ls-refs", "unborn")` and `l.head` from `symref-target:refs/heads/a` |
| src/ls_refs.rs | function::tests::extend_preserves_first_seen_order_and_deduplicates_prefixes | not applicable | gitoxide RefPrefixes dedup API; bgit sends ref-prefix values directly (net/proto.blood:140) |
| src/ls_refs.rs | function::tests::from_refspecs_keeps_exact_refs_and_dwim_expansions | not applicable | gitoxide RefPrefixes DWIM expansion; bgit sends ref-prefix values directly (net/proto.blood:140) |
| src/ls_refs.rs | function::tests::invoke_preserves_transport_retryability | not applicable | Rust error classification: retry policy through ls-refs invoke |
| tests/protocol/command.rs | known_but_unadvertised_fetch_capabilities_are_unsupported | not applicable | Rust error classification: unadvertised capabilities as unsupported |
| tests/protocol/command.rs | v1::fetch::default_features::it_chooses_all_supported_non_stacking_capabilities_and_leaves_no_progress | not applicable | bgit uses v0/v1 without multi_ack: one request (net/proto.blood:434, NOTES.md "Differences from git"); the selected capabilities differ from gitoxide's |
| tests/protocol/command.rs | v1::fetch::default_features::it_chooses_the_best_multi_ack_and_sideband | not applicable | bgit uses v0/v1 without multi_ack (net/proto.blood:434, NOTES.md "Differences from git"); it does not choose multi_ack_detailed |
| tests/protocol/command.rs | v2::fetch::default_features::all_features | not applicable | gitoxide Command::Fetch.default_features API; bgit's v2 fetch sends thin-pack, ofs-delta (tested by `net_tests.blood: "a version 2 server"` sent bytes) |
| tests/protocol/command.rs | v2::fetch::initial_arguments::for_all_features | not applicable | gitoxide initial_v2_arguments API; bgit's v2 fetch arguments are tested by `net_tests.blood: "a version 2 server"` sent bytes |
| tests/protocol/command.rs | v2::ls_refs::default_features::default_as_there_are_no_features | not applicable | gitoxide Command::LsRefs feature selection API |
| tests/protocol/command.rs | v2::ls_refs::validate::ref_prefixes_can_always_be_used | not applicable | gitoxide argument validation API |
| tests/protocol/command.rs | v2::ls_refs::validate::unknown_argument | not applicable | gitoxide argument validation API |
| tests/protocol/command.rs | v2::ls_refs::validate::unknown_feature | not applicable | gitoxide argument validation API |
| tests/protocol/fetch/ref_map.rs | from_refs::malformed_object_format_retains_its_source | not applicable | Rust error chain: Utf8Error retained for malformed object-format capability |
| tests/protocol/fetch/ref_map.rs | from_refs::missing_object_format_defaults_to_sha1 | covered | `net_tests.blood: "a version 2 server"` uses SHA-1 without naming it; `"errors of a server"` tests a v2 server with no refs but object-format |
| tests/protocol/fetch/ref_map.rs | from_refs::sha1_capability_is_honored | covered | `net_tests.blood: "servers with SHA-256"` checks both SHA-1 and SHA-256 advertisements with `t.advert.hash` and `t.advert.suits` |
| tests/protocol/fetch/ref_map.rs | from_refs::sha256_capability_is_honored | covered | `net_tests.blood: "servers with SHA-256"` checks SHA-256 `object-format=sha256` and `t.advert.suits(.Sha256)` |
| tests/protocol/fetch/ref_map.rs | from_refs::unborn_refs_keep_typed_absence_through_name_matching | covered | `suite/serve` wire: "empty ls" sends ls-refs with `unborn` to an empty repository and compares git's and bgit's answer (line 279) |
| tests/protocol/fetch/ref_map.rs | from_refs::unknown_object_format_errors | covered | `net_tests.blood: "servers with SHA-256"` feeds `object-format=sha512` and other wrong formats to `ls_remote` and checks they fail |
| tests/protocol/fetch/ref_map.rs | is_missing_required_mapping::is_false_if_an_explicit_mapping_exists | not applicable | gitoxide RefMap::is_missing_required_mapping helper; bgit's fetch uses plan.blood which reports mismatches differently |
| tests/protocol/fetch/ref_map.rs | is_missing_required_mapping::is_false_if_wildcards_are_the_only_unmatched_explicit_refspecs | not applicable | gitoxide RefMap::is_missing_required_mapping helper |
| tests/protocol/fetch/ref_map.rs | is_missing_required_mapping::is_true_if_only_implicit_mappings_exist_for_exact_refspecs | not applicable | gitoxide RefMap::is_missing_required_mapping helper |
| tests/protocol/fetch/ref_map.rs | is_missing_required_mapping::is_true_if_remote_refs_exist_but_nothing_mapped | not applicable | gitoxide RefMap::is_missing_required_mapping helper |
| tests/protocol/fetch/response.rs | missing_required_features_are_unsupported | not applicable | bgit works without multi_ack and side-band-64k for v0/v1 (net/proto.blood:434); it does not require these features |
| tests/protocol/remote_progress.rs | parse::a_message_we_dont_understand | not applicable | gitoxide RemoteProgress parser; bgit passes progress text through with `remote: ` prefix (net/pushing.blood:137-144); sideband 2 text is compared by `suite/serve` push (serve_equal of said) |
| tests/protocol/remote_progress.rs | parse::counting_objects_with_percentage | not applicable | gitoxide RemoteProgress parser; git also displays the text without parsing it |
| tests/protocol/remote_progress.rs | parse::enumerating_just_with_count | not applicable | gitoxide RemoteProgress parser; git also displays the text without parsing it |
