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
  history is walked as without. `pack-objects` and `repack` do not use bitmaps for reading.
- `bitmap_of` writes a `.bitmap` file for a pack: type bitmaps, reachability bitmaps for selected commits with EWAH compression, and a name-hash cache.
  `Packer.save_bitmap` and `repack -b` use it; `gc` writes one by default in a bare repository. `repack.writeBitmaps` turns it on elsewhere.
  `git rev-list --test-bitmap` and `git fsck` accept the files, and `git clone` uses them.
- `--filter` and `--missing` go through `bgit.rev.Sift`, as in `rev-list`. `--exclude-promisor-objects` leaves out what promisor packs have.
- Not there: delta islands, splitting by size, objects above 512 MiB (core's limit), multi-pack-index bitmaps.

`bin/suite pack [--quick]` has git read every pack.

## for core
`pack_offset` and `entry_head` in odb.blood became `pub` for this package. `Odb.read_raw` (an entry's kind, base and compressed bytes) would replace both here.
