# bgit.choose
Choosing parts of a patch by the answers of `git add -p`, and items of a list by those of `git add -i`. Nothing here asks, prints or writes; the command line for it is cli/patch.blood and cli/menu.blood.
- `read(plain, shown, paint) -> Vec<File>`: a patch in git's form, cut into files and pieces; `shown` is the same with colours, line for line. A `File` without pieces is binary or empty.
- `File.header`, `show(i)`, `question(words)` give what is printed; `answer(line, words, told) -> Step` takes a line. `Step.Number` and `Pattern` ask for a second line (`go_to`, `search`), `Edit` for a text (`sheet`, `replace`, then `edited`).
- Without questions: set `pieces[i].fate`, `split(i)`, `replace(i, text, mark)`; then `patch(all, reverse)` is the patch of what was taken, for `bgit.apply`. `reverse`: it will be undone, so the numbers fit the new side.
- `beginnings`, `choose`, `choose_one`: lists with numbers, ranges and beginnings of names.

    let files = bgit.choose.read(text, text, bgit.choose.Paint {})?
    files[0].pieces[1].fate = .Taken
    let part = files[0].patch(false, false)

Written from git-add(1) and what git 2.98 prints and hands to `git apply`. As in git, a number in a list with another sign behind it than `-` goes on to the end.

How a patch is put together: each hunk has a side that is certain, the old one, or with `reverse` the new one; the other number follows from the hunks written before. Parts of one hunk remember where in it they begin and end, so that
neighbours become one hunk again and what both have comes once. `replace` answers `Apart` when an edit takes away or changes such lines: the two would be no patch together.

## Differences from git
- A letter counts only while it is in the question. Git goes on taking one that was there for an earlier hunk of the file (`J` at the last hunk goes to the first, `K` at the first stays silent, `s` splits into 1 hunk); here it gets its message, such as `No next hunk`.
- `/` looks in the text of the hunks only. Git also finds the question in front of them, such as its letters.
- Parts of a hunk that follow each other are always written as one hunk. Git writes some as hunks of their own (when they begin at the same line of the new side, or the numbers in the `@@` line were changed); its patch then fails, at an edit or at the end, also without any edit. Here it applies. Where only the index does not take it, `checkout -p HEAD` then applies it to the worktree, if told so; git asks the same and applies nothing.
- An edit that takes away or changes a line that two parts share does not apply, and that is said at once, without the messages of `git apply` on standard error. Mostly git's patch fails there, too; but git takes some of these edits, as when the line is only taken out of
  one part and the other still has it (random cases of `bin/suite patch` show it).
