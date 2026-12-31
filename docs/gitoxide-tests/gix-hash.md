# Tests of gix-hash

The tests of the crate `gix-hash` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/hash/change_id.rs | formats_and_parses_exactly_like_jujutsu | not applicable | change ids of Jujutsu; git has none |
| tests/hash/change_id.rs | formats_sha256_with_the_same_jj_algorithm | not applicable | change ids of Jujutsu; git has none |
| tests/hash/change_id.rs | rejects_invalid_reverse_hex | not applicable | change ids of Jujutsu; git has none |
| tests/hash/comparisons.rs | compares_sha1_with_text | not applicable | compares types of Rust with text |
| tests/hash/comparisons.rs | compares_sha256_with_text | not applicable | compares types of Rust with text |
| tests/hash/hasher.rs | interruption_preserves_its_io_error_kind | not applicable | the size of types of Rust and how one of its readers is interrupted |
| tests/hash/hasher.rs | size_of_hasher_sha1_and_sha256 | not applicable | the size of types of Rust and how one of its readers is interrupted |
| tests/hash/hasher.rs | size_of_hasher_sha1_only | not applicable | the size of types of Rust and how one of its readers is interrupted |
| tests/hash/hasher.rs | size_of_try_finalize_return_type | not applicable | the size of types of Rust and how one of its readers is interrupted |
| tests/hash/kind.rs | all | not applicable | which hashes a build of gitoxide has |
| tests/hash/kind.rs | all | not applicable | which hashes a build of gitoxide has |
| tests/hash/kind.rs | all | not applicable | which hashes a build of gitoxide has |
| tests/hash/kind.rs | display | translated | `suite/names` formats |
| tests/hash/kind.rs | empty_blob | covered | `core/core_tests`: ids of known objects |
| tests/hash/kind.rs | empty_tree | covered | `core/core_tests`: ids of known objects |
| tests/hash/kind.rs | from_hex_len::none_if_there_is_no_exact_fit | translated | `suite/names` ids: in git the repository says how long an id is, not the number of digits |
| tests/hash/kind.rs | from_hex_len::some_sha1 | translated | `suite/names` ids: in git the repository says how long an id is, not the number of digits |
| tests/hash/kind.rs | from_str | translated | `suite/names` formats: git knows only `sha1` and `sha256` |
| tests/hash/kind.rs | longest_sha1 | not applicable | which hashes a build of gitoxide has |
| tests/hash/kind.rs | longest_sha1_and_sha256 | not applicable | which hashes a build of gitoxide has |
| tests/hash/kind.rs | longest_sha256 | not applicable | which hashes a build of gitoxide has |
| tests/hash/kind.rs | shortest_sha1 | not applicable | which hashes a build of gitoxide has |
| tests/hash/kind.rs | shortest_sha1_and_sha256 | not applicable | which hashes a build of gitoxide has |
| tests/hash/kind.rs | shortest_sha256 | not applicable | which hashes a build of gitoxide has |
| tests/hash/object_id.rs | from_bytes_or_panic_sha1 | not applicable | a conversion between types of Rust |
| tests/hash/object_id.rs | from_bytes_or_panic_sha256 | not applicable | a conversion between types of Rust |
| tests/hash/object_id.rs | from_hex::invalid::non_hex_characters | translated | `suite/names` ids; `core/core_tests`: ids are digits, as many as the hash has |
| tests/hash/object_id.rs | from_hex::invalid::too_long | translated | `suite/names` ids; `core/core_tests`: ids are digits, as many as the hash has |
| tests/hash/object_id.rs | from_hex::invalid::too_short | translated | `suite/names` ids; `core/core_tests`: ids are digits, as many as the hash has |
| tests/hash/object_id.rs | from_hex::valid::twenty_hex_chars_lowercase | translated | `suite/names` ids; `core/core_tests`: ids are digits, as many as the hash has |
| tests/hash/object_id.rs | from_hex::valid::twenty_hex_chars_uppercase | translated | `suite/names` ids; `core/core_tests`: ids are digits, as many as the hash has |
| tests/hash/object_id.rs | sha1::empty_blob | covered | `core/core_tests`: ids of known objects |
| tests/hash/object_id.rs | sha1::empty_tree | covered | `core/core_tests`: ids of known objects |
| tests/hash/object_id.rs | sha1::rfc_3174 | translated | `core/core_tests`: ids of known objects, SHA-1 of known messages |
| tests/hash/object_id.rs | sha1::shambles | translated | `core/core_tests`: messages made to have the same SHA-1 are refused |
| tests/hash/object_id.rs | sha256::empty_blob | covered | `core/core_tests`: ids with SHA-256 |
| tests/hash/object_id.rs | sha256::empty_tree | covered | `core/core_tests`: ids with SHA-256 |
| tests/hash/oid.rs | is_empty_blob | covered | `core/core_tests`: ids of known objects |
| tests/hash/oid.rs | is_empty_tree | covered | `core/core_tests`: ids of known objects |
| tests/hash/oid.rs | is_null | translated | `core/core_tests`: ids of known objects |
| tests/hash/oid.rs | is_null_sha256 | translated | `core/core_tests`: ids of known objects |
| tests/hash/oid.rs | to_hex_with_len::display_entire_range_sha1 | translated | `suite/names` ids |
| tests/hash/oid.rs | to_hex_with_len::display_entire_range_sha256 | translated | `suite/names` ids |
| tests/hash/oid.rs | to_prefix::turns_byte_ranges_into_standalone_prefixes | not applicable | a part from the middle of an id; git has only beginnings |
| tests/hash/prefix.rs | cmp_oid::it_detects_equality_sha1 | translated | `suite/names` ids: `rev-parse --disambiguate` among ids that begin alike |
| tests/hash/prefix.rs | cmp_oid::it_detects_equality_sha256 | translated | `suite/names` ids: `rev-parse --disambiguate` among ids that begin alike |
| tests/hash/prefix.rs | cmp_oid::it_detects_inequality_sha1 | translated | `suite/names` ids: `rev-parse --disambiguate` among ids that begin alike |
| tests/hash/prefix.rs | cmp_oid::it_detects_inequality_sha1_and_sha256 | not applicable | compares ids of two hashes; a repository has one |
| tests/hash/prefix.rs | cmp_oid::it_detects_inequality_sha256 | translated | `suite/names` ids: `rev-parse --disambiguate` among ids that begin alike |
| tests/hash/prefix.rs | cmp_oid::sha256_prefix_longer_than_sha1_candidate | not applicable | compares ids of two hashes; a repository has one |
| tests/hash/prefix.rs | from_hex_nonempty::id_2_chars_and_less | translated | `suite/names` ids |
| tests/hash/prefix.rs | from_hex_nonempty::id_6_chars | translated | `suite/names` ids |
| tests/hash/prefix.rs | from_hex_nonempty::id_7_chars | translated | `suite/names` ids |
| tests/hash/prefix.rs | from_hex_nonempty::id_always_too_long | translated | `suite/names` ids |
| tests/hash/prefix.rs | from_hex_nonempty::id_empty | translated | `suite/names` ids |
| tests/hash/prefix.rs | from_hex_nonempty::id_too_long | translated | `suite/names` ids |
| tests/hash/prefix.rs | hex_output::panics_when_buffer_is_too_small_for_odd_prefix | not applicable | a buffer of the caller in Rust |
| tests/hash/prefix.rs | hex_output::writes_only_the_significant_hex_digits | translated | `suite/names` ids |
| tests/hash/prefix.rs | new::errors_if_hex_len_is_longer_than_oid_len_in_hex | translated | `suite/names` ids |
| tests/hash/prefix.rs | new::errors_if_hex_len_is_too_short | translated | `suite/names` ids |
| tests/hash/prefix.rs | new::various_valid_inputs_sha1 | translated | `suite/names` ids |
| tests/hash/prefix.rs | new::various_valid_inputs_sha256 | translated | `suite/names` ids |
| tests/hash/prefix.rs | reverse_hex::matches_change_ids_at_odd_nibbles | not applicable | the digits of the change ids of Jujutsu; git has none |
| tests/hash/prefix.rs | reverse_hex::validates_reverse_hex_like_forward_hex | not applicable | the digits of the change ids of Jujutsu; git has none |
| tests/hash/prefix.rs | serde_rejects_lengths_beyond_digest_and_preserves_short_prefixes | not applicable | the serialization of a type of Rust |
| tests/hash/prefix.rs | try_from::id_6_chars | translated | `suite/names` ids |
| tests/hash/prefix.rs | try_from::id_7_chars | translated | `suite/names` ids |
| tests/hash/prefix.rs | try_from::id_always_too_long | translated | `suite/names` ids |
| tests/hash/prefix.rs | try_from::id_to_short | translated | `suite/names` ids |
| tests/hash/prefix.rs | try_from::id_too_long | translated | `suite/names` ids |
| tests/hash/prefix.rs | try_from::invalid_chars | translated | `suite/names` ids |

Where git and gitoxide differ, or git is no model:

- gitoxide wants four digits for the beginning of an id. git does too where one object is meant, but `rev-parse --disambiguate` lists from two digits on, and bgit with it.
- In a repository with SHA-1 git takes 41 digits for an object that is in a pack, and does not look at the last one. bgit refuses them, as both do for a loose object.
- With more than 64 digits `git rev-parse --disambiguate` is stopped by an assertion of its own. bgit lists nothing.
- gitoxide shows as many digits as asked for, also none. git shows at least four, and for 0 all of them in `ls-tree`, `ls-files` and `show-ref`.
- git takes any word for a number of digits, such as `--short=x`, and reads it as 0. bgit refuses what is no number.
