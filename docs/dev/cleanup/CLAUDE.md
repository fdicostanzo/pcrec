# docs/dev/cleanup/ — how our clean-up tools decide and remove (D226)

- `scratchprune.md` — the one page: roots, rules, which protection is asked at which stage, undo, limits, what is not covered.
- `scratch_keep.txt` — the keep list `scripts/scratchprune` reads: a name and a reason per line.

Code: `scripts/scratchprune` (decides), `scripts/saferemove.py` (the only code that removes; `scripts/wtprune` uses it too).
Test: `make test-remover` (in `make test`); `scripts/tests/scratchprune.test` alone for a quick look. Editing a rule: change the page (its table by stage too), the rule table and a planted fault together.
