# Tests of gix-index

The tests of the crate `gix-index` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/access/icase.rs | tests::sparse_probes_and_bulk_tables_agree | not applicable | two ways of one Rust library to look names up without regard to case, against each other. bgit has one; what it finds: `suite/options` index-kept, `in any case` |
| src/access/mod.rs | tests::entry_by_path_with_conflicting_file | translated | `write/write_tests` a path, its sides and its neighbours |
| src/entry/flags.rs | at_rest::tests::flags_extended_conversion | translated | `suite/options` index-shapes: `skipped`, `only announced`, `both`, `no further flag`, and `reserved flag` and `unknown flag`, which both refuse; index-kept: `version 2 with a mark` with `--debug` |
| src/entry/flags.rs | at_rest::tests::flags_from_bits_with_conflict | translated | `suite/options` index-shapes: `stage 1`, `stage 3 valid`, `sides 1 2 3` |
| src/extension/tree/mod.rs | tests::size_of_tree | not applicable | the bytes that a Rust type takes in memory |
| src/extension/tree/verify.rs | tests::malformed_object_tree_entries_are_not_ignored | not applicable | a check of the trees that an index knows against the objects, which git has not either: `fsck` takes their ids as heads (`suite/options` index-shapes: `trees, child of a wrong name [fsck --no-dangling]`) |
| src/extension/untracked_cache.rs | tests::directory_invalidation_respects_collapsed_listings_and_unknown_children | translated | `write/write_tests` what a change makes the cache of untracked files forget |
| src/extension/untracked_cache.rs | tests::varints_cover_single_byte_and_multi_byte_boundaries | translated | `write/write_tests` numbers of paths at the edges of a byte |
| src/write.rs | tests::eoie_depends_on_the_start_of_extensions | not applicable | a checksum that bgit does not write and does not need; an index with one is read: `suite/options` index-shapes, `place of the end` |
| src/write.rs | util::writes_track_offsets_beyond_u32 | not applicable | a writer that counts beyond 4 GiB; bgit refuses such an index (`unsupported: index file above 4 GiB`), as its places have 32 bits. No case, for want of a file of that size |
| tests/index/access.rs | dirwalk_api_and_icase_support | translated | `suite/options` index-kept: `in any case` with `status --porcelain -uall` and `ls-files -o` |
| tests/index/access.rs | entry_by_path | translated | `suite/options` index-kept: `found below`; `write/write_tests` a path, its sides and its neighbours |
| tests/index/access.rs | entry_by_path_and_stage | translated | `suite/options` index-kept: `found by stage` |
| tests/index/access.rs | entry_by_path_with_conflicting_file | translated | `suite/options` index-kept: `found by stage` and `found below` with `m` and `ab/m` |
| tests/index/access.rs | entry_closest_to_directory_or_directory_icase_with_submodule | translated | `suite/options` index-kept: `in any case` with `mod`, `MOD/` |
| tests/index/access.rs | entry_closest_to_directory_or_directory_with_submodule | translated | `suite/options` index-kept: `found below` with `sub`, `sub/`, `sub/in`, beside `sub-` and `sub0` |
| tests/index/access.rs | entry_range | translated | `suite/options` index-kept: `found below` with `m` and `n` |
| tests/index/access.rs | file_directory_conflict | translated | `suite/options` index-kept: `file against folder` |
| tests/index/access.rs | ignorecase_clashes_and_order | translated | `suite/options` index-kept: `in any case` with `FILE_X`, `file_x`, `X` |
| tests/index/access.rs | lookups_across_disjoint_directory_spellings | translated | `suite/options` index-kept: `in any case` with `SUB`, `sub/`, `sub/FOUR` |
| tests/index/access.rs | path_is_directory | translated | `suite/options` index-kept: `found below` with `ab`, `ab/d/`, `b/c`, `aa/x/` |
| tests/index/access.rs | path_is_directory_icase | translated | `suite/options` index-kept: `in any case` with `d/`, `SUB` |
| tests/index/access.rs | path_is_directory_icase_with_clashes | translated | `suite/options` index-kept: `in any case` with `d`, `D`, `D/a` |
| tests/index/access.rs | path_is_directory_icase_with_submodule | translated | `suite/options` index-kept: `in any case` with `MOD/` |
| tests/index/access.rs | path_is_directory_with_submodule | translated | `suite/options` index-kept: `found below` with `sub/`, `file against folder` with `sub/x` |
| tests/index/access.rs | path_overlapping_sparse_directory_can_normalize_case_and_unicode | not applicable | looks for folders in an index with folders in place of files, which bgit refuses: `suite/options` index-kept, `sparse index` |
| tests/index/access.rs | path_overlapping_sparse_directory_matches_at_component_boundaries | not applicable | the same: `suite/options` index-kept, `sparse index` |
| tests/index/access.rs | path_overlapping_sparse_directory_requires_a_collapsed_entry | not applicable | the same: `suite/options` index-kept, `sparse index` |
| tests/index/access.rs | prefixed_entries | translated | `suite/options` index-kept: `found below` |
| tests/index/access.rs | prefixed_entries_icase_with_name_clashes | translated | `suite/options` index-kept: `in any case` |
| tests/index/access.rs | prefixed_entries_with_multi_stage_file | translated | `suite/options` index-kept: `found below` with `ab/m`, `m` |
| tests/index/access.rs | remove_entries | translated | `suite/options` index-kept: `removed`, `from one tree to another` with `rm -q --cached -r sub` |
| tests/index/access.rs | remove_entry_at_index | translated | `suite/options` index-kept: `removed` with `a`, the first, and `long path by its name` |
| tests/index/access.rs | sort_entries | translated | `suite/options` index-kept: the entries of `kept_places` come in no order, and git and bgit write the same file; index-shapes: `wrong order`, which bgit refuses |
| tests/index/entry/mod.rs | flags::from_stage | translated | `suite/options` index-shapes: `sides 1 2 3`; index-kept: `conflicts` |
| tests/index/entry/mode.rs | apply | translated | `suite/options` index-kept: `from one tree to another` with `--chmod=+x`; `write/write_tests` modes as git takes them |
| tests/index/entry/mode.rs | debug | not applicable | how Rust shows a mode while a program is mended |
| tests/index/entry/mode.rs | executable_non_file_nodes_are_not_type_changes | translated | `write/write_tests` modes as git takes them |
| tests/index/entry/mode.rs | is_dir_for_pattern_matching | translated | `suite/options` index-kept: `found below` with `sub/` |
| tests/index/entry/mode.rs | observed_symlinks_retain_their_type | translated | `write/write_tests` modes as git takes them |
| tests/index/entry/mode.rs | tree_modes_are_canonicalized | translated | `suite/options` index-shapes: `mode 100600` and those after it; index-kept: `tree of a mode of old`; `write/write_tests` modes as git takes them |
| tests/index/entry/stat.rs | is_racy | covered | `suite/write` young_entries, times_v2, times_v4 |
| tests/index/entry/stat.rs | matches::check_stat | translated | `write/write_tests` what tells that a file was touched; `suite/write` times_v2 |
| tests/index/entry/stat.rs | matches::use_ctime | translated | `write/write_tests` what tells that a file was touched; `suite/write` times_v2 |
| tests/index/entry/stat.rs | matches::use_nsec | translated | `write/write_tests` what tells that a file was touched: git as built here does not compare them, and so does bgit |
| tests/index/entry/stat.rs | matches::use_stdev | translated | `write/write_tests` what tells that a file was touched: git as built here does not compare it, and so does bgit |
| tests/index/entry/time.rs | conversion_roundtrip | not applicable | turns a time into the type of the Rust library and back. The bytes in the file: `suite/write`, which compares the stat data of each entry |
| tests/index/file/access.rs | set_path::future_writes_respect_the_newly_set_path | not applicable | a setter of a Rust type. An index elsewhere, with `GIT_INDEX_FILE`: `suite/handed` |
| tests/index/file/fuzzed.rs | entry_padding_overflow_is_reported_without_panicking | translated | `suite/options` index-shapes: `version 2 cut at ...`, `length too great`, `one entry more` |
| tests/index/file/fuzzed.rs | fsmonitor_extension_with_out_of_range_ewah_size_is_reported_without_panicking | translated | `suite/options` index-shapes: `watcher of version 1`, `watcher of version 2`. bgit does not read this extension, so nothing in it can harm |
| tests/index/file/fuzzed.rs | impossible_entry_count_is_rejected_before_any_large_allocation | translated | `suite/options` index-shapes: `many entries`, `most entries` |
| tests/index/file/fuzzed.rs | oversized_entry_count_is_reported_without_allocating_absurd_memory | translated | `suite/options` index-shapes: `most entries`. git asks for the memory |
| tests/index/file/fuzzed.rs | tree_extension_with_large_entry_count_is_reported_without_panicking_while_writing | translated | `suite/options` index-shapes: `trees, more entries`, `trees, most entries` |
| tests/index/file/fuzzed.rs | tree_extension_with_overflowing_child_entry_counts_is_rejected_without_panicking | translated | `suite/options` index-shapes: `trees, child with many more`. git believes the count and tells files as deleted; bgit does not |
| tests/index/file/fuzzed.rs | tree_extension_with_trailing_bytes_is_reported_without_panicking | translated | `suite/options` index-shapes: `trees, something after it` |
| tests/index/file/fuzzed.rs | unpromoted_fuzz_artifacts_do_not_panic_while_parsing | translated | the shapes of those files, made anew: `suite/options` index-shapes, and `suite/write` damaged_index with random damage |
| tests/index/file/fuzzed.rs | untracked_cache_with_impossible_directory_counts_is_rejected_without_allocating_absurd_memory | translated | `suite/options` index-shapes: `cache of what is not tracked with ...`, damaged at each place |
| tests/index/file/fuzzed.rs | untracked_cache_with_out_of_range_bitmap_bits_is_reported_without_panicking | translated | `suite/options` index-shapes: `cache of what is not tracked with ...` |
| tests/index/file/fuzzed.rs | untracked_cache_with_truncated_ewah_is_reported_without_panicking | translated | `suite/options` index-shapes: `cache of what is not tracked with ...` |
| tests/index/file/init.rs | at::shorter_than_checksum | translated | `suite/options` index-shapes: `0 bytes`, `1 bytes`, `12 bytes`, and one byte less than the least |
| tests/index/file/init.rs | at_or_new::create_empty_in_memory_state_if_file_does_not_exist | translated | `suite/options` index-kept: `no index` |
| tests/index/file/init.rs | at_or_new::missing_shared_index_is_an_error | covered | `suite/options` split-index: `no shared index` |
| tests/index/file/init.rs | at_or_new::opens_existing | translated | `suite/options` index-shapes: `as it is` |
| tests/index/file/init.rs | from_state::writes_data_to_disk_and_is_a_valid_index | translated | `suite/options` index-kept: `tree of a file`, `files` |
| tests/index/file/init.rs | truncated_files_return_errors_before_checksum_verification | translated | `suite/options` index-shapes: `version 2 cut at ...`, `version 4 cut at ...`, with the right checksum of what is left |
| tests/index/file/read.rs | file_with_conflicts | translated | `suite/options` index-kept: `conflicts` |
| tests/index/file/read.rs | fsmn_v1 | translated | `suite/options` index-shapes: `watcher of version 1`. bgit takes such an index and does without the extension |
| tests/index/file/read.rs | invalid_cache_trees_do_not_lookup_their_placeholder_ids | translated | `suite/options` index-shapes: `trees, child not known [fsck --no-dangling]`, `trees, not known` |
| tests/index/file/read.rs | reuc_extension | translated | `suite/options` index-shapes: `undo`, `undo, two`; index-kept: `resolved conflicts` |
| tests/index/file/read.rs | sparse_checkout_cone_mode | translated | `suite/options` index-kept: `sparse index`, which bgit refuses with `unsupported:` |
| tests/index/file/read.rs | sparse_checkout_cone_mode_no_dirs | translated | `suite/options` index-shapes: `folders in place of files`, refused with `unsupported:`; index-kept: `sparse checkout, everything` |
| tests/index/file/read.rs | sparse_checkout_non_cone_mode | translated | `suite/options` index-kept: `sparse checkout, patterns` |
| tests/index/file/read.rs | sparse_checkout_non_sparse_index | translated | `suite/options` index-kept: `sparse checkout, cone` |
| tests/index/file/read.rs | split_index_and_regular_index_of_same_content_are_indeed_the_same | translated | `suite/options` index-kept: `in two parts and whole` |
| tests/index/file/read.rs | split_index_without_any_extension | covered | `suite/options` split-index; `config/config_tests` an index in two parts is put together again |
| tests/index/file/read.rs | truncated_long_path_entry | translated | `suite/options` index-shapes: `length that says long`, `version 2 cut at ...` |
| tests/index/file/read.rs | untr_extension | covered | `suite/write` untracked_cache_v2, untracked_cache_v4 |
| tests/index/file/read.rs | untr_extension_empty | covered | `suite/write` untracked_cache_v2 |
| tests/index/file/read.rs | untr_extension_nested | translated | `suite/options` index-shapes: `the cache of what is not tracked is there`; `suite/write` untracked_cache_v2 |
| tests/index/file/read.rs | untr_extension_populated | covered | `suite/write` untracked_cache_v2, untracked_cache_v4 |
| tests/index/file/read.rs | untr_extension_with_oids | translated | `suite/options` index-shapes: `the cache of what is not tracked is there`, with a `.gitignore` |
| tests/index/file/read.rs | v2_empty | translated | `suite/options` index-shapes: `32 bytes` and `no entries`; index-kept: `tree of nothing` |
| tests/index/file/read.rs | v2_empty_skip_hash | translated | `suite/options` index-shapes: `no checksum`; index-kept: `files, no checksum true` |
| tests/index/file/read.rs | v2_split_index | covered | `suite/options` split-index |
| tests/index/file/read.rs | v2_split_index_recursion_is_handled_gracefully | translated | `suite/options` index-kept: `in parts of parts` |
| tests/index/file/read.rs | v2_very_long_path | translated | `suite/options` index-kept: `long paths` |
| tests/index/file/read.rs | v2_with_multiple_entries_without_eoie_ext | translated | `suite/options` index-shapes: `as it is` |
| tests/index/file/read.rs | v2_with_single_entry_tree_and_eoie_ext | translated | `suite/options` index-shapes: `place of the end`, `trees, whole` |
| tests/index/file/read.rs | v3_added_files | translated | `suite/options` index-kept: `conflicts` with a file that is only announced; `announced and gone` |
| tests/index/file/read.rs | v3_extended_flags | translated | `suite/options` index-kept: `version 2 with a mark` with `--debug` |
| tests/index/file/read.rs | v4_with_delta_paths_and_ieot_ext | translated | `suite/options` index-shapes: `version 4, ...`, `blocks`; index-kept: `many entries` in version 4 |
| tests/index/file/write.rs | default_write_invalidates_all_tree_nodes_after_index_edits | translated | `suite/options` index-kept: `..., trees [...]`: git writes the right tree from each index that bgit left |
| tests/index/file/write.rs | default_write_invalidates_the_untracked_cache_after_an_index_edit | covered | `suite/write` untracked_cache_v2: git's `status` after each change by bgit |
| tests/index/file/write.rs | extended_flags_automatically_upgrade_the_version_to_avoid_data_loss | translated | `suite/options` index-kept: `version 2 with a mark` |
| tests/index/file/write.rs | indices_larger_than_the_write_buffer_roundtrip | translated | `suite/options` index-kept: `many entries`, `many entries, some skipped`, with a checksum and without |
| tests/index/file/write.rs | long_paths_match_git | translated | `suite/options` index-kept: `long paths`, `long paths, some skipped`, the same bytes as git in each version |
| tests/index/file/write.rs | optional_extensions_can_be_selected_independently | not applicable | a choice that only callers of the Rust library have; bgit writes what git writes |
| tests/index/file/write.rs | partial_writes_are_completed_and_write_errors_are_not_lost | covered | `suite/write` failed_write, with a full disk |
| tests/index/file/write.rs | remove_flag_is_respected | translated | `suite/options` index-kept: `removed`; the flag itself is one of the Rust library |
| tests/index/file/write.rs | roundtrips | translated | `suite/options` index-kept: `files`, `conflicts`, `resolved conflicts`, `long paths`, the same bytes as git |
| tests/index/file/write.rs | roundtrips_sparse_index | translated | `suite/options` index-kept: `sparse checkout, ...` written in each version; with folders in place of files bgit refuses |
| tests/index/file/write.rs | shared_permissions_apply_to_new_and_replaced_indexes | translated | `suite/options` index-kept: `index shared with ...`. bgit has no `core.sharedRepository`: `unsupported:`, and no index is written |
| tests/index/file/write.rs | skip_hash | translated | `suite/options` index-kept: `..., no checksum false` and `... true` |
| tests/index/file/write.rs | state_comparisons_with_various_extension_configurations | translated | `suite/options` index-kept: all that is written in each version; index-shapes: `undo`, `watcher of version 1` |
| tests/index/file/write.rs | untracked_caches_roundtrip_when_enabled | covered | `suite/write` untracked_cache_v2, untracked_cache_v4, which compare the cache as git wrote it |
| tests/index/fs.rs | metadata::from_path_no_follow | translated | `suite/options` index-kept: `files`, where a link has its own stat data; index-unseen |
| tests/index/fuzzed.rs | impossible_tree_child_count_is_ignored | translated | `suite/options` index-shapes: `trees, children without end`. git dies of it, bgit does without the trees |
| tests/index/fuzzed.rs | impossible_untracked_cache_directory_counts_are_rejected_before_reserving | translated | `suite/options` index-shapes: `cache of what is not tracked with ...` |
| tests/index/fuzzed.rs | impossible_v4_entry_count_is_rejected_before_reserving | translated | `suite/options` index-shapes: `many entries`, for all versions the same check; `version 4 cut at ...` |
| tests/index/fuzzed.rs | index_file_artifacts_run_fuzzer | translated | `suite/write` damaged_index; `write/write_tests` an index reads back as written, and damage is a fault |
| tests/index/fuzzed.rs | malformed_entry_padding_is_rejected_instead_of_panicking | translated | `suite/options` index-shapes: `filled with a letter`, `length too small`, `version 2 cut at ...` |
| tests/index/fuzzed.rs | malformed_entry_padding_with_untracked_cache_is_rejected_instead_of_panicking | translated | `suite/options` index-shapes: `length too small`, `one entry less` |
| tests/index/fuzzed.rs | malformed_fsmonitor_extension_is_ignored_instead_of_panicking | translated | `suite/options` index-shapes: `watcher of version 1`, `watcher of version 2` |
| tests/index/fuzzed.rs | malformed_tree_extension_is_ignored_instead_of_panicking | translated | `suite/options` index-shapes: `trees, no numbers`, `trees, letters`, `trees, no line end`, `trees, nothing`. This showed a fault: bgit refused the index |
| tests/index/fuzzed.rs | malformed_untracked_cache_bitmap_is_rejected_instead_of_panicking | translated | `suite/options` index-shapes: `cache of what is not tracked with ...` |
| tests/index/fuzzed.rs | malformed_untracked_cache_extension_is_ignored_instead_of_panicking | translated | `suite/options` index-shapes: `cache of what is not tracked with ...` |
| tests/index/fuzzed.rs | unsupported_version_is_classified | translated | `suite/options` index-shapes: `version 0`, `version 1`, `version 5`, `version of 32 bits`, refused with `unsupported:` |
| tests/index/init.rs | from_tree | translated | `suite/options` index-kept: `from one tree to another` with `read-tree`; `tree of ...` |
| tests/index/init.rs | from_tree_returns_file_directory_conflicts_until_fixed | translated | `suite/options` index-kept: `tree of file and folder`, `tree of file, another, folder`. This showed a fault: `read-tree` made an index with both. git takes one of the two and forgets the other; bgit refuses the tree |
| tests/index/init.rs | from_tree_validation | translated | `suite/options` index-kept: `tree of a file ..`, `.git`, `.GIT`, `a/b` and the others, as files and as folders |
| tests/index/init.rs | new | translated | `suite/options` index-kept: `no index`, `tree of nothing` |
| tests/index/main.rs | size_of_entry | not applicable | the bytes that a Rust type takes in memory |
| tests/index/main.rs | size_of_entry_time | not applicable | the bytes that a Rust type takes in memory |
| tests/index/metadata.rs | adapted_untracked_caches_match_gits_uncached_listing_after_tracking_changes | covered | `suite/write` untracked_cache_v2 |
| tests/index/metadata.rs | metadata_requires_sorted_indexes_with_matching_hashes | translated | `suite/options` index-shapes: `wrong order`; an index with ids of the other kind: `suite/format` with `--sha256` repositories. There is no call that takes two indexes |
| tests/index/metadata.rs | only_unchanged_stage_zero_entries_reuse_stat_and_flags | translated | `suite/options` index-kept: `from one tree to another` with `read-tree -m`, `reset` and `after ...`, stat data and flags included |
| tests/index/metadata.rs | racy_stat_sizes_remain_untrustworthy_after_serializing_a_new_index | covered | `suite/write` young_entries |
| tests/index/metadata.rs | tree_caches_keep_unaffected_subtrees_and_drop_directory_replacements | translated | `suite/options` index-kept: `from one tree to another, trees [...]`, with a file in place of a folder |
| tests/index/metadata.rs | untracked_caches_invalidate_changed_directories_and_ignore_descendants | translated | `write/write_tests` what a change makes the cache of untracked files forget; `suite/write` untracked_cache_v2 |
| tests/index/path_list.rs | empty_and_invalid_inputs | not applicable | a compressed list of paths that only the Rust library keeps in memory |
| tests/index/path_list.rs | sequential_and_random_access_agree_across_blocks | not applicable | a compressed list of paths that only the Rust library keeps in memory |
