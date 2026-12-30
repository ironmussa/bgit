# bgit.perl

Perl's regular expressions as PCRE2 has them, for `grep -P` and `log -P`. Written from pcre2pattern(3) and pcre2syntax(3) and by asking `git grep -P`; PCRE2's source
was not read. `read.blood` turns the text into a tree, `make.blood` the tree into steps, `find.blood` walks the steps and goes back where they fail. The tables of
`tables.blood` come from Unicode 15.1.0: `bin/gen unicode FOLDER >perl/tables.blood`, with `UnicodeData.txt` and `CaseFolding.txt` in FOLDER.

`Ways.wide` is UTF-8 with the kinds and cases of Unicode; a byte that belongs to no character then fits nothing. Without it each byte is a character.

Refused with `unsupported:`: the names of scripts and the long names in `\p{...}`, `(*...)` but for `(*F)` and `(*FAIL)`, `(?C)`, `(?J)`, `(?a)`, `\C`, names of groups
over 32 characters or not of ASCII, `(?(VERSION)`, `(?(R&name)`, calls and references in a look behind, an expression that calls itself without end, and a search of more
than 60 million steps. git gives up some of those last two too, by the limits of its stack.

PCRE2 changes between versions, and git uses the one of the system. bgit follows 10.46. Not compared for that reason: `{,2}`, blanks in braces, where `\X` parts. With a PCRE2 before 10.43 the suite leaves out more: see `perl_changed` in suite/perl.blood.
