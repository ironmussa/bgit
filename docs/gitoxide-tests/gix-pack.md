# Tests of gix-pack

The tests of the crate `gix-pack` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

Where git's answer is no model, the suite asks only bgit; `PACKS_APART` in `suite/packs.blood` has the list:

- Deltas that need each other: git never ends (`cat-file`, `verify-pack`). bgit says that the object is damaged.
- The size of an object that cannot be read: git often tells the number that stands before it, or what was in its memory. bgit may refuse to, and in a list it says `missing`.
- A place behind the end of the pack, or sizes that never end: git stops in the middle of the list. bgit says `missing` and goes on.
- A pack that cannot be used: git lists its ids as missing in `--batch-all-objects`; bgit names the pack on standard error.
- A delta whose base is only in another pack: git does not find it. bgit does, and gives the right object.
- A damaged multi-pack-index: git ends, or believes it. bgit has to find what git finds without the file.
- Where git ends with 1 and bgit with 128, or the other way round, on something that both refuse, the suite asks no more than that both refuse.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/cache/delta/traverse/resolve.rs | tests::complete_traversal_rejects_bytes_past_the_stream_end | translated | `suite/packs` damaged: `plain, says too little`; `suite/indexpack` hand |
| src/cache/delta/traverse/resolve.rs | tests::traversal_accepts_forward_delta_bases | translated | `suite/packs` deltas: chains with the base last |
| src/cache/delta/traverse/resolve.rs | tests::traversal_accepts_reused_progress | not applicable | the progress reports of a Rust interface |
| src/cache/delta/traverse/resolve.rs | tests::traversal_buffer_can_be_reused | not applicable | a buffer that the caller gives; bgit's functions take none |
| src/cache/delta/traverse/resolve.rs | tests::traversal_parallelizes_children_of_one_root | not applicable | how work goes to the threads; the results with one and two threads: `suite/indexpack` |
| src/cache/delta/traverse/resolve.rs | tests::traversal_rejects_unreachable_delta_cycles | translated | `suite/packs` circles |
| src/cache/delta/traverse/resolve.rs | tests::traversal_resolves_children_lazily | not applicable | the order of the work inside of the library; the result is the same |
| src/cache/delta/traverse/resolve.rs | tests::tree_delta_workers_check_limits_before_reserving | not applicable | limits of memory that the caller sets; git's commands have none for this |
| src/cache/delta/traverse/resolve.rs | tests::tree_delta_workspace_limit_checks_both_growth_stages | not applicable | limits of memory that the caller sets; git's commands have none for this |
| src/cache/delta/traverse/resolve.rs | tests::tree_root_workspace_limit_checks_inflated_size_before_reserving | not applicable | limits of memory that the caller sets; git's commands have none for this |
| src/cache/delta/tree.rs | tests::allocation_failure_is_reported | not applicable | a list of the size of the address space, made in Rust; no input of git asks for it |
| src/cache/delta/tree.rs | tests::forward_ref_delta_parent_is_allowed | translated | `suite/packs` deltas: chains with the base last |
| src/cache/delta/tree.rs | tests::from_offsets_in_pack::duplicate_and_overlapping_offsets_are_rejected | translated | `suite/packs` damaged: `place in the middle`; indexes: `an id twice` |
| src/cache/delta/tree.rs | tests::from_offsets_in_pack::invalid_ofs_delta_base_distance_is_reported | translated | `suite/packs` damaged: `distance 0`, `base before the pack`, `base in the header` |
| src/cache/delta/tree.rs | tests::from_offsets_in_pack::ref_delta_resolver_error_is_propagated_unchanged | not applicable | the fault of a function that the caller gives |
| src/cache/delta/tree.rs | tests::from_offsets_in_pack::ref_delta_resolver_none_is_a_missing_base | translated | `suite/packs` deltas: `no base` |
| src/cache/delta/tree.rs | tests::from_offsets_in_pack::ref_delta_resolver_some_attaches_child_to_base | translated | `suite/packs` deltas: `base that is loose` |
| src/cache/delta/tree.rs | tests::from_offsets_in_pack::v1 | translated | `suite/packs` indexes: `version 1` |
| src/cache/delta/tree.rs | tests::from_offsets_in_pack::v2 | translated | `suite/packs` indexes: `sound` |
| src/cache/delta/tree.rs | tests::pack_end_must_follow_the_last_entry | translated | `suite/packs` damaged: `place of the sum`, `place behind the end` |
| src/cache/delta/tree.rs | tests::size::size_of_pack_tree_item | not applicable | the size of a Rust type in memory |
| src/cache/delta/tree.rs | tests::size::size_of_pack_verify_data_structure | not applicable | the size of a Rust type in memory |
| src/cache/delta/tree.rs | tests::unresolved_ref_delta_parent_is_corruption | translated | `suite/packs` deltas: `no base`, with `verify-pack` |
| src/cache/lru.rs | _static::tests::journey | not applicable | a cache that is kept in memory and shows in no result |
| src/cache/lru.rs | _static::tests::no_limit | not applicable | a cache that is kept in memory and shows in no result |
| src/data/delta.rs | tests::instructions_cannot_exceed_the_declared_result_size | translated | `suite/packs` damaged: `result longer than said`, `result shorter than said` |
| src/data/entry/decode.rs | tests::accepts_non_canonical_pack_entry_header_encoding | translated | `suite/packs` damaged: `head longer than it must be` |
| src/data/entry/decode.rs | tests::non_canonical_pack_entry_header_keeps_ofs_delta_base_offsets_correct | translated | `suite/packs` damaged: `delta with a head longer than it must be` |
| src/data/entry/decode.rs | tests::oversized_encoded_header_size_is_rejected | translated | `suite/packs` damaged: `size above 64 bits`, `head that never ends` |
| src/data/entry/header.rs | tests::leb64_encode_max_int | translated | `suite/packs` damaged: `distance of 64 bits`; the test `distances to a base` in `pack/pack_tests.blood` |
| src/data/entry/header.rs | tests::verified_base_pack_offset_rejects_the_pack_header | translated | `suite/packs` damaged: `distance 0`, `base in the header`, `base before the pack` |
| src/data/file/decode/entry.rs | tests::size_of_decode_entry_outcome | not applicable | the size of a Rust type in memory |
| src/data/file/decode/header.rs | tests::size_of_decode_entry_outcome | not applicable | the size of a Rust type in memory |
| src/index/access.rs | tests::lookup_bisects_when_the_interpolation_keys_match | translated | `suite/packs` indexes: `ids in heaps` |
| src/lib.rs | tests::exact_capacity_is_only_an_optimization | not applicable | how much memory is asked for at once |
| src/lib.rs | tests::traversal_metadata_allocation_failure_is_reported | not applicable | a list of the size of the address space, made in Rust; no input of git asks for it |
| tests/pack/bundle.rs | locate::blob | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/bundle.rs | locate::commit | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/bundle.rs | locate::locate_and_verify::all | translated | `suite/packs` deltas: every object of each pack, and `verify-pack` |
| tests/pack/bundle.rs | locate::tree | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/bundle.rs | write_to_directory::a_prepared_pack_aborts_on_keep_contention | covered | `suite/cli` stored: a `.keep` that is there stays as it is; that git goes on is what bgit does |
| tests/pack/bundle.rs | write_to_directory::a_prepared_pack_can_be_retried_after_index_installation_fails | not applicable | two steps of a Rust interface, prepare and publish; bgit and git have one |
| tests/pack/bundle.rs | write_to_directory::a_prepared_pack_stays_protected_until_the_publication_guard_is_dropped | not applicable | two steps of a Rust interface; the `.keep` of `--keep`: `suite/packs` stored |
| tests/pack/bundle.rs | write_to_directory::an_existing_keep_marker_is_preserved_and_not_owned_by_the_receiver | covered | `suite/cli` stored: a `.keep` that is there stays as it is |
| tests/pack/bundle.rs | write_to_directory::dropping_a_prepared_pack_discards_its_files | not applicable | two steps of a Rust interface; that a refused pack leaves nothing: `suite/packs` stored |
| tests/pack/bundle.rs | write_to_directory::eager_write_completes_thin_packs | covered | `suite/cli` stored: `--fix-thin`; more in `suite/packs` stored, `thin` |
| tests/pack/bundle.rs | write_to_directory::given_a_directory | translated | `suite/packs` stored: `small`, with names, modes and content of the files |
| tests/pack/bundle.rs | write_to_directory::immutable_bundle_permissions_match_git_after_umask | translated | `suite/packs` stored: `shared umask` with three masks |
| tests/pack/bundle.rs | write_to_directory::in_pack_ref_deltas_with_forward_references | translated | `suite/packs` stored: `bases behind` |
| tests/pack/bundle.rs | write_to_directory::many_small_objects_can_be_indexed_and_traversed | translated | `suite/packs` stored: `many`; 70,000 of them in `suite/indexpack` hand |
| tests/pack/bundle.rs | write_to_directory::preparation_keeps_only_the_verified_pack_bytes | translated | `suite/packs` stored: `junk behind`, which bgit refuses. git installs the pack and writes the rest to standard output |
| tests/pack/bundle.rs | write_to_directory::preparation_verifies_empty_packs | translated | `suite/packs` stored: `no objects`, which bgit refuses as not supported. git installs an empty pack, and gitoxide nothing |
| tests/pack/bundle.rs | write_to_directory::rewriting_a_pack_checks_for_cancellation_while_hashing | not applicable | a flag of the caller that stops the work |
| tests/pack/bundle.rs | write_to_directory::size_limits_abort_pack_ingestion | not applicable | limits of memory that the caller sets; git's own is `--max-input-size`, which bgit's `index-pack` refuses |
| tests/pack/bundle.rs | write_to_directory::unresolved_ref_delta_base_is_reported | translated | `suite/packs` stored: `thin, no base` |
| tests/pack/bundle.rs | write_to_directory::version_3_with_thin_pack_lookup | translated | `suite/packs` stored: `version 3` |
| tests/pack/bundle.rs | write_to_directory::without_providing_one | covered | `suite/indexpack`: the index of a pack that is only read, against git's |
| tests/pack/data/file.rs | decode_entry::blob_ofs_delta_single_link | translated | `suite/packs` deltas: `chain of 1` |
| tests/pack/data/file.rs | decode_entry::blob_ofs_delta_two_links | translated | `suite/packs` deltas: `chain of 2` |
| tests/pack/data/file.rs | decode_entry::cache_keys_are_stable_only_for_the_open_pack | not applicable | a cache that the caller gives |
| tests/pack/data/file.rs | decode_entry::commit | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/data/file.rs | decode_entry::decoding_a_delta_caches_its_full_and_intermediate_bases | not applicable | a cache that the caller gives |
| tests/pack/data/file.rs | decode_entry::workspace_budget_and_reuse | not applicable | limits of memory and buffers that the caller gives |
| tests/pack/data/file.rs | decompress_entry::blob | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/data/file.rs | decompress_entry::blob_with_two_chain_links | translated | `suite/packs` deltas: `chain of 2` |
| tests/pack/data/file.rs | decompress_entry::caller_provided_buffer_must_be_large_enough | not applicable | a buffer that the caller gives; bgit's functions take none |
| tests/pack/data/file.rs | decompress_entry::commit | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/data/file.rs | decompress_entry::decompress_into_caller_provided_buffer | not applicable | a buffer that the caller gives; bgit's functions take none |
| tests/pack/data/file.rs | decompress_entry::tree | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/data/file.rs | method::checksum | translated | `suite/packs` deltas: `verify-pack` of each pack |
| tests/pack/data/file.rs | method::interrupted_checksum_preserves_cancellation_and_io_source | not applicable | a flag of the caller that stops the work |
| tests/pack/data/file.rs | method::iter | covered | `suite/indexpack` hand: the entries of packs with all kinds; `verify-pack -v` in `suite/packs` |
| tests/pack/data/file.rs | method::verify_checksum | translated | `suite/packs` damaged: `damaged in the middle`, `pack cut in the sum`, with `verify-pack` |
| tests/pack/data/file.rs | method::verify_checksum_from_memory | not applicable | a pack held in memory instead of a file; the check is the same as in `verify_checksum` |
| tests/pack/data/file.rs | resolve_header::blob_ofs_delta_single_link | translated | `suite/packs` deltas: `chain of 1` |
| tests/pack/data/file.rs | resolve_header::blob_ofs_delta_two_links | translated | `suite/packs` deltas: `chain of 2` |
| tests/pack/data/file.rs | resolve_header::commit | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/data/file.rs | resolve_header::tree | translated | `suite/packs` deltas: `all kinds` |
| tests/pack/data/file.rs | unresolved_delta_base_is_not_found | translated | `suite/packs` deltas: `no base` |
| tests/pack/data/fuzzed.rs | artifact_inputs_can_be_opened_without_panicking | translated | `suite/packs` damaged. The files of gitoxide's fuzzer are not copied; the kinds of damage in them are made by hand |
| tests/pack/data/fuzzed.rs | impossible_object_count_is_rejected_before_decoding | translated | `suite/packs` damaged: `4 billion objects` |
| tests/pack/data/fuzzed.rs | invalid_ofs_delta_base_distance_is_reported_without_panicking | translated | `suite/packs` damaged: `distance 0`, `base before the pack`, `distance of 64 bits` |
| tests/pack/data/fuzzed.rs | malformed_delta_instruction_relocation_is_reported_without_panicking | translated | `suite/packs` damaged: `copy behind the base`, `text cut short` |
| tests/pack/data/fuzzed.rs | non_canonical_pack_entry_header_is_accepted | translated | `suite/packs` damaged: `head longer than it must be` |
| tests/pack/data/fuzzed.rs | out_of_bounds_entry_data_offset_is_reported_without_panicking | translated | `suite/packs` damaged: `place far behind`, `place of 64 bits` |
| tests/pack/data/fuzzed.rs | overlong_delta_header_size_is_reported_without_panicking | translated | `suite/packs` damaged: `sizes that never end` |
| tests/pack/data/fuzzed.rs | oversized_declared_object_size_is_reported_without_panicking | translated | `suite/packs` damaged: `size of 1 EB` |
| tests/pack/data/fuzzed.rs | oversized_pack_entry_header_is_reported_without_panicking | translated | `suite/packs` damaged: `head that never ends` |
| tests/pack/data/fuzzed.rs | runaway_delta_chain_is_reported_without_panicking | translated | `suite/packs` circles |
| tests/pack/data/fuzzed.rs | short_delta_application_is_reported_without_panicking | translated | `suite/packs` damaged: `result shorter than said` |
| tests/pack/data/fuzzed.rs | truncated_ref_delta_metadata_is_reported_without_panicking | translated | `suite/packs` damaged: `id of the base cut short` |
| tests/pack/data/header.rs | encode_decode_roundtrip | covered | `suite/indexpack` hand: headers with versions 2 and 3 and many counts |
| tests/pack/data/header.rs | unsupported_version_is_not_invalid_input_or_corruption | translated | `suite/packs` damaged: `version 4`, `version 0`. The words of gitoxide's error are its own |
| tests/pack/data/input.rs | entries_to_bytes::eager_write_error_ends_the_batch_without_polling_input_again | not applicable | the fault of a writer that the caller gives |
| tests/pack/data/input.rs | entries_to_bytes::empty_pack_finalization_error_is_yielded_once | not applicable | the fault of a writer that the caller gives |
| tests/pack/data/input.rs | lookup_ref_delta_objects::deltas_point_to_their_bases_after_many_size_changes | translated | `suite/packs` stored: `thin, two bases` |
| tests/pack/data/input.rs | lookup_ref_delta_objects::inner_errors_are_passed_on | not applicable | the fault of an iterator that the caller gives |
| tests/pack/data/input.rs | lookup_ref_delta_objects::invalid_ofs_delta_base_distance_is_reported_after_base_insertion | translated | `suite/packs` stored: `thin, distance 0 behind a base` |
| tests/pack/data/input.rs | lookup_ref_delta_objects::missing_bases_are_left_for_in_pack_resolution | translated | `suite/packs` stored: `bases behind`, `thin, one base is missing` |
| tests/pack/data/input.rs | lookup_ref_delta_objects::null_ids_are_looked_up_like_any_other_base | translated | `suite/packs` stored: `base of the null id` |
| tests/pack/data/input.rs | lookup_ref_delta_objects::ofs_deltas_are_adjusted_if_size_changes_cancel_each_other_out | translated | `suite/packs` stored: `thin, two bases` |
| tests/pack/data/input.rs | lookup_ref_delta_objects::only_ref_deltas_are_handled | translated | `suite/packs` stored: `small` with `--fix-thin` gives the pack as it was |
| tests/pack/data/input.rs | lookup_ref_delta_objects::ref_deltas_have_their_base_injected_if_not_done_before_and_all_future_entries_are_offset | translated | `suite/packs` stored: `thin, two bases` |
| tests/pack/data/input.rs | lookup_ref_delta_objects::size_hint_does_not_overflow | not applicable | the length that a Rust iterator promises |
| tests/pack/data/output/count_and_entries.rs | empty_pack_is_allowed | covered | `suite/pack` bad: `empty` |
| tests/pack/data/output/count_and_entries.rs | entry_sizes_depend_on_compression_level | translated | `suite/packs` written: `level 0` to `level 9` |
| tests/pack/data/output/count_and_entries.rs | invalid_ofs_delta_base_distance_is_an_error | translated | `suite/packs` damaged: `distance 0`, `base before the pack`, with `pack-objects` |
| tests/pack/data/output/count_and_entries.rs | thin_pack_base_lookup_distinguishes_errors_from_absence | translated | `suite/packs` damaged: `pack-objects` of a pack with a wrong base; bases that are left out: `suite/pack` thin |
| tests/pack/data/output/count_and_entries.rs | traversals | covered | `suite/pack`: `--revs` with 11 ranges, thin and whole |
| tests/pack/data/output/count_and_entries.rs | tree_additions_from_each_merge_parent_are_kept | translated | `suite/packs` written: `merge of a side branch` |
| tests/pack/data/output/mod.rs | size_of_count | not applicable | the size of a Rust type in memory |
| tests/pack/data/output/mod.rs | size_of_entry | not applicable | the size of a Rust type in memory |
| tests/pack/index.rs | empty_pack_statistics | translated | `suite/packs` deltas: `no objects`, with `verify-pack -v` |
| tests/pack/index.rs | from_memory_backing_supports_verification_and_traversal | not applicable | an index held in memory instead of a file; the checks are the same |
| tests/pack/index.rs | iter | translated | `suite/packs` indexes: `sound`, `version 1`, with `show-index` |
| tests/pack/index.rs | large_buckets::clustered_ids | translated | `suite/packs` indexes: `ids in heaps` |
| tests/pack/index.rs | large_buckets::prefix_lookup_ignores_bytes_beyond_the_prefix | translated | `suite/packs` indexes: `ids spread` and `ids in heaps`, prefixes of odd length |
| tests/pack/index.rs | large_buckets::uniformly_distributed_ids | translated | `suite/packs` indexes: `ids spread` |
| tests/pack/index.rs | large_buckets::unsorted_ids_do_not_panic_or_loop_forever | translated | `suite/packs` indexes: `ids in the wrong order` |
| tests/pack/index.rs | lookup_and_iteration_agree_with_git_generated_large_offsets | translated | `suite/packs` indexes: `large places`; made by git: `suite/indexpack` hand, 64-bit places |
| tests/pack/index.rs | pack_lookup | translated | `suite/packs` indexes: `sound`, `large places` |
| tests/pack/index.rs | traverse_with_index_and_forward_ref_deltas | translated | `suite/packs` deltas: chains with the base last, with `verify-pack -v` |
| tests/pack/index.rs | tree_from_filtered_offsets_traverses_and_caps_speculative_allocation | not applicable | the upper bound of a Rust iterator |
| tests/pack/index.rs | unsupported_version_is_classified | translated | `suite/packs` indexes: `version 3` |
| tests/pack/index.rs | version::any::lookup_missing | translated | `suite/packs` indexes: ids of zeros and of `ff` in each case |
| tests/pack/index.rs | version::any::write_to_stream | covered | `suite/indexpack`: the bytes of indexes against git's |
| tests/pack/index.rs | version::v1::lookup | translated | `suite/packs` indexes: `version 1` |
| tests/pack/index.rs | version::v2::lookup | translated | `suite/packs` indexes: `sound` |
| tests/pack/index.rs | version::v2::lookup_prefix_longer_than_index_hash | translated | `suite/packs` indexes: `a digit too many`. git takes the id with more digits behind it for the id, bgit knows no such name |
| tests/pack/index/fuzzed.rs | artifact_inputs_can_be_opened_without_panicking | translated | `suite/packs` indexes. The files of gitoxide's fuzzer are not copied; the kinds of damage in them are made by hand |
| tests/pack/index/fuzzed.rs | invalid_large_offset_index_is_reported_when_read | translated | `suite/packs` indexes: `large place out of the table` |
| tests/pack/index/fuzzed.rs | truncated_large_offset_table_is_reported_without_panicking | translated | `suite/packs` indexes: `large place that is missing` |
| tests/pack/index/fuzzed.rs | truncated_v1_index_is_reported_without_panicking | translated | `suite/packs` indexes: `version 1 cut short` |
| tests/pack/iter.rs | new_from_header::generic_iteration | translated | `suite/packs` stored: `small`, `many` |
| tests/pack/iter.rs | new_from_header::header_encode | covered | `suite/indexpack` hand: heads of entries of all kinds and sizes |
| tests/pack/iter.rs | new_from_header::oversized_inflated_entry_is_rejected | translated | `suite/packs` damaged: `plain, says too little` |
| tests/pack/iter.rs | new_from_header::restore_partial_pack | not applicable | a mode that keeps the sound beginning of a damaged pack; git has none |
| tests/pack/iter.rs | new_from_header::verify_and_restore_with_missing_or_invalid_trailers | translated | `suite/packs` stored: `no sum`, `sum of zeros`, `cut in the sum`. The mode that restores a pack is not in git |
| tests/pack/iter.rs | new_from_header::version_3_is_accepted | translated | `suite/packs` stored: `version 3` |
| tests/pack/iter.rs | size_of_entry | not applicable | the size of a Rust type in memory |
| tests/pack/malformed.rs | complete_delta_with_mismatched_declared_size_is_rejected | translated | `suite/packs` damaged: `delta, says too much`, `delta, says too little` |
| tests/pack/malformed.rs | decode_header_ignores_zero_filled_delta_remainder | translated | `suite/packs` damaged: `delta, says too much`, with `cat-file -s` |
| tests/pack/malformed.rs | decode_header_with_mismatched_declared_delta_size_is_rejected | translated | `suite/packs` damaged: `delta, says too little`, with `cat-file -s` |
| tests/pack/malformed.rs | delta_copy_is_reported_without_panicking | translated | `suite/packs` damaged: `copy behind the base`, `copy far behind the base` |
| tests/pack/malformed.rs | delta_with_mismatched_base_size_is_rejected_before_allocating_work_buffers | translated | `suite/packs` damaged: `delta for a shorter base`, `delta for a longer base` |
| tests/pack/malformed.rs | empty_plain_object_is_accepted | translated | `suite/packs` deltas: `all kinds` has an empty blob and an empty tree |
| tests/pack/malformed.rs | forward_ref_delta_chain_is_accepted | translated | `suite/packs` deltas: chains with the base last |
| tests/pack/malformed.rs | in_pack_delta_base_size_is_validated_before_and_after_inflating | translated | `suite/packs` damaged: `delta for a shorter base`, `delta for a longer base` |
| tests/pack/malformed.rs | large_mismatched_declared_delta_size_is_rejected_during_full_decode | translated | `suite/packs` damaged: `delta, says very much` |
| tests/pack/malformed.rs | oversized_delta_result_is_rejected_without_panicking | translated | `suite/packs` damaged: `result of 1 TB` |
| tests/pack/malformed.rs | pack_entry_and_workspace_limits_are_checked_before_reserving | not applicable | limits of memory that the caller sets; git's commands have none for this |
| tests/pack/malformed.rs | plain_object_with_mismatched_declared_size_is_rejected | translated | `suite/packs` damaged: `plain, says too much`, `plain, says too little` |
| tests/pack/malformed.rs | ref_delta_entry_cycles_are_rejected | translated | `suite/packs` circles |
| tests/pack/malformed.rs | ref_delta_header_cycles_are_rejected | translated | `suite/packs` circles, with `cat-file -t` and `-s` |
| tests/pack/malformed.rs | ref_delta_header_resolver_error_is_propagated_unchanged | not applicable | the fault of a function that the caller gives |
| tests/pack/malformed.rs | ref_delta_header_resolver_none_is_an_unresolved_base | translated | `suite/packs` deltas: `no base` |
| tests/pack/malformed.rs | ref_delta_header_resolver_some_decodes_external_base | translated | `suite/packs` deltas: `base that is loose` |
| tests/pack/malformed.rs | ref_delta_resolver_error_is_propagated_unchanged | not applicable | the fault of a function that the caller gives |
| tests/pack/malformed.rs | ref_delta_resolver_none_is_an_unresolved_base | translated | `suite/packs` deltas: `no base` |
| tests/pack/malformed.rs | ref_delta_resolver_some_decodes_external_base | translated | `suite/packs` deltas: `base that is loose` |
| tests/pack/malformed.rs | truncated_delta_header_ignores_zero_filled_remainder | translated | `suite/packs` damaged: `delta of one byte`, `empty delta` |
| tests/pack/multi_index/access.rs | from_memory | not applicable | a file held in memory; the checks are the same |
| tests/pack/multi_index/access.rs | general | translated | `suite/packs` midx: `sound` |
| tests/pack/multi_index/access.rs | lookup_missing | translated | `suite/packs` midx: the last id in each case is in no pack |
| tests/pack/multi_index/access.rs | lookup_prefix | translated | `suite/packs` midx: `rev-parse --verify` of 9 digits in each case |
| tests/pack/multi_index/access.rs | lookup_prefix_longer_than_index_hash | translated | `suite/packs` indexes: `a digit too many` |
| tests/pack/multi_index/access.rs | lookup_with_ambiguity | translated | `suite/packs` indexes: `ids by a multi-pack-index` |
| tests/pack/multi_index/fuzzed.rs | artifact_inputs_can_be_opened_without_panicking | translated | `suite/packs` midx. The files of gitoxide's fuzzer are not copied; the kinds of damage in them are made by hand |
| tests/pack/multi_index/fuzzed.rs | high_bit_offsets_follow_the_presence_of_the_large_offset_chunk | translated | `suite/packs` midx: `high bit without a table`, `all bits without a table`, `place in the table` |
| tests/pack/multi_index/fuzzed.rs | impossible_pack_count_is_rejected_before_reserving | translated | `suite/packs` midx: `4 billion packs` |
| tests/pack/multi_index/fuzzed.rs | integrity_verification_rejects_corrupt_offset_references | translated | `suite/packs` midx: `wrong place`, `place out of the table`, with `multi-pack-index verify` |
| tests/pack/multi_index/fuzzed.rs | malformed_fanout_is_reported_without_panicking | translated | `suite/packs` midx: `counts that fall`, `total too high`, `total of 4 billion` |
| tests/pack/multi_index/fuzzed.rs | out_of_bounds_entry_indices_are_validation_errors | not applicable | an index into the list that the caller gives |
| tests/pack/multi_index/fuzzed.rs | out_of_bounds_large_offsets_are_rejected_on_access | translated | `suite/packs` midx: `place out of the table`, `place far out of the table` |
| tests/pack/multi_index/fuzzed.rs | out_of_bounds_pack_indices_are_rejected_on_access | translated | `suite/packs` midx: `pack out of the list`, `pack far out of the list` |
| tests/pack/multi_index/fuzzed.rs | unsupported_headers_are_classified | translated | `suite/packs` midx: `version 3`, `ids of kind 9` |
| tests/pack/multi_index/verify.rs | checksum | translated | `suite/packs` midx: `wrong sum` |
| tests/pack/multi_index/verify.rs | integrity | covered | `suite/gc` midx: `verify` of sound and damaged files |
| tests/pack/multi_index/write.rs | from_a_hash_parameterized_pack | covered | `suite/gc` midx, also with `--sha256` |
| tests/pack/multi_index/write.rs | from_paths | covered | `suite/gc` midx: the file against git's, byte by byte |
| tests/pack/multi_index/write.rs | interrupted_before_writing | not applicable | a flag of the caller that stops the work |
| tests/pack/multi_index/write.rs | interrupted_while_writing_chunks | not applicable | a flag of the caller that stops the work |
| tests/pack/multi_index/write.rs | rejects_unused_large_offsets_before_writing | translated | `suite/packs` written: `large place that is not used` |
