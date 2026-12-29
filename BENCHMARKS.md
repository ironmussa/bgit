# Benchmarks

All measurements below compare `bgit` (compiled with `blood build bgit.cli.main --opt 3 --lto thin`) against `git 2.43.0` on the `git` repository itself (`v2.43.0`, ~4,411 tracked files, ~70,000 commits), with `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL=/dev/null`.

They are produced by the pure-Blood benchmark runner in [`bench/main.blood`](bench/main.blood) (no Python required), which checks byte-for-byte output and exit-code parity before timing each command.

## Environment

- **CPU:** AMD Ryzen AI 9 365 (20 hardware threads)
- **OS:** Linux 7.0.0-44-generic (`x86_64`)
- **Toolchain:** Blood 0.0.24, Clang/LLD 18.1.3 (`--release`)
- **Oracle:** `git version 2.43.0`

## Reproduce (pure Blood, no Python)

```sh
sh bench/repos.sh /tmp/bgit-repos
blood build bgit.cli.main --opt 3 --lto thin -o bin/bgit
blood build bgit.bench.main --release -o bin/bench
./bin/bench /tmp/bgit-repos "$PWD/bin/bgit"
```

## Median times (`bin/bench`)

`ratio = git / bgit` (higher is faster for `bgit`). Every read-only command verified byte-for-byte (`parity = ok`).

| Command | git 2.43 | bgit | ratio | parity |
|---|---:|---:|---:|---|
| `status` | 5.54 ms | **2.18 ms** | **2.54x** | ok |
| `status --porcelain=v2` | 5.44 ms | **2.11 ms** | **2.58x** | ok |
| `for-each-ref` | **1.82 ms** | 1.85 ms | 0.98x | ok |
| `for-each-ref --format=%(refname)` | 1.15 ms | **0.66 ms** | **1.73x** | ok |
| `tag -l` | 1.01 ms | **0.64 ms** | **1.58x** | ok |
| `ls-files` | 1.19 ms | **1.06 ms** | **1.12x** | ok |
| `ls-files -s` | 1.95 ms | **1.27 ms** | **1.53x** | ok |
| `ls-files -o --exclude-standard` | 3.91 ms | **2.45 ms** | **1.60x** | ok |
| `grep -n strbuf_add` | 16.69 ms | **5.80 ms** | **2.88x** | ok |
| `grep -i -n strbuf_add` | 15.69 ms | **6.62 ms** | **2.37x** | ok |
| `log -n 100 --oneline` | 2.58 ms | **2.14 ms** | **1.21x** | ok |
| `log -n 50` | **1.85 ms** | 1.97 ms | 0.94x | ok |
| `log --oneline` (all, `wt-cg`) | 387.68 ms | **224.86 ms** | **1.72x** | ok |
| `log --oneline` (all, `git.git`) | 396.81 ms | **225.47 ms** | **1.76x** | ok |
| `diff` (clean wt) | **1.79 ms** | 1.85 ms | 0.97x | ok |
| `diff --cached` (clean wt) | **1.21 ms** | 1.23 ms | 0.99x | ok |
| `diff v2.42.0..v2.43.0` | 162.63 ms | **105.85 ms** | **1.54x** | ok |
| `blame builtin/commit.c` | 315.58 ms | **143.87 ms** | **2.19x** | ok |
| `describe --tags` | 1.35 ms | **0.84 ms** | **1.61x** | ok |
| `rev-list --count HEAD` (`wt-cg`) | 42.66 ms | **16.41 ms** | **2.60x** | ok |
| `diff` (20 dirty files) | 6.99 ms | **6.05 ms** | **1.15x** | ok |
| `diff --stat` (20 dirty files) | 6.58 ms | **6.06 ms** | **1.09x** | ok |
| `add -u` (20 dirty files) | 4.32 ms | **4.28 ms** | **1.01x** | ok |
| `add .` (20 dirty files) | **6.83 ms** | 7.71 ms | 0.89x | ok |
| `diff --cached` (20 staged files) | 7.34 ms | **6.28 ms** | **1.17x** | ok |
| `commit -q` (20 staged files) | 4.29 ms | **3.77 ms** | **1.14x** | ok |
| `mv t tests` (1,700 files) | 36.98 ms | **28.36 ms** | **1.30x** | ok |

## Optimization progression (before vs after)

Measured on the same machine across the optimization batches (all keeping `core/` untouched and verified byte-for-byte against `git` 2.43):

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
