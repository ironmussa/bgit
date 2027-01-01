# bgit.rev

`Store` (store.blood) is an open repository: refs, objects, commits, cache. The mapped files are linear and travel beside it as `f`.
Every function is a method of `Store`, except the walk. Results and their order are those of git 2.98.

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
`@{push}`, `@{p}`; dates in `@{...}` other than a number of seconds or `YYYY-MM-DD HH:MM:SS` with a zone; paths with `./` or `../`;
`info/grafts`, reftable, sparse index; back references and collating elements in expressions.

## Differences
- Git ends a walk with excluded commits soon after the last included one, so with wrong dates, or with a commit-graph and `--first-parent`, it now and then shows a commit that is excluded.
  With a commit-graph, `--topo-order --first-parent` and an exclusion it can also show a parent before its child; here children always come first.
  Here the result is the set that is really left. With `--objects` it depends on where the walk ended which objects of excluded commits are left out. The test proves both against the
  whole history (`rev_hidden` in suite/rev.blood) and counts the cases.
- Dates of commits: what git takes from a line that is odd is in `bgit.date_of` (learnt by running it). git orders by unsigned numbers, so one before 1970 is later than all others; `Commit.time` ends at
  2^63-1, and beyond that all are equal. `bgit.commit_date` has the exact number, for `rev-list --timestamp`.
- A tag whose `type` is not what its object is cannot be followed, as in git. Where such a tag is only one among many (`describe`, `name-rev`, `log --decorate`, `for-each-ref`, `tag --contains`) git 2.98 fails with 128 or crashes, and which of the two
  depends on what it read before; bgit passes over the tag, or says what is wrong with it. A parent that is no commit is noticed only when it is read; git notices it when it has seen that object before.
- Expressions work on bytes: `.` is one byte, also in UTF-8 text. git in a UTF-8 locale takes a character.
- Levels in a commit-graph: a file of a chain whose levels were not computed makes those of the files above it wrong too, so bgit then goes without any. git looks at the newest file alone, and with such a chain finds no merge base where there is one.
- Corrected dates in a commit-graph that go back from one file of a chain to the next: an old git wrote them for dates after 2106. bgit then uses the levels. git 2.98 believes the dates, finds no merge base and counts commits that both sides have; `suite/gix_scenes` compares with git without the commit-graph.
- `NAME@{1}` with a suffix that leads nowhere, as in `main@{1}^{tag}`: git takes all between the outer braces for a date and gives a commit that has nothing to do with it. Here it is an unknown revision.
- `rev-parse --verify -q X@{u}@{1}` for a branch that follows nothing ends with 1; git ends with 128 and says why.
- A parent that is not there: a commit can be read without it, and only a walk that goes on to it fails, with its id. git passes over it where it lies behind an excluded commit (`rev-list tip..base`) and in `for-each-ref --merged`, and then may answer
  what is not so; bgit fails there. With `--author-date-order`, and `log --graph` where only the graph has the commit, git gives more lines before it fails.
- An id with more digits behind it, up to 64 in all: when they are zeros they are left out, as in git. With other digits git finds the object only if it is in a pack, not if it is loose; here that is an unknown revision.
- A short id of several objects: what the command wants decides (`resolve_committish`, `resolve_as`), or else `core.disambiguate` (`resolve`, `resolve_commit_any`); which command does what was asked of git, the table is in
  suite/short_ids.blood. `cherry` and `bisect good|bad` do not read the key at all. git first says "short object ID X is ambiguous" with a list and then fails in the words of the command; here there is one line of the two. `rev-parse X..HEAD`
  prints the word before it fails, here only the error.
- `--ancestry-path=TAG` with an annotated tag: git then leaves out what is behind the tag's commit, with the commit itself it does not. Here both are the same.
- Warnings ("refname is ambiguous") are not given. `git rev-parse` prints the name of an existing file; here that is an unknown revision.
- `^a^@` and other marks after `^` are an error, as in `git rev-parse` (`git rev-list` takes them).

## For core
- `Commits` skips generation numbers; `Gens` in store.blood reads them (GDA2, GDO2, levels). They belong into `Commit`.
- `Commits.open` needs the common folder, not the git folder: `shallow` is there too.
- One tree entry parser: `entry` in store.blood (with git's `canon_mode`).
