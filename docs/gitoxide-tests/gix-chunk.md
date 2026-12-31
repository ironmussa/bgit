# Tests of gix-chunk

The tests of the crate `gix-chunk` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/decode.rs | malformed_chunk_tables_are_validation_errors | translated | `suite/graph` chunks: each entry of the table without its name, at the end, past the end and behind the next, a chunk twice, the end too early and missing; header: `no chunks`, `chunks beyond the end`. An empty chunk is no fault of the table for git, only of the chunk |
