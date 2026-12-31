# Tests of gix-bitmap

The tests of the crate `gix-bitmap` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/bitmap.rs | fuzzed::ewah_artifacts_run_fuzzer | translated | `suite/packs` bitmaps. The files of gitoxide's fuzzer are not copied; the kinds of damage in them are made by hand |
| tests/bitmap.rs | fuzzed::literal_only_bitmaps_preserve_all_set_bits | translated | `suite/packs` bitmaps: `plain words` |
| tests/bitmap.rs | fuzzed::non_zero_padding_bits_in_last_literal_word_are_rejected | translated | `suite/packs` bitmaps: `padding` |
| tests/bitmap.rs | fuzzed::runaway_run_length_is_rejected | translated | `suite/packs` bitmaps: `endless` |
| tests/bitmap.rs | fuzzed::zero_padding_bits_in_last_literal_word_are_accepted | translated | `suite/packs` bitmaps: `plain words`, whose number of bits is no multiple of 64 |
