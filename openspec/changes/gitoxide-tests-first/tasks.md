# Tasks

"Do a crate" means: classify each test, translate those that apply, mend the faults they show, and write the differences from git in `NOTES.md`. Verify each crate with `sh scripts/gitoxide-inventory.sh DIR <crate>` (passes, no `translate` left), `blood check`, and `blood test` and `bin/suite X --quick` of each package touched. The number in brackets is its count of tests.

## 1. Method

- [x] 1.1 Start from `origin/main` with #8 and #12 in it; verify that `git log` shows 8d262df and 986eeb7 and that `git --version` says 2.43
- [x] 1.2 Write `scripts/gitoxide-inventory.sh`; verify that it counts 192 tests in `gix-object`, and that it fails for a missing entry, an entry without case or reason, and an entry for a test that does not exist
- [x] 1.3 Describe the method in `CONVENTIONS.md` (origin, git as judge, verdicts, place of a case) and add the test files to `THIRD-PARTY.md`; verify that both name commit 5fde445 and agree with `design.md`
- [x] 1.4 Look through the crates out of scope that touch git's behaviour (`gix-path`, `gix-command`, `gix-fs`, `gix-encoding`, `gix-sec`, `tests`, `gitoxide-core`); verify that `docs/gitoxide-tests/README.md` lists every crate as in or out, with a reason
- [x] 1.5 Save the examiner's harness and `work/exam/pilot.md` from the machine at Railway to a place outside this repository; verify that the counts of its results agree with the report (done: `~/bgit-exam-archive`, 216 failures of 2,005 for b7947c1, none for git itself)

## 2. Pilot: gix-object

- [x] 2.1 Classify the 192 tests in `docs/gitoxide-tests/gix-object.md`; verify that the inventory check passes
- [x] 2.2 Translate the cases for commits and their messages, and mend what they show; verify with `blood test` and the suites of the packages touched
- [x] 2.3 Translate the cases for tags, trees, modes, headers and signatures, damaged ones included, and mend what they show; verify as in 2.2, and that no entry says `translate`
- [x] 2.4 Report the share of each verdict, the faults found and an estimate for the rest; verify that the owner has decided whether groups 3 to 6 go on (decided: group 3 goes on, with git 2.98 as the judge of its suites; the others are decided after it)

## 3. Foreign or damaged data

- [x] 3.1 Do `gix-hash` (71), `gix-validate` (330, of which macros make 317) and `gix-actor` (18)
- [x] 3.2 Do `gix-pack` (183) and `gix-bitmap` (5)
- [x] 3.3 Do `gix-odb` (165)
- [x] 3.4 Do `gix-commitgraph` (40), `gix-chunk` (1), `gix-shallow` (2) and `gix-fsck` (6)
- [x] 3.5 Do `gix-index` (131)
- [x] 3.6 Do `gix-ref` (226, of which macros make 10) and `gix-lock` (19)

## 4. Text that is interpreted

- [x] 4.1 Do `gix-config` (424) and `gix-config-value` (64), beginning with what the files from 0.62 already cover
- [x] 4.2 Do `gix-url` (215)
- [x] 4.3 Do `gix-refspec` (83) and `gix-date` (139)
- [x] 4.4 Do `gix-revision` (137), `gix-revwalk` (6) and `gix-traverse` (74)
- [x] 4.5 Do `gix-pathspec` (68), `gix-glob` (46), `gix-ignore` (13), `gix-attributes` (48) and `gix-quote` (13)
- [x] 4.6 Do `gix-mailmap` (24), `gix-submodule` (32) and `gix-note` (17)

## 5. Operations

- [x] 5.1 Do `gix-diff` (152) and `gix-imara-diff` (40)
- [x] 5.2 Do `gix-merge` (116)
- [x] 5.3 Do `gix-discover` (82) and `gix-dir` (105)
- [x] 5.4 Do `gix-status` (65) and `gix-filter` (80)
- [x] 5.5 Do `gix-worktree` (72), `gix-worktree-state` (37), `gix-worktree-stream` (7) and `gix-archive` (4)
- [x] 5.6 Do `gix-blame` (84)

## 6. Network and the whole library

- [ ] 6.1 Do `gix-packetline` (16), `gix-transport` (138), `gix-protocol` (30) and `gix-negotiate` (6)
- [ ] 6.2 Do `gix-credentials` (91)
- [ ] 6.3 Classify the tests of `gix` (1229) in `docs/gitoxide-tests/gix.md`; verify that the inventory check passes
- [ ] 6.4 Split what `gix` leaves to translate into tasks by area, added below this one; verify that every entry that says `translate` belongs to one of them

## 7. Whole

- [ ] 7.1 Run the inventory check for all crates in scope and `sh test-all.sh`, also with `SHA256=1` for the suites that `bin/suite format` names; verify that all pass and no entry says `translate`
