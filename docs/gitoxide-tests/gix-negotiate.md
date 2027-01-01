# Tests of gix-negotiate

The tests of the crate `gix-negotiate` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/baseline/mod.rs | run | not applicable | the test replays exact "have" sequences of gitoxide's three algorithms against baseline recordings; bgit uses its own consecutive negotiation (net/negotiate.blood after gix-negotiate, NOTES.md); the fetch result (complete pack, correct refs) is tested by `suite/net` fetch and `suite/depth` shallow |
| tests/negotiate.rs | missing_parents_are_skipped_like_shallow_boundaries | covered | `suite/depth` shallow: fetches from and into shallow repositories whose parents are at the border |
| tests/negotiate.rs | size_of_entry | not applicable | Rust memory layout: size_of for negotiation entry struct |
| tests/negotiate.rs | window_size::initial_value_without_previous_window_size | not applicable | gitoxide's growth sequence (16, 32, ..., 19824) differs from git's (16, 32, ..., 16384); bgit follows git's schedule (net/proto.blood:345); the fetch result is tested by `suite/net` fetch |
| tests/negotiate.rs | window_size::transport_is_not_stateless | not applicable | gitoxide's growth sequence for stateful connections (caps at 96) differs from git's; bgit follows git's schedule (net/proto.blood:345) |
| tests/negotiate.rs | window_size::transport_is_stateless | not applicable | gitoxide's growth sequence for stateless connections (up to 19824) differs from git's (up to 16384); bgit follows git's schedule (net/proto.blood:345) |
