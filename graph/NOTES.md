# bgit.graph
`build`, `write`, `verify`, and `graph_layer`, `open_graphs` (core). Files are byte for byte those of git 2.98 for `commit-graph write [--reachable]`.
- Not supported: split graphs (written), changed-path filters, `--append`, `--stdin-*`, generation version 1. All of these are read, and `verify` checks a chain file by file.
- `verify` has git's lines and exit codes, also for damaged files: worked out by damaging files in one place each and running git (`suite/graph_damage`, after the tests of gitoxide).

## Differences from git
- A file of a chain counts only if it stands on just the files below it. git takes one that stands on more of them, finds wrong parents and `log` loses commits. bgit then does without that file;
  `verify` says "commit-graph chain does not match", where git tells of wrong parents or dies.
- Generations (GDA2, GDO2) are read only by walks that need them. git dies of damaged ones in every command; plain `log` of bgit shows the history, and `verify` tells of the damage.
- What git tells of a damaged file on standard error while it goes on without it (`log`), bgit tells only in `verify` and `fsck`.
- A level that has reached the greatest number says nothing about the order, as it may be that of the parent too.
