# bgit.mail
Patches in mails. The judge is git 2.43 (`mailsplit`, `mailinfo`, `format-patch`, `am`).
- `split(text, SplitOptions) -> mails`, `next_mail`, `maildir(folder) -> files in order`.
- `read(mail, MailOptions) -> Mail { info, message, patch, flowed, bad, errors, warnings }`; `None` for an empty one. `sender`, `clean_subject`, `is_scissors`.
- `letter(id, name, mail, date, message, Letter) -> text` up to the patch.
`am` and `format-patch` are in cli/am.blood and cli/format.blood. `am` keeps its state in `rebase-apply` in git's form: either program can go on where the other stopped.

`read` works in three steps (read.blood): MIME parts, flowed text, then headers inside the text, message and patch. Written from the RFCs, git's documentation and what `git mailinfo` does.

`split`, the scissors and `write` too: RFC 4155, 2047 and 5322, and tries.

## Known differences from git
- `is_separator` takes a line with a time and a year from 91 on in the next word, whatever comes behind; git goes by the last time in the line. A year may have letters behind it (`95z`).
- Scissors at the very end of a line count with both characters, for git only the first does: `------>8` cuts for bgit, `aaaaaaa>8` for git.
- The warning about CR LF in encoded text comes once for a mail; git repeats it for some mails of several parts.
- `From` headers with an unclosed quote or comment: git 2.43 puts stray bytes behind the name, bgit does not.
- Character sets: those of bgit.pretty (UTF-8, ISO-8859-x, Windows, KOI8). Others make a mail "bad" with a message; git takes what iconv knows.
- `am`: `-i`, `--rebasing` on the command line (a rebase runs `am` by itself, see merge/NOTES.md), patches of StGit and Mercurial are "unsupported:", and so are `--skip` and `--abort` where there is no commit yet. `gc --auto` does not run at the end.
- `am -3`: a merge in the manner of git's older strategy, see merge/older.blood; patches to a submodule that is there already are "unsupported:". A word that `--whitespace` or `apply.whitespace` does not know stops
  the patch as one that does not fit; git ends with 129, or with a failed assertion for the setting.
- `am -3 --reject`: the first try writes files again, also with the content they had. git then takes them for changed if their time is another one than before, and does not merge; bgit looks at the content.
- `am --abort` and `--skip` go back as `reset --merge` does.
- `format-patch`: where the description file of a cover letter or the text of a base is missing, git has already written the first line of the mail before it ends; bgit writes nothing.
- `format-patch --range-diff=A..B` where B lies below a commit that the series leaves out: git may then take the words for the end of a range and complain; bgit compares the two ranges.
- `format-patch --interdiff=X`: X is one commit.
- Binary patches: another delta or compressed stream than git's, with the same result.
