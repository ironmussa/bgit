# Where each file comes from

State: 28 December 2026, 351 `.blood` files. "Own" means: written for bgit; a comparison with the sources of git 2.43.0 and gitoxide 5fde445 found no structure taken from them. Such a comparison judges similarity, it cannot prove where something came from.

## Files that follow a work of others

| File | Follows |
|---|---|
| `blame/attrs` | results of gitoxide, built on `attr/` |
| `blame/blame` | translated from gitoxide, gix-blame; the heap after the Rust standard library |
| `blame/git` | own search over `blame/hunks` and `blame/trees`; its frame like that of `blame/blame`, after gitoxide, gix-blame |
| `blame/hunks` | translated from gitoxide, gix-blame |
| `blame/main` | front of `blame/blame` |
| `blame/trees` | rename search after gitoxide, gix-diff; path lookup own |
| `core/delta` | translated from gitoxide, gix-pack |
| `core/sha` | generated from `gen/`; filter rules and vectors of sha1dc 0.1.5 (MIT) |
| `diff/lines` | translated from gix-imara-diff, Apache-2.0 only |
| `diff/rename` | after gitoxide, gix-diff |
| `diff/unique` | function `rarest` after the histogram diff of JGit (Eclipse Distribution License 1.0) |
| `gen/sha.tmpl` | rules and vectors of sha1dc 0.1.5 (MIT) |
| `gen/stream.tmpl` | rules and vectors of sha1dc 0.1.5 (MIT) |
| `indexpack/main` | results and file names after gix-pack, method own |
| `log/log` | after gitoxide-core and gix-traverse; the heap after the Rust standard library |
| `merge/collect` | after gitoxide, gix-merge, in part |
| `merge/entries` | after gitoxide, gix-merge |
| `merge/file` | after gitoxide, gix-merge |
| `merge/moves` | after gitoxide, gix-merge |
| `merge/renames` | after gitoxide, gix-diff and gix-merge |
| `net/negotiate` | after gitoxide, gix-negotiate |
| `pretty/charset` | character sets, generated with iconv |
| `pretty/parse` | table `ZONES` from gitoxide, gix-date |
| `perl/tables` | data of Unicode 15.1.0 (Unicode License v3), made by `gen/unicode` |
| `pretty/width_tables` | data of Unicode 15.1.0 (Unicode License v3) |
| `refs/edit` | order of the steps of a transaction after gitoxide, gix-ref; the rest own |
| `rev/bases` | function `meet` after gitoxide, gix-revision |
| `rev/describe` | search after gitoxide, gix-revision; choice of names own |
| `suite/config_words` | own |
| `suite/configfile` | own; the inputs follow the tests of gitoxide, gix-config and gix-config-value |
| `suite/names` | own; the inputs follow the tests of gitoxide, gix-hash, gix-validate and gix-actor |
| `suite/refstore` | own; the inputs follow the tests of gitoxide, gix-lock and gix-ref |
| `suite/urls` | own; the inputs follow the tests of gitoxide, gix-url |
| `suite/refspecs` | own; the inputs follow the tests of gitoxide, gix-refspec |
| `suite/dates` | own; the inputs follow the tests of gitoxide, gix-date |
| `suite/revisions` | own; the inputs follow the tests of gitoxide, gix-revision and gix-traverse |
| `suite/patterns` | own; the inputs follow the tests of gitoxide, gix-glob, gix-ignore, gix-attributes, gix-pathspec and gix-quote |
| `suite/people`, `suite/modules`, `suite/note_trees` | own; the inputs follow the tests of gitoxide, gix-mailmap, gix-submodule and gix-note |
| `suite/places`, `suite/walks` | own; the inputs follow the tests of gitoxide, gix-discover and gix-dir |
| `suite/origins`, `suite/contents`, `suite/hunks` | own; the inputs follow the tests of gitoxide, gix-diff and gix-imara-diff |
| `suite/merge_shapes`, `suite/merge_objects` | own; the inputs follow the tests of gitoxide, gix-merge |
| `suite/blamed` | own; the inputs follow the tests of gitoxide, gix-blame |
| `suite/changed`, `suite/filtered` | own; the inputs follow the tests of gitoxide, gix-status, gix-filter and gix-encoding |
| `suite/worktree_trees`, `suite/worktree_state`, `suite/worktree_rules` | own; the inputs follow the tests of gitoxide, gix-worktree and gix-worktree-state |
| `suite/archive_filters` | own; the inputs follow the tests of gitoxide, gix-worktree-stream and gix-archive |
| `suite/unread`, `suite/short_ids`, `suite/leaving` | own |
| `suite/gix_rev`, `suite/gix_scenes` | own; the inputs follow the tests of gitoxide, gix |
| `suite/objects` | own; the inputs follow the tests of gitoxide, gix-object |
| `suite/packs`, `suite/packs_more` | own; the inputs follow the tests of gitoxide, gix-pack and gix-bitmap |
| `suite/stores` | own; the inputs follow the tests of gitoxide, gix-odb |

