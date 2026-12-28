# bgit.editor
Finding and running the user's editor, and what is done to the text before and after it.
- `command(cfg)`, `sequence_command(cfg)`: GIT_EDITOR, core.editor, VISUAL, EDITOR, vi; GIT_SEQUENCE_EDITOR, sequence.editor. Only from the environment and the configuration.
- `open(line, file, dir, more)` runs it and fails with git's words. Write out what is to be read before.
- `Cleanup.of(word, edited)`, `clean`, `cut_line`, `cut_at` (scissors), `is_empty`, `untouched`, `comment_char` (with `auto`), `sign_off`, `sign_off_end`.
The line of `sign_off` is put by `bgit.pretty.put_sign_off` (pretty/signoff.blood).
`Cx.edit` and `Cx.written` in cli/ use it for commit, tag, notes; merge uses it for its own commands.
`core.commentChar` does not reach `%(trailers)` of the pretty formats, which take `#`.
