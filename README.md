# tasko
tasko is a quick to-do list that sorts itself: urgent things float up, finished things sink, and a filter hides whatever you are not looking at.

## Overview

tasko is a plain, fast desktop app for a personal task list. You type a task, choose High, Medium or Low, and press Enter. That is the whole workflow. The list keeps itself ordered with open tasks first and, inside that, by priority, so the thing you should do next is always the top row.

## Installation

- Python 3.8 or newer
- tkinter (bundled on most installers; `python3-tk` on Debian-family Linux)

Start it with `python3 app.py`. A packaged release can be launched as `python3 tasko.pyz`.

## Screen layout

| Area | Purpose |
| --- | --- |
| Top row | Text box, priority drop-down, Add button |
| Filter row | Open, Done or All, plus "N open, M done" on the right |
| Table | Columns for the done mark, priority and task text |
| Bottom row | Toggle done, cycle priority, delete, clear done |

High-priority open tasks are shown in red. Completed tasks are grey and show `[x]`; open ones show `[ ]`.

## Doing things

**Add.** Type and press Enter, or click Add. Empty text is ignored, and very long text is cut at 200 characters. The new task gets whatever priority is chosen in the drop-down, which starts as Medium.

**Complete.** Select a row and press Space, or double-click it, or use the button. Press again to reopen it. With the default Open filter the finished task disappears from view; switch to Done or All to see it.

**Reprioritise.** Select a row and press P. It cycles High, Medium, Low, then back to High, and the row jumps to its new position.

**Remove.** Delete removes the selected row for good. "Clear done" removes every finished task in one go and is not reversible.

**Filter.** Radio buttons, or Ctrl+1 (Open), Ctrl+2 (Done), Ctrl+3 (All).

## Shortcuts, collected

- Enter in the text box: add
- Ctrl+N: focus the text box
- Space (table focused): toggle done
- P (table focused): cycle priority
- Delete: remove selected task
- Ctrl+1 / Ctrl+2 / Ctrl+3: filters
- Ctrl+Q: quit

## Saved data

Everything is stored in `~/.config/tasko/tasks.json`, or `%APPDATA%\tasko\tasks.json` on Windows. It is a list of objects with `text`, `prio` and `done`. Any unknown priority value found in the file is read as Medium, and a corrupt file results in an empty list rather than an error. Save happens after every change and at exit.

## Example day

Morning: you add "Send invoice" (High), "Reply to landlord" (Medium) and "Tidy desk" (Low). The table shows them in that order. After lunch the landlord email becomes urgent, so you select it and press P once for Low, then High after the next press; the cycle runs High, Medium, Low and back, so read the column after each press and stop at the one you want. You send the invoice, press Space on it, and it leaves the Open view. At the end of the day press Ctrl+3 to see everything, then "Clear done" to start tomorrow with only what is left.

## How the sort works

Tasks are sorted by two keys, in this order: done or not (open first), then priority rank (High 0, Medium 1, Low 2). Python's sort is stable, so tasks with the same status and priority stay in the order you added them. The sort is applied each time the table redraws, which happens after every action, so there is no way for the list to get out of order.

## Small details

- The summary on the right of the filter row always counts the whole list, regardless of which filter is chosen.
- Selecting a row and then changing filters drops the selection; the table is rebuilt.
- Priority names are stored as words in the file (`High`, `Medium`, `Low`), so a hand edit is easy.
- Double-clicking works anywhere on a row, including the text column.

## Who it suits

tasko fits someone who keeps a running list of ten to fifty things and wants to see the important ones first. It works less well for project planning, where you need dates and dependencies. A sensible habit is to keep High for no more than a few items at a time; when everything is High, the sort tells you nothing.


## What it leaves out

tasko is deliberately small. Missing on purpose or for now:

- Due dates, reminders and recurring tasks
- Tags, projects or sub-tasks
- Manual drag ordering (the order comes from status and priority; ties keep their insertion order)
- Editing the text of an existing task; delete and re-add instead
- Undo for deletions
- Any sync or sharing

## Common questions

**Why did my task move?** Sorting is automatic: open before done, then High before Medium before Low.

**I pressed Space and nothing happened.** The table must have focus. Click a row first; if the cursor is in the text box, Space types a space.

**Is there a limit on the number of tasks?** Not a hard one. A few thousand will still feel fine.

**Can I back it up?** Copy `tasks.json`.

**The red tint is hard to see.** Priority is also written in words in its own column.

## Roadmap, loosely

1. Edit a task in place.
2. Optional due date with an overdue highlight.
3. Export the list as plain text.
4. Undo for the last delete.

## License

MIT, see LICENSE.
