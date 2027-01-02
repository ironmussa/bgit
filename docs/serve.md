# `bgit serve`

A resident JSON-lines server over `stdin`/`stdout` for host programs that query repositories frequently or need push notifications of repository changes.

## Framing & concurrency

- **Transport:** UTF-8 JSON objects, one per newline (`\n`), up to `1048576` bytes per request line. Non-UTF-8 Git paths are encoded losslessly through `bgit.text`.
- **Requests (`stdin`):** `{"id": <u64>, "method": "<name>", ...params}`.
- **Responses (`stdout`):**
  - Success: `{"id": <u64>, "result": <value>}`
  - Error: `{"id": <u64|null>, "error": {"message": "<text>"}}` (unsupported methods or platforms start with `unsupported:`). Errors never terminate the process.
- **Push events (`stdout`, no `"id"`):** `{"event": "<name>", "watchId": <u64>, "data": <object>}`.
- **Concurrency:** Requests run on a bounded worker pool (2–4 threads) and may complete out of order; match responses by `id`. `ping` and `stats` are answered directly on the reader thread without waiting behind busy workers. A dedicated writer thread serializes all lines to `stdout`.
- **Shutdown:** Closing `stdin` (EOF) drains in-flight requests, stops all watchers, closes kernel descriptors, and exits with code `0`.
- **Environment:** `bgit serve` refuses `GIT_DIR` / `GIT_WORK_TREE` (`unsupported:`). Every request passes its own absolute `cwd`.

## Methods

### `ping`
Health check; never waits behind busy workers.
- Request: `{"id": 1, "method": "ping"}`
- Result: `"pong"`

### `stats`
Live server counters; never waits behind busy workers.
- Request: `{"id": 2, "method": "stats"}`
- Result: `{"repoWatches": <u64>, "fileWatches": <u64>, "inFlight": <u64>}`

### `diffSummary`
Working-tree + staged summary since `HEAD`, matching `git diff --numstat` semantics (respects `diff.algorithm`, `.gitattributes`, and line-ending/filter conversions). Submodules and conflicts report 0 lines; renames appear as a deletion and an addition; untracked nested repositories end with `/`.
- Request:
  ```json
  {"id": 3, "method": "diffSummary", "cwd": "/abs/path", "maxFiles": 0, "excludePatterns": [".lock"]}
  ```
  `maxFiles` (`0` = unlimited) and `excludePatterns` (substring filters) are optional. Untracked files larger than `524288` bytes are listed with `0` lines.
- Result:
  ```json
  {
    "files": [{"path": "src/a.ts", "status": "added|modified|deleted|conflicted", "staged": false, "additions": 3, "deletions": 1}],
    "total": 1,
    "truncated": false,
    "linesAdded": 3,
    "linesDeleted": 1
  }
  ```
  A file with both staged and unstaged edits is listed once with `staged: true` and its staged line counts, while `linesAdded`/`linesDeleted` always reflect total lines against `HEAD` plus untracked files.

### `refFingerprint`
Cheap opaque fingerprint of `HEAD`, `refs/remotes/origin/<branch>`, configured upstream, any requested `extraRefs`, and `.git/index` mtime/size. Does not open packfiles for branch or remote refs.
- Request:
  ```json
  {"id": 4, "method": "refFingerprint", "cwd": "/abs/path", "extraRefs": ["refs/heads/main"]}
  ```
  `extraRefs` is optional.
- Result: `"HEAD=refs/heads/main@<oid>\nrefs/remotes/origin/main=<oid|->\n...\nindex=<sec>:<nsec>:<size>"`

### `branchSummary`
Committed-only summary between `baseBranch` and `branch` without touching the working tree.
- Request:
  ```json
  {"id": 5, "method": "branchSummary", "cwd": "/abs/path", "baseBranch": "main", "branch": "feat"}
  ```
- Result:
  ```json
  {
    "linesAdded": 42,
    "linesDeleted": 10,
    "unpushedCommitCount": 2,
    "unpulledCommitCount": 0,
    "hasRemoteBranch": true,
    "isMergedIntoBase": false
  }
  ```
  Line counts diff `merge-base..branch`, skipping known binary extensions and blobs larger than `8 MiB`.

### `watchRepo` (Linux, macOS, Windows)
Watches Git metadata for a checkout or linked worktree (`HEAD`, `index`, recursive `refs/`, `packed-refs`, merge/rebase/cherry-pick/revert/bisect state, `worktrees/`, `config`) on one shared native watcher thread (Linux `inotify`+`epoll` with refcounted watch descriptors across linked worktrees, macOS `FSEvents`, Windows `ReadDirectoryChangesExW`/`W`+IOCP). Fails with `unsupported:` on other hosts.
- Request: `{"id": 6, "method": "watchRepo", "cwd": "/abs/path"}`
- Result: `{"watchId": 1}`
- Events (`repoChanged`, coalesced over ~50 ms; an initial all-`true` snapshot is emitted immediately after the response):
  ```json
  {
    "event": "repoChanged",
    "watchId": 1,
    "data": {
      "references": true,
      "index": false,
      "operations": false,
      "layout": false,
      "configuration": false,
      "errors": [],
      "recoveryPending": false
    }
  }
  ```

### `watchFiles` (Linux, macOS, Windows)
Watches non-ignored worktree directories of one checkout on a dedicated bounded thread, respecting `.gitignore` and `.git/info/exclude` (including ignored ancestor directories) and ignoring `.git`. Uses per-directory `inotify`+`epoll` on Linux (dynamically attaching new subdirectories and stopping if `maxDirectories` is exceeded), and O(1) recursive `FSEvents` on macOS or `ReadDirectoryChangesExW`/`W`+IOCP on Windows. Waits until initial watches are armed before returning `watchId`. Fails immediately if tracked directories already exceed `maxDirectories`, or fails with `unsupported:` on other hosts.
- Request: `{"id": 7, "method": "watchFiles", "cwd": "/abs/path", "maxDirectories": 4096}` (`maxDirectories` defaults to `4096`).
- Result: `{"watchId": 2}`
- Events (`filesChanged`, coalesced over ~100 ms):
  ```json
  {"event": "filesChanged", "watchId": 2, "data": {"changed": true, "stopped": null}}
  ```
  When the watch cap is exceeded dynamically or a fatal watcher error occurs, the watch stops itself and emits `{"changed": false, "stopped": "<reason>"}`.

### `unwatch`
Stops a `watchRepo` or `watchFiles` watcher. Idempotent and non-blocking.
- Request: `{"id": 8, "method": "unwatch", "watchId": 1}`
- Result: `true` if a live watch was stopped, `false` otherwise.

## Tests
- Unit tests: `blood test bgit.cli` (`cli/live_tests.blood`).
- Integration comparison against `git`: `bin/suite live` and `bin/suite live --sha256` (`suite/live.blood`).
