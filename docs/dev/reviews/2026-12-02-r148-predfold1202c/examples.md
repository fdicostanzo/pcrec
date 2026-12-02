# r148 predfold1202c — lens examples

## Findings

### EXAMPLES-1 — "the pattern" in the domain sentence does not say whether a second `&` pattern operand narrows; the answer moves on it
CONFIRMED (answer-bearing ambiguity; severity doc, a design reading to state). Piece core/conditions/form/optional-entry,
R/subject/core.md:1767 (the absent-domain bullet; mirrored at core.md:1844 optional-general, core.md:1976 defaults).
Repro (work/drill.py, libpcre2 via R/kit/probe.py; the `&` operand checked WHOLE on the stretch per core/filters/and;
absent test = "holds when h is absent and some value of the DOMAIN is in S", core.md:1762+1767):
`/(?<h>\d)?x/ & /(?:[5-9])?x/ & (h ?: <5)` — control (no condition) WHOLE accepts `x`, `7x`.
- domain over the `&` chain of pattern operands = {5..9}: WHOLE `x` FAILS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x`
  FAILS / FIND-ALL `7x 3x x` [] (= the narrowed spelling `/(?<h>[5-9])?x/ & (h ?: <5)`, identical in all three modes).
- domain read from the left operand alone = {0..9}: WHOLE `x` HOLDS / SEARCHED `7x x` `x`@1 / FIND-ALL `7x 3x x`
  [`x`@1, `x`@4, `x`@6].
Same for a complement operand (`/(?<h>\d)?x/ & ~/[0-4]x/`: domain {5..9} over the chain, all three modes = the plain spelling).
The sentence says "some match of the pattern, conditions excluded"; "conditions excluded" implies the `&` chain is in
view and the owner's words ("ultimately, thats what the intersection operation is") point the same way, but no
sentence says a pattern operand of the chain (or `~B`) narrows, and no printed line shows it. Fix shape: one clause
("the pattern: every pattern operand of the `&` chain, `~B` included; conditions excluded") + the printed pair above.
Effort: one sentence + two lines. Blast radius: every `?:` program with a second pattern operand (optional-edges'
joint/computed cases read the same domain). Minimum witness length 1 (`x`); pool alphabet `0-9xy`, length <= 3.

### EXAMPLES-2 — "conditions excluded" makes a `?:` condition narrowing and the same narrowing in the regex answer differently; no line says so
CONFIRMED as a consequence of the ruled text (severity doc; not an argument against the ruling). Piece
core/conditions/form/optional-entry, core.md:1767-1769 ("So a group narrowed by its context answers as its plain
spelling" is stated for the regex side only).
Repro (work/drill.py; absent test as in EXAMPLES-1; domain computed on the pattern WITHOUT the conditions):
- `/(?<h>\d)?x/ & (h ?: >4) & (h ?: <5)`: the pattern part `/(?<h>\d)?x/ & (h ?: >4)` accepts exactly `x`, `[5-9]x`
  (= `/(?<h>[5-9])?x/`); domain {0..9}: WHOLE `x` HOLDS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x` `x`@1 /
  FIND-ALL `7x 3x x` [`x`@1, `x`@4, `x`@6].
- `/(?<h>[5-9])?x/ & (h ?: <5)` (same language before the last entry): domain {5..9}: WHOLE `x` FAILS / SEARCHED `7x x`
  FAILS / FIND-ALL `7x 3x x` [], `pcrec.test.never`.
- With the plain condition, `/(?<h>\d)?x/ & (h: >4) & (h ?: <5)` vs `/(?<h>[5-9])x/ & (h ?: <5)` (both `[5-9]x`):
  ANSWERS equal (never holds, all three modes []/FAILS), but only the regex spelling draws `pcrec.test.never` by
  the domain rule; the condition spelling's `(h ?: <5)` meets <5 in {0..9} and is silent. No printed sentence claims
  otherwise (the warnings table, core.md:3593, is per test: that test can pass alone), so this is not a refutation.
This is the "Two entries" line (core.md:1791, each entry its own witness) seen from the other side: moving a
narrowing from a `?:` condition into the regex (or back) is NOT answer-preserving. A reader refactoring by the
sentence "narrowed by its context answers as its plain spelling" gets the opposite. Fix shape: one clause ("a
condition does not narrow the domain: the line ...") + the first pair above as printed lines. Effort small; blast
radius readers/refactorers of `?:` programs. Minimum witness length 1 (`x`).

### EXAMPLES-3 — lib/assert/each still offers `@each(…)` as an open spelling though `@` effects are gone (nit, pre-existing, piece touched by the fold)
CONFIRMED by reading. R/subject/library.md:837 and :841 ("its spelling is open (`@each(…)`, the lean `assert.each(…)`)");
parked_details.md:942 records "`@` effects gone, review r141 C22", and core.md:3277/3685 list effect calls with no `@`.
The fold edited this piece's `module:` line (fold.diff +156, `pcrec.assert`) without touching the candidate.
Not a printed program, so no answer; a candidate spelling that is no longer legal predicate language. Severity doc
(nit); effort one clause (drop the `@` candidate or mark it superseded); blast radius the one piece.

## PROBED-AND-HELD

Runs: libpcre2 through R/kit/probe.py (scripts in examples/work/: run1-4.py, drill.py, lib.py). CONTROL first:
`K.cond('(?<h>\d)?x', ['h'], lambda L: True)` reproduced the bare pattern (WHOLE x/3x/7x all True; SEARCHED `7x x`
(0,2); FIND-ALL 3 hits). Absent test implemented = core.md:1762 "(h ?: S) holds when h is in S, or when h is absent
and some value its group could match is in S (decided once at compile time)" with the domain of core.md:1767 (K.domain
on the pattern, conditions excluded); numbers = canonical numerals (core/values/number-domain, K.canon).
(1) RE-RUN, every value printed reproduced in WHOLE / SEARCHED / FIND-ALL (22 lines, 0 mismatches):
- optional-entry (12): "The entry `?:`", "The plain entry", "The default inside the set", "Under `!`", "A loop that can
  match empty" (both `?:` and `:` halves; needs a PER-PASS marker inside the loop: the kit's start-of-pattern marker
  gives `7x` FAILS, a per-pass marker gives the printed HOLDS), "No value of the group in the set", "Its not, the plain
  entry", "A group narrowed by its context" (domain {5..9}), "The same labels, spelled plainly" (domain {5..9}), "Two
  entries", "One entry"; also `(h ?: ~<5)` = "Its not, the plain entry" (the `!` qualification, domain {0..9}).
