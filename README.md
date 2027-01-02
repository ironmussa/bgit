# bgit

A Git library written in Blood, designed after gitoxide's functions, with git 2.98.0 as the judge of every result. No C, no `unsafe`.

| Package | What it does |
|---|---|
| `bgit` (core) | objects, packs, multi-pack-index, SHA-1 with collision detection, commits, commit-graph, repository discovery, lock files |
| `bgit.config`, `bgit.refs` | configuration with includes; refs, reflogs, transactions, pack-refs |
| `bgit.write`, `bgit.attr` | object model, index, add, rm, write-tree, commit, tag; ignore rules, attributes, pathspecs, filters |
| `bgit.worktree`, `bgit.submodule`, `bgit.hooks` | checkout, switch, restore, reset, worktrees, sparse checkout; submodules; hooks |
| `bgit.rev`, `bgit.history`, `bgit.pretty` | revision names, rev-list, merge-base, describe; log, show, shortlog; formats and dates |
| `bgit.diff`, `bgit.apply`, `bgit.mail` | differences, renames, patches, stats; apply; format-patch, mailinfo, am |
| `bgit.choose` | choosing parts of a patch by answers, as `add -p` does, and items of a list |
| `bgit.listing` | lists of refs, branches and tags: fields, sorting, filters |
| `bgit.merge` | merge, cherry-pick, revert, rebase, stash, rerere, bisect |
| `bgit.status`, `bgit.report`, `bgit.editor` | the state of the worktree; its long, short and porcelain forms; the editor and clean-up of messages |
| `bgit.log`, `bgit.blame` | `gix log`; `git blame` |
| `bgit.sign` | signatures of commits and tags through gpg, gpgsm and ssh-keygen |
| `bgit.perl` | Perl's regular expressions for `grep -P` and `log -P` |
| `bgit.pack`, `bgit.indexpack`, `bgit.verify`, `bgit.gc` | make, index and check packs; gc, repack, prune |
| `bgit.graph`, `bgit.fsck`, `bgit.archive`, `bgit.notes` | commit-graph; the check of a whole repository; tar and zip; notes |
| `bgit.net` | clone, fetch, push, ls-remote, bundles, shallow repositories, over local processes, ssh, http and https |
| `bgit.cli` | the program `bgit` |

It needs [Blood](https://github.com/anomalyco/blood) 0.0.24, with Clang 16 or later and lld (`apt install clang lld`). The tests also need git 2.98.0, first in `PATH` (`sh scripts/judge-git.sh DIR` builds it in `DIR`); those of signatures gpg, gpgsm and ssh-keygen.

    blood pkg fetch                                         # once: the packages of package.lock
    blood check                                             # everything
    blood build bgit.cli.main --opt 3 --lto thin -o bin/bgit
    blood test                                              # unit and property tests
    blood build bgit.suite.main --release -o bin/suite      # the comparisons with git
    bin/suite NAME [--quick] [SECTION...]                   # one of them; without arguments it names them
    sh test-changed.sh                                      # only what the change in the worktree can break
    QUICK=1 sh test-all.sh                                  # all of them, short; JOBS is how many at once
    sh bench/repos.sh DIR                                   # test data for rev, diff, write and the benchmark: then set REPOS=DIR
    blood build bgit.bench.main --release -o bin/bench && ./bin/bench DIR "$PWD/bin/bgit"  # pure-Blood benchmark vs git
    REPOS=DIR bin/bench guard                               # speed against git and gix; fails when bgit gets slower

What is not supported fails with a message that starts with `unsupported:`. Each package lists its limits in `NOTES.md`, and `docs/pending.md` says what is still to do; the rules for contributors are in
`CONVENTIONS.md`. Status: experimental, on a pre-alpha language (Blood 0.0.24).

## Speed

Median times of git 2.98.0, gitoxide 0.62 and bgit on an AMD Ryzen AI 9 365 with 20 hardware threads (31 December 2026). The repository is that of git itself at v2.43.0, with 71,556 commits and
4,411 files. Results were compared with git's before they were measured, except for the clone. `–`: not there, or not compared.

| | git | gitoxide | bgit |
|---|---:|---:|---:|
| `status` | 7.1 ms | 14.2 ms | **3.3 ms** |
| `log --oneline`, all commits | 429 ms | 850 ms | **250 ms** |
| `log --graph --oneline`, all commits | 676 ms | – | **389 ms** |
| `blame` of one long file | 596 ms | 686 ms | **188 ms** |
| `merge-base` | 331 ms | 237 ms | **200 ms** |
| `grep` | 17.5 ms | – | **6.3 ms** |
| `diff` between two releases | 164 ms | – | **117 ms** |
| `add` of all files | 633 ms | – | **232 ms** |
| `commit` | 125 ms | – | **83 ms** |
| `switch` between two releases | 235 ms | – | **156 ms** |
| `merge` | 93 ms | – | **79 ms** |
| `merge-tree` | 21.6 ms | 39.7 ms | **15.3 ms** |
| `rm -r` of a folder with 1,700 files | 158 ms | – | **60 ms** |
| `archive` | 157 ms | – | **73 ms** |
| `fsck` | 19.0 s | – | **15.0 s** |
| `fetch` | 4.9 s | – | **3.4 s** |
| `rebase` of 10 commits | **632 ms** | – | 656 ms |
| `gc` | 3.3 s | – | **2.9 s** |
| `clone --bare` from a local repository | 7.9 s | **4.0 s** | 4.9 s |
| `am` of 10 patches | **33 ms** | – | 46 ms |
| `cherry-pick` | **6.9 ms** | – | 15.8 ms |
| `name-rev` of a recent commit, without a commit-graph | **19 ms** | – | 223 ms |

gitoxide uses all threads for a clone and bgit at most two; on two cores bgit is the quicker one (4.8 s against 5.5 s).
[`BENCHMARKS.md`](BENCHMARKS.md) has all 57 commands of `bin/bench`, where bgit is slower, and how to measure again. `bin/bench guard` fails when bgit gets slower.

## Licence

bgit is under the MIT licence, Copyright (c) 2026 Argenis Alberto Leon Rendon, see `LICENSE`, except for these parts:

| Part | Licence |
|---|---|
| `diff/lines.blood` | Apache-2.0 only (from gix-imara-diff) |
| `diff/unique.blood`, function `rarest` | Eclipse Distribution License 1.0 (after JGit) |
| `pretty/width_tables.blood`, `perl/tables.blood` | Unicode License v3 (data) |

Other files follow gitoxide, sha1dc or the Rust standard library, which are used under MIT. `THIRD-PARTY.md` names them and has all notices, `FILES.md` lists every file; whoever passes bgit on keeps it.

bgit is not git and is not meant to have code of it: the parts that once followed git's source were written anew, and each file was compared with it. That is a technical check, not legal advice. Many
messages have the same words as git's, so that people and scripts find what they know.
