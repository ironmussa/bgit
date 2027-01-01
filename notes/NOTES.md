# bgit.notes
`Notes.read/get/set/remove/write`: trees with the same folder levels as git, checked for up to 6000 notes; other files in the tree stay.
- Only plain files with an id for a name are notes; capitals count, and are written small. Several notes about one object become one when they are read: their texts with an
  empty line between, in the order of the tree, and that text is stored, as git does even for `list`. What has the place of a note goes when the tree is written.
- `list` and `show` read a notes ref that is a tree or a tag, as `log --notes` does; to change notes it has to be a commit.
- Not supported: the editor (so also empty messages), merge, --stdin, --separator, notes.rewrite*. `git log` shows notes by default; that belongs to log.
