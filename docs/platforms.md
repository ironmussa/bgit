# macOS and Windows

Linux x64 is where everything is compared with git. `.github/workflows/platforms.yml` builds `bgit.cli.main` on macOS arm64 and Windows x64 and runs `scripts/smoke.sh`, a few commands next to the git of that machine.
What bgit refuses is listed there as `LACKS` and is no failure. On macOS the test blocks run too. It is no judge of details: that is git 2.98.0, in the suites, and those run on Linux only.

What differs between systems is in `core/host.blood`: the path of the program, the current folder, the name of the machine, waiting for a descriptor. Nothing else may read `/proc`.
`status/work.blood` reads the records of a folder itself, and has where their fields are on each system.

## macOS
Builds from the same source. Done differently there:
- The git dir of a new repository is asked for `CoNfIg`, and `core.ignoreCase` is set when it answers, as git does. git also sets `core.precomposeUnicode`; bgit does not.
- With `core.precomposeUnicode=true`, as git sets it, a name on disk whose accent stands after its letter is `unsupported:` in what walks the worktree. Names in arguments are taken as they are.
- Paths that HFS+ takes for `.git` are refused, as `core.protectHFS` is on there.
- `unsupported:` without `user.name` and `user.email`: std cannot ask the system for its users, and `/etc/passwd` has only those of services. Also `~name/` in a setting, which fails.
- With `core.ignoreCase=true`, which git and bgit set on most disks there, what opens a `Bench` (`cli/worktree.blood`) is `unsupported:`: `diff`, `checkout`, `switch`, `restore`, `reset`, `branch`, `worktree`. This is what bgit lacks most on macOS,
  and Windows will need it as well; it is task 5.2 of `openspec/changes/everyday-options`. `merge` and `stash` do not refuse it, and nobody has tried them there with names that differ only in case.
- `credential-cache` with a path of its socket over 90 bytes fails.
- `gc.pid` of a process that is gone counts for twelve hours, as without `/proc` nobody can tell.

## Windows
It does not build. Sizes are of the change, in lines.

To build (found with `--target windows-x64` from Linux; with these two out of the way it gets to the linker):
1. Five layers are provided outside of `main`: `CaFile` and `Wire.Live` (`cli/main.blood`, `remote`), `Gate.Plain` (`cli/net.blood`), `PushGate` (`cli/push.blood`), `YardHere` (`cli/serve.blood`). Blood 0.0.24 refuses it for Windows only: what std calls there
   needs the capability `Ffi`, and `std.os.Libc`, which gives it elsewhere, has no call on Windows and gives nothing. They have to move to `main`, below the layers over the environment, or become functions that are handed on. About 150 lines; or a fix in Blood.
2. `std.os.Libc.poll` does not exist there: `readable` in `core/host.blood`. About 20 lines.

To work, by reading std and our source; nothing of it has run:
3. Absolute paths. 72 tests for a first `/` in 43 files; `C:/x`, `C:\x` and `//server/x` are relative for them, and `real_path` starts at `/`. One `is_absolute` in core and a root in `real_path`, `join` and `parent`. About 250 lines.
4. Hooks. std says that no file can be run (`access_bytes`), so `exec_ok` is false and a hook would be left out without a word. Until there is an answer it has to be `unsupported:`. 8 files, about 50 lines.
5. Programs. 17 places in 13 files start `sh`, and `net/wire.blood` starts every local server through `env`. git for Windows brings both, but not in `PATH`. Find its `sh`, and give the environment to std instead of `env`. About 120 lines.
6. Links. `readlinkat` and `symlinkat` always fail. Checkout has to honour `core.symlinks=false`, which `init` has to set, with `core.fileMode=false`. 11 files, about 100 lines.
7. `futimens` fails: `core/odb.blood` takes that as "not renewed" and `gc/repack.blood` stops. About 30 lines.
8. Unix sockets do not exist: `credential-cache` and partial clones (`cli/asker.blood`, `core/odb.blood`) are to say `unsupported:`. About 20 lines.
9. Where things are: `/etc/gitconfig` and `/etc/gitattributes` (12 files), `/tmp` (9 files), `HOME`. About 80 lines.
10. Files that are open or mapped cannot be replaced or removed: `gc`, `repack`, `fetch` and the index have to close first. Only running it will tell; the largest risk.

Each needs its cases, so all of it is rather a project of several changes than one.

## The suites there
- git 2.98.0 as judge: `scripts/judge-git.sh` uses `sha256sum` and `nproc`, and the packages that it builds with are named for Ubuntu. macOS needs those of Homebrew; on Windows git is built with the SDK of Git for Windows, or its release of that version serves, which is not the same program.
- `suite/suite.blood` finds itself by `/proc/self/exe`; `suite/gc.blood` and `suite/status.blood` also use `/proc`. `bgit.self_exe` and `bgit.host_name` serve.
- `test-all.sh`, `test-changed.sh` and what the cases run are written for the tools of GNU.
- Cases with names that differ in case, that are not UTF-8 (APFS refuses them) or with an accent of its own need a disk that tells them apart, or to be left out by name.
