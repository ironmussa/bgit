# bgit.rev

`Store` (store.blood) is an open repository: refs, objects, commits, cache. The mapped files are linear and travel beside it as `f`.
Every function is a method of `Store`, except the walk. Results and their order are those of git 2.43.

- `parse.blood`: `expand` (one argument of `git rev-parse`: several tips), `resolve` (one object), `resolve_commit`.
- `short.blood`: `candidates`, `expand_short` (with a hint for several candidates), `abbrev`, `short`.
- `walk.blood`: `walk`, `walk_specs` give a `Walk`; `Walk.next` streams commits, `Walk.objects` then the other objects.
  Without exclusions and in the default order nothing is read ahead. `Topo` and `Date` with a commit-graph that has generation
  numbers only go as deep as needed: a commit is given out once all with a higher generation have been looked at. Without one, the whole set is sorted first.
  `prepare`, `take`, `follow`, `search`, `found`, `spread` and `pick` are its steps, for `bgit.history`, which decides on the way which parents count.
  What excluded ends reach is found by generation numbers, or else by date and 64 commits further than needed, as dates can be wrong.
- `bases.blood` (after gitoxide's `gix-revision/src/merge_base/function.rs`): `merge_bases`, `octopus_bases`, `independent`, `is_ancestor`; generation numbers (levels or corrected dates) stop the walk early.
- `describe.blood`: `describe`; its search follows gitoxide's `gix-revision/src/describe.rs`, the choice of names and the words of errors are our own. `regex.blood`: POSIX extended expressions on bytes for `:/text` and `^{/text}`, in linear time.
- `extra.blood`: small readers for `refs` (loose and packed), `reflog` and `in_index`. `bgit.refs` and `bgit.write` have complete ones, but need the configuration, which a `Store` does not read.
- `store.blood`: `virtual_commit` adds a commit that exists only in memory (for merges of merge bases).

## Partial clones
`promise.blood` knows what is promised: an object in a pack with a `.promisor` file, and all that such objects refer to. `Store.must` and `Store.fill` ask the `Odb` for what is missing, which asks the helper (`Odb.ask`). `promisors` names the remotes that keep objects, and `kept_by_server` marks what is in their packs, for `Sift.known`.

## Not supported, with an error that starts with "unsupported:"
`@{u}`, `@{upstream}`, `@{push}`; dates in `@{...}` other than a number of seconds or `YYYY-MM-DD HH:MM:SS` with a zone; paths with `./` or `../`;
`info/grafts`, reftable, sparse index; back references and collating elements in expressions.

## Differences
- Git ends a walk with excluded commits soon after the last included one, so with wrong dates, or with a commit-graph and `--first-parent`, it now and then shows a commit that is excluded.
  With a commit-graph, `--topo-order --first-parent` and an exclusion it can also show a parent before its child; here children always come first.
  Here the result is the set that is really left. With `--objects` it depends on where the walk ended which objects of excluded commits are left out. The test proves both against the
  whole history (`rev_hidden` in suite/rev.blood) and counts the cases.
- Dates of commits: what git takes from a line that is odd is in `bgit.date_of` (learnt by running it). git orders by unsigned numbers, so one before 1970 is later than all others; `Commit.time` ends at
  2^63-1, and beyond that all are equal. `bgit.commit_date` has the exact number, for `rev-list --timestamp`.
- A tag whose `type` is not what its object is cannot be followed, as in git. A parent that is no commit is noticed only when it is read; git notices it when it has seen that object before.
- Expressions work on bytes: `.` is one byte, also in UTF-8 text. git in a UTF-8 locale takes a character.
- Warnings ("refname is ambiguous") are not given. `git rev-parse` prints the name of an existing file; here that is an unknown revision.
- `^a^@` and other marks after `^` are an error, as in `git rev-parse` (`git rev-list` takes them).

## For core
- `Commits` skips generation numbers; `Gens` in store.blood reads them (GDA2, GDO2, levels). They belong into `Commit`.
- `Commits.open` needs the common folder, not the git folder: `shallow` is there too.
- One tree entry parser: `entry` in store.blood (with git's `canon_mode`).
