# Tests of gix-actor

The tests of the crate `gix-actor` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/signature/decode.rs | tests::parse_signature::email_with_space | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| src/signature/decode.rs | tests::parse_signature::empty_name_and_email | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| src/signature/decode.rs | tests::parse_signature::invalid_signature | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| src/signature/decode.rs | tests::parse_signature::invalid_time | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| src/signature/decode.rs | tests::parse_signature::negative_offset_0000 | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| src/signature/decode.rs | tests::parse_signature::negative_offset_double_dash | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| src/signature/decode.rs | tests::parse_signature::tz_minus | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| src/signature/decode.rs | tests::parse_signature::tz_plus | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| tests/actor/identity.rs | lenient_parsing | translated | `suite/names` actors |
| tests/actor/identity.rs | round_trip | translated | `suite/names` actors |
| tests/actor/signature.rs | parse_missing_timestamp | translated | `suite/names` actors |
| tests/actor/signature.rs | parse_timestamp_with_trailing_digits | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| tests/actor/signature.rs | round_trip | translated | `suite/names` actors |
| tests/actor/signature.rs | signature_ref_round_trips_with_seconds_in_offset | translated | `suite/names` actors; `write/write_tests`: signatures of odd shape |
| tests/actor/signature.rs | trim | translated | `suite/names` actors |
| tests/actor/signature.rs | write_to::invalid::email | translated | `suite/names` people: git cleans such a name and takes it |
| tests/actor/signature.rs | write_to::invalid::name | translated | `suite/names` people: git cleans such a name and takes it |
| tests/actor/signature.rs | write_to::invalid::name_with_newline | translated | `suite/names` people: git cleans such a name and takes it |

Where git and gitoxide differ, or git is no model:

- gitoxide refuses to write a name or mail with `<`, `>` or a line end. git leaves these characters out, and at both ends also blanks, control characters and `, : ; " ' \`, but not dots. Section people compares both.
- A name that has nothing else is refused by both in a new object. For a reflog git writes an empty name then; bgit refuses that too, because it has one rule for who acts (`cli/NOTES.md`).
- `blame` of a commit from before 1970 ends with 128 in both. git has then written the id of the first line; bgit writes no part of a line.
