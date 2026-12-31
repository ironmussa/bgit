# Benchmarks

`bgit` against git 2.98.0 and gitoxide 0.62 on the repository of git itself (`v2.43.0`: 71556 commits, 4411 files), measured on 31 December 2026 with the machine idle.
All times are medians. The quickest is in bold.

Two runners in Blood make them, and both check the result before they measure:

- `bin/bench` ([`bench/main.blood`](bench/main.blood)) runs 57 commands with git and bgit in turn. It compares the output and the exit code; of a command that changes something also the commit, the index, the refs and the worktree that it leaves. All 57 were equal.
- `bin/bench guard` ([`bench/guard.blood`](bench/guard.blood)) has longer cases, with gitoxide where it has such a command, and fails when bgit gets slower than `bench/baseline.json`.

## Environment

- **CPU:** AMD Ryzen AI 9 365 (20 hardware threads)
- **OS:** Linux 7.0.0-44-generic (`x86_64`)
- **Build:** Blood 0.0.24, `--opt 3 --lto thin`
- **Settings:** `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, `LC_ALL=C`

## Reproduce

With git 2.98.0 first in `PATH` (`sh scripts/judge-git.sh DIR` builds it) and `gix` anywhere in it:

```sh
sh bench/repos.sh /tmp/bgit-repos
for x in log status verify indexpack rev net diff bench; do blood build bgit.$x.main --opt 3 --lto thin -o bin/$x; done
blood build bgit.cli.main --opt 3 --lto thin -o bin/bgit
bin/bench /tmp/bgit-repos "$PWD/bin/bgit"                  # or only some sections: files, history, objects, change
REPOS=/tmp/bgit-repos bin/bench guard
```

## Where bgit is slower

- `name-rev` of a recent commit without a commit-graph: it names the whole history before it answers, where git stops early. With a commit-graph it takes about 24 ms against 18; of a commit as old as `v1.0.0~5` bgit is the quicker one without it, 225 ms against 364.
- `index-pack`, `clone` and the check of a pack against gitoxide: bgit works with at most two threads there and gitoxide with all. On two cores bgit is the quicker one, see below.
- `cherry-pick`, `am`, `stash` and `tag -a`.
- `repack` and `gc`, which the guard runs on one thread. Since `986eeb7` bgit writes a `.bitmap` in a bare repository, as git does, and that took a third of the time: `d3ad691`, which wrote none, took 2.4 s for the same `repack`, and `5296b88` and the version measured here 3.3 to 3.6 s, for the same pack. The bitmaps have since been made cheaper (see `pack/NOTES.md`); the tables below are from before that.
- `cat-file --batch-check --batch-all-objects`, `ls-tree -l` and `rev-list --objects --all`.
- `grep -P`, `check-ignore`, and commands of about a millisecond such as `rev-parse HEAD`.

## Files and differences

| Command | git 2.98.0 | bgit | git / bgit |
|---|---:|---:|---:|
| `status` | 5.73 ms | **2.47 ms** | 2.32x |
| `status --porcelain=v2` | 5.73 ms | **2.37 ms** | 2.41x |
| `ls-files` | 1.22 ms | **0.93 ms** | 1.31x |
| `ls-files -s` | 1.64 ms | **1.11 ms** | 1.48x |
| `ls-files -o --exclude-standard` | 4.24 ms | **2.80 ms** | 1.51x |
| `check-ignore -v git` | **1.19 ms** | 1.74 ms | 0.68x |
| `grep -n strbuf_add` | 17.52 ms | **6.32 ms** | 2.77x |
| `grep -i -n strbuf_add` | 16.59 ms | **7.20 ms** | 2.31x |
| `grep -P -n strbuf_\w+\(` | **18.34 ms** | 27.82 ms | 0.66x |
| `grep -c TODO v2.30.0` | **69.96 ms** | 70.83 ms | 0.99x |
| `diff` | **1.81 ms** | 2.03 ms | 0.89x |
| `diff --cached` | **1.26 ms** | 1.36 ms | 0.92x |
| `diff v2.42.0 v2.43.0` | 163.65 ms | **117.22 ms** | 1.40x |
| `diff --word-diff v2.42.0 v2.43.0` | 183.05 ms | **152.63 ms** | 1.20x |
| `diff -M --stat v2.0.0 v2.43.0` | 504.99 ms | **433.10 ms** | 1.17x |

## History

| Command | git 2.98.0 | bgit | git / bgit |
|---|---:|---:|---:|
| `log -n 50` | **1.78 ms** | 1.84 ms | 0.96x |
| `log -n 100 --oneline` | 2.55 ms | **2.35 ms** | 1.08x |
| `log -n 200 --stat` | 106.44 ms | **78.52 ms** | 1.36x |
| `log -n 200 -p` | 111.00 ms | **80.42 ms** | 1.38x |
| `log --oneline` | 399.26 ms | **239.74 ms** | 1.67x |
| `log --oneline (commit-graph)` | 393.45 ms | **235.33 ms** | 1.67x |
| `log --oneline --graph (commit-graph)` | 675.92 ms | **388.85 ms** | 1.74x |
| `log --oneline --author=Junio` | 479.29 ms | **270.26 ms** | 1.77x |
| `log --oneline --grep=rebase` | **435.77 ms** | 443.37 ms | 0.98x |
| `log --oneline -- builtin/commit.c (commit-graph)` | 225.92 ms | **129.50 ms** | 1.74x |
| `log --oneline -S strbuf_addf v2.42.0..v2.43.0` | 209.89 ms | **114.67 ms** | 1.83x |
| `show v2.43.0~5` | **1.84 ms** | 2.01 ms | 0.92x |
| `shortlog -sn HEAD` | 418.76 ms | **258.85 ms** | 1.62x |
| `blame builtin/commit.c` | 322.62 ms | **149.12 ms** | 2.16x |
| `rev-list --count HEAD (commit-graph)` | 23.33 ms | **16.77 ms** | 1.39x |
| `merge-base v2.0.0 HEAD` | 330.73 ms | **198.69 ms** | 1.66x |
| `describe --tags` | 1.02 ms | **0.92 ms** | 1.11x |
| `name-rev HEAD~100` | **19.35 ms** | 222.65 ms | 0.09x |

## Objects and refs

| Command | git 2.98.0 | bgit | git / bgit |
|---|---:|---:|---:|
| `rev-parse HEAD` | **0.57 ms** | 0.74 ms | 0.77x |
| `for-each-ref` | 2.36 ms | **2.17 ms** | 1.08x |
| `for-each-ref --format=%(refname)` | 0.96 ms | **0.83 ms** | 1.15x |
| `tag -l` | 0.88 ms | **0.83 ms** | 1.06x |
| `tag --contains v2.30.0` | 311.21 ms | **191.99 ms** | 1.62x |
| `ls-tree -r HEAD` | **3.70 ms** | 4.08 ms | 0.91x |
| `ls-tree -r -l HEAD` | **13.68 ms** | 20.03 ms | 0.68x |
| `cat-file --batch-check --batch-all-objects` | **364.71 ms** | 608.53 ms | 0.60x |
| `rev-list --objects --all` | **1858.62 ms** | 2301.28 ms | 0.81x |
| `archive --format=tar v2.43.0` | 156.62 ms | **73.34 ms** | 2.14x |
| `count-objects -v` | **1.03 ms** | 1.06 ms | 0.97x |

## Commands that change the repository

| Command | git 2.98.0 | bgit | git / bgit |
|---|---:|---:|---:|
| `add -u (20 files)` | **5.01 ms** | 5.83 ms | 0.86x |
| `add . (20 files)` | **8.19 ms** | 8.91 ms | 0.92x |
| `commit -q -m bench (20 files)` | **6.42 ms** | 6.58 ms | 0.98x |
| `restore . (20 files)` | 9.85 ms | **9.34 ms** | 1.06x |
| `stash push -q (20 files)` | **28.62 ms** | 35.00 ms | 0.82x |
| `checkout -q --detach v2.42.0` | 127.19 ms | **74.19 ms** | 1.71x |
| `reset -q --hard v2.42.0` | 87.66 ms | **72.72 ms** | 1.21x |
| `cherry-pick topic-start` | **6.91 ms** | 15.80 ms | 0.44x |
| `rebase -q v2.43.0 (10 commits)` | **631.98 ms** | 656.04 ms | 0.96x |
| `am -q .git/topic.patch (10 patches)` | **32.87 ms** | 45.68 ms | 0.72x |
| `tag -a -m bench bench` | **0.96 ms** | 1.63 ms | 0.59x |
| `mv t tests (1,700 files)` | 37.95 ms | **27.63 ms** | 1.37x |
| `rm -r -q t (1,700 files)` | 157.94 ms | **59.94 ms** | 2.63x |

## With gitoxide (`bin/bench guard`)

The names are those of the cases in `bench/guard.blood`. Those without `bgit` in front run the small program of one package, up to `patch`; the last ones all run `bgit`. `–`: it has no such command, or it is not compared. `index-pack` of git gets `--threads=2`, as that of bgit has. The case `diff --stat` is left out: its runs did not agree.

| Case | git 2.98.0 | gitoxide 0.62 | bgit |
|---|---:|---:|---:|
| `log` | – | 819.6 ms | **245.7 ms** |
| `status` | 5.8 ms | 11.7 ms | **2.6 ms** |
| `pack verify` | – | **616.3 ms** | 2.01 s |
| `index-pack` | 7.53 s | **1.40 s** | 2.22 s |
| `merge-base` | 331.0 ms | 237.0 ms | **200.1 ms** |
| `rev-list` | 366.4 ms | 337.9 ms | **232.6 ms** |
| `clone --bare` | 7.87 s | **3.96 s** | 4.89 s |
| `clone` | 8.22 s | **3.81 s** | 4.80 s |
| `patch` | 191.8 ms | – | **160.8 ms** |
| `bgit status` | 7.1 ms | 14.2 ms | **3.3 ms** |
| `bgit blame` | 595.8 ms | 686.4 ms | **187.9 ms** |
| `bgit log -1line` | 428.9 ms | 850.1 ms | **249.5 ms** |
| `bgit log` | 580.9 ms | – | **341.3 ms** |
| `bgit fsck` | 19.02 s | – | **15.00 s** |
| `merge` | 93.2 ms | – | **78.8 ms** |
| `merge-tree` | 21.6 ms | 39.7 ms | **15.3 ms** |
| `switch` | 235.4 ms | – | **155.7 ms** |
| `add` | 633.3 ms | – | **231.6 ms** |
| `add changes` | 234.8 ms | – | **135.3 ms** |
| `commit` | 124.7 ms | – | **83.4 ms** |
| `repack` | **3.38 s** | – | 3.61 s |
| `gc` | **3.53 s** | – | 3.76 s |
| `archive` | 171.9 ms | – | **77.6 ms** |
| `archive file` | 199.2 ms | 103.6 ms | **92.9 ms** |
| `push` | 5.22 s | – | **4.48 s** |
| `fetch` | 4.93 s | – | **3.41 s** |
| `describe` | **1.3 ms** | 12.6 ms | 1.4 ms |
| `describe far` | 22.9 ms | – | **16.8 ms** |
| `for-each-ref` | 2.0 ms | – | **1.9 ms** |
| `for-each-ref dates` | 7.3 ms | – | **2.1 ms** |
| `ls-files` | 1.7 ms | 5.8 ms | **1.3 ms** |
| `ls-files others` | 4.2 ms | – | **2.8 ms** |
| `grep` | 17.9 ms | – | **6.5 ms** |
| `diff files` | 94.6 ms | – | **76.1 ms** |
| `rev-parse` | **0.7 ms** | 3.7 ms | 1.0 ms |
| `mv` | 10.5 ms | – | **8.6 ms** |
| `mv file` | **2.5 ms** | – | 3.3 ms |

The same on two cores (`taskset -c 0,1`), for the cases that depend on the number of threads:

| Case | git 2.98.0 | gitoxide 0.62 | bgit |
|---|---:|---:|---:|
| `pack verify` | – | 2.39 s | **2.09 s** |
| `index-pack` | 7.52 s | 3.16 s | **2.19 s** |
| `clone --bare` | 10.92 s | 5.50 s | **4.83 s** |
| `clone` | 11.16 s | 5.67 s | **4.85 s** |
| `bgit status` | 5.1 ms | 11.5 ms | **4.3 ms** |
| `bgit fsck` | 21.64 s | – | **20.05 s** |
| `repack` | **3.09 s** | – | 3.28 s |
| `gc` | **3.17 s** | – | 3.29 s |

## Optimization progression (before vs after)

Older measures against git 2.43.0 on the same machine, kept as they were taken:

| Command | Baseline (`d3ad691`) | Optimized | Speedup | Main changes |
|---|---:|---:|---:|---|
| `status --porcelain=v2` | 4.11 ms | **2.78 ms** | **1.5×** | Single config load, lazy stores, overlapped SHA-1 + `pre_head`, per-dir `seen` |
| `status` (11k-line `~/.gitconfig`) | 11.12 ms | **5.54 ms** | **2.0×** | Single config read/parse, zero-alloc `Config.var` & lex fast path |
| `for-each-ref` | 2.74 ms | **1.71 ms** | **1.6×** | Single-pass `packed-refs`, `Store.slim`, zero-ODB ref-only fast path |
| `mv t tests` (1,700 files) | 10.48 ms* | **8.34 ms*** | 1.25× | Stack header `Index.write`, `DirFd` + `fstatat_bytes` folder move, lazy `Store` |
| `ls-files` / `ls-files -s` | 2.56 / 2.96 ms | **1.08 / 1.18 ms** | **2.4×** | Zero-copy streaming index reader (v2/v3/v4), no ODB/extensions |
| `ls-files -o --exclude-standard` | 4.86 ms | **3.15 ms** | **1.5×** | No `Store`, overlapped SHA-1, `DirFd`, galloping merge, LPT parallel walk |
| `grep -n strbuf_add` | 21.83 ms | **6.47 ms** | **3.4×** | Lazy stores, whole-file prefilter, parallel `DirFd` + 64 KiB read buffer |
| `grep -i -n strbuf_add` | 157.10 ms | **7.11 ms** | **22.1×** | SIMD non-letter anchor + 8-byte SWAR ASCII case-insensitive scan (`find_ci`) |
| `describe --tags` | 2.58 ms | **0.93 ms** | **2.8×** | `Store.describe_exact` on `Store.slim` (skips `Commits.open` & ODB lookups on non-matching tags) |
| `log --oneline` (all, `wt-cg`) | 375.10 ms | **246.46 ms** | **1.5×** | 256-bit loose-dir bitmap (eliminates ~140k `openat`), O(1) pack `abbrev`, zero-copy `oneline_raw` |
| `log -n 50` / `log -n 100 --oneline` | 3.32 / 4.03 ms | **1.83 / 2.43 ms** | **1.7×** | Skip unused `Mailmap.load` and diff config; fast `has_replace_refs` |
| `diff` (clean wt) | 16.55 ms | **2.05 ms** | **8.1×** | Zero-parse parallel raw index `stat` scan (incl. uninitialized submodules), zero ODB open, overlapped SHA-1 |
| `diff --cached` (clean wt) | 11.25 ms | **1.41 ms** | **8.0×** | Zero-alloc raw root `TREE` OID check + overlapped SHA-1, skips index parse & worktree refresh |
| `diff --cached` (20 staged files) | 18.21 ms | **7.21 ms** | **2.5×** | Recursive cache-tree diff (`diff_cached_dir`) skipping 208/209 unchanged subtrees |
| `diff` (20 dirty files) | 16.80 ms | **7.97 ms** | **2.1×** | Reuse pre-scanned `fresh` entries + lazy `Scratch` |
| `add -u` / `add .` (20 dirty files) | 11.13 / 13.03 ms | **5.65 / 8.17 ms** | **1.6–2.0×** | Parallel `DirFd` `stat_scan_parallel`, `Edit.open_parallel`, `Walk.run_parallel` |
| `commit -q` (20 staged files) | 9.22 ms | **4.81 ms** | **1.9×** | `Store.slim`, `Edit.open_parallel`, skip 2× redundant index re-read/re-hash |

\* `mv t tests` baseline (`10.48 ms → 8.34 ms`) was measured on `/tmp/bgit-repos/wt` before `git reset --hard`; the `bin/bench` table row (`34.81 ms` vs `28.90 ms`) runs on a fresh shared clone after `reset --hard`.
