# bgit.pack: writing packs

    let sel = bgit.pack.select(mut store, f, want, have, thin)?             // ids and paths; for a thin pack also bases that the reader has
    let p = bgit.pack.Packer.new(objects, sel.items, sel.outer, opt, mut store.odb, f, mut store.cache)?
    while p.next(mut buf, mut store.odb, f, mut store.cache)? { ... }       // bytes, about a megabyte at a time
    p.save(base, ...)                                                       // or files: <base>-<id>.pack and .idx
    bgit.pack.index_of(p.entries, p.id)                                     // index version 2

`Options`: window, depth, level, reuse_delta, reuse_object, ofs_delta, big, threads. For repack and gc: give `items` in any order, with paths, and `outer` empty.
`Asked` has the options of `git pack-objects`; those that need to know the roots (`--all`, `--unpacked`, `--keep-pack`, ...) are done by bgit.gc. `command` is the rest with `--stdout` or a base name, `--revs`, `--thin`, `--window`, `--depth`, `--threads`, `--compression`, `--no-reuse-*`.

- Deltas and compressed data are copied out of packs after a check of their CRC-32. Reused chains longer than `depth` are cut.
- The search compares objects of one kind in the order of their paths read from the end, larger ones first; a delta has to save half, and long chains count against it. Pieces of the list go to the threads; each thread opens the object store itself.
- New deltas are kept in memory, compressed, until they are written: about the size of what they add to the pack.
- In git.git, from scratch (`--no-reuse-delta`), the pack was 6 % larger than git's; with reuse, 0.1 %.
- `save` flushes each file, writes `.rev`, and with `times` a `.mtimes` file (a cruft pack); the index comes last. `Ids` is a set of ids with a number for each.
- `Builder` (build.blood) is for packs that grow object by object without a list in advance (`fast-import`): no deltas, all in memory, and what is in it can be read back.
- `whole_pack` reads a `.bitmap` file (written from the description of the format) and tells whether ids lead to everything in its pack; `Packer.lead` then sends that pack as it is, in
  front of the rest, and checks its checksum on the way. upload-pack uses it for clients that have nothing. If only a part of the pack is wanted, or there is a bitmap of a multi-pack-index only,
  history is walked as without. `pack-objects` and `repack` do not use bitmaps.
- `--filter` and `--missing` go through `bgit.rev.Sift`, as in `rev-list`; `--exclude-promisor-objects` is not there.
- `Packer.bitmap` lets `save` write a `.bitmap` file (bitmaps.blood). A pack that lacks something that one of its commits leads to fails: the bitmaps would promise what is not there.
  Trees of commits in a row differ in an entry or two, so a tree is compared with the one before and only what differs is looked up: without that, to write the bitmaps of git's history up to v1.7.3 looked up
  11.3 million entries of 49 thousand trees, and took a third of the time of a `repack`. Commits spread evenly get a bitmap; which ones is no matter of right or wrong, and git chooses others.
- Not there: delta islands, splitting by size, objects above 512 MiB (core's limit).

## Packs of others, and differences from git
`bin/suite packs` has them; the reasons are in `docs/gitoxide-tests/gix-pack.md` too.
- Indexes of version 1 are read everywhere and written nowhere. They have no checksums of the entries, so an entry is unpacked once before it is copied.
- A pack that cannot be used, for its index or itself, stops nobody who finds what is wanted elsewhere: `Odb.bad` names it, and so does the fault for an object that is missing.
  Commands that remove something (`gc`, `repack`, `prune`, `reflog expire`) call `Odb.sound` first and stop.
- Deltas that need each other are damaged objects. git never ends on them.
- The base of a delta may be in another pack; git looks in the same one only.
- `index-pack --stdin` refuses a pack without objects (`unsupported:`), and one with something behind it; git installs the first, and hands on what is behind the second.
- Of a damaged pack `unpack-objects` may store more objects than git before it stops, or fewer.

## Stores that lean on others, and stores that change (`core/odb`, `core/alternates`)
`bin/suite stores` has them.
- `info/alternates` is read as git does it: paths in C quotes, `#` for comments, no more than six stores behind one another, each store once by whatever name. What is left out is in `Odb.odd`,
  which `cat-file --batch` prints; other commands name it only when an object is missing. git always tells.
- A miss looks for new packs, new alternates and mended packs, if a folder changed since (by ctime) or some pack could not be used. git looks at each miss. A new line in the `info/alternates` of an alternate counts too; a running git does not see it.
- bgit maps all packs when it opens the store, so it still reads what another process removed. git may miss such an object, and one whose pack comes back below a multi-pack-index.

`bin/suite pack [--quick]` has git read every pack.

## for core
`pack_offset` and `entry_head` in odb.blood became `pub` for this package. `Odb.read_raw` (an entry's kind, base and compressed bytes) would replace both here.
