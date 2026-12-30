# bgit.merge

Three-way merges with the results of git 2.43, and the commands on top of them. Library first: nothing here prints; `cli/merge.blood` does.

## Merging texts (file.blood)
`FileMerger.new(algorithm)`, `m.merge(base, ours, theirs, FileOptions, mut out) -> conflicts`: levels 0-3, styles merge/diff3/zdiff3, ours/theirs/union, marker size, labels,
CRLF markers. Follows gitoxide's `gix-merge/src/blob/builtin_driver/text/{function,utils}.rs`; the levels, marker labels and line ends are git's. The caller refuses binary files
(`bgit.diff.is_binary`). `git merge-file` uses Myers and level 3, merges of trees histogram and level 2; both work without the indent heuristic, which is why `bgit.diff.Differ` has `indent`.

## Merging trees (names, state, collect, renames, moves, entries, trees, submodule)
`Merger.new(TreeOptions, repo)`; `merge_trees` (three trees), `merge_commits` (finds and merges the merge bases), `merge_on` (bases given). The result is `Merged`: the
tree, which is always complete, the index entries of paths in conflict, the messages, and whether it is clean. No worktree or index is touched; objects go through a `Writer`; a `light` one keeps them in memory.
`Merged.report` and `Merged.listing` give git's texts (`merge-tree --write-tree`). `TreeOptions.of_repo` reads `merge.*` and the attributes.

A path is a number (names.blood: folder and name). `Rec` (state.blood) is a path in question: `was` is what the trees have, `now` the versions to be merged there. The steps, in `Merger.three`:
1. `walk_folder` (collect.blood) walks the three trees side by side. Files that one side changed in place are settled at once. Folders that only one side changed are left closed (`held`).
2. `find_moves` (renames.blood) looks for renames on a side only if a deleted file matters: the other side changed it, or added something to its folder. Then the closed folders of that side are opened.
   Order: equal contents, unique base names (or by where the folder went), then the best pairs. Follows gitoxide's `gix-diff/src/rewrites/tracker.rs`, votes for folders `gix-merge/src/tree/function/directories.rs`.
