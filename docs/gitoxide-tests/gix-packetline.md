# Tests of gix-packetline

The tests of the crate `gix-packetline` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/async_io/read.rs | tests::resume_and_finish_use_the_validated_length | not applicable | Rust async I/O internals: poll_fill_line with PartialLine state machine and Waker |
| tests/packetline/decode.rs | streaming::error_on_empty_line | translated | `suite/serve` wire: "length 4", "length 4 then flush", "length 4 before want" send 0004 to upload-pack and compare git's and bgit's answers; `suite/serve` push: "options" sends an empty push option. git differs from gitoxide: the pkt-line parser accepts 0004 (git sends it for empty push options), but upload-pack rejects it in the ref advertisement |
| tests/packetline/decode.rs | streaming::error_on_error_line | covered | `net_tests.blood: "errors of a server"` parses an ERR line from a scripted server |
| tests/packetline/decode.rs | streaming::error_on_invalid_hex | covered | `net_tests.blood: "packet limits"` feeds "00g0" and "-001" to the reader |
| tests/packetline/decode.rs | streaming::error_on_oversized_line | covered | `net_tests.blood: "packet limits"` feeds "fff1" and "ffff" to the reader |
| tests/packetline/decode.rs | streaming::flush | covered | `net_tests.blood: "packets survive any cutting"` generates flushes in random sequences |
| tests/packetline/decode.rs | streaming::ignore_extra_bytes | covered | `net_tests.blood: "packets survive any cutting"` feeds streams in random chunks and checks consumption |
| tests/packetline/decode.rs | streaming::incomplete::missing_data_bytes | covered | `net_tests.blood: "packet limits"` and `"packets survive any cutting"` test partial data |
| tests/packetline/decode.rs | streaming::incomplete::missing_hex_bytes | covered | `net_tests.blood: "packet limits"` feeds b"00" and checks None |
| tests/packetline/decode.rs | streaming::round_trip::empty_sideband_payload_is_invalid_instead_of_panicking | not applicable | Rust API: PacketLineRef::decode_band() on empty Data; bgit has no such method |
| tests/packetline/decode.rs | streaming::trailing_line_feeds_are_not_removed_automatically | covered | `net_tests.blood: "packets survive any cutting"` checks data byte-for-byte including newlines |
| tests/packetline/read/sideband.rs | lines_are_continued_after_pending_reads_with_block_on | not applicable | Rust async I/O: AsyncRead with alternating Poll::Pending |
| tests/packetline/read/sideband.rs | progress_and_data_sidebands_with_block_on | covered | `net_tests.blood: "side bands put together again"` verifies sideband 1 data reassembly |
| tests/packetline/read/sideband.rs | progress_handler_panic_leaves_reader_reusable_with_block_on | not applicable | Rust panic safety: catch_unwind on progress handler callback |
| tests/packetline/read/sideband.rs | truncated_prefix_or_payload_after_pending_reads | not applicable | Rust async I/O: AsyncRead with alternating Poll::Pending on truncated packets |
| tests/packetline/read/sideband.rs | with_sidebands_is_send | not applicable | Rust trait bound: Send on sideband reader type |
