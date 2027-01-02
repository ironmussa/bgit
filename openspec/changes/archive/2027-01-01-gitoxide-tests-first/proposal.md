# Proposal

## Why

bgit needs a large, independent set of cases to find where it differs from git. git's own tests are GPL-2.0, so only an examiner may read them and nothing of them may enter the repository. gitoxide's tests are MIT or Apache-2.0: anyone may read and translate them, and bgit already follows gitoxide's functions. They come first; the full run of git's tests waits.

## What Changes

- Every test of gitoxide at commit 5fde445 in the crates in scope gets a verdict in an inventory: covered, to translate, translated, or not applicable, with the place or the reason.
- The tests that apply and that bgit lacks are translated to Blood. The inputs come from gitoxide; the expected results come from git 2.43.
- Faults of bgit that these cases show are mended.
- `gix-object` (192 tests) goes first, alone. What it shows gives the size of the rest, and the owner decides then whether to go on.
- `CONVENTIONS.md` and `THIRD-PARTY.md` say how cases are taken from gitoxide and how their origin is named.

Size, counted by test attributes in the source: 7,548 tests in all, 4,835 in the crates in scope. Many of those test only a Rust interface or something that `suite/` already compares, so fewer will be translated. How many is not known before the inventory.

### Out of scope

- gitoxide as a judge. Where it and git differ, git is right.
- Running gitoxide's tests against bgit: they call Rust functions, not a program.
- Commands that gitoxide does not test, such as rebase (`gix-rebase` and `gix-sequencer` have no tests). `suite/` stays their only check.
- The full run of git's tests. It is paused, not dropped, and follows this change.
- The three known causes of about 70 of the 216 failures in the examiner's pilot: `GIT_PRINT_SHA1_ELLIPSIS`, `index.lock` after SIGTERM, `log.excludeDecoration` without a value. They are mended apart from this change.
- git 2.98 as the judge.

## Capabilities

### New Capabilities
- `gitoxide-cases`: how the tests of gitoxide are classified, translated and judged, and when that work is finished.

### Modified Capabilities

None.

## Impact

- New: `docs/gitoxide-tests/`, one inventory for each crate, and `scripts/gitoxide-inventory.sh`, which checks them.
- Tests: `X/*_tests.blood` and `suite/*.blood` of the packages concerned.
- Code: any package in which a case shows a fault, `core/` included.
- Documents: `CONVENTIONS.md`, `THIRD-PARTY.md`, `NOTES.md` of the packages.
- CI takes longer as cases are added. No new dependency at run time.
