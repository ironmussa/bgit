# Tests of gix-transport

The tests of the crate `gix-transport` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/client/blocking_io/file.rs | tests::local::fallback_command_prefers_the_core_dir_program_and_can_always_run_git_itself | not applicable | Rust: detecting git's core_dir_program path from the file system |
| src/client/blocking_io/file.rs | tests::ssh::connect::ambiguous_host_disallowed | covered | `suite/net` ssh: "option-like host" and "option-like host, scp" (lines 435-436) |
| src/client/blocking_io/file.rs | tests::ssh::connect::path | covered | `suite/net` ssh: "scp" and "url" (lines 420-421) test SSH paths with ~, relative, absolute |
| src/client/blocking_io/file.rs | tests::ssh::connect::remote_command_preserves_shell_quoting_in_one_argument | covered | `suite/net` ssh: "quoting" (line 422) compares the SSH command line with git |
| src/client/blocking_io/file.rs | tests::ssh::connect::upload_pack_invocation_preserves_scp_like_path_distinction | covered | `suite/net` ssh: "scp" (line 420) compares paths in scp-style and SSH-URL forms |
| src/client/blocking_io/http/curl/remote.rs | absolute_location_tests::keeps_absolute_locations | covered | `suite/net` http: "redirect" and "two redirects" (lines 492-493) test absolute path redirects |
| src/client/blocking_io/http/curl/remote.rs | absolute_location_tests::keeps_percent_encoded_non_separators_in_relative_locations | translated | `suite/net` http: "percent-encoded redirect" clones through a redirect with `%61` in the path |
| src/client/blocking_io/http/curl/remote.rs | absolute_location_tests::keeps_percent_encoded_separators_in_relative_locations | translated | `suite/http` logins: "%2F in a redirect stays as it is" looks at the path that is asked for next |
| src/client/blocking_io/http/curl/remote.rs | absolute_location_tests::resolves_query_only_locations_against_the_request_path | not applicable | a query-only redirect (`?q`) does not occur in git's HTTP protocol; the path determines the content |
| src/client/blocking_io/http/curl/remote.rs | absolute_location_tests::resolves_relative_locations_from_the_request_directory | translated | `suite/net` http: "relative redirect" clones through a relative `../../../plain/` redirect |
| src/client/blocking_io/http/curl/remote.rs | absolute_location_tests::resolves_root_relative_locations | covered | `suite/net` http: "redirect" (line 492) uses root-relative `/plain/$q` redirect |
| src/client/blocking_io/http/curl/remote.rs | absolute_location_tests::uses_request_scheme_for_scheme_relative_locations | translated | `suite/net` http: "scheme-relative redirect" clones through a `//host:port/plain/` redirect |
| src/client/blocking_io/http/curl/remote.rs | authentication_tests::http_statuses_are_classified_conservatively | not applicable | curl-specific: HTTP status code to Rust enum mapping |
| src/client/blocking_io/http/curl/remote.rs | authentication_tests::only_current_challenges_are_collected_and_continuations_are_unfolded | not applicable | curl-specific: WWW-Authenticate header collection and continuation unfolding |
| src/client/blocking_io/http/curl/remote.rs | resolve_location_path_tests::keeps_root_relative_locations_rooted_and_normalized | covered | `suite/net` http: "redirect" uses root-relative redirect |
| src/client/blocking_io/http/curl/remote.rs | resolve_location_path_tests::replaces_fragment_only_locations_on_the_request_path | not applicable | a fragment-only redirect (`#f`) does not occur in git's HTTP protocol; fragments are not sent to the server |
| src/client/blocking_io/http/curl/remote.rs | resolve_location_path_tests::replaces_query_only_locations_on_the_request_path | not applicable | a query-only redirect does not occur in git's HTTP protocol; the path determines the content |
| src/client/blocking_io/http/curl/remote.rs | resolve_location_path_tests::resolves_relative_locations_from_the_request_directory | translated | `suite/net` http: "relative redirect" clones through a relative redirect |
| src/client/blocking_io/http/curl/remote.rs | resolve_location_path_tests::strips_request_query_before_resolving_relative_locations | translated | `suite/net` http: "relative redirect" resolves `../../../plain/` from a URL with a query string |
| src/client/blocking_io/http/curl/remote.rs | tests::aborted_uploads_preserve_the_callback_error | not applicable | curl-specific: callback error preservation on aborted upload |
| src/client/blocking_io/http/curl/remote.rs | tests::failed_download_writes_preserve_the_pipe_error | not applicable | curl-specific: pipe error preservation on failed download |
| src/client/blocking_io/http/curl/remote.rs | tests::malformed_statuses_preserve_native_errors | not applicable | curl-specific: native error preservation for malformed HTTP status lines |
| src/client/blocking_io/http/mod.rs | tests::authentication_headers_refuse_cleartext | covered | `suite/http` logins: "nothing was sent" (line 130) checks that no Authorization header is sent before a 401 challenge, even over plain http |
| src/client/blocking_io/http/mod.rs | tests::backend_failures_remain_http_errors | not applicable | Rust error type: backend error wrapping as Http variant |
| src/client/blocking_io/http/redirect.rs | tests::base_url_allows_cross_authority_redirects_if_the_tail_matches | covered | `suite/http` other servers: redirect to another server with `other=PORT` (line 221) |
| src/client/blocking_io/http/redirect.rs | tests::base_url_allows_same_host_scheme_upgrade | not applicable | bgit refuses https without `bgit.unauditedTls=true` (NOTES.md); a redirect from http to https fails with "unsupported: https", tested by `suite/net` http: "redirhttps" (line 502) |
| src/client/blocking_io/http/redirect.rs | tests::base_url_complete | covered | `suite/net` http: "two redirects" (line 493) resolves absolute URL redirect |
| src/client/blocking_io/http/redirect.rs | tests::base_url_rejects_authority_changes | covered | `suite/http` https: "no way back to http" (line 368-369) |
| src/client/blocking_io/http/redirect.rs | tests::can_reuse_credentials_complete | covered | `suite/http` other servers: credentials lost on redirect to another server (lines 221-228); logins: "push with a login" reuses credentials to the same server (line 148) |
| src/client/blocking_io/http/redirect.rs | tests::rejected_redirects_remain_unclassified | not applicable | Rust error classification: rejected redirects have no error class |
| src/client/blocking_io/http/redirect.rs | tests::swap_tails_complete | translated | `suite/net` http: "redirect" and "two redirects" prove that the base URL is updated correctly after a redirect |
| src/client/blocking_io/http/reqwest/remote.rs | tests::http_proxy_default_port_matches_curl | not applicable | reqwest-specific: default proxy port |
| src/client/blocking_io/ssh/tests.rs | build_client_feature_check_command::bracketed_option_like_hosts_are_rejected_even_with_user | not applicable | gitoxide-specific: SSH -G feature probe command |
| src/client/blocking_io/ssh/tests.rs | build_client_feature_check_command::ipv6_destinations_have_no_brackets_user_or_port | not applicable | gitoxide-specific: SSH -G feature probe command |
| src/client/blocking_io/ssh/tests.rs | options::ssh_command::command_field_determines_ssh_command | not applicable | gitoxide Options struct SSH command field priority |
| src/client/blocking_io/ssh/tests.rs | options::ssh_command::kind_serves_as_fallback | not applicable | gitoxide Options struct kind-to-exe fallback |
| src/client/blocking_io/ssh/tests.rs | options::ssh_command::no_field_means_ssh | not applicable | gitoxide Options struct default to "ssh" |
| src/client/blocking_io/ssh/tests.rs | program_kind::from_os_str::known_variants_are_derived_from_basename | not applicable | gitoxide ProgramKind detection from filesystem path basename |
| src/client/blocking_io/ssh/tests.rs | program_kind::from_os_str::ssh_disguised_within_a_script_cannot_be_detected_due_to_invocation_with_dash_g | not applicable | gitoxide ProgramKind detection with spaces in command |
| src/client/blocking_io/ssh/tests.rs | program_kind::from_os_str::unknown_variants_fallback_to_simple | not applicable | gitoxide ProgramKind fallback to Simple |
| src/client/blocking_io/ssh/tests.rs | program_kind::line_to_err::all | not applicable | gitoxide SSH error message parsing into Rust ErrorKind |
| src/client/blocking_io/ssh/tests.rs | program_kind::line_to_err::tortoiseplink_putty_plink | not applicable | gitoxide PuTTY error message parsing |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ambiguous_host_is_allowed_with_user_explicit_ssh | translated | `suite/net` ssh: "user at option-like host" with `ssh://me@-oProxy` |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ambiguous_host_is_allowed_with_user_implicit_ssh | translated | `suite/net` ssh: "user at option-like host, scp" with `me@-oProxy:path` |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ambiguous_host_is_disallowed_without_user | covered | `suite/net` ssh: "option-like host" (line 435) |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ambiguous_user_and_host_remain_disallowed_together_explicit_ssh | translated | `suite/net` ssh: "both option-like" with `ssh://-a@-b` |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ambiguous_user_and_host_remain_disallowed_together_implicit_ssh | translated | `suite/net` ssh: "both option-like, scp" with `-a@-b:path` |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ambiguous_user_is_disallowed_explicit_ssh | translated | `suite/net` ssh: "option-like user" with `ssh://-arg@host` |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ambiguous_user_is_disallowed_implicit_ssh | translated | `suite/net` ssh: "option-like user, scp" with `-arg@host:path` |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::bracketed_option_like_hosts_cannot_hide_options | translated | `suite/net` ssh: "bracketed option-like host" with `[-oProxyCommand=x]:path` |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::disallow_shell_is_honored | not applicable | gitoxide disallow_shell option |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::manually_assigned_bracketed_hosts_are_stripped_for_all_variants | covered | `suite/net` ssh: "ipv6" (line 431) clones through `ssh://[::1]:22`, verifying brackets are stripped |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::port_for_all | not applicable | Windows SSH programs: TortoisePlink, Plink, Putty port passing |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::simple_cannot_handle_any_arguments | not applicable | gitoxide ProgramKind::Simple |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ssh | covered | `suite/net` ssh: "scp", "url", "port", "ipv6" (lines 420-431) compare SSH command line with git |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::ssh_env_v2 | covered | `suite/net` ssh cases use v2 protocol; GIT_PROTOCOL=version=2 is set implicitly |
| src/client/blocking_io/ssh/tests.rs | program_kind::prepare_invocation::tortoise_plink_has_batch_command | not applicable | Windows SSH program: TortoisePlink -batch flag |
| src/client/git/mod.rs | message::tests::carriage_returns_are_allowed_like_in_git | not applicable | bgit does not support git:// (net/wire.blood:120); the refusal is tested by `suite/net` url: "git://h/p" (line 456) |
| src/client/git/mod.rs | message::tests::version_1_without_host_and_version | not applicable | bgit does not support git:// (net/wire.blood:120); the refusal is tested by `suite/net` url: "git://h/p" (line 456) |
| src/client/git/mod.rs | message::tests::version_2_without_host_and_version | not applicable | bgit does not support git:// (net/wire.blood:120); the refusal is tested by `suite/net` url: "git://h/p" (line 456) |
| src/client/git/mod.rs | message::tests::version_2_without_host_and_version_and_extra_parameters | not applicable | bgit does not support git:// (net/wire.blood:120); the refusal is tested by `suite/net` url: "git://h/p" (line 456) |
| src/client/git/mod.rs | message::tests::with_host_with_port | not applicable | bgit does not support git:// (net/wire.blood:120); the refusal is tested by `suite/net` url: "git://h/p" (line 456) |
| src/client/git/mod.rs | message::tests::with_host_without_port | not applicable | bgit does not support git:// (net/wire.blood:120); the refusal is tested by `suite/net` url: "git://h/p" (line 456) |
| src/client/git/mod.rs | message::tests::with_host_without_port_and_extra_parameters | not applicable | bgit does not support git:// (net/wire.blood:120); the refusal is tested by `suite/net` url: "git://h/p" (line 456) |
| src/client/git/mod.rs | message::tests::with_strange_host_and_port | not applicable | bgit does not support git:// (net/wire.blood:120); the refusal is tested by `suite/net` url: "git://h/p" (line 456) |
| src/client/non_io_types.rs | error::tests::authentication_and_unsupported_errors_preserve_recovery_meaning | not applicable | Rust error classification: AuthenticationRequired and UnsupportedProtocolVersion |
| src/client/non_io_types.rs | error::tests::custom_errors_expose_classifications | not applicable | Rust error classification: AmbiguousPath, ExpectedLine, ExpectedDataLine |
| src/client/non_io_types.rs | error::tests::http_keeps_retryable_sources | not applicable | Rust error classification: HTTP error retry policy and source chain |
| src/client/non_io_types.rs | error::tests::io_classification_is_independent_of_conversion | not applicable | Rust error classification: I/O ErrorKind retry policy through Error::from |
| tests/blocking-transport-http-curl-rust-tls.rs | ca_bundle_verifies_the_server_and_key_exchange_is_post_quantum | not applicable | Rust TLS library: post-quantum key exchange specifics |
| tests/blocking-transport-http-curl-rust-tls.rs | classical_only_server_negotiates_secp384r1_without_hello_retry_request | not applicable | Rust TLS library: secp384r1 negotiation specifics |
| tests/blocking-transport-http-curl-rust-tls.rs | the_platform_store_rejects_an_untrusted_https_proxy_even_with_a_ca_bundle | not applicable | bgit says "Unsupported: proxies over https and SOCKS" (NOTES.md); the refusal is tested by `net_tests.blood: "proxies"` which rejects `socks5://` and `https://` proxy URLs |
| tests/blocking-transport-http-curl-rust-tls.rs | without_ca_bundle_the_platform_store_rejects_an_untrusted_server | covered | `suite/http` https: refuses unknown CA, self-signed, expired (lines 347-358) |
| tests/blocking-transport-http-reqwest.rs | client_configuration_is_lazy_retained_on_restart_and_cached | not applicable | reqwest-specific: client configuration caching and restart |
| tests/blocking-transport-http-reqwest.rs | cross_authority_redirects_are_not_followed_without_matching_tail | covered | `suite/http` other servers: redirect to another server with `other=PORT` (line 221); `suite/net` http: "redirodd" fails when tail does not match |
| tests/blocking-transport-http-reqwest.rs | cross_authority_redirects_do_not_reapply_client_default_credentials | covered | `suite/http` other servers: redirect to another server loses login and extraHeader (lines 221-224) |
| tests/blocking-transport-http-reqwest.rs | redirects_are_not_followed_with_configure_request_hook | not applicable | reqwest-specific: request hook blocking redirects |
| tests/blocking-transport-http-reqwest.rs | redirects_honor_the_client_referer_setting | not applicable | reqwest-specific: referer header on redirect |
| tests/blocking-transport-http-reqwest.rs | redirects_share_the_client_timeout_budget | not applicable | reqwest-specific: timeout budget shared across redirects |
| tests/blocking-transport-http-reqwest.rs | relative_redirects_normalize_the_updated_base_url | translated | `suite/net` http: "relative redirect" normalizes `../../../plain/` to `/plain/` |
| tests/blocking-transport-http-reqwest.rs | request_failure_without_status_preserves_error_source | not applicable | reqwest-specific: error source preservation |
| tests/blocking-transport-http-reqwest.rs | url_credentials_are_sensitive_in_request_hooks | not applicable | reqwest-specific: credential sensitivity in request hooks |
| tests/client/blocking_io/http/mod.rs | authentication_challenges_are_preserved_per_response | covered | `suite/http` logins: "a login waits for the question" (line 134) and "two tries at most" (line 137) verify the 401 challenge/response flow |
| tests/client/blocking_io/http/mod.rs | chained_relative_redirected_unauthorized_handshake_updates_url_from_previous_hop | translated | `suite/http` logins: "redirect then login" clones through `moved+auth` (301 redirect then 401 challenge on the new URL) |
| tests/client/blocking_io/http/mod.rs | check_content_type_is_case_insensitive | translated | `suite/net` http: "content-type case" clones through a server that sends `CONTENT-TYPE` (uppercase) |
| tests/client/blocking_io/http/mod.rs | clone_v1 | covered | `suite/net` http: "no version 2" (line 488) clones over HTTP v1 |
| tests/client/blocking_io/http/mod.rs | handshake_and_lsrefs_and_fetch_v2 | covered | `suite/net` http: "plain" (line 488) and fetch (lines 535+) use v2 by default |
| tests/client/blocking_io/http/mod.rs | handshake_and_lsrefs_and_fetch_v2_googlesource | not applicable | Google Source specific: non-standard service announcement in query string |
| tests/client/blocking_io/http/mod.rs | handshake_and_lsrefs_and_fetch_v2_service_announced | covered | `suite/net` http: "plain" (line 488) includes service announcement in v2 |
| tests/client/blocking_io/http/mod.rs | handshake_v1 | covered | `suite/net` http: "no version 2" (line 488) |
| tests/client/blocking_io/http/mod.rs | handshake_v2_surfaces_sha256_object_format | covered | `net_tests.blood: "servers with SHA-256"` |
| tests/client/blocking_io/http/mod.rs | http_authentication_error_can_be_differentiated_and_credentials_are_transmitted | covered | `suite/http` logins: wrong login → "Authentication failed" (lines 135-137) |
| tests/client/blocking_io/http/mod.rs | http_authtype_credentials_are_transmitted_in_get_and_post | translated | `suite/http` helpers: "token, good" and "token, wrong" compare what the helper is asked and what is sent with git |
| tests/client/blocking_io/http/mod.rs | http_authtype_rejects_invalid_header_values | translated | `suite/http` helpers: "token, return" and "token, control" see that nothing is sent; git 2.98.0 sends both |
| tests/client/blocking_io/http/mod.rs | http_credentials_are_picked_up_from_url | covered | `suite/http` logins: login from URL (lines 131-132) |
| tests/client/blocking_io/http/mod.rs | http_error_results_in_observable_error | covered | `suite/net` http: "notfound" and "badtype" (line 495) |
| tests/client/blocking_io/http/mod.rs | http_status_500_is_communicated_via_special_io_error | translated | `suite/net` http: "err500" clone fails with exit 128 |
| tests/client/blocking_io/http/mod.rs | http_statuses_distinguish_authentication_authorization_and_capabilities | translated | `suite/http` logins: "forbidden is not auth" and "403 is different from 401" with the `forbidden` flag |
| tests/client/blocking_io/http/mod.rs | http_will_use_pipelining | not applicable | gitoxide HTTP pipelining flag |
| tests/client/blocking_io/http/mod.rs | next_request_rejects_an_unread_response_body | not applicable | gitoxide request sequencing constraint |
| tests/client/blocking_io/http/mod.rs | proxy_rejects_encoded_credentials | covered | `suite/serve` proxy: uses `http://al:p%3Aw@127.0.0.1:PORT` (line 563) with percent-encoded proxy credentials and checks they don't leak (line 601) |
| tests/client/blocking_io/http/mod.rs | redirected_post_does_not_forward_basic_auth_to_the_new_host | covered | `suite/http` other servers: redirect to another server loses login (lines 221-224) |
| tests/client/blocking_io/http/mod.rs | redirected_unauthorized_handshake_updates_url_before_returning | covered | `suite/http` other servers: "login after a redirect" (line 227) redirects to another server and asks for login at the new URL |
| tests/client/blocking_io/http/mod.rs | redirects_are_not_followed_with_configured_extra_headers | covered | `suite/http` other servers: redirect drops extraHeader (lines 221-224) |
| tests/client/blocking_io/http/mod.rs | relative_redirected_handshake_updates_url_before_returning | translated | `suite/net` http: "relative redirect" clones through a relative redirect, proving the URL is updated |
| tests/client/blocking_io/http/proxy.rs | ambient_proxy_environment_is_ignored_by_default | not applicable | gitoxide default; bgit reads proxy environment as git does |
| tests/client/blocking_io/http/proxy.rs | basic_proxy_credentials_do_not_authenticate_the_origin | covered | `suite/serve` proxy: proxy with logins, credentials stay separate from origin |
| tests/client/blocking_io/http/proxy.rs | bypass_and_empty_proxy_use_direct_connection | covered | `suite/serve` proxy: no_proxy bypass |
| tests/client/blocking_io/http/proxy.rs | configured_proxy_and_empty_bypass_override_environment_snapshot | covered | `suite/serve` proxy: proxy by setting (http.proxy) |
| tests/client/blocking_io/http/proxy.rs | configured_proxy_is_used_for_get_and_post | covered | `suite/serve` proxy: configured proxy for GET and POST |
| tests/client/blocking_io/http/proxy.rs | curl_negotiate_proxy_auth_does_not_answer_digest | not applicable | curl-specific: proxy auth method negotiation (Digest) |
| tests/client/blocking_io/http/proxy.rs | curl_proxy_auth_method_missing_from_libcurl_is_tolerated | not applicable | curl-specific: missing auth method tolerance |
| tests/client/blocking_io/http/proxy.rs | curl_unavailable_http_proxy_auth_does_not_update_credentials | not applicable | curl-specific: unavailable proxy auth credential handling |
| tests/client/blocking_io/http/proxy.rs | environment_proxy_fallback_and_precedence | covered | `suite/serve` proxy: http_proxy, https_proxy, ALL_PROXY precedence |
| tests/client/blocking_io/http/proxy.rs | https_uses_connect_and_https_proxy_environment | covered | `suite/serve` proxy: CONNECT for https |
| tests/client/blocking_io/http/proxy.rs | proxy_authentication_survives_http_redirects_without_leaking_to_bypassed_origins | covered | `suite/serve` proxy: credentials don't leak (line 601); `suite/http` other servers: redirect to another server drops credentials (lines 221-228); both components verified independently |
| tests/client/blocking_io/http/proxy.rs | reconfiguration_changes_proxy | not applicable | gitoxide-specific: mid-stream proxy reconfiguration |
| tests/client/blocking_io/http/proxy.rs | redirects_use_the_backend_proxy_fallback_policy | not applicable | gitoxide-specific: backend proxy fallback policy on redirect; bgit's proxy decisions are based on git's rules (net/proxy.blood), tested by `suite/serve` proxy |
| tests/client/blocking_io/http/proxy.rs | reqwest_checks_proxy_errors_after_request_url_changes | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_defers_invalid_https_proxy_until_redirect | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_preserves_explicit_origin_authorization_with_url_credentials | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_proxy_credentials_come_from_helpers | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_proxy_redirects_preserve_post_body_rules | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_proxy_setup_errors_release_streamed_uploads | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_rebuilds_pooled_redirect_routes_when_bypass_changes | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_rejects_unsupported_proxy_configuration_on_every_attempt | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_reports_failed_proxy_erase_after_connect_rejection | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | reqwest_retires_connections_after_redirects_change_proxy | not applicable | reqwest-specific proxy behavior |
| tests/client/blocking_io/http/proxy.rs | socks5h_resolves_the_destination_at_the_proxy | not applicable | bgit says "Unsupported: proxies over https and SOCKS" (NOTES.md) |
| tests/client/blocking_io/http/proxy.rs | socks_alias_uses_socks4 | not applicable | bgit says "Unsupported: proxies over https and SOCKS" (NOTES.md) |
| tests/client/blocking_io/http/proxy.rs | socks_credentials_do_not_become_http_headers_after_redirects | not applicable | bgit says "Unsupported: proxies over https and SOCKS" (NOTES.md) |
| tests/client/blocking_io/http/proxy.rs | standalone_connector_can_opt_into_the_proxy_environment | not applicable | gitoxide-specific: standalone connector proxy opt-in API |
| tests/client/blocking_io/mod.rs | ssh_rejects_encoded_credentials_without_mutating_url | translated | `suite/net` ssh: "encoded password" with `ssh://me%3Ax:p%40ss@host` compares the SSH command line with git's |
| tests/client/blocking_io/mod.rs | ssh_username_password_credentials_update_or_clear_username | translated | `suite/net` ssh: "password in url" with `ssh://me:pw@host` compares the SSH command line with git's |
| tests/client/capabilities.rs | from_bytes | covered | `net_tests.blood: "a version 2 server"` and `"errors of a server"` test capability parsing |
| tests/client/capabilities.rs | from_bytes_with_sha256_object_format | covered | `net_tests.blood: "servers with SHA-256"` tests SHA-256 capability |
| tests/client/capabilities.rs | malformed_advertisements_are_corruption | covered | `net_tests.blood: "errors of a server"` tests malformed advertisements |
| tests/client/git.rs | connect::unavailable_http_backends_are_unsupported | not applicable | gitoxide HTTP backend availability detection |
