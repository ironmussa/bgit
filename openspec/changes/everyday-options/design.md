# Design

## Context

See `proposal.md` for the reasons. What shapes the approach:

- Each command has its options in one string, such as `FETCH` in `cli/fetch.blood`. A word that is not in it ends as "unknown option" with code 129. Options that are known but not built are refused one by one (`FETCH_NOT`).
- git prints its options with `git COMMAND --git-completion-helper-all`. That is running git, not reading its source.
- `config` already has all that its subcommands need; only the way to ask for it is missing.
- `clone` refuses `clone.*` and shared settings before it makes anything (`cli/net.blood`).

## Goals / Non-Goals

**Goals:**
- The options that people and programs use each day, with git's results.
- A check by machine that no option of git is overlooked.

**Non-Goals:**
- Every option of git. What is rare stays refused.
- New commands, and the large functions named as out of scope.

## Decisions

### 1. The list comes from git, each time
A new suite `known` runs git's helper for each command that bgit has, in a repository, and gives each option to bgit. It fails for an answer that says the option is unknown, unless git says the same. It compares no results; the other suites do. A list written by hand would be old with the next git.

The helper leaves out short options and some hidden ones, and a word that bgit takes may still do nothing. So each group also reads the man page of its commands.

### 2. The order is by use, and that is a judgement
There is no count of how often each option is used. The order goes by: what git's manual teaches first (`config`), what starts any work (`clone`, `init`), what programs call (remotes), what a person calls by hand, and last what only large repositories need. The owner can change it between groups.

### 3. Refusals first
Group 1 is small, and after it nothing in bgit claims that git lacks an option. Later groups then only turn a refusal into a result.

### 3b. Opposites and shortened names in `Opts`, before the other groups
Groups 2 to 6 add options. If `Opts` knows opposites and shortened names first, each new option has them from the start; done later, every list would be gone through twice. Which options have an opposite stands in the list of each command, because git does not give one to all; `known` checks it against git. An opposite is not the same as leaving the option out: it also counts against a setting, so each kind needs a case, not only the reader.

### 4. Settings of `clone -c` count from the start
They are added to the configuration that the clone itself reads, and written in the new repository before anything is fetched, so that `core.autocrlf`, `http.*` or `remote.origin.fetch` already count. Writing them at the end would give wrong files without a word.

### 5. Borrowed objects through `objects/info/alternates`
bgit already reads them. `--shared` and `--reference` only write that file, and `--dissociate` copies the objects and takes it away. The source is never written.

### 6. Templates run foreign code later
Hooks of a template come from a folder that the user names. They are copied as git does, and run only when git would run them; cases check both. Without a named template bgit goes on without one, as `cli/NOTES.md` says.

### 7. One thread for each group, one landing for each topic
Groups 1 to 3 touch different files but for the lists of options, so 2 and 3 can run side by side after 1 and 1b have landed. Each topic lands alone, with its cases, and takes its line out of `docs/pending.md`.

### 8. A decision after group 3
Groups 4 to 6 are described but do not start before the owner has seen what 1 to 3 cost.

## Risks / Trade-offs

- [An option is taken but ignored] → Each new option has a case in which git's result differs with and without it; where there is none, the man page is the reason, in `NOTES.md`.
- [Trying an option does harm, such as `clean` or `gc`] → The suite gives each one to a fresh copy of a small repository below `work/`, without a remote and with a time limit.
- [The suite is slow: about 1,700 options] → The trial of 2027-01-01 took less than two minutes with 12 at once. It runs in parts.
- [`-4` and `-6` cannot be compared well on one computer] → Cases use a local server on both addresses; where that is not possible they stay refused.
- [A program reads code 129 to learn that an option is missing] → git itself has the option, so no program for git 2.98 depends on it.
