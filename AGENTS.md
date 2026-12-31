# bgit, for agents

A Git library and program in Blood, with git 2.98.0 as the judge of every result.

## Read first
- `CONVENTIONS.md`: the rules of this repository. They win over everything below and over Blood's own guides.
- `.claude/skills/blood/SKILL.md`: how to write Blood, with `references/` and `examples/`. It is the copy that comes with Blood 0.0.24, the version in `workspace.blood`.
  Do not follow the guide of a newer version: the language breaks between versions.
- `X/NOTES.md` before you change package `X`: its limits and the sources it follows.

## Do not forget
- Never open or copy git's source code, not even from memory (`CONVENTIONS.md`, "Licence"). Learn the behaviour from the man pages and by running `git`. Its tests neither: only the examiner opens them.
- No `unsafe`, no C, no FFI symbols. Paths, names and messages are bytes, not UTF-8.
- What is not supported fails with `unsupported:`, never with a wrong result. Never special-case a test.
- Before you write a helper, look for it: `blood map --sig 'std.*<word>*'` and `core/`.
- New comparisons with git go in `suite/`, in Blood; write no Python. What is right comes from running `git`, never from bgit's own code.
- Commit only when asked.
- `main` is linear: never make a merge commit on it. Work reaches it without a pull request, unless the user asks for one. Read `docs/agents/landing.md` before you land, publish or open a pull request ("aterriza", "publica", "abre PR").

## Commands

    blood pkg fetch                                 # once
    sh scripts/judge-git.sh ~/.local/opt/git-2.98.0  # once: the git to compare with; put its bin/ first in PATH, the git of the system is another version
    blood check bgit.X                              # one package; without a name, everything
    blood test bgit.X                               # its test blocks
    blood lint X/                                   # advice on what you changed
    blood build bgit.cli.main --opt 3 --lto thin -o bin/bgit
    blood build bgit.suite.main --release -o bin/suite
    bin/suite X --quick                             # comparison with git
    bin/suite X --quick --sha256                    # the same in repositories with SHA-256; `bin/suite format` has what works there
    sh test-changed.sh                              # what your change can break, and nothing else; --list only names it, --wide leaves nothing out
    QUICK=1 sh test-all.sh                          # all of them, short, as many at once as there are cores (JOBS)
    ONLY="merge gc" QUICK=1 sh test-all.sh          # some; logs in work/X.log, seconds of each part in work/times.log
    sh complexity.sh [FILE...]                      # complexity of each function against complexity.txt; `sh scripts/git-hooks/install.sh` makes it run before each commit

In funny (when you have the tool `funny_run_checks`), run the tests with it and not in Bash, so that the user sees each part live: kind `test`, command `FUNNY_TEST_EVENTS=1 sh test-changed.sh`.
The same for `test-all.sh`, with `background: true` when it runs everything. The scripts tell what runs with `scripts/events.sh`; without that variable they print nothing more.

Finished means: `sh test-changed.sh` passes: it runs `blood check`, and the test blocks and comparisons with git that the change can break. Say what you did not run.
Do not run all suites unless the user asks: CI does it each night. The smaller the change, the less runs: land each topic by itself. When `test-changed.sh` leaves parts to the night, say how many.

`blood guide <topic>` and `blood show --docs <symbol>` answer offline. Builds need Clang 16 or later and lld; `$BLOOD_CC` names another clang.

## When Blood is upgraded
Change `toolchain` in `workspace.blood`, the version in `.github/workflows/tests.yml`, `CONVENTIONS.md`, `README.md` and here, and copy the new skill from
`~/.blood/default/share/skill/` (without the `.sig` files; keep `LICENSE`).
