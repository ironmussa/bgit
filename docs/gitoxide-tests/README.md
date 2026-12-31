# The tests of gitoxide

gitoxide (MIT or Apache-2.0) has some 7,500 tests. bgit takes from them what to try: each test in scope gets a verdict here, and those that say something about git become cases of bgit's own.
What is right comes from git 2.98.0 alone, never from gitoxide. `CONVENTIONS.md` ("Tests from gitoxide") has the rules.

All of this is about gitoxide at commit 5fde445. `<crate>.md` has the list of one crate:

| Verdict | Means | Needs |
|---|---|---|
| `covered` | bgit had a case for it before | the case |
| `translate` | still to be done | |
| `translated` | a case was written for it | the case |
| `not applicable` | git does not show it, or it is about Rust | the reason |

A test is named by its modules and its function. One that a macro makes has a line of its own, with ` (macro)` behind the name.

    git clone https://github.com/GitoxideLabs/gitoxide DIR && git -C DIR checkout 5fde445   # outside of this repository
    sh scripts/gitoxide-inventory.sh DIR                     # checks every list here
    sh scripts/gitoxide-inventory.sh --list DIR gix-hash     # the lines for a new list

A crate is finished when its list passes, no line says `translate`, and all its cases pass.

## Crates in scope

Finished: `gix-object`.

To do, with the number of tests, in the order of the work:

1. Foreign or damaged data: `gix-hash` 71, `gix-validate` 27, `gix-actor` 18, `gix-pack` 183, `gix-bitmap` 5, `gix-odb` 165, `gix-commitgraph` 40, `gix-chunk` 1, `gix-shallow` 2, `gix-fsck` 6, `gix-index` 131, `gix-ref` 218, `gix-lock` 19.
2. Text that is interpreted: `gix-config` 424, `gix-config-value` 64, `gix-url` 215, `gix-refspec` 83, `gix-date` 139, `gix-revision` 137, `gix-revwalk` 6, `gix-traverse` 74, `gix-pathspec` 68, `gix-glob` 46, `gix-ignore` 13, `gix-attributes` 48, `gix-quote` 13, `gix-mailmap` 24, `gix-submodule` 32, `gix-note` 17.
3. Operations: `gix-diff` 152, `gix-imara-diff` 40, `gix-merge` 116, `gix-discover` 82, `gix-dir` 105, `gix-status` 65, `gix-filter` 80, `gix-worktree` 72, `gix-worktree-state` 37, `gix-worktree-stream` 7, `gix-archive` 4, `gix-blame` 84.
4. The network: `gix-packetline` 16, `gix-transport` 138, `gix-protocol` 30, `gix-negotiate` 6, `gix-credentials` 91. Then `gix` 1,229, which uses all others.

## Crates out of scope

| Crate | Tests | Why |
|---|---|---|
| `gix-encoding` | 42 | tables and streams for character sets. Exception: `tests/encoding/git_baseline.rs` compares with git's `working-tree-encoding`; it is looked at together with `gix-filter` |
| `gix-path` | 195 | turns paths of Rust and of Windows into bytes, and looks for an installed git; bgit's paths are bytes, and it needs no git |
| `gix-command` | 77 | starts programs and shells from Rust. That bgit starts filters, hooks and editors as git does is in the suites `attr`, `hooks` and `cli` |
| `gix-fs` | 68 | helpers for folders and links, and what a file system can do |
| `gix-sec` | 10 | the trust model of gitoxide; `safe.directory` comes up in `gix-discover` and `gix` |
| `tests` | 209 | gitoxide's tools for its own tests |
| `gitoxide-core`, `src` | 25, 11 | the program `gix`, whose commands and output are not git's |
| `gix-tix`, `gix-tui` | 1,152, 0 | an interface for the terminal |
| `gix-reqwest` | 326 | a client for HTTP |
| `gix-notify`, `gix-fsmonitor`, `gix-fsmonitor-daemon` | 137, 111, 15 | watch the file system; bgit has no daemon of its own |
| `gix-error`, `gix-trace`, `gix-macros` | 185, 39, 7 | errors, tracing and macros for Rust |
| `gix-parallel`, `gix-utils`, `gix-hashtable` | 24, 31, 4 | threads, helpers and tables for Rust |
| `gix-tempfile`, `gix-prompt`, `gix-zlib` | 14, 10, 23 | temporary files, prompts, and a layer over zlib |
| `gix-fetchhead`, `gix-lfs`, `gix-rebase`, `gix-sequencer` | 0 | have no tests |
