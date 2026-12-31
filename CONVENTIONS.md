# bgit: a Git library in Blood

Port of gitoxide's functions (reference: gix at commit 5fde445) with git 2.98.0 as the judge of results (`scripts/judge-git.sh` installs it).

## Layout
One workspace. `core/` is package `bgit` (namespace `bgit`); every other folder `X/` is package `bgit.X` (namespace `bgit.X`).
- core: `sys` (Fault, byte paths, be32/be64/hex, files), `id` (Id: the id of an object with its length; `raw` for its bytes, `hex` for its digits), `hash` (kinds, object_id, sha1, Lanes: 8 at once), `sha` (generated), `delta`,
  `odb` (Files, Odb, Cache: packs, loose, alternates), `commits` (commit facts, commit-graph, shallow), `repo` (discover, resolve, head_id), `lock` (Lock).
- A repository names its objects with SHA-1 or SHA-256: `bgit.Hash`, which `Repo`, `Odb` and what they open carry as `hash`. Never write 20 or 40 for the length of an id: `hash.len()` and `hash.digits()`, and
  `hash.to_id`, `hash.parse_id`, `hash.sum`, `hash.object_id` to make one. `bgit.NO_ID` stands where there is none and has no digits, so `hash.or_null(id)` writes it, and `is_null` asks for it, not `==`.
  What another repository, a server or a bundle sends has the format that it names, not that of the repository here.
- A library function never prints and never exits: it returns a value or fails with `bgit.Fault { msg }`. Only `main` prints.
- Every package has `main` in `main.blood`: a small command line for tests, `usage:` in its doc comment.

## Rules
- core/ has one owner (the coordinator). Do not edit it. If something is missing, write it in your package in a file `extra.blood` and list it in NOTES.md
  under "for core"; if something is wrong, say exactly what.
- Only touch your own folder, and add your package to `members` in workspace.blood (one word; others do the same, so re-read the file just before editing).
  To check only yours: `blood check bgit.X`. If another package is broken at that moment, wait and retry; never fix it for them.
- Paths, names and messages are bytes ([u8]), never assumed to be UTF-8. No `unsafe`, no C, no FFI symbols. `ffi: Ffi { symbols: [] }` in package.blood is
  needed for std.os and is fine.
- `bgit.text` makes a `str` of any bytes and loses none; `bgit.raw` and `bgit.put_text` give the bytes back. Whatever is written, to a file or a stream, and may hold a
  name, a path or a message goes through one of these two, never through `std.bytes.of_str` or `push_str`.
- Copy no code between packages. Depend on the package that has it (Dep { name: "bgit", allow_ffi: true }), or list it under "for core".
- Never special-case a test. What is not supported fails with a clear message that starts with "unsupported:", never with a wrong result.
- Writers use Lock, write new content fully before renaming, and leave the repository unchanged on error.
- Damaged input gives a Fault, never a trap or endless loop.
- Blood 0.0.24: read `skills/blood/SKILL.md` and `docs/guide/{language,ownership,effects,perf}.md` of Blood; copy idioms from core/.

## Tests
The comparisons with git are in Blood, in the package `suite/`: `suite/X.blood` has the cases of X, `suite/suite.blood` what all use (running git and bgit, sections, seeded choices, counts), and two kinds of
twin repositories stand in `suite/twins.blood` (two worktrees that get the same commands) and `suite/pairs.blood` (one worktree with two git dirs). `bin/suite X [--quick] [SECTION...]` builds what it needs,
makes repositories below work/X, compares with git byte for byte, prints counts, and gives exit 0 only if all pass. `BGIT` names another bgit, `NO_BUILD=1` builds nothing.
`--sha256` makes the repositories of the cases in that format (not where a suite has an environment of its own); `format` runs the commands there and between repositories of both formats, checks that what does not work says "unsupported:", and that git finds the same repository after them.
`--but SECTION...` runs all other sections, `--share K/N` one share of the cases of those sections that ask `Suite.mine`.
`test-all.sh` runs the suites at the same time (`JOBS`), each in a folder of its own in `/tmp`, and the long ones in parts by its table `split`; what the table does not name runs in one more part. `work/times.log` has
the seconds of each part: split a suite that takes much longer than the others. If its sections use `s.rng`, set `s.apart`, so that they choose the same cases alone as together.
`test-changed.sh` runs only the parts that run a changed function; of those that run a function that nearly everything uses, the quickest 12 (`--wide`: all). It reads `tests-map.txt`, which `COVER=1 QUICK=1 sh test-all.sh` measures with programs that count their functions; `COVER=1 ONLY="X"` renews the lines of X. Renew it when a suite is new or split,
and when `test-changed.sh` says that it is old. A part that is not in it always runs.
For a new suite add the name to `suite/main.blood`, to `test-all.sh` (with the package whose program it runs, if any) and to `.github/workflows/tests.yml`. All files there share one namespace: names begin with that of the suite. A program that git calls in a
case (a filter, a server) is `suite tool NAME`; small hooks and editors are `sh`. No Python, neither in the repository nor in what a case runs.
Plus `test` blocks in `X/X_tests.blood` for pure functions and property tests of parsers.
Set GIT_CONFIG_NOSYSTEM=1, GIT_CONFIG_GLOBAL=/dev/null, fixed dates and names for determinism.

