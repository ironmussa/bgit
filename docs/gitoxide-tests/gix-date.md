# Tests of gix-date

The tests of the crate `gix-date` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/time/baseline.rs | parse_compare_format | translated | `suite/pretty` whole and counting (its texts come from a script of gitoxide that asks git; ours ask git 2.98.0 themselves) |
| tests/time/format.rs | default | not applicable | a format of gitoxide's own (`Fri Nov 30 1973 …`), which git does not have |
| tests/time/format.rs | format_or_unix | not applicable | what gitoxide shows for a zone its library refuses; git shows a zone that is out of range as +0000: `suite/pretty` headers |
| tests/time/format.rs | git_default | covered | `suite/pretty` showing |
| tests/time/format.rs | git_rfc2822 | covered | `suite/pretty` showing |
| tests/time/format.rs | iso8601 | covered | `suite/pretty` showing |
| tests/time/format.rs | iso8601_strict | covered | `suite/pretty` showing |
| tests/time/format.rs | jiff_zoned_datetime_roundtrip | not applicable | goes there and back through the Rust library `jiff` |
| tests/time/format.rs | raw | covered | `suite/pretty` showing |
| tests/time/format.rs | rfc2822 | covered | `suite/pretty` showing |
| tests/time/format.rs | short | covered | `suite/pretty` showing |
| tests/time/format.rs | unix | covered | `suite/pretty` showing |
| tests/time/main.rs | is_set | not applicable | a method that tells whether a Rust value is the default one |
| tests/time/main.rs | write_to::invalid | not applicable | a Rust value with a zone of 100 hours; bgit takes no zone from 24 hours on. What a header with one shows: `suite/pretty` headers (`+10030`) |
| tests/time/main.rs | write_to::max | translated | `suite/pretty` headers |
| tests/time/main.rs | write_to::min | translated | `suite/pretty` headers |
| tests/time/main.rs | write_to::valid_roundtrips | translated | `suite/pretty` headers |
| tests/time/parse/compact_iso8601.rs | full_format | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | hour_minute_only | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | hour_minute_with_colon | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | hour_minute_with_colon_timezone | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | hour_minute_with_compact_timezone | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | hour_minute_with_positive_timezone | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | hour_only | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | hour_only_with_timezone | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | with_colons_in_time | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | with_space_before_timezone | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | with_subseconds_colon_time | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | with_subseconds_ignored | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | with_subseconds_no_timezone | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/compact_iso8601.rs | with_timezone | translated | `suite/pretty` whole (`20110906T…`) |
| tests/time/parse/correctness.rs | adjacent_count_unit_pairs_are_complete_operations | translated | `suite/pretty` counting |
| tests/time/parse/correctness.rs | calendar_subtraction_stays_in_the_target_month | translated | `suite/pretty` counting |
| tests/time/parse/correctness.rs | clocks_are_not_erased_by_today_or_confused_with_fractional_counts | translated | `suite/pretty` counting |
| tests/time/parse/correctness.rs | explicit_offsets_are_never_unset_sentinels | translated | `suite/pretty` whole (`-0001`) |
| tests/time/parse/correctness.rs | invalid_calendar_dates_meridians_and_future_directions_are_rejected | translated | `suite/pretty` whole and counting; git takes most of them |
| tests/time/parse/correctness.rs | signed_epochs_are_exact_and_reference_free | translated | `suite/pretty` whole (`@-1000`, `-1000 +0100`) |
| tests/time/parse/correctness.rs | textual_and_numeric_years_share_a_complete_pivot_and_literal_years | translated | `suite/pretty` whole |
| tests/time/parse/correctness.rs | weekdays_use_the_updated_calendar_and_keep_the_local_clock | translated | `suite/pretty` counting |
| tests/time/parse/correctness.rs | zero_and_zero_padded_counts_are_numbers | translated | `suite/pretty` counting |
| tests/time/parse/flexible_offset.rs | a_relative_date_keeps_the_offset_of_the_time_it_is_relative_to | not applicable | a zone of 25 hours for the present, which only the Rust library has; a vague date has no zone in git |
| tests/time/parse/flexible_offset.rs | colon_separated_offset | translated | `suite/pretty` whole |
| tests/time/parse/flexible_offset.rs | fifteen_minute_offset | translated | `suite/pretty` whole |
| tests/time/parse/flexible_offset.rs | malformed_numeric_offsets_cannot_turn_into_local_or_unsigned_zones | translated | `suite/pretty` whole |
| tests/time/parse/flexible_offset.rs | numeric_dates_without_offsets_use_the_reference_timezone | translated | `suite/pretty` whole |
| tests/time/parse/flexible_offset.rs | offsets_preserve_jiffs_range_and_precision | translated | `suite/pretty` whole |
| tests/time/parse/flexible_offset.rs | relative_adjustments_keep_an_explicit_calendar_offset | translated | `suite/pretty` counting |
| tests/time/parse/flexible_offset.rs | short_date_offsets_keep_the_inherited_clock_with_weekday_labels | translated | `suite/pretty` counting and whole |
| tests/time/parse/flexible_offset.rs | timezone_inference_preserves_jiffs_timestamp_range | translated | `suite/pretty` whole |
| tests/time/parse/flexible_offset.rs | two_digit_hour_offset | translated | `suite/pretty` whole |
| tests/time/parse/flexible_offset.rs | z_suffix_for_utc | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | absolute_tokens_follow_gits_component_and_offset_rules | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | bad_raw | translated | `suite/pretty` headers and whole |
| tests/time/parse/mod.rs | calendar_and_clock_context_preserve_offsets | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | complete_dates_keep_their_offset_before_relative_fallback | translated | `suite/pretty` counting |
| tests/time/parse/mod.rs | date_only_conversion_errors_retain_their_cause | not applicable | what a Rust error holds; the dates themselves: `suite/pretty` whole (`9999-12-31`) |
| tests/time/parse/mod.rs | double_negation_in_offset | translated | `suite/pretty` headers (`--700`) |
| tests/time/parse/mod.rs | from_str_errors_are_classified_and_retain_input | not applicable | what a Rust error holds; that such texts are refused: `suite/pretty` whole |
| tests/time/parse/mod.rs | fuzz::artifact_inputs_can_be_parsed_without_panicking | translated | `suite/pretty` counting and whole (texts with characters gone, doubled or changed) |
| tests/time/parse/mod.rs | fuzz::invalid_but_does_not_cause_panic | translated | `suite/pretty` counting and whole (texts with characters gone, doubled or changed) |
| tests/time/parse/mod.rs | fuzz::reproduce_1979 | translated | `suite/pretty` counting and whole (texts with characters gone, doubled or changed) |
| tests/time/parse/mod.rs | git_default | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | git_rfc2822 | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | header_ignores_fields_after_the_first_timezone | translated | `suite/pretty` headers |
| tests/time/parse/mod.rs | invalid_dates_can_be_produced_without_current_time | not applicable | the text of an error of gitoxide's own |
| tests/time/parse/mod.rs | iso8601_dots::basic | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | legacy_rfc2822_year_keeps_the_calendar_and_zone | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | malformed_raw_dates_cannot_be_reinterpreted_as_calendar_fields | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | named_timezones_do_not_change_relative_or_raw_inputs | translated | `suite/pretty` counting and whole |
| tests/time/parse/mod.rs | named_zones_can_touch_a_clock | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | numeric_dates::date_only_dotted_and_slashed_dates_parse_like_git | translated | `suite/pretty` counting |
| tests/time/parse/mod.rs | numeric_dates::four_digit_years_keep_existing_interpretation | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | numeric_dates::separator_preference_fallback_and_year_first | translated | `suite/pretty` counting and whole |
| tests/time/parse/mod.rs | numeric_dates::short_year_mapping_is_value_based | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | numeric_dates::spelling_determines_calendar_order_in_both_scans | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | numeric_dates::unsupported_years_and_malformed_dates_are_rejected | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | obsolete_rfc2822_zones_are_explicitly_utc | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | parse_errors_retain_original_input | not applicable | what a Rust error holds; that such texts are refused: `suite/pretty` whole |
| tests/time/parse/mod.rs | parse_header_is_not_too_lenient | translated | `suite/pretty` headers |
| tests/time/parse/mod.rs | raw | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | rfc2822 | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | rfc2822_folding_preserves_the_time_and_offset | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | short | translated | `suite/pretty` counting |
| tests/time/parse/mod.rs | short_dates_use_target_rules_and_preserve_the_local_clock | translated | `suite/pretty` counting |
| tests/time/parse/mod.rs | short_rfc2822_years_use_the_same_pivot_with_comments_and_whitespace | translated | `suite/pretty` counting |
| tests/time/parse/mod.rs | signed_iso_years_are_calendar_fields | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | subsecond_precision::fractions_are_validated_before_discarding | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | subsecond_precision::iso8601_with_subseconds | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_date_comments_do_not_supply_calendar_fields | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_dates::absolute_textual_dates_allow_missing_or_reordered_timezones | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_dates::complete_layouts_ordinals_and_offsets | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_dates::incomplete_or_malformed_dates_are_not_absolute | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_dates::iso_end_of_day_is_normalized | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_dates::local_textual_dates_preserve_the_inferred_offset | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_dates::month_names_accept_case_insensitive_prefixes | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_dates::numeric_iso_end_of_day_is_normalized | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | textual_dates::two_digit_textual_years_use_a_complete_pivot | translated | `suite/pretty` whole |
| tests/time/parse/mod.rs | time_without_offset_defaults_to_utc_without_reference | translated | `suite/pretty` whole; git takes the user's zone |
| tests/time/parse/relative.rs | am_pm_adjustments_use_local_clock_components | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | annotated_iso_dates_do_not_reach_relative_guessing | translated | `suite/pretty` counting and whole |
| tests/time/parse/relative.rs | attached_relative_words_and_iso_clocks_keep_the_calendar | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | clock_assignments_clear_fractional_seconds | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | counted_weekdays_require_now_and_check_overflow | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | counted_weekdays_use_the_local_weekday | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | delimited_numeric_dates_are_absolute_not_relative_guesses | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | explicit_clocks_replace_named_clocks_without_rewinding_the_day | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | fractional_clock_suffixes_do_not_become_calendar_days | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | large_offsets | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | large_offsets_do_not_panic | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | long_spelled_count_sequences_keep_the_first_count | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | months_and_years_constrain_month_ends | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | named::now | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | named::now_case_insensitive | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | named::today | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | named::yesterday | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | named_clocks_compose_with_durations_and_calendar_weekdays | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | named_clocks_use_the_reference_timezone | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | never_resets_to_the_unix_epoch | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | never_uses_the_local_epoch_calendar_and_historical_offset | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | normalization_preserves_the_requested_local_clock | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | numeric_calendar_fields_compose_with_relative_clocks_and_counts | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | numeric_clocks_check_component_and_timestamp_ranges | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | numeric_clocks_keep_the_local_date_and_token_boundaries | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | offset_leading_to_before_unix_epoch_can_be_represented | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | padded_weekday_counts_match_unpadded_counts | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | pending_numbers_fill_calendar_fields_and_units | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | punctuation_between_relative_counts_and_units | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | relative_month_names_accept_prefixes_and_attached_days | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | relative_punctuation_keeps_counts_and_clock_words | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | seconds_followed_by_a_unit_are_counts_even_at_the_epoch_threshold | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | short_dates_keep_explicit_weekday_counts | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | textual_month_fragments_infer_missing_calendar_fields | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | textual_month_inference_uses_local_calendar_fields | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | the_timezone_of_now_controls_calendar_arithmetic | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | today_preserves_explicit_clocks_and_the_accumulated_date | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | today_uses_local_midnight | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | various | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | various_examples | translated | `suite/pretty` counting |
| tests/time/parse/relative.rs | weekday_selection_and_fixed_duration_days_have_distinct_dst_semantics | translated | `suite/pretty` counting |
