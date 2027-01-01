# status: `git status --porcelain=v1 -z --no-renames` in Blood and in Rust

## Run (all from the worktree W, same job)
- git: `git --no-optional-locks status --porcelain=v1 -z --no-renames`
- Blood: `/home/claude/spike/status/b3 W [THREADS]`, `b4` for AVX-512. Rust: `r3`, `r4`, same arguments.
  THREADS defaults to the CPU count, at most 8. Exit: 0, 1 for an error or refusal, 2 for bad usage.
- Worktrees here: `big` (copy of wt), `touched` (big with every mtime changed: hashes all content), `edited1..3` (big with ~200
  random edits), `synth` (50,001 files in 4,000 directories), `synth-edited`.
- `bin/suite status [--quick]` rebuilds and tests (`SEED=`, `COUNT=` change it; it needs BIG as below).

## Design (the same in both languages)
1. Map the index (Rust) or read it into memory (Blood, see below). One pass builds entries (28 bytes, stat fields stay in the file), the directories they imply, and one hash
   table of names per directory. v2/v3 paths are not copied.
2. A list of jobs, taken from an atomic counter: index checksum, HEAD against index, then one job per tracked directory, largest
   first. Directories over 1,024 files are split into one listing job and jobs of 512 stats.
3. A directory job opens the directory once, lists it, looks each name up and stats tracked files relative to the open
   descriptor. Listing for untracked files and checking tracked files is a single walk. Files missing from the listing cost no stat.
4. Directories are opened without following a link in their last component. At the end, a directory only counts if every one
   above it was listed as a real directory, so no per-parent lstat is needed.
5. HEAD's tree id equal to the cache-tree root ends the staged comparison; otherwise only differing subtrees are read.
6. `.gitignore`, `info/exclude` and the global file are read only when some untracked name has to be judged; `.gitattributes`
   only when a file has to be hashed.
7. Files to hash go through eight SHA-1 lanes with collision detection (from ../verify). The index checksum is one stream:
   eight consecutive blocks share a vector schedule and filter, the rounds are scalar (`gen/`).

Index checksum: git status does not verify it. Here a wrong one is refused, as the index is damaged (an all-zero checksum or
`index.skipHash` skips it). The index is never written.

pkg/git and pkg/walk were read but not used: pkg/git's status works on UTF-8 text and pkg/walk's matcher follows ripgrep. The
ignore and attribute code is in `bgit.attr`; `delta.blood` comes from ../micro.

Threads in Blood: the first version used `std.tasks.PoolTasks`. On this machine its worker mostly ran on the caller's CPU for the
first 4 to 6 ms (seen in /proc/thread-self/schedstat), so two threads were no faster than one: 7.8 ms against 5.0 for Rust. With
`std.sys.Thread` it is 5.2 to 5.5. Those threads can only share values that are not linear, so the index is read, not mapped, and each
thread opens the worktree itself. This matters only for jobs of a few milliseconds.

Blood capability: `package.blood` declares `ffi: Ffi { symbols: [] }`. There is no foreign symbol, C or `unsafe` of its own, but the
compiler asks for that line before a package may use `std.os` (descriptor-relative calls), as pkg/walk does.

## Tests
- `scenarios`: 85 scripted scenarios (86 worktrees, one is linked); the suite compares byte for byte with git at 1, 2 and 5
  threads, and checks that nothing in the repository changed.
- `random`: random repositories with random ignore and attribute files, index versions and edits. It found one real difference
  (a tracked directory replaced by a link to itself), now fixed and a scenario.
- `refuse`, `damage`: refusals, checksums, and 1,200 damaged indexes with a corrected checksum (no crash, both programs agree).
- Large worktrees above. SHA-1 vectors and the sha-mbles collision for the new single-stream code.

## Supported, beyond the basic cases
Config: system, XDG, user, repository and worktree files, `include.path`; core.{fileMode,symlinks,trustctime,checkStat,
excludesFile,attributesFile,autocrlf,sparseCheckout}, index.skipHash, status.showUntrackedFiles, diff.ignoreSubmodules,
submodule.*.ignore. Every conversion of `bgit.attr` is applied, filter programs included: those run on one thread, after the others are done. `core.ignoreCase`. Submodules: ` M` when HEAD moved, or when the
submodule's own status (run recursively) is not empty. Linked worktrees and alternates work.

