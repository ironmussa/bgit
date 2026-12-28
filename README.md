# bgit

A Git library written in Blood, designed after gitoxide's functions, with git 2.43 as the judge of every result. No C, no `unsafe`.

| Package | What it does |
|---|---|
| `bgit` (core) | objects, packs, multi-pack-index, SHA-1 with collision detection, commits, commit-graph, repository discovery, lock files |
| `bgit.config`, `bgit.refs` | configuration with includes; refs, reflogs, transactions, pack-refs |
| `bgit.write`, `bgit.attr` | object model, index, add, rm, write-tree, commit, tag; ignore rules, attributes, pathspecs, filters |
| `bgit.worktree`, `bgit.submodule`, `bgit.hooks` | checkout, switch, restore, reset, worktrees, sparse checkout; submodules; hooks |
| `bgit.rev`, `bgit.history`, `bgit.pretty` | revision names, rev-list, merge-base, describe; log, show, shortlog; formats and dates |
| `bgit.diff`, `bgit.apply`, `bgit.mail` | differences, renames, patches, stats; apply; format-patch, mailinfo, am |
| `bgit.merge` | merge, cherry-pick, revert, rebase, stash, rerere, bisect |
| `bgit.status`, `bgit.report`, `bgit.editor` | the state of the worktree; its long, short and porcelain forms; the editor and clean-up of messages |
| `bgit.log`, `bgit.blame` | `gix log`; blame |
| `bgit.sign` | signatures of commits and tags through gpg, gpgsm and ssh-keygen |
| `bgit.pack`, `bgit.indexpack`, `bgit.verify`, `bgit.gc` | make, index and check packs; gc, repack, prune |
| `bgit.graph`, `bgit.fsck`, `bgit.archive`, `bgit.notes` | commit-graph; the check of a whole repository; tar and zip; notes |
| `bgit.net` | clone, fetch, push, ls-remote, bundles, shallow repositories, over local processes, ssh, http and https |
| `bgit.cli` | the program `bgit` |

It needs [Blood](https://github.com/anomalyco/blood) 0.0.24, with Clang 16 or later and lld (`apt install clang lld`). The tests also need git 2.43 and Python 3.

    blood pkg fetch                                         # once: the packages of package.lock
    blood check                                             # everything
    blood build bgit.cli.main --opt 3 --lto thin -o bin/bgit
    blood test                                              # unit and property tests
    python3 -I X/test.py [--quick]                          # comparison with git (test.sh for blame and status)
    QUICK=1 sh test-all.sh                                  # all of them, short
    sh bench/repos.sh DIR                                   # test data for rev, diff, write and the benchmark: then set REPOS=DIR
    python3 bench/run.py                                    # speed against git and gix; fails when bgit gets slower

What is not supported fails with a message that starts with `unsupported:`. Each package lists its limits in `NOTES.md`; the rules for contributors are in
`CONVENTIONS.md`. Status: experimental, on a pre-alpha language (Blood 0.0.24).

## Licence

bgit is under the MIT licence, Copyright (c) 2026 Argenis Alberto Leon Rendon, see `LICENSE`, except for these parts:

| Part | Licence |
|---|---|
| `diff/lines.blood` | Apache-2.0 only (from gix-imara-diff) |
| `diff/unique.blood`, function `rarest` | Eclipse Distribution License 1.0 (after JGit) |
| `pretty/width_tables.blood` | Unicode License v3 (data) |

Other files follow gitoxide, sha1dc or the Rust standard library, which are used under MIT. `THIRD-PARTY.md` names them and has all notices, `FILES.md` lists every file; whoever passes bgit on keeps it.

bgit is not git and is not meant to have code of it: the parts that once followed git's source were written anew, and each file was compared with it. That is a technical check, not legal advice. Many
messages have the same words as git's, so that people and scripts find what they know.
