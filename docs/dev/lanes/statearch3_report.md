# Lane statearch3: nine text fixes to the state-code note
2026-12-29, sonnet. Text only; nothing under `src/` changed, nothing timed. `docs/design/state_code_arch.md` is ACCEPTED (R-1), 238 lines.

## Fixed
All nine of `statearch3_findings.txt`; each claim was checked first (binary of 2026-12-29, or the cited line). None was found false.
- N1: a row "refused by request" after "the VM by request". Seen: `a&b`, `(ab)&..` and `\bfoo\w+`, `\b(foo)` under `-e utf8 --ucp`, all refused with `--engine=vm`. The `&` cases need `--features all,bool-ops`; with `all` alone `&` is an ordinary byte.
- N2: the "no groups" row's way back (VM, refused, or the plain form) and the lookaround cells budget, which the "addition" row got too.
- N3: the `third-engine` example is now `^(?:ab|cd)+x` (stamped "dfa", scan "attempt", indirect jumps).
- N4: S24 names `Ctx.product.dfa` and has R derive it.
- N5: S5412, S5606, S5607 bind R; S5609, S5610, S739 bind the reader. C-18 now asks for those lines and prints the note's list (without S5441, S5932, readers of the verdict).
- N6: S25 points at register row 2. N7: one sentence under the grid.
- N8: the VM row's late "no" conditions; S6 "at least ... 23 show neither"; S26's two other tests.
- N9: three lines under "What the design step must decide"; the thresholds in row 52's cell.
- `commands.sh` C-19 also runs three of the examples above.

## For the owner
`third-engine`: on 2026-08-18 you ruled DFAs written as code "a third engine type". Is that retired?
Today one such search already exists by default: `^(?:ab|cd)+x` has its states as places in the code
and is stamped "dfa", not as an engine of its own.
Leaning: retire it; code versus table is how a machine is written, not a third engine.

## STATE AT HANDOFF
Rulings applied through R-1. Committed on lane/statearch3: the note, `commands.sh`, the findings file, this report, the history index line.
OWED: none.
