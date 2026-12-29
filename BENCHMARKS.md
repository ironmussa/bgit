# Benchmarks

All measurements below compare `bgit` (compiled with `blood build bgit.cli.main --release`) against `git 2.43.0` on the `git` repository itself (`v2.43.0`, ~4,411 tracked files, ~70,000 commits), with `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL=/dev/null`.

They are produced by the pure-Blood benchmark runner in [`bench/main.blood`](bench/main.blood) (no Python required), which checks byte-for-byte output and exit-code parity before timing each command.

## Environment

- **CPU:** AMD Ryzen AI 9 365 (20 hardware threads)
- **OS:** Linux 7.0.0-44-generic (`x86_64`)
- **Toolchain:** Blood 0.0.24, Clang/LLD 18.1.3 (`--release`)
- **Oracle:** `git version 2.43.0`

## Reproduce (pure Blood, no Python)

```sh
sh bench/repos.sh /tmp/bgit-repos
blood build bgit.cli.main --release -o bin/bgit
blood build bgit.bench.main --release -o bin/bench
./bin/bench /tmp/bgit-repos "$PWD/bin/bgit"
```

## Median times (`bin/bench`)

`ratio = git / bgit` (higher is faster for `bgit`). Every read-only command verified byte-for-byte (`parity = ok`).

| Command | git 2.43 | bgit | ratio | parity |
|---|---:|---:|---:|---|
| `status` | 7.61 ms | **3.33 ms** | **2.29x** | ok |
| `status --porcelain=v2` | 7.34 ms | **3.03 ms** | **2.42x** | ok |
| `for-each-ref` | 3.18 ms | **2.66 ms** | **1.20x** | ok |
| `for-each-ref --format=%(refname)` | **1.67 ms** | 1.70 ms | 0.98x | ok |
| `ls-files` | 1.98 ms | **1.53 ms** | **1.29x** | ok |
| `ls-files -s` | 2.37 ms | **1.63 ms** | **1.46x** | ok |
| `ls-files -o --exclude-standard` | 5.66 ms | **3.76 ms** | **1.51x** | ok |
| `grep -n strbuf_add` | 18.53 ms | **6.49 ms** | **2.86x** | ok |
| `grep -i -n strbuf_add` | **17.83 ms** | 19.28 ms | 0.93x | ok |
| `log -n 100 --oneline` | 3.56 ms | **3.21 ms** | **1.11x** | ok |
| `log -n 50` | 2.85 ms | **2.79 ms** | **1.02x** | ok |
| `log --oneline` (all, `wt-cg`) | 413.01 ms | **248.49 ms** | **1.66x** | ok |
| `log --oneline` (all, `git.git`) | 419.24 ms | **238.99 ms** | **1.75x** | ok |
| `diff` (clean wt) | **2.02 ms** | 2.84 ms | 0.71x | ok |
| `diff --cached` (clean wt) | **1.40 ms** | 1.53 ms | 0.92x | ok |
| `diff v2.42.0..v2.43.0` | 187.55 ms | **115.64 ms** | **1.62x** | ok |
| `blame builtin/commit.c` | 333.63 ms | **152.44 ms** | **2.19x** | ok |
| `rev-list --count HEAD` (`wt-cg`) | 48.71 ms | **19.74 ms** | **2.47x** | ok |
| `diff` (20 dirty files) | 8.98 ms | **8.23 ms** | **1.09x** | ok |
| `diff --stat` (20 dirty files) | 7.75 ms | **7.54 ms** | **1.03x** | ok |
| `add -u` (20 dirty files) | **4.90 ms** | 5.23 ms | 0.94x | ok |
| `add .` (20 dirty files) | **8.08 ms** | 8.65 ms | 0.93x | ok |
| `diff --cached` (20 staged files) | 7.62 ms | **7.32 ms** | **1.04x** | ok |
| `commit -q` (20 staged files) | 4.49 ms | **4.25 ms** | **1.06x** | ok |
| `mv t tests` (1,700 files) | 34.81 ms | **28.90 ms** | **1.20x** | ok |