## Working in parallel (from round 1)
- Every function also appears in the program: put it in your own file `cli/<area>.blood` and add only the dispatch and usage lines to `cli/main.blood`. Tests in
  `suite/X.blood` run it through `bin/bgit` where that makes sense. Build with your own database and output while others build:
  `blood build ... --db work/X/db -o bin/X`; only rebuild `bin/bgit` when you need it, to `work/X/bgit`.
- Another package may be edited only by its owner of the round, except for making an item `pub` or fixing a plain bug: then rerun its suite and say so.
- Library first: a function takes ids, stores and options and returns values or Faults; the command line only parses and prints.
- Only two cores are shared by everyone. Test with `--quick` while developing and `sh test-changed.sh` at the end; everything runs in CI each night. Never time things for a claim.
- Commit only when asked. Nothing is ever pushed or sent to a real server: remotes in tests are folders and local processes under work/X.
- Hand back: what works, the public API in short, tests with counts, known differences from git, and what core or others should get.

## Licence: the library is to be MIT
- git is GPL-2.0. Do not open git's source code (`/home/claude/bench/repos/wt` apart from its `Documentation/`, `git.git`, the web, or from memory) and do not copy its tables, comments or structure.
  What you may use: git's documentation (man pages, `Documentation/`, the format and protocol descriptions), what the program `git` does when you run it, RFCs, and gitoxide
  (MIT/Apache-2.0, /home/claude/src/gitoxide; name the file you follow in NOTES.md). The repositories above may still be used as data in tests.
- Whoever compares our code with git's source writes down what is found as behaviour, never as code, and does not write the replacement.
- git's own tests (`t/` of its repository) are GPL-2.0 too. They may be run against bgit, unchanged and outside of this repository; nothing of them comes in here, neither copied nor translated.
  One agent, the examiner, runs them and may read them and what helps them (`t/`), but not git's other source. It writes down each finding as behaviour in its own words ("`git X` with an empty file
  ends with code 1") and writes no code of bgit and no case of `suite/`. Whoever mends bgit gets that text alone, tries it with the program `git`, writes a case of their own, and does not open the tests.
- gix is no judge: its tests say what to try, but what is right is what `git` 2.98.0 does.
- Tests from gitoxide (commit 5fde445). They may be read and translated, unlike git's. `docs/gitoxide-tests/<crate>.md` gives each test of a crate one verdict: `covered`, `translate`, `translated`
  or `not applicable`, with the case or the reason; `sh scripts/gitoxide-inventory.sh DIR` checks it.
  - What a program shows is a case in `suite/`, which asks git itself; a pure function gets a `test` block in `X/X_tests.blood`, with values that git gave.
  - Where gitoxide and git differ, the case follows git. Where git's answer is no model (left memory, damage taken as sound), the case checks that bgit refuses, and the list and `NOTES.md` say why.
  - What bgit lacks gets a case that checks for `unsupported:`.
  - The head of the file names gitoxide, its licence, the crate and the files it follows, and `THIRD-PARTY.md` has a line for it.
- Messages that have to be the same as git's are taken from its output.
- If you find that you remember how git does something inside, do not build on it: work out the rule by running git, design your own way, and say so in your report.
