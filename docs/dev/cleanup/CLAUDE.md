# docs/dev/cleanup/ — how our clean-up tools decide and remove (D226)

- `scratchprune.md` — the one page: roots, rules, stages, undo, limits, what is not covered.
- `scratch_keep.txt` — the keep list `scripts/scratchprune` reads: a name and a reason per line.

Code: `scripts/scratchprune` (decides), `scripts/saferemove.py` (the only code that removes; `scripts/wtprune --dir` uses it too).
Test: `scripts/tests/scratchprune.test`. Editing a rule: change the page, the rule table and a planted fault together.
