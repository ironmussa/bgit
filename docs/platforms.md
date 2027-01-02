# macOS and Windows

Linux x64 is where everything is compared with git. `.github/workflows/platforms.yml` builds `bgit.cli.main` on macOS arm64 and Windows x64 and runs `scripts/smoke.sh`, some commands next to the git of that machine.
What bgit refuses is listed there as `LACKS` and is no failure. On macOS the test blocks run too. It is no judge of details: that is git 2.98.0, in the suites, and those run on Linux only.

What differs between systems is in `core/host.blood`: the path of the program, the current folder, the name of the machine, waiting for a descriptor. Nothing else may read `/proc`.
`status/work.blood` reads the records of a folder itself, and has where their fields are on each system.

## macOS
Builds from the same source. Done differently there:
- The git dir of a new repository is asked for `CoNfIg`, and `core.ignoreCase` is set when it answers, as git does. git also sets `core.precomposeUnicode`; bgit does not.
- With `core.precomposeUnicode=true`, as git sets it, a name on disk whose accent stands after its letter is `unsupported:` in what walks the worktree. Names in arguments are taken as they are.
- Paths that HFS+ takes for `.git` are refused, as `core.protectHFS` is on there.
- `unsupported:` without `user.name` and `user.email`: std cannot ask the system for its users, and `/etc/passwd` has only those of services. Also `~name/` in a setting, which fails.
- `core.ignoreCase=true`, which git and bgit set on most disks there, is compared with git on Linux, on a disk of the same kind (`bin/suite worktree case`). That disk folds ASCII and Unicode; bgit compares names by the letters of ASCII only.
- `credential-cache` with a path of its socket over 90 bytes fails.
- `gc.pid` of a process that is gone counts for twelve hours, as without `/proc` nobody can tell.

## Windows
It builds, and all 53 checks of `scripts/smoke.sh` pass there (2027-01-02, Windows Server 2025, Blood 0.0.24, in the shell of git for Windows). Nothing else has run: neither the test blocks nor the suites. From Linux, `--target windows-x64` gets to the linker.

Done differently there:
- Blood cannot tell whose a folder is, so every repository counts as that of someone else: `safe.directory` has to name it, or be `*`. The message says so.
- Paths are kept with `/` and the drive as a capital (`bgit.native`); `bgit.root_len` and `bgit.is_absolute` know `C:/` and `//server/share/`. Lists of paths are divided by `;`.
- New repositories and clones say `core.fileMode=false` and `core.symlinks=false`. A file can be run if it is there, as for git.
- `receive-pack` sees the end of a pack by the sum that closes it, as nothing tells whether a pipe has more (`Ending` in net/intake.blood). `upload-pack --timeout` is `unsupported:` for the same reason.
- Nothing sets the time of a file: an object that is there already is written once more, and what `gc` takes out of a pack counts as new and stays longer.

Known to be missing, by reading the source. Sizes are of the change, in lines:
1. `HOME` is mostly not set outside of the shell of git for Windows; git then takes the folder of the user's profile. Until then the settings of the user are not read. About 20 lines.
2. Programs. Hooks, filters, editors and aliases start `sh`, and `net/wire.blood` starts a local server through `env`. git for Windows brings both, but they are not in `PATH` outside of its shell. Find its `sh`, and give the environment to std instead of `env`. About 100 lines.
3. Programs in `PATH` are looked for without `.exe`.
4. Unix sockets do not exist: `credential-cache` and partial clones (`cli/asker.blood`, `core/odb.blood`) are to say `unsupported:`. About 20 lines.
5. Where things are: `/etc/gitconfig` and `/etc/gitattributes` (12 files), `/tmp` (9 files). About 60 lines.
6. Pathspecs with `\` are not turned to `/`.
7. Files that are open or mapped cannot be replaced or removed. `gc`, `fetch` and `push` of a small repository work; large ones and several processes at once were not tried.

## The suites there
- git 2.98.0 as judge: `scripts/judge-git.sh` uses `sha256sum` and `nproc`, and the packages that it builds with are named for Ubuntu. macOS needs those of Homebrew; on Windows git is built with the SDK of Git for Windows, or its release of that version serves, which is not the same program.
- `suite/suite.blood` finds itself by `/proc/self/exe`; `suite/gc.blood` and `suite/status.blood` also use `/proc`. `bgit.self_exe` and `bgit.host_name` serve.
- `test-all.sh`, `test-changed.sh` and what the cases run are written for the tools of GNU.
- Cases with names that differ in case, that are not UTF-8 (APFS refuses them) or with an accent of its own need a disk that tells them apart, or to be left out by name.
