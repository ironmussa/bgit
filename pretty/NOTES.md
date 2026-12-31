# bgit.pretty

How git shows dates, people and commits. Nothing here prints.

- `DateMode.parse`, `show_date`, `relative`, `plain_date`: all of `--date=`, with `-local`, `human` and `format:`. `parts` and `days_from` are the calendar.
- `parse_date` (exact dates: `GIT_AUTHOR_DATE`, `--date`) and `approxidate` (`3 days ago`, `last friday noon`). As git, `approxidate` takes the present for what it does not know. `now()` obeys `GIT_TEST_DATE_NOW`.
- `Commit.load` / `Commit.of`: a commit in UTF-8. Other sets with one byte for a character are in `charset.blood`, which is generated with iconv; a commit whose text is not in the set it names stays as it is, as in git.
- `Look` holds how to show; `Look.fixed` writes the forms oneline, short, medium, full, fuller and raw below the line with the id, and `Look.expand` the placeholders. This is also what `archive` uses for `export-subst`. `needs(form)` tells whether refs, notes or the mailmap have to be read.
- `Proof` (proof.blood): what a check of a signature found. `asks_proof(form)` says whether a format has `%G?` or the like; the caller then puts the answer of `bgit.sign` into
  `Extra.proof`. Without it such a format of a signed commit is refused.
- `Table`: lists in columns, for `column` and the lists of `branch` and `tag`. `trailer_options` reads the options of `%(trailers)`.
- `Mailmap`: a line for a name with an address goes before one for the address alone. A null byte ends a line, and in `mailmap.blob` everything.
- `Decorations`, `show_trailers`, `color`, `wrap`, `columns`.

How git reads dates, as found by asking it (`suite/dates.blood` has the texts):
- Both ways go through the text once. Two or three numbers with the same sign between them are tried as a time or a date; if they are none, only the first counts for itself and reading goes on behind it.
- A date is year first if its first number is above 70, else American, or European between dots; then the other order. A date more than ten days ahead is none, if a time of day is known.
  For exact dates that is told by the clock of the machine, whatever `GIT_TEST_DATE_NOW` says.
- Exact dates need year, month and hour. A day that is missing is -1: `Sep 2011` is 30 August. `T` before digits lets the next number alone be an hour, or hour and minutes.
- The last zone with a sign wins; zones by name, and four digits without a sign, count only as long as there is none. `-0001` is none.
- Vague dates: what is not said comes from the present; a year before 1900 counts as not said. Months and years are taken off without looking at the calendar (31 March less a month is 3 March),
  and `last friday` then goes by the weekday of before. Summer time stays as it was at the last look at the clock.

Differences from git:
- The forms email and mboxrd, and sets with several bytes for a character are refused.
- Dates that git's C library formats by the locale are always those of the C locale.
- Whether it is summer time is guessed from how the clock differs over ten months before and after, since Blood tells only the whole difference. Where a zone had summer time for longer than that
  (London from 1968) or was changed for good in between, a vague date can come out an hour off.
- `Jan 1970` without a day is before 1970. git writes that into a commit as a number near 2^64; bgit refuses it as unsupported.
- 30 December 2011 in Samoa, a day that did not exist there, comes out a day apart.
- A commit that ends within its header, has a line of CR in it or a null byte in the name of its encoding: git shows what is left in its memory for the message, bgit nothing.
- An encoding that does not exist is `unsupported:`, like the ones that bgit lacks; git shows the text as it is stored.
- `%<|(-N)` counts from column 80, whatever `COLUMNS` says.

Tests: `bin/suite pretty` (dates, against git; `suite/dates.blood` for reading them), `bin/suite history` (all else, through `log`, `show`, `archive`, `check-mailmap`).