## Refused with an error and exit 1
- sparse index, unknown mandatory extensions, unsorted index, a wrong index checksum (git accepts that one)
- reftable, `core.worktree` naming another directory, `includeIf`, idx v1
- `refs/replace` when the caller gives no `Ask.origin` (the program of this package, and the quick path of `bgit status`, which then takes the long one). With it, objects come from its folders and replacements.
- Blood only: a symbolic link whose own name is not UTF-8, when its target must be read. `std` takes link names as `str`.
  Other non-UTF-8 names work, and so does such a link while its stat data settles the question.

## Submodules that are something else now
- With a link at its place git gives up (exit 128), unless what is in the submodule does not count (`dirty`, `all`). `status_of` only gives these in `linked`, as it knows no pathspecs; who shows the result fails with
  `in_place_of_module` if one of them is asked for.
- A submodule without a commit is looked into as well: its staged files make it ` M`. One whose `.git` is no repository is a fault (`bgit.worktree.check_module`), unless what is in it does not count.
- Where `status` of a submodule fails, the fault has the line of git behind it (`failed_in`).
- What is to be ignored as a whole (`all` in the settings) is not told when it is gone or a file either. Staged changes and conflicts are.

## Paths in the index that no folder holds
git never writes them, but reads them, and asks the system for them as they are. Here entries are met by the names in folders, so a path with an empty part (`a//b`, `/a`, `x/`) is "unsupported:", as is one with
`.` or `..` in it if the system finds a file there; otherwise it counts as deleted, as in git. The commands that read the index with `bgit.write` refuse only a slash at either end.

## Files of rules
What git says about `.gitignore`, `.gitattributes` and the files for all that it cannot read, or lines that it leaves out, is in `Report.notes`, each line once. Every thread reads these files for itself. git reads
`info/exclude` and `core.excludesFile` also where it has no use for them: `status -uno` then warns and here it does not, and dies of a folder in their place, which bgit then does not notice.

## Not handled, without a warning
- `GIT_*` variables and the owner of the repository, which `bgit.cli` checks before (`Cx.repo`); fsmonitor and the untracked cache are ignored (same output, no speedup)
- Blood gets the worktree path and HOME as text, so these two must be UTF-8
- untracked directories nested deeper than the open-file limit are refused

## Why gix is slower than git
Rough numbers on `big` (4,882 files, clean, 2 CPUs), gix's own `--trace` spans as medians of 25; spans overlap in time:
- The stat calls are not the reason: gix makes 4,882 `newfstatat`, git 5,180, these programs 4,884.
- Startup: `gix --version` takes 3.8 ms, `/bin/true` 1.1 ms, `git --version` 1.5 ms. The binary has about 57,000 dynamic
  relocations and touches 800 pages before doing anything. That is about a fifth of gix's time.
- HEAD against index: gix decodes all of HEAD's trees into a second index on every run (`from_tree`, 3.3 ms). git and these
  programs compare HEAD's tree id with the cache tree, which needs one commit.
- Two walks: a single-threaded walk for untracked files (5.4 ms) next to the lstat pass over tracked files (5.8 ms). The lstat pass
  uses whole paths and adds a `statx` for parent directories (about 300 more calls). `-u=no` saves only about 2 ms of wall time
  because the walk runs beside the rest.
- Up to seven extra threads share two CPUs and wait for each other (about 50 futex calls, 33 `sched_yield`; git 4, these 2 or fewer).
- Loading the index: checksum 0.48 ms, which git skips, and decoding 0.37 ms; discovery and config 0.4 ms. These run before the threads.
With everything touched (`touched`) gix is much faster than git; there the time is hashing.

## Not done
- the checksum could overlap the parsing (it waits for it now); worth at most a few tenths of a millisecond on wt
- Blood cannot use SHA-NI here: `std.crypto.Sha1` hides its state, and collision detection needs it about every 20 blocks
- io_uring for the stat calls: not tried (as far as I know Linux hands statx to worker threads; not measured)
