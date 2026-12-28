# bgit.archive
`Form.tar/zip`, `comment`, `begin`, `Filling.next` for each entry, `Form.take` for what is ready, `finish` for the rest; `fill` does all at once.
`archive` writes a tar or zip in pieces of a megabyte. For tgz each 32 MB of tar are packed by themselves, so a larger archive is a gzip file of several members (RFC 1952, 2.2); the standard
library cannot pack in pieces. tar files are byte for byte those of git 2.43; zip and tgz have the same entries, times, modes and content (the compressor differs).
- Attributes come from the archived tree and from outside files. Not supported: paths, --worktree-attributes, --add-file, --remote, tar.<format>.command, zip64, configured filters.
- `export-subst` goes through `bgit.pretty`; what that refuses (a signature check, a zone name) is refused here.
