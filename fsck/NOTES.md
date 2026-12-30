# bgit.fsck
`check(objects, heads, options, mut files) -> Report{out, err, code}`; `check_commit/tag/tree/modules/attributes(rules, bytes) -> problems`; `is_dot_git` and the like.
Output (as a set of lines), the error and warning lines and the exit code are those of git 2.43; the order of lines differs (git's is that of its hash table).
- A tree entry whose mode does not fit its object is reported at that tree. What git reports then depends on the order in which it met the objects.
- `.gitmodules` that cannot be parsed: git also reports what stands before the error.
- Damaged packs: only the first problem of a pack is named; git's wording differs.
- Not supported: --verbose, --name-objects, shallow repositories; objects that a partial clone was promised are no fault; multi-pack-index and bitmaps are not checked.
