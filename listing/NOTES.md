# bgit.listing

Lists of refs for `for-each-ref`, `branch`, `tag`, and `verify-tag --format`: which refs (`Filter`, `Lister.select`), in what order (`Key`, `Lister.arrange`), and how each is shown
(`Format`, `Lister.show`). Nothing here prints; `Lister.told` has lines for standard error. The command line is in `cli/listing.blood`.

- `Format.parse` reads a format once. `Lister.open` takes format and keys, and opens only what they need: without a walk through the history, no commit-graph and no tables for commits.
- What `packed-refs` says of a tag is not read again: that a ref is a tag object is enough for `objecttype`, and for `committerdate`, which a tag does not have. Dates of commits come from the commit-graph if there is one.
- `--contains` keeps what it learned of each commit for the next ref (`bgit.rev.Holds`); `--merged` is one walk for all refs (`Store.reached`). Neither trusts dates for a "no".
- `%(if)`: for the branch that is not taken nothing is read.
- The file system is only asked for all names once more than a few short names are wanted.
- Written from git-for-each-ref(1), git-branch(1), git-tag(1), git-config(1), strverscmp(3) and tries with git 2.43. `%(*field)` goes one tag deep, as in 2.43.

## Differences from git
- With a damaged line of a person (no brackets) git reads on into the next line for addresses, `localpart` without `@` included, and dates; here nothing is shown.
- `%(*push)` is empty where there is nothing to push to; git dies ("missing object").
- An error in a ref that `--count` cuts off is not found, as it is not read.
- `versionsort.suffix` with the empty suffix before others: git's rules contradict each other there (1.1 < 1.10 < 1.1-rc < 1.9 < 1.10), and the order depends on how one sorts.
- The remote of a branch without settings is the only one there is, or `origin`. git, too, but no longer once it has met a branch with another remote.
- `--exclude=` with an empty pattern excludes nothing; git then leaves out packed refs.
- As in git: a key `ahead-behind` changes nothing unless the format has such a field, and `align` counts the visible part of colour codes.
- `branch` and `tag` with `--sort=ahead-behind:X` and the same field in the format: git 2.43 leaves the field empty, and crashes if the two name different commits. bgit sorts by it and shows it.
- An object without an empty line behind its header has no message; git still shows a signature that stands in it for `contents:signature`.
- Of two mistakes in one command another may be told first, with 128 for 129.
- Options can't be shortened (`--contain`). Refused in walks: what `bgit.rev` refuses.
- As in git: a commit or tag that cannot be read fails every field but `objecttype`, `objectsize`, `objectname` and `deltabase`. Those with `*` are not checked: git fails for them even where the ref is a damaged commit.

## For core
- `Commits.load` takes the text of a commit out of the cache and does not put it back when `parse` fails: who goes on after that Fault runs into a trap in `load_at` when the object is
  the base of another (`core/commits.blood`). Here such a Fault now ends the command.

Tests: `bin/suite lists` (all fields, blocks, quotes, versions, random repositories), `listing_tests.blood`.
