# Tests of gix-commitgraph

The tests of the crate `gix-commitgraph` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/file/init.rs | tests::commit_counts_cannot_exceed_the_format_limit | translated | `suite/graph` fields: `very many commits`, `more commits than there are` |
| src/lib.rs | tests::generation_just_above_the_on_disk_limit_is_unreliable | not applicable | a number that no file can hold: a level has 30 bits. The greatest that it can hold: `suite/graph` levels, `greatest` |
| tests/commitgraph/access.rs | corrected_commit_dates_include_overflow_offsets_in_every_layer | translated | `suite/graph` chains: `great dates`; dates: `far` |
| tests/commitgraph/access.rs | generation_numbers_overflow_is_handled_in_chained_graph | translated | `suite/graph` chains: `great dates` |
| tests/commitgraph/access.rs | large_buckets::clustered_ids | translated | `core/core_tests` ids are found among many with the same first byte |
| tests/commitgraph/access.rs | large_buckets::uniformly_distributed_ids | translated | `core/core_tests` ids are found among many with the same first byte |
| tests/commitgraph/access.rs | large_buckets::unsorted_ids_do_not_panic_or_loop_forever | translated | `core/core_tests` ids are found among many with the same first byte; in a file: `suite/graph` write, damage |
| tests/commitgraph/access.rs | legacy_and_capped_topological_levels_are_not_usable | translated | `suite/graph` levels: `not computed` and `greatest`, with both versions of generations |
| tests/commitgraph/access.rs | malformed_corrected_date_chunks_and_offsets_are_corruption | translated | `suite/graph` dates: `far, ...`; parents: `date of commit ... moved by ...`. git takes a chunk of a wrong size as none; `log` of bgit does not read generations and shows the history, `verify` tells |
| tests/commitgraph/access.rs | mixed_split_graph_uses_topological_levels_in_every_layer | translated | `suite/graph` chains: `mixed`, `mixed first` |
| tests/commitgraph/access.rs | octopus_merges | translated | `suite/graph` parents: `many parents` |
| tests/commitgraph/access.rs | single_commit | translated | `suite/graph` header: `as it is` |
| tests/commitgraph/access.rs | single_commit_future_64bit_dates_work | translated | `suite/graph` dates: `date 17147483646` |
| tests/commitgraph/access.rs | single_commit_huge_dates_overflow_v1 | translated | `suite/graph` dates: `date 68719476737 version 1` |
| tests/commitgraph/access.rs | single_commit_huge_dates_v2_verify_with_a_truncated_timestamp | translated | `suite/graph` dates: `date 68719476737 version 2`. git's `verify` tells the date that was cut, and so does bgit |
| tests/commitgraph/access.rs | single_parent | translated | `suite/graph` parents: `one parent` |
| tests/commitgraph/access.rs | two_parents | translated | `suite/graph` parents: `two parents` |
| tests/commitgraph/generation.rs | display_names_special_values | not applicable | the words that a Rust type has for its special values |
| tests/commitgraph/generation.rs | only_computed_unsaturated_generations_are_reliable | translated | `suite/graph` fields: `generation 1`, `generation 1073741822`, `generation 0`, `generation 1073741823`; levels |
| tests/commitgraph/main.rs | chain_entries_and_file_counts_are_bounded | translated | `suite/graph` chains: `long name`, `a name that is none`, `the same many times`, `CR LF`, `no line end`. git takes none of a list with CR LF or without its last line end |
| tests/commitgraph/main.rs | checksum_mismatches_retain_their_classification | translated | `suite/graph` header: `checksum`; chains: `checksum of file ...` |
| tests/commitgraph/main.rs | chunk_errors_keep_their_causes | translated | `suite/graph` header: `no chunks`; chunks: `without ...` |
| tests/commitgraph/main.rs | empty_graph_inputs_differ_from_empty_stored_chains | translated | `suite/graph` chains: `empty`. For git an empty list is no graph, and no fault |
| tests/commitgraph/main.rs | extra_edge_indices_cannot_overflow_or_run_past_the_chunk | translated | `suite/graph` parents: `many parents, place ...` with the greatest number, and `edges ... bytes short` |
| tests/commitgraph/main.rs | extra_edges_require_aligned_lengths | translated | `suite/graph` parents: `many parents, edges 1 bytes short` to 3. git does not ask for whole entries, but misses the last |
| tests/commitgraph/main.rs | file_verification_reports_generation_bounds | not applicable | numbers that only a function of Rust gives. That a parent has 1 and its child 2: `suite/graph` write compares the files byte for byte |
| tests/commitgraph/main.rs | filename_errors_keep_hash_decode_causes | translated | `suite/graph` chains: `a name that is none`, `a word between`, `a file that is not there`. Where the name of a file is not its checksum neither git nor bgit says so, unless another file stands on it: `checksum of file ...` |
| tests/commitgraph/main.rs | graph_constructors_require_the_desired_hash_kind | translated | `suite/graph` header: `other hash`; chains: `hash of file ...` |
| tests/commitgraph/main.rs | initialization_io_errors_keep_their_sources | not applicable | which error of Rust is inside another. A graph that is not there is no fault: `suite/graph` chains, `file ... gone` and the runs without a graph |
| tests/commitgraph/main.rs | malformed_file_data_is_corruption | translated | `suite/graph` header: `only the signature`, `signature`, `one byte short`; fields: `no commits`, `counts that fall` |
| tests/commitgraph/main.rs | missing_path_is_not_found | covered | `suite/graph` write: `empty` verifies nothing without a graph; `suite/fsck` plain |
| tests/commitgraph/main.rs | mixed_chain_hash_kinds_are_corruption | translated | `suite/graph` chains: `name of the other hash` |
| tests/commitgraph/main.rs | ordinary_parent_iteration_rejects_out_of_bounds_positions | translated | `suite/graph` parents: `one parent`, `two parents`, `many parents`, each place with a number out of range |
| tests/commitgraph/main.rs | processor_errors_keep_their_classes_and_sources | not applicable | errors of a Rust function that the caller hands in |
| tests/commitgraph/main.rs | split_chain_inconsistency_is_corruption | translated | `suite/graph` chains: `file below ...`, `files below ... one short`, `other order`, `without the first`, `without the second`. git takes a file that stands on more files than are there and loses commits; bgit does not use it |
| tests/commitgraph/main.rs | split_parents_cannot_point_into_later_files | translated | `suite/graph` chains: `parent in the file behind ...` |
| tests/commitgraph/main.rs | uncomputed_parent_generations_are_not_corruption | translated | `suite/graph` parents: `parent without generation ...`. git does tell of generations of which only some are 0 |
| tests/commitgraph/main.rs | unsupported_headers_are_classified | translated | `suite/graph` header: `version 2`, `version 0`, `hash 255` |
| tests/commitgraph/main.rs | verification_errors_classify_data_not_uncomputed_generations | translated | `suite/graph` fields: `tree of zeros`, `first parent is an edge`, `first parent out of range`, `generation 2`, `generation 0` |
| tests/commitgraph/main.rs | verification_rejects_corrected_dates_that_disagree_with_parents | translated | `suite/graph` parents: `date of commit ... moved by ...`. git asks only that a date is above those of the parents |
