# Tests of gix-quote

The tests of the crate `gix-quote` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/quote.rs | ansi_c::quote::every_byte_round_trips | translated | `suite/attr` quoted: names |
| tests/quote.rs | ansi_c::quote::matches_git_quote_c_style | translated | `suite/attr` quoted: names |
| tests/quote.rs | ansi_c::undo::a_quote_that_is_never_closed_is_an_error | translated | `suite/attr` quoted: read back |
| tests/quote.rs | ansi_c::undo::fuzzed | translated | `suite/attr` quoted: read back |
| tests/quote.rs | ansi_c::undo::out_of_quote_characters_can_be_passed_and_will_not_be_consumed | translated | `suite/attr` quoted: read back |
| tests/quote.rs | for_display::safe_ascii_and_unicode_remain_unchanged | not applicable | a form with `\x1b` for messages of gitoxide; git has no such form |
| tests/quote.rs | for_display::terminal_controls_and_ambiguous_bytes_are_quoted_losslessly | not applicable | a form with `\x1b` for messages of gitoxide; git has no such form |
| tests/quote.rs | single::complex | translated | `suite/attr` quoted: for a shell |
| tests/quote.rs | single::empty | translated | `suite/attr` quoted: for a shell |
| tests/quote.rs | single::existing_exclamation_mark_gets_escaped | translated | `suite/attr` quoted: for a shell |
| tests/quote.rs | single::existing_quote_gets_escaped | translated | `suite/attr` quoted: for a shell |
| tests/quote.rs | single::unquoted_becomes_quoted | translated | `suite/attr` quoted: for a shell |
