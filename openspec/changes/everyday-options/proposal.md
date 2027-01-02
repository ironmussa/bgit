# Proposal

## Why

bgit gives git's results where it has a function, but a person or a program that uses git each day soon meets an option it does not have. On 2027-01-01 every long option and subcommand that git 2.98.0 names for its own commands was tried once in bgit 3a76a51: 1,392 options are taken, 101 are refused with `unsupported:`, and 226 are answered with "unknown option", as if git did not have them. About half of those 226 are options of diff that `rev-list` and `range-diff` also name. Taken means only that bgit did not refuse the option, not that its result was compared.

That trial also showed what no list had: all of `git config list/get/set/unset`, which git's manual now teaches first, is missing.

## What Changes

- **First, no silent harm.** In a repository with `extensions.compatObjectFormat`, `add` and `commit` end with code 0 but leave out the second name of each object. They refuse instead.
- **No option of git is "unknown".** What bgit lacks says `unsupported:`. A suite asks git for its options and fails when bgit does not know one, so the list cannot grow unseen with a new git.
- **Opposites and shortened names** (proposed after group 1): `--no-X` and names such as `--am` work in all commands that share the reader of options, instead of being refused one by one.
- **`config`** gets its subcommands: `list`, `get`, `set`, `unset`, `rename-section`, `remove-section`, `edit`.
- **`clone` and `init`**: `-c`, `clone.*`, templates, `--shared`, `--reference`, `--dissociate`, `--sparse`, `--revision`, `--jobs`, `--local`, `--no-hardlinks`, `-v`, `--progress`, `-4`, `-6`, `--server-option` and the options about submodules.
- **Then, after a decision of the owner**: remotes (`fetch`, `push`, `pull`, `ls-remote`), daily work (`worktree repair`, `clean -i`, `difftool --dir-diff` and others), and upkeep of large repositories (`commit-graph --split` and `--changed-paths`, `maintenance`, `repack`).
- **Small ones that no group named** (5b, after the same decision): what `known` found and is of use by hand or in scripts. What is hardly ever used stays refused, and `cli/NOTES.md` names it.
- The other differences from git in `docs/pending.md` are mended in the group that they belong to.

### Out of scope

They stay refused, and stay in `docs/pending.md` or `FUNCIONES.md`:
- The ref format `reftable`, sparse index, two object formats at once, and the file system monitor: each needs a plan of its own.
- GIT_NAMESPACE and GIT_SHALLOW_FILE, which only servers use. `core.sharedRepository`, which touches every file that bgit writes.
- Commands that bgit does not have: `refs`, `repo`, `replay`, `history`, `last-modified`, `backfill`, `bugreport`, `diagnose`, `filter-branch`, `send-email`, `http-backend`, and `stash export` and `import`.
- Cleaning up after a signal: Blood has no handlers for it without FFI.
- Options of diff for `rev-list` and `range-diff`: not built. Those that git takes are refused with `unsupported:`. 21 that git names for `rev-list` (`--stat`, `--patch`, `--name-only` and others) it refuses itself with 129, and so does bgit.

## Capabilities

### New Capabilities
- `command-options`: what bgit does with each option that git names: git's result, or a refusal that says so.

### Modified Capabilities

None.

## Impact

- Code: `cli/` (most of all `settings`, `net`, `init`, `fetch`, `branches`), `net/`, `config/`, `worktree/`, `graph/`, `gc/`.
- Tests: a new suite for the list of options; new cases in the suites `config`, `net`, `init`, `remote` and `small`.
- Documents: `docs/pending.md`, `FUNCIONES.md`, `NOTES.md` of the packages.
- What bgit prints for an option it lacks changes from "unknown option" (code 129) to `unsupported:` (code 128).