## Own work

| Folder | Files |
|---|---|
| `(top)` | workspace |
| `apply` | apply_tests, desk, fit, package, patch, spaces |
| `archive` | archive, package, tar, zip |
| `attr` | attr, attr_tests, convert, filter, ignore, main, package, pat, spec |
| `blame` | blame_tests, guess, local, moves, package, ranges |
| `choose` | answers, choose_tests, hunks, items, package |
| `cli` | am, apply, archive, bisect, blame, branches, bundle, cat, changes, commit, compare, difftree, fetch, files, format, fsck, gc, graph, grep, history, hooks, index_tools, init, listing, log, look, mail, main, menu, merge, missing, mv, names, net, notes, objects, opts, pack, package, patch, people, place, pull, push, recurse, remote, revparse, serve, settings, shortlog, sign, small, sparse, stage, stash, status, submodule, subsummary, tag, trailers, work, worktree |
| `config` | config, config_tests, edit, extra, lex, main, package |
| `core` | alternates, commits, core_tests, hash, id, lock, odb, package, repo, sys, wild |
| `diff` | bytes, convert, diff_tests, driver, languages, main, package, patch, pen, stat, tree |
| `editor` | editor, editor_tests, message, package |
| `fsck` | check, fsck, names, package |
| `gc` | gc, gc_tests, midx, package, packs, prune, reach, reflog, repack, unpack |
| `graph` | graph, package |
| `history` | changes, combined, graph, history_tests, package, printer, shortlog, walk, words |
| `hooks` | hooks, main, package, refs |
| `indexpack` | lanes, package, resolve |
| `listing` | format, lister, listing_tests, main, package, select, show, sort |
| `log` | package |
| `mail` | mail_tests, package, read, split, write |
| `merge` | autostash, bisect, cherry, driver, hooks, hunks, join, main, merge_tests, message, names, octopus, package, pick, ranges, rebase, replay, rerere, rules, script, sequence, show, stash, state, submodule, title, trees, work |
| `net` | bundle, clone, connected, credential, depth, extra, fetch, gate, http, intake, main, match, net_tests, package, pick, pkt, plan, proto, proxy, push, pushing, receive, refs, refspec, serve, take, thin, upload, url, urlmatch, wire |
| `notes` | notes, package |
| `pack` | bitmap, delta, ids, main, pack_tests, package, plan, select, write |
| `pretty` | color, commit, date, expand, mailmap, main, names, package, pretty_tests, proof, signoff, table, trailers, width |
| `refs` | extra, main, names, package, packed, reflog, refs, refs_tests, short |
| `report` | collect, long, names, package, print, report_tests, state |
| `rev` | extra, main, package, parse, regex, rev_tests, short, store, upstream, walk |
| `sign` | main, package, parts, sign_tests, tool |
| `status` | cfg, index, main, objects, package, work |
| `submodule` | main, modules, names, package, place, submodule_tests, url |
| `suite` | archive, format, fsck, graph, init, main, notes, odd, package, suite, suite_tests |
| `verify` | main, package |
| `worktree` | branch, changes, checkout, extra, linked, move, package, paths, site, sparse, switch, update, worktree_tests |
| `write` | clean, extra, index, main, object, ops, package, store, tree, untracked, walk, worktree, write_tests |
