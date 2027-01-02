# Design

## Context

See `proposal.md` for the reasons. What shapes the approach:

- gitoxide's tests are Rust. Most call a function of a crate; others open a repository that a shell script makes by running `git` (403 such scripts in the whole tree).
- `config/values_tests.blood`, `config/include_tests.blood` and `pretty/color_tests.blood` were already made this way from gitoxide 0.62. This change extends that method.
- bgit has two places for tests: `test` blocks in `X/X_tests.blood` for pure functions, and `suite/X.blood`, which compares the program with git.
- `CONVENTIONS.md` forbids Python, C and `unsafe`, and any special treatment of a test.

## Goals / Non-Goals

**Goals:**
- A method that several agents can follow at the same time, one crate each, without reading each other's work.
- A check by machine that nothing of a crate was forgotten.

**Non-Goals:**
- The same number or structure of tests as gitoxide. One case of bgit may answer for several of theirs.
- An interface like gitoxide's. bgit gets no function only to satisfy a test.

## Decisions

### 1. The commit is fixed at 5fde445
It is the reference that `CONVENTIONS.md` and `THIRD-PARTY.md` already name. A newer one would move the target during the work. The source is fetched outside the repository; only the inventory and the translated cases come in.

### 2. One inventory file for each crate
`docs/gitoxide-tests/<crate>.md` has one table: file, test, verdict, and case or reason. Files apart let agents work side by side without conflicts. One big file, or issues on GitHub, would be harder to check and to review.

A test is named by its file, its enclosing modules and its function, since names repeat between modules.

### 3. The check is a shell script
`sh scripts/gitoxide-inventory.sh GITOXIDE_DIR [CRATE...]` lists the tests of a crate from its source, compares them with the inventory and prints the count of each verdict. It exits with 0 only if they agree. It is `sh`, like `complexity.sh`. CI does not run it, as it needs gitoxide's source and the inventory changes only with this work.

It finds tests by their attribute (`#[test]` and forms such as `#[crate::test]`). Tests that a macro makes are not seen; whoever does a crate looks for such macros and adds a line by hand, marked `macro`, which the check accepts.

### 4. How to choose the verdict
In this order:
1. It tests only Rust: types, traits, iterators, allocations, serde, features → `not applicable`.
2. Neither git 2.43 nor its documentation shows the behaviour → `not applicable`.
3. A case of bgit already has the same input class and would fail if the behaviour broke → `covered`. Name it. A similar title is not enough: read the case.
4. Otherwise → `translate`, and `translated` when its case is in.

A function that bgit lacks is no reason for `not applicable`: the case checks the refusal.

### 5. Where a case goes
- Parsing and writing of bytes: a `test` block in the package. Its expected value is written down after running git 2.43 once.
- Whatever needs a repository or prints: `suite/`, where git runs beside bgit each time. This is preferred when both would do, since nothing can go stale.

Repositories are built again with the tools of `suite/`, not by bringing in gitoxide's scripts. Small damaged files may be copied as bytes, with their origin.

### 6. Faults are mended in the task that finds them
A crate is finished only when its cases pass, so the mend belongs to it. If a fault needs a design of its own, bgit refuses the case with `unsupported:` first, and the function goes to `FUNCIONES.md` under "Falta". A wrong result never stays.

### 7. Pilot first, then a decision
`gix-object` is small and reads data that may be damaged. At its end we know the share of each verdict and the faults found. The later groups stay as planned, but do not start before the owner has seen those numbers.

### 8. Order by risk
1. Foreign or damaged data: `object`, `pack`, `odb`, `index`, `ref`.
2. Text that is interpreted: `url`, `refspec`, `date`, `revision`, `pathspec`, `config` and their like.
3. Operations: `diff`, `merge`, `status`, `blame` and what they stand on.
4. Network, then `gix` itself. Its 1,229 tests go last because they use all other crates, so many should be covered by then.

### Crates out of scope
2,713 tests: `gix-tix`, `gix-reqwest`, `tests`, `gix-path`, `gix-error`, `gix-notify`, `gix-fsmonitor`, `gix-fsmonitor-daemon`, `gix-command`, `gix-fs`, `gix-encoding`, `gix-trace`, `gix-utils`, `gix-parallel`, `gix-zlib`, `gix-tempfile`, `gix-prompt`, `gix-sec`, `gix-macros`, `gix-hashtable`, `gitoxide-core`, `src`. They are the interface, helpers for Rust and the system, or functions outside bgit's plan. This was judged by the crate's purpose, not test by test; task 1.4 looks at the doubtful ones.

## Risks / Trade-offs

- [`covered` is claimed too easily] → The entry names the case, and the review of each crate opens a sample of ten such entries.
- [Expected values are taken from gitoxide by habit] → The header of each file says that git 2.43 gave them; cases in `suite/` run git itself.
- [The local git is not 2.43] → Check `git --version` before writing down a value. Some machines used so far had 2.47 and 2.56.
- [Good results are read as "compatible with git"] → gitoxide tests little of what commands print, and nothing of rebase. The run of git's tests stays as the next step.
- [The examiner's harness is lost while it waits] → A copy is in `~/bgit-exam-archive`, outside the repository. It has the scripts, the results and the report, not git's tests, which the examiner fetches again. Its `results/` quote those tests: only the examiner opens them.
- [CI becomes slow] → Prefer `test` blocks for parsing, and split suites in `test-all.sh` as its table allows.

## Open Questions

- How many of the 4,835 have to be translated? The pilot gives a first estimate. It changes the length of the work, not the method.