## Optimization progression (before vs after)

Measured on the same machine across commits `47e04ce`, `ab1a34d`, and `8d69b4a` (all keeping `core/` untouched and verified byte-for-byte against `git` 2.43):

| Command | Baseline (`d3ad691`) | Optimized | Speedup | Main changes |
|---|---:|---:|---:|---|
| `status --porcelain=v2` | 4.11 ms | **2.47–3.03 ms** | ~1.5× | Single config load, lazy stores, overlapped SHA-1 + `pre_head`, per-dir `seen` |
| `status` (11k-line `~/.gitconfig`) | 11.12 ms | **5.54 ms** | **2.0×** | Single config read/parse, zero-alloc `Config.var` & lex fast path |
| `for-each-ref` | 2.74 ms | **2.11 ms** | 1.3× | Single-pass `packed-refs`, `Store.slim`, zero-ODB ref-only fast path |
| `mv t tests` (1,700 files) | 10.48 ms* | **8.34 ms*** | 1.25× | Stack header `Index.write`, `DirFd` + `fstatat_bytes` folder move, lazy `Store` |
| `ls-files` / `ls-files -s` | 2.56 / 2.96 ms | **1.04 / 1.21 ms** | **2.4×** | Zero-copy streaming index reader (v2/v3/v4), no ODB/extensions |
| `ls-files -o --exclude-standard` | 4.86 ms | **3.21 ms** | **1.5×** | No `Store`, overlapped SHA-1, `DirFd`, galloping merge, LPT parallel walk |
| `grep -n strbuf_add` | 21.83 ms | **6.30 ms** | **3.5×** | Lazy stores, whole-file prefilter, parallel `DirFd` + 64 KiB read buffer |
| `grep -i -n strbuf_add` | 157.10 ms | **18.83 ms** | **8.3×** | ASCII case-insensitive plain scan (`find_ci`) instead of backtracking regex |
| `log --oneline` (all, `wt-cg`) | 375.10 ms | **244.68 ms** | **1.5×** | 256-bit loose-dir bitmap (eliminates ~140k `openat`), O(1) pack `abbrev`, zero-copy `oneline_raw` |
| `log -n 50` / `log -n 100 --oneline` | 3.32 / 4.03 ms | **2.06 / 2.39 ms** | **1.6×** | Skip unused `Mailmap.load` and diff config; fast `has_replace_refs` |
| `diff` (clean wt) | 16.55 ms | **2.84 ms** | **5.8×** | Move `e.fresh` before `lstat` (-11k syscalls), single `Place.open`, lazy `Scratch`, parallel `DirFd` scan + overlapped SHA-1 |
| `diff --cached` (clean wt) | 11.25 ms | **1.53 ms** | **7.4×** | Skip worktree refresh on `--cached` (-4.6k syscalls), O(1) root cache-tree match |
| `diff --cached` (20 staged files) | 18.21 ms | **7.32 ms** | **2.5×** | Recursive cache-tree diff (`diff_cached_dir`) skipping 208/209 unchanged subtrees |
| `diff` (20 dirty files) | 16.80 ms | **8.23 ms** | **2.0×** | Reuse pre-scanned `fresh` entries + lazy `Scratch` |
| `add -u` / `add .` (20 dirty files) | 11.13 / 13.03 ms | **5.23 / 8.65 ms** | **1.5–2.1×** | Parallel `DirFd` `stat_scan_parallel` + `Walk.run_parallel` |
| `commit -q` (20 staged files) | 9.22 ms | **4.25 ms** | **2.2×** | `Store.slim`, parallel index refresh, skip 2× redundant index re-read/re-hash |

\* `mv t tests` baseline (`10.48 ms → 8.34 ms`) was measured on `/tmp/bgit-repos/wt` before `git reset --hard`; the `bin/bench` table row (`34.81 ms` vs `28.90 ms`) runs on a fresh shared clone after `reset --hard`.
