# bgit.gc: repack, prune, gc, reflog expiry, multi-pack-index

    let r = bgit.gc.repack(repo, cfg, bgit.gc.RepackOptions { all: true, delete: true, rest: .Drop })?      // new packs, how many went
    let gone = bgit.gc.prune(repo, cfg, bgit.gc.PruneOptions { limit, dry })?                              // unreachable loose objects, left-over files
    let c = bgit.gc.gc(repo, cfg, bgit.gc.GcOptions { auto: true }, now)?                                  // all of it, in git's order
    bgit.gc.needed(repo, cfg)?                                                                             // whether `gc --auto` would run
    bgit.gc.expire(repo, cfg, git_dir, name, ExpireOptions {}, now, mut odb, f, mut cache)?                // one reflog; expire_all, delete_entry
    bgit.gc.write_midx(objects, MidxOptions {}, mut notes)?                                                // verify_midx, expire_midx, repack_midx, Midx.open
    unpack_objects, unpack_file, count_objects, prune_packed, server_info, loose_objects, Packs.open, roots, Reach, expiry

Times are seconds; `NEVER` (0) and `NOW` are the ends. `Rest` says what becomes of unreachable objects in old packs: `.Drop` (-a), `.Loosen` (-A), `.Keep` (-k),
`.Cruft` (--cruft, what `gc` does). `pack_objects` serves the options of the command that need to know the roots (`--all`, `--unpacked`, ...).
The commands are in cli/gc.blood. Which linked worktrees are gone is found there too (bgit.worktree); `gc` gets their folders in `GcOptions.gone` and deletes them before it packs, so that what only they named goes at once.

## What is never deleted
- Roots: all refs, and of every worktree its HEAD, own refs (more than git: `refs/bisect`, `refs/worktree`, `refs/rewritten` of the other ones too), reflogs, index entries,
  cached trees and entries kept for undoing a resolution. A root that can't be read, or something reachable that is missing, stops the command before it deletes anything.
  Only ids in reflogs may be gone. As in git, `ORIG_HEAD`, `MERGE_HEAD`, `FETCH_HEAD` and their like are not roots.
- With a limit, everything younger stays, and what it leads to.
- `prune` lists the candidates first and reads the roots afterwards; before deleting it reads them again, and looks at the time of each file again.
- `repack` lists the old packs first. The new pack is flushed to the disk and has its index before an old one goes; before that the roots are read again, and if one leads to
  something that only an old pack has, the call fails and everything stays. Packs with `.keep` (also one that comes meanwhile) stay. The index of a pack goes first.
- A small gap remains between the last look and the deletion, as in git: `prune --expire=now`, `gc --prune=now` and `repack -a -d` can hurt a writer that is about to
  use garbage again. The default `gc` moves garbage to a cruft pack and keeps it for two weeks, which is safe with writers at work.
- `gc.pid` is git's lock; whether its owner lives is read from /proc.

## Partial clones
Learnt from git 2.98. Nothing is ever fetched.
- What packs with a `.promisor` file have goes into one new pack with an empty one, whether something leads to it or not. `--geometric` joins these packs among themselves.
- The other packs get what refs, reflogs and indexes lead to without passing an object of those packs. A blob that was made here too, but that only the server's trees name, counts as unreachable: `-a -d` drops it, since the server has it.
- `prune` looks behind the server's objects too and keeps such a blob; `prune --exclude-promisor-objects`, which `gc` uses, does not.
- What is missing has to be named by an object in such a pack, else the command stops. Without a remote with `promisor` (or `extensions.partialClone`), `repack -a` and `gc` say "unsupported:", as nobody could give back what they drop.
- Different from git: git's `prune` fetches old trees that are missing; here they are passed over. `gc` in a bare partial clone with commits of its own fails in git, because of the bitmaps; here it writes none.
  An object in a pack of the server and also in another one with `.keep` stays in the new pack of the server; git leaves it out, and what it names is no longer promised. No empty packs are written.
  `--geometric` does not bring along the packs of alternates.
- Unsupported: `--drop-filtered`, `pack-objects --all`.

## Replaced objects
All stores here are without replacements (`Repo.unreplaced()`), as packs hold the originals. Both an original and its replacement stay, since `refs/replace/` is a root. `gc` writes no commit-graph where something is replaced.

## Differences from git
- Deltas are chosen anew by bgit.pack, so packs have the same objects as git's and other bytes. Files that have only one right form (multi-pack-index, commit-graph, packed-refs,
  info/refs, reflogs, `.rev`, `.mtimes`) are the same.
- Bitmaps (`-b`, `repack.writeBitmaps`, and by themselves in a bare repository) are over other commits than git's, without hashes of names, and never in a shallow repository.
- `--filter` puts what it leaves out into a second pack, which is no promisor pack; only with `-a`. A filter that hides something from a pack that is to have bitmaps fails, as in git, and nothing goes. git writes a second pack even when it is empty; bgit doesn't, and it refuses `--filter-to` into a folder that is not there before it does anything. Loose objects that the filter leaves out stay loose in both.
- Unsupported, with a message: `--drop-filtered`, `--max-pack-size`,
  `--max-cruft-size`, `--window-memory`, `--write-midx`, `--stale-fix`, `gc.recentObjectsHook`, `--strict` for unpack-objects, the pre-auto-gc hook.
- `gc --auto` works in the foreground. No other command of bgit starts it by itself.
- Old entries of the reflog are matched to `gc.<pattern>.*` as in git: the first section that fits decides alone.
- `multi-pack-index repack` makes no pack without objects (git does if the chosen packs have none that count); with packs of the same age the one with the smaller name counts (git: the one
  that the folder lists first). As in git, what an older file says about its packs stays, but any new pack wins over it.

`bin/suite gc [--quick] [random|midx|unpack|cases|bitmaps|filters|promised|kill|race]`: the same command by git and bgit on two copies, compared file by file; kills at random moments; writers
(git and bgit) at work in linked worktrees while everything is packed and pruned.

## for core
`work/pack/core-odb.patch` (the whole file is beside it, in work/pack/core/) does three things:
- `Odb.find` uses a multi-pack-index if a folder with three or more packs has a sound one, then the packs that it does not cover, then loose files, then all packs.
  A damaged one is left out, or what it says of an object is not believed: the indexes of the packs tell the truth. git ends then.
- A miss looks for packs that came after the store was opened, if the folder changed. Without that, a long command fails with "object ... not found" when a `gc` moves
  loose objects into a pack behind its back (nothing is lost; seen about once in 100 commits in the `race` test).
- `Odb.open` passes over a pack whose index goes while it is being opened.

## for write
`Store.write` fails with ENOENT if a `gc` removes the empty folder between `make_dirs` and the creation of the file, twice in a row (git has the same gap).
- With `GIT_INDEX_FILE`, `gc` and `prune` keep what either index names; git drops what only the usual one has.