3. `follow_folders`, `join_moves` (moves.blood, after gitoxide's `normalize.rs`) move versions in `now` to other paths.
4. `settle` (entries.blood, after `pipeline.rs` and `entry.rs`) decides the paths from the last to the first, so that a file knows whether anything is left of a folder in its place.
5. `write_folders` (trees.blood) applies the edits to the trees of our side, or to theirs for folders taken whole, deepest first.

Where gitoxide and git differ, git was asked by running it; section `shapes` of `bin/suite merge` has a small merge for each such rule. A `Merger` may be used for many merges, but knows nothing of the one before: setting
`trees` to `.None`, as picks and rebases do, has no effect any more.

These results of git look like defects but are kept, as trees and exit codes have to be the same. All but the last need files that follow a renamed folder:
- A file that one side renamed, and that comes back to its old path with a folder which the other side renamed, is gone from the result, with `directoryRenames=true` without a conflict. So is another file
  that comes to the old path of a renamed one (both at the end of `one_moved`).
- Files that would get below a path which was a file in one of the trees and a folder in none are not in the tree (`decide`, `is_no_folder`); as a conflict they are in the index.
- A file of our side that took the place of a folder and then follows another folder becomes an entry without mode and id (`GHOST`). If something of another type is there, the index has such an entry for the base too. Commands refuse to go on with it before they change files.
- If one side renames a file to a path that both sides have with the same content, the version of our side there is taken without looking at the other one (`settled`). The same holds when that path is one of the two targets of a rename/rename conflict: it stays in conflict, but the two versions are not merged and nothing is said about them.

## Merges of `am -3` and `checkout -m` (older)
`TreeOptions.older` takes another way from step 3 on (`settle_older`), as git 2.43 does in `am -3`, in `checkout -m` (carry.blood) and with the strategy subtree only: all renames of both sides count, no file follows a folder, and one pass over the paths from the last to the first decides,
where a file is decided at its new path. It was found by running `git am -3`. What differs from `merge`:
- The messages come in the order of that pass and in other words; those about binary files go to the error output (`Merged.warned`).
- rename/delete is one conflict with only the renamed version in the index; rename/rename to two paths keeps the version of each side in the index and the merged one in the files.
- A file whose name a folder has goes to `NAME~SIDE`, but the index has it under its own name: `Merged.loose` lists what is only in the worktree. A folder that is just in the worktree counts too, also an empty one.
- Files of two types: the regular one stays at the path, with all versions in the index.
- If `am` starts from a file that both sides renamed to the same path, their label has the old name; where the other side added a file at the new path, the renamed file counts as ours in the inner conflict. Both look like slips of git, but are in the files.
Contradicting renames (one side's target is part of another pair) and a link against a submodule are "unsupported:".

## Commands (work, pick, sequence, rebase, join, message)
`Work.open(site, author, level)`, then `join` (merge), `pick_all`/`pick_continue`/`pick_skip`/`pick_abort`/`pick_quit`, `rebase` and its likes; `Work.close` gives the list of
`Line`s to show. State files are git's (`MERGE_*`, `sequencer/`, `rebase-merge/`): either program can go on with what the other began. The worktree is changed by `bgit.worktree`.

`Work.stash_push/apply/drop/clear/store/create` and `stashes` (stash.blood; `hunks.blood` applies patches by the rules of `git apply`), with git's three commits per stash and
its reflog as the list. For `stash -p` the caller asks `stash_before`, lets the user choose, and gives the tree as `StashOptions.chosen`. `Work.rerere(auto)` and `rerere_status/remaining/diff/clear/forget` (rerere.blood): merges, picks, rebases, stashes and `git commit` call it by themselves.
`Work.bisect_args`, `bisect_start`, `bisect_state`, `bisect_skip`, `bisect_next`, `bisect_replay`, `bisect_terms`, `bisect_clean` (bisect.blood): the result is a `Verdict`, whose `status()` is
git's exit status. Going back to the branch (`bisect_home`) is left to the caller, as `checkout` has things to say; so is running the program of `bisect run`. The choice of the
commit to test is git's, with its rounding and its order among equals, unless the best commit was skipped: then bgit goes a third down the list of the others, which stand in the order of
their worth (`detour`), as neighbours often fail for the same reason. The numbers in the message are those of the best commit, as in git. It uses the walk of `bgit.history`.

How a step ends: `Work.pick` gives a `Fate` (done, dropped, conflict, stopped by a program or an empty commit, refused before anything changed). A rebase makes an `After` of it: go on, halt with an
exit status, or halt with the line back in the list. All commits are made by `Work.git_commit`, which behaves as `git commit` does for the options in `Committing`. A chain of `squash` and `fixup` has its
state in `rebase-merge/current-fixups`, `message-squash` and `message-fixup`. Pick, sequence, rebase, script, replay, message, join, stash and bisect follow no file of gitoxide.

`cherry` (cherry.blood) and `range_diff` (ranges.blood) need no `Work`: the first compares patches as rebase does, the second reads what `git log -p` prints, as git itself does it. The pairs are found by the Hungarian method with prices (`assign`, from its textbook description); of
several choices of the same cost git may take another one, and with a high `--creation-factor` it does not always find the cheapest; the tests check the costs.

`Work.join(names, JoinOptions)` takes any number of heads, or `FETCH_HEAD` alone: with two and more the strategy is octopus (octopus.blood), which works everything out before it
touches index or files; "ours" is there too. `Work.title(data, TitleOptions)` (title.blood) is git's `fmt-merge-msg`, with `merge.log`, for data in the form of FETCH_HEAD. It is written from the documentation and from what the program prints.
Autostash (autostash.blood): the id of the stash is in `MERGE_AUTOSTASH` or `rebase-merge/autostash` before a file changes. `Work.apply_autostash` is for the commit that concludes a merge,
`Work.keep_autostash` for commands that end one in another way. A rebase that fails brings the changes back before the Fault goes on.
`rebase` with `merges` writes its list by script.blood (labels, branch points, cousins as in git) and replay.blood has the steps `label`, `reset` and `merge`; `update_refs` keeps
the refs that go along in `rebase-merge/update-refs`.

Content (driver.blood): `merge.<name>.driver` and `merge.default`; the programs come from the configuration only, an attribute can just name one. `renormalize` and the options for white space
(`TreeOptions.renormalize`, `ignore`). submodule.blood: submodules whose repository is there are fast-forwarded, or git's advice names the merges that exist.
In sparse checkouts files with conflicts are written even where the patterns leave them out.

Signatures: `JoinOptions.sign`, `PickOptions.sign` and `RebaseOptions.sign` (see `bgit.sign.wanted`), kept in `sequencer/opts` and `rebase-merge/gpg_sign_opt` as git does. `JoinOptions.vet` is
`--verify-signatures`. Merged signed tags become `mergetag` headers, and their check stands as comments in the message. A pick that is concluded by `--continue` is signed only by `commit.gpgSign`,
as in git; stashes never are.

Hooks (hooks.blood): give `Site.hooks` with `said: .Some([])`, as `begin` in cli/merge.blood does; what hooks print is then a `Line` at its place. Run are pre-merge-commit, commit-msg, prepare-commit-msg,
post-merge, pre-commit, post-commit, post-rewrite, pre-rebase, post-checkout and reference-transaction. Without `Site.hooks` commands refuse where a hook would run.

## Subtree merges
shift.blood brings the base and theirs to the shape of ours, each for itself. A folder that is named and that only one side has is taken as it is. Else the best counts, and the first of
two that are as good: nothing at all, then the folders of ours, then those of the other tree, each before what is in it, three levels deep. Two folders are compared name by name.
What both have with the same content is worth 50 (files and submodules), 100 (links) or 200 (folders), with other content -1, a link against a file -10; what only one has costs 10, 100 or 200.
`-s subtree` is more than `-X subtree`: git then merges as `am -3` does (`TreeOptions.older`), with ids for labels in `cherry-pick` and `rebase`, without AUTO_MERGE and without the paths with conflicts in the message.
These weights come from measurements with git, not from its documentation: trees that differ in one thing, and how many files it takes to make up for it.

## Rebase by patches
`rebase --apply`, `-C`, `--whitespace` and `rebase.backend=apply`: patches.blood has the steps before and after, cli/by_patches.blood chooses the way and runs `format-patch` and `am` in between,
with the arguments that `GIT_TRACE` shows of git. `rebase-apply` has the state of `am`, the file `rebasing`, and what `rebase` needs to go on; it is complete before the first patch is applied, and `git am`
or git itself can go on with it. Text, author and patch come from the commit (`original-commit`), not from the mail. Not there: `patch-merge-index`, an index that git leaves behind.
Followed although they look like slips of git: `--committer-date-is-author-date` and `--reset-author-date` count only with `--apply` itself; `-q` is forgotten after a stop.
With several merge bases `rebase -r` puts only what leaves the best one onto the new base (`prepare_rebase`).

## Not supported, with an error that starts with "unsupported:"
Strategies other than ort, octopus, ours and subtree, several strategies; `-s subtree` with several merge bases or where files follow a renamed folder (`-X subtree` has neither limit); `merge -v`, `branch.<name>.mergeOptions`; `merge-tree --trivial-merge`;
rebase: `fixup -C` in todo lists,
`amend!` with autosquash, instructionFormat, abbreviateCommands, missingCommitsCheck; commits in other encodings than UTF-8; core.commentChar;
`-e` in cherry-pick and revert with `commit.cleanup` set to whitespace, verbatim or scissors (tests of `--cleanup`: `bin/suite merge cleanup`);
bisect in a bare repository, `bisect start PATHS` with a bad commit and no good one, `bisect visualize` with another program than `log`.

## Differences from git
- Contradicting renames on which git 2.43 dies of a failed assertion are refused ("the renames around ..."). Not all are: where one side moves a folder to where the other side had moved another one, git now and then
  stops (seed 7151 of the random trees, merge of c5 and c4) and bgit gives a conflict with all versions.
- A file that goes although the other side has a folder of its name: git says "directory in the way", unless its search for renames made it begin again, and then sometimes for other files. bgit always says it
  if renames were searched for on the side with the folder. 26 of the 74350 merges of random trees; trees, index and exit code are the same. `MergeRun.alike` in suite/merge.blood accepts only that.
- The entry without mode and id (`GHOST`) stands only for our side; when the other file there was renamed, git puts one as the version of the base, too (seed 542 of the random trees, c5 and c12). Commands
  refuse to go on with either.
- `am -3` words its conflicts as `merge` does; git still takes the older words of merge-recursive there, in another order. Where both sides renamed a file its stage of the index can have the merged content, too.
- The warnings about files that do not follow a folder ("Avoiding applying ...") come sorted by path; git has them in the order of a hash map. One of the 21588 merges of git.git shows it. Trees and index are the same.
  There is none for a file at whose path a file of the other side would have come, following a folder.
- Which `.gitattributes` tell how to normalise (`merge.renormalize`) where the worktree has none was found by trying; the rule is at `Merger.attributes`.
- `git merge` with staged changes stashes them, fails and brings them back, with a line in the reflog of HEAD. bgit only fails.
- An octopus that leaves a file and a folder of the same name ends without a result; git may leave the path where its helper failed.
- git's octopus gives up where a file it has just written looks changed ("not uptodate"), which depends on the clock; bgit goes on.
- Conflicts of an octopus have the names of the heads in their markers; git has those of temporary files. Where one of the last head's files is new on both sides, git leaves out the markers
  if the repository has no empty blob; bgit writes them. If something is in the way, bgit says so in the words of a merge of two, after the lines about each head.
- Where a folder that ours renamed goes to the top and theirs added `folder/x/a` to it, git can lose an unchanged file of a folder `x` that was there before; bgit keeps it (seed 2100 of `patched`).
- `am` with a link to itself where a folder with `.gitattributes` could be: git says that the patch does not fit and merges, bgit applies it.
- Where a link cannot be made while a rebase by patches goes to the new base, git leaves more files unwritten than bgit (seed 1513 of `patched`).
- `git rebase` leaves the autostash in `rebase-merge` or `rebase-apply` when pre-rebase refuses, a setting is wrong or HEAD cannot be detached; bgit brings the changes back.
- Where the system refuses to write a file (a link to nowhere at all), git and bgit both stop, but the words and the exit status differ in some commands.
- `rebase -r -X OPTION` with an octopus: git cannot make it again with a strategy option and stops; bgit makes it, without the option.
- `rebase -r` of an octopus of which only one head is left: git's octopus gives up, bgit makes an ordinary merge.
- `reset --merge` (for `--abort`, `--skip`) can still stop with "Entry ... not uptodate" where a file of HEAD comes back in place of a folder with conflicts and git goes through (seed 20091 of the random tests).
- reference-transaction is not told of deletions of refs that are not there (CHERRY_PICK_HEAD, REBASE_HEAD), as git does in passing.
- The editor's file has the usual comments without the list of changes. Output comes when the command is through; programs of `rebase --exec` get no input, and what they print stands in its place among it.
- `reset --merge` of git (for `--abort` and `--skip`) gives up in some cases where a file of HEAD has to come back in place of a folder with conflicts; bgit goes back.
- Staged files whose folder is a file in HEAD or in the target: git deletes them silently; bgit keeps them, or refuses if a file has to stand there.
- For a submodule in place of a file, git's merge-ort now and then makes an entry with a null id; git then dies after it has changed files, bgit before.

- `stash apply --index` with other changes staged refuses before it touches the index; git loses them.
  Without a name in the configuration git signs stashes as "git stash"; bgit asks for a name.
- `stash push -S` does not warn about blanks at line ends, and gives up before it changes anything where files that are not tracked are in the way.
- After `bisect skip` of the best commit bgit takes another one than git (see above); so `bisect run` with exit status 125 can take other steps to the same result.
- With more than 1024 commits in question git takes one that is nearly in the middle, bgit always the best; so another commit can come up to be tested. The help below a todo list is a text of our own.
- A bad commit that is called good as well: with other good commits farther back git says that some good revs are not ancestors of the bad one; bgit says that it was both.
- Without a commit in HEAD, `cherry-pick` of several commits writes zeros into `sequencer/head`, git what happens to be in memory.
- After `bisect skip A..B` git searches with marks left over from the walk through that range, and then may count wrong or say that a commit "was both good and bad"; bgit searches afresh.
  With more than two good commits git's warning about a skipped merge base names another commit; bgit names the merge base.
- When only skipped commits are left in a bisection of some paths, git's log can leave out commits of side branches; bgit lists them.
- bisect asks no questions: with a bad commit alone it goes on after the warning, and it never starts by itself. Wrong subcommands do not get git's list of all.
- Deleting refs, git leaves a `packed-refs` with only its header; bgit does not make one.

## Tests
`bin/suite merge [--quick] [files|trees|...]`. Fixtures run `git commit`: every run has a folder of its own, and GIT_CEILING_DIRECTORIES keeps git
from finding the repository of the project when one of them is missing. Keep it so.
