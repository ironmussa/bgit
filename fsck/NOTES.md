# bgit.fsck
`check(objects, heads, options, mut files) -> Report{out, err, code}`; `check_commit/tag/tree/modules/attributes(rules, bytes) -> problems`; `is_dot_git` and the like.
Output (as a set of lines), the error and warning lines and the exit code are those of git 2.98; the order of lines differs (git's is that of its hash table).
- A tree entry whose mode does not fit its object is reported at that tree. What git reports then depends on the order in which it met the objects.
- `.gitmodules` that cannot be parsed: git also reports what stands before the error.
- Damaged packs: only the first problem of a pack is named; git's wording differs.
- References are checked as well (`--no-references` leaves that out): names, contents and links of loose ones, and the lines of `packed-refs`. With a HEAD that is garbage git stops in other words.
- Not supported: --verbose, --name-objects, shallow repositories (refused); objects that a partial clone was promised are no fault; multi-pack-index and bitmaps are not checked.
- The commit-graph is checked as by `commit-graph verify`, a chain too. Clones that lack objects: `sieved` in `suite/fsck`, after the tests of gitoxide (gix-fsck).
