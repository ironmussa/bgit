# bgit.pretty

How git shows dates, people and commits. Nothing here prints.

- `DateMode.parse`, `show_date`, `relative`, `plain_date`: all of `--date=`, with `-local`, `human` and `format:`. `parts` and `days_from` are the calendar.
- `parse_date` (exact dates: `GIT_AUTHOR_DATE`, `--date`) and `approxidate` (`3 days ago`, `last friday noon`). As git, `approxidate` takes the present for what it does not know. `now()` obeys `GIT_TEST_DATE_NOW`.
- `Commit.load` / `Commit.of`: a commit in UTF-8. Other sets with one byte for a character are in `charset.blood`, which is generated with iconv; a commit whose text is not in the set it names stays as it is, as in git.
- `Look` holds how to show; `Look.fixed` writes the forms oneline, short, medium, full, fuller and raw below the line with the id, and `Look.expand` the placeholders. This is also what `archive` uses for `export-subst`. `needs(form)` tells whether refs, notes or the mailmap have to be read.
- `Proof` (proof.blood): what a check of a signature found. `asks_proof(form)` says whether a format has `%G?` or the like; the caller then puts the answer of `bgit.sign` into
  `Extra.proof`. Without it such a format of a signed commit is refused.
- `Table`: lists in columns, for `column` and the lists of `branch` and `tag`. `trailer_options` reads the options of `%(trailers)`.
- `Mailmap`, `Decorations`, `show_trailers`, `color`, `wrap`, `columns`.

Differences from git:
- The forms email and mboxrd, and sets with several bytes for a character are refused.
- Dates that git's C library formats by the locale are always those of the C locale.
- A commit that ends within its header, has a line of CR in it or a null byte in the name of its encoding: git shows what is left in its memory for the message, bgit nothing.
- An encoding that does not exist is `unsupported:`, like the ones that bgit lacks; git shows the text as it is stored.
- `%<|(-N)` counts from column 80, whatever `COLUMNS` says.

Tests: `bin/suite pretty` (dates, against git), `bin/suite history` (all else, through `log`, `show`, `archive`, `check-mailmap`).
