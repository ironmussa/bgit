# bgit.attr

Ignore rules, attributes, pathspecs, and the conversion of content between repository and worktree. The judge is git 2.98.

## Files
`pat` (one pattern line; the matcher itself is `core/wild.blood`), `ignore` (`Rules`: all ignore files of a worktree), `attr` (`AttrFile`, `Attributes`), `spec` (`Specs`: pathspecs),
`convert` (line ends, ident, encodings: pure functions), `filter` (`Options` from the configuration, `Converter` with the filter programs), `main` (for tests).

## Origin
`pat`, `core/wild`, `spec` and the line ends and `ident` in `convert` are written from gitignore(5), gitattributes(5), gitglossary(7) and tests with git. The matcher remembers the last `*` and the last `**` only, so
no pattern takes longer than the product of the two lengths.

## Use
- Attributes: `Attributes.new(common dir, system file, user file, fold)`. It does not know where the files of folders come from, as that depends on the
  direction (add: worktree, then index; checkout: index, then worktree; archive: tree). So: `while a.missing(path) is .Some(file) { a.put(file, text) }`, then
  `a.get(path, name)`, `a.all(path)`, `a.conv(path, ends)`. A path with a slash at its end is a folder.
- Into the repository: `v = a.conv(path, o.ends)`; `x = c.clean(v, path, d, write)`; `keep = wants_old(v.ends, x) && has_crlf(blob in the index)`;
  `c.finish(v, path, x, keep, write)`. `write` is whether an object gets written: only then do `core.safecrlf` and wrong encodings count.
- Into the worktree: `c.to_worktree(v, path, blob, Origin { ref_, treeish, blob })`. Files without `v.none()` keep their size, others not.
- `Converter` is linear, as it owns the running `process` filters: `close` it. `c.notes` has warnings and errors for the user, ready to print.
- `Rules` reads the worktree. An ignore file with the skip-worktree bit counts from the index where the worktree has none that can be read: `hold` gives `Rules` its text beforehand, and
  `bgit.write` has `rules_with` (for a walk), `hold_rules` and `hold_way` (for one path) to do so. git does this for all commands but `grep --untracked` and `check-ignore --no-index`, and for `ls-files` only
  below the folder that all pathspecs share. bgit fails when such an object is missing; git goes on without those rules.
- `Options.runs(v)` says whether a program would run, for code that must not (threads of status).
- Pathspecs: `Specs.parse(words, folder of the user, real top, near)`; `matches(path, is_dir, attributes if wants_attributes())` marks `seen`.
  With `sated` a pathspec without wildcards that is the very name of a path takes no other. One with wildcards still takes the others too.

## Safety
Commands of filters come from the configuration only; attributes name a driver, and a name without a driver does nothing. They run in the top folder.
A path gets into a command only through `%f`, quoted for the shell.

## Known differences from git
- With exclusions: git takes the beginning that all other pathspecs share for a part of the exclusions too, without a look, so that `ls-files -- :/e/ ':^*.o'` in the folder `d` also leaves out `e/x.o`. For bgit an exclusion means what it says.
- `:/./a` and `:/../a`: counted from the top, a path is taken as it is, and no file has one with such parts. git now and then lists `./a` for it; bgit never does, and never leaves the worktree.
- An exclusion shorter than the folder that the other pathspecs share, as in `ls-files -- dir1/s/ ':!b'` or `add dir1/s/ ':!b'`: git reads behind the end of its text, and what it leaves
  out depends on what lies there. bgit compares the exclusion as a whole. One that is long enough is compared as git does it, only behind that folder: `ls-files -- dir1/ ':!dir2/x'` leaves out `dir1/x`.
- Encodings: UTF-8, UTF-16 and UTF-32 with their LE, BE and BOM forms, ISO-8859-1. Others are "unsupported:". git takes what iconv knows.
- The `delay` capability of the filter protocol is not announced, which filters have to accept.
  A program that breaks the protocol by a wrong length or an unknown capability is a Fault for all filters, as in git; anything else counts as a filter that failed.
- A mark (BOM) at the start of an attribute file is skipped also if the file comes from the index or a tree.
- `:(prefix:N)`, which git uses between its own programs, is refused. The variables GIT_*_PATHSPECS are read by `cli/place.blood`; `Specs` does not know them.
- Attributes in `submodule.active` and in the pathspecs of `submodule` are "unsupported:".
- Many stars: git tries every way to spread them, so that `**/a/` 48 times on a deep path does not end. bgit gives the same answer at once.
- Warnings about files of rules (`Rules.notes`, `Attributes.notes`: a file that cannot be read, a link, `[attr]` below the top, negative patterns, bad names, long lines) are told once by each reader; git repeats them each
  time it reads a file again. Commands that read such files only to show or merge contents are silent: `log -p`, `show`, `blame`, `grep`, `archive`, `merge-file`, `worktree add`, as are those that read `info/exclude` for no use, such as `commit` and `checkout`.
  `add` of a file in a folder also tells what is wrong with the ignore file of that folder when the file is tracked. Files of 100 MiB and more are left out as in git, without a word. A line that sets a name beginning with `builtin_` is left out as a whole, as in git.
- `builtin_objectmode` is known to `check-attr`; in a pathspec it is "unsupported:".
- A bare repository has attributes only from `info/attributes`, the files of user and system, and the tree that `attr.tree` or `GIT_ATTR_SOURCE` names; not from HEAD. Writing a worktree with `attr.tree` set is "unsupported:".
- A filter in a worktree whose path is not UTF-8 is "unsupported:" (std starts programs only in folders named in UTF-8).
- Where a required filter fails, the lines before the last ("external filter '...' failed") are shown on the way out only. git shows them always.