- optional-edges (9): "The joint", "The record of the same entries", "A joint left part against a bound", "A computed
  value", "His example, never holding" (domain {"",0..9}), "The absent label, against `< 8`" (absent witnesses 0,1,2),
  "Over an unbounded group" and "An unbounded group, no arithmetic" (domain over a finite pool: `\d+` alphabet 0129x
  length <= 4, 84 values; witnesses 0..2 resp. 0..7 canonical), "One label read twice" (a+a even, never), "Two digits"
  (domain 00..99, 100 values; the only absent witness `10`; `05` no number).
- core/conditions/defaults (1): `(h = "x": ~<5)` line reproduced; the `?:` = `(h = "0": <5)` identity reproduced (same
  answers as "The entry `?:`" in all three modes).
- The `!` qualifications on the NARROWED pattern (domain {5..9}): `!(h ?: <5)` (x HOLDS) differs from `(h: ~<5)` (x
  FAILS) exactly where the domain misses S, as core.md:1772 qualifies; `!(h: <5)` = `(h ?: ~<5)` held (all 3 subjects + FIND-ALL).
  Minimum witness lengths: 1 (`x`) to 3 (`10x`, `5,3`); domain pools reach length 3-4.
RECLASSIFICATION census (seven documents core, core_details, library, library_details, parked, parked_details,
building_blocks; lines containing the token): `math.` 67/8/8/2/3/2/3; `assert.` 2/0/6/7/1/1/0; `json.` 0/0/5/8/0/1/0;
`import(` 6/7/5/8/1/0/0. PRINTED answer lines: `math.` 30 (core 28, library 2: lib/math lines 90, 770), all bare
`math.` = legal under `{*} := pcrec` (core/modules/default-set: `math.add` under the line); `assert.`, `json.`,
`import(` in printed lines: 0. No fenced program in the seven documents. Every `import(` is of a user file
(`import("dates")`, `import("isodate"|"numbers")`, `import("a"|"b")`) or a quoted history/rejected line (core_details
685/4122/4123/4160/4188, library_details 1106/1109/1118: `assert := import("assert")` quoted as the owner's 2026-11-14
words or a superseded spelling). No line spells `import("math"|"assert"|"json")` or `X := import(...)` of them as
current. `module:` fields: pcrec.math (1), pcrec.assert (2), pcrec.json (1), all consistent with library.md:13-18 and
core.md:3427-3428. Prose `the math module` (core:401), `the assert module` (library:820/842), `the json module`
(library:1072) are member descriptions, consistent.
(2) DOMAIN DRILL (pool alphabet `0-9xy`, length <= 3; minimum witness length 1 (`x`), 2 (`7x`, `yx`)), program
`P & (h ?: <5)`, every answer in WHOLE (x, 3x, 7x, yx, 3yx) / SEARCHED (`7x x`, `3x x`) / FIND-ALL (`7x 3x x`):
- lookbehind `/(?:(?<h>\d)(?<=[5-9]))?x/` vs plain `/(?<h>[5-9])?x/`: domains {5..9} both; all modes identical (FAILS/[]).
- LOOKAHEAD `/(?:(?=[5-9])(?<h>\d))?x/`: domain {5..9}; identical to the plain spelling in all modes.
- dead branch `/(?<h>[0-4](?=y)|[5-9])?x/`: domain {5..9} (the dead branch contributes nothing); identical.
- label only in a dead branch `/(?:(?<h>\d)(?=y))?x/`: domain {} ("a label no match can set has none"): `x` FAILS in
  every mode, consistent with core.md:1112 (`pcrec.test.never`, `:` and `?:` alike).
- complement `/(?<h>\d)?x/ & ~/[0-4]x/`: domain over the chain {5..9}; identical to the plain spelling (EXAMPLES-1 on
  the sentence's silence).
- second `&` operand: EXAMPLES-1. Condition narrowing: EXAMPLES-2 ("conditions excluded" is what makes `& (h ?: >4)`
  differ from the regex narrowing, answers; and `& (h: >4)` differ only in the warning).
- `pcrec.test.never`: no printed sentence claims something the drill refutes (5 printed never-lines re-run, all hold;
  the "where h's domain meets S nowhere" rule is an if, not an iff).
Counts: 22 printed lines re-run (0 mismatches) + 4 `!`-qualification runs + 11 drill programs (6 regex-side narrowings
held as "answers as its plain spelling"); 3 findings (1 answer-bearing doc ambiguity, 1 doc, 1 nit).
CRITIC COMPLETE
