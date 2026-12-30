# Lane tieback: every choice names its way back (2026-12-29, opus, design only)

## Answer

Design: `docs/design/choice_ways_back.md`, revision 0. Nothing under `src/` changed.

- **"Mends nothing today" is no longer true.** One way back is missing at the shipped limits, and legal patterns are refused for it. That is a bug, below, and needs its own change now.
- **Phase 3 as planned would not have caught it:** the cell is filled, a condition empties it. The check moves to the moment of refusal: every part still in the refused artifact needs a written reason.
- **Build now:** the bug fix, then unit 1 (the table and that check). Units 2 and 3 wait for the character-stepping DFA.
- **The step that finds moving groups is no reason to build it.** Its two refusals are right under `--engine=dfa`; as a default, `decline-split` would answer both.

**The bug, for a number.** `build/pcrec -p rx -e utf8 --features all -o out.c --pattern '\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}'` is refused: "pattern too large: 1275810 bytes". With `--engine=vm` it compiles, 56,878 bytes.

- Cause: after too many DFA states, a smaller filter machine is kept; its text is over the limit; `fit_prefilter_applies` (src/core/compile.c:1730) does not offer to drop it after an overflow. Checked by `trial.diff` (that condition, plus the two guards that repeat its premise): it compiles, 57,043 bytes.
- Class: K177's, a way back resting on a premise nobody proved. The premise is written in three places. Siblings: of the retry conditions, four read `dfa_disabled`; the other three are right.
- Reach: with lowered limits, 71 of 7,647 patterns; 0 with the trial.
- Fix shape: offer the drop only after every dial position was refused. The plain three lines move four patterns that compile today and make three of them 4 to 35 times slower in instructions on some texts. The recommended form is not tried.

## For the owner

**What it gives you.** Some ordinary patterns are refused as too large although pcrec can build them in 57 KB; two capitalised words of up to 80 letters, for example. The fix makes them compile. The table then makes sure that a new engine cannot be added without saying what happens when it gets too large, and it would have shown this bug.

**What it costs.** The fix: about 40 lines. The table and its check: about 190 lines, most of it a test. The rest: about 130 new and 105 deleted, later. Compiled patterns do not change, apart from those that are refused today.

**Would I build it now?** The fix, yes. The table and its check, yes, right after it. The rest, no: it pays when the character-stepping DFA is built.

## What moved since the plan

- Retry rows 17 to 18, limits 85 to 86, things 12 to 15: the split, the one-pass search, the moving-groups step. The 12 all stand.
- Holes at shipped limits: 0 to 1. The plan's made-up patterns had the shape `(?:\p{L}{1,n} ){3}`, which at n = 50 fits at another dial position; two different letter runs in one pattern do not.
- New and deleted lines: 220/160 to 320/105, estimates by reading.
- `fit_seq_legal[]` stays hand-written, as the independent check of the rows.

## STATE AT HANDOFF

- OWED: none. Rulings file: empty.
- **For main:** (1) the bug's number; (2) form (b) or the plain three lines; (3) unit 1 with the fix, or later.
- **Checks run** (`tieback_evidence/`): `ways.sh` with and without `trial.diff`, 7,647 patterns, two lowered-limit compilers; `overflow_prefilter.py` (instruction counts, no timing); `big_drops.py`.
- **Not run:** any `make test-*`; the trial over the corpus at shipped limits; the traced compiler's self-check beyond one witness. Thirteen refused cells of eight patterns, at limits under 24 KB only, were not traced one by one.
- **Seen, not followed:** `(?:\p{L}{1,50} ){3}` takes 2,475 M instructions for all matches in 60,000 bytes of small letters today, 3.5 M without its filter. The cause was not looked for.
- **Patterns for the suite.** utf8: `\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}`, `(\p{L}{1,80})\p{P}? (\p{Lu}\p{L}{1,80})`, `(\p{L}{1,64})\p{N}{1,64}@(\p{L}{1,64})`. Bytes: the two five-branch patterns at the top of `overflow_prefilter.txt`, `(a|b)*a(?:a|b){11}`, `(a|b)*a(?:a|b){13}`, `(?:^|,)(a|b)*a(?:a|b){12}`, `(?:(?:(?:(?:(?:(?:(?:ab|b)*){7}){7}){7}){7}){7}){7}z`. Already in it: `\p{L}+@`, `(\p{L}{1,160}) \p{Lu}`, `(?:\p{L}{1,50} ){3}`, `(?:\p{L}{1,80} ){2}\p{Lu}`, `\b\p{L}{1,160}\b\p{P}`.
