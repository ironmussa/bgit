# Tests of gix-fsck

The tests of the crate `gix-fsck` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/connectivity/mod.rs | blob_existence_errors_are_not_missing_objects | not applicable | a Rust trait that fails on purpose, and what class its error has. Objects that are there but cannot be read: `suite/fsck` damage |
| tests/connectivity/mod.rs | failed_existence_retries_keep_completed_results | not applicable | the state of a Rust object that is called again after an error; `fsck` runs once. That each missing blob is told once: `suite/fsck` sieved, `told once` |
| tests/connectivity/mod.rs | missing_blobs | translated | `suite/fsck` sieved: `blobless`, with the promise of the server and without it; what each commit lacks with `rev-list --missing=print` |
| tests/connectivity/mod.rs | missing_trees | translated | `suite/fsck` sieved: `treeless`, the same way |
| tests/connectivity/mod.rs | missing_trees_are_not_reported_again_during_retries | not applicable | the same. That each missing tree is told once: `suite/fsck` sieved, `told once` |
| tests/connectivity/mod.rs | no_missing | translated | `suite/fsck` sieved: `whole` |
