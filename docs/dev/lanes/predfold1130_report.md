# Lane predfold1130 — six owner rulings of 2026-11-28 folded into the predicate documents

Plan row [COND-FAMILY], DESIGN ONLY. Branch lane/predfold1130, cut at 8354e1746 (the record's last entry applied).
The only source of rulings is docs/design/plan_row_bodies/COND-FAMILY.md, from "2026-11-28 OWNER RULING —
group-over-hole" to the end (seven entries: four rulings, two leans, one discussion), plus the rulings file's R-1:
the fifth ruling caller-reads-placed-part (two more entries, taken by cherry-pick of the manager's record commits
8370ced57 and 681d1475b, unchanged, as 551126286 and 75dcb352b), and R-2: the sixth, last-placement-warning (one
entry, 788ac876a taken as d95e8dc83). The record is not edited by the lane.

## STATE AT HANDOFF

OWED: none

- Rulings file: two entries, R-1 (caller-reads-placed-part) and R-2 (last-placement-warning), applied; the last
  entry applied is R-2.
- Done in order: premise test, census (committed b4c52b20e before any document edit), fold, report.
- Premise: predfix114 green but for one red, SUCCESSOR114 `('predfix113', 'SPECLINES113', 'KEY CHANGED')`. Its key
  differs from the declared one only in the order of three items of a list built from a set (`python3 -I` ignores
  PYTHONHASHSEED). Not a document fact (accepted by the manager): SUCCESSOR1130 compares every red key with its
  python list literals read as sets, items sorted (CANON1130). Two controls: on each fresh key with a list, the key
  with its first list reversed must canonicalise to the same text (order-blind), and plant s15 changes one character
  INSIDE a list item of predfix113's SPECLINES113 key, which SUCCESSOR1130 must catch (a real change still red).
  Fresh full runs matched the declarations at two tips (before R-1, and the delivered tip), with no reorder red.
- `pred_doc_lint` failed 0 (10911 checks); `make -s test-plan-lint` and `make -s test-doc-lint` green; the model's
  verdict is in EVIDENCE AND COMMANDS.

## RULINGS FOLDED

- group-over-hole ("agree with lean"). core/labels/rule/group-node: statement ("one exactly around a hole labels that
  use"), a His-words bullet with the asked statement and the lean, the lines "A group around a hole, the label on the
  use" (`g.h` legal), "... A named under it" and "... A's own name" (compile errors, "write `g.h`"), "More than the
  hole" (a reading, below). kinds: a row for a group exactly around a hole. Details: the printed reading REJECTED;
  group-node reading (c) and alone-as-middle reading (2) WITHDRAWN; the open question item marked RULED.
- gate-beside-direct-branch ("error"). core/labels/rule/one-path: the bullet quotes the ruling; "A gate beside a
  direct target, across `|`" is a compile error naming `n.P.d`; "Both branches under one name" prints and RUNS the
  writer's spelling `[n = ([(=) = P] | /a(?<d>\d)/)] & (n.d: < 5)` (old answers). Details: the printed reading REJECTED.
- reference-placed-twice ("last placement"). core/operators/bindings/reference-call: a bullet that line 3 is AMENDED
  2026-11-28 in its one clause "a name used twice", with his principle verbatim; the ruled line 3 text is unaltered;
  "A name used twice" is now a legal three-mode line (the record's run: WHOLE `2200-01-01 1999-01-01` HOLDS).
  one-use-read: a bullet that a reference argument reads the same way. reference: a details rulings item (its base
  does not repeat the clause). Details: the 2026-11-27 item marked AMENDED; the old clause REJECTED.
- argument-level-names ("yes to the table"). core/labels/rule/gates: the rule sentence and the four rows as RUN lines
  (`[a = A]` `a.h`; `B(A)` `B.p.h`; `B([a = A])` `B.p.h` and `a.h`; `[p = X]` `p.a.h`). Flipped: argument-place
  (`B.p.h` legal; `B.p.a.h`, `B.a.h` errors), caller-label (`Y.c.p.h`, `c.p.h` legal; `Y.c.p.a.h`, `c.p.a.h`,
  `Y.c.a.h`, `c.a.h` errors), stacked-chain (`X.y.c.p.h`), export/arguments (`identity.h` legal, `identity.a.h` an
  error), argument-default and shorthand-outside (`pub.p.h` legal, `pub.p.A.h` an error), ownership's message, kinds'
  caller row, library argument-labels. The body's `rx.g` under `B([a = A])` is legal (r114 F14, RULE1130). Details:
  caller-label-export (2026-11-27) and the stacked-labels correction marked REVISED 2026-11-28 where they printed the
  caller's label as a step; his words quoted. The two leans and the discussion entry have `(class: LEAN)` /
  `(class: DISCUSSION)` items in every piece they tag (TAGS1130 over all nine entries with R-1: 34 tagged pieces).

- caller-reads-placed-part ("agree with lean and three statements", rulings R-1). core/labels/paths/placed-part: a
  His-words bullet with the three statements and his principles quoted ("a placement isn't a label"; "Labels are to
  placements"); two lines: "The caller's read, the part placed" (`Y(isodate) & (isodate.year: < 2100)` over
  `Y(date) := date.year SEQ "!"`, a compile error naming `[y = date.year]` read as `Y.y`, for now) and "The caller's
  read, never placed" (over `Y(date) := /x/`, a compile error). Statement 1 had no printed line for a CALLER's read
  (the line "Read and never placed, undeclared" in reference-call is a body's read, a different case), so a line was
  added. Statement 3: a new parked piece parked/ideas/placed-path-name ("a placed path's implicit name is the path,
  inside the body and for the caller alike"), one idea with part-of-argument line 5, with its trigger. Details:
  DISCUSSION and RULING items in every piece the two entries tag (placed-part, gates, argument-place,
  binding-prefix); the caller's path matched into the body REJECTED for now; review r114 F10 settled. No printed
  program at the start commit moves under it (CENSUS1130's declared moves unchanged); RULE1130 runs six programs.
  "NOT RULED": no committed document listed caller-reads-placed-part as not ruled (grep); it is not in this
  report's OWNER QUESTIONS LEFT.
- last-placement-warning ("warning off by default but available to turn on.", rulings R-2). core/labels/paths/
  binding-prefix: one bullet quoting his words: a plain read after two or more placements of one name, reaching
  only the last, can raise a warning, OFF by default, can be turned on; no answer changes (no run line moves;
  RULE1130 runs the asked example, `A SEQ "-" SEQ A & (A.h: < 5)`: WHOLE `7-3` HOLDS, `3-7` FAILS, the record's
  told run). Marked NOT ruled in the piece: how it is turned on (a spelling, under construction); that it covers an
  explicit label mentioned twice; that its message names the array form `all(@A.h, <5)` (both the manager's
  readings). Details: the ruling item (binding-prefix, flow), "no warning" REJECTED, the three readings, history.
  "NOT RULED": no committed document listed the warning as not ruled (grep); not in OWNER QUESTIONS LEFT.

## MANAGER READINGS TESTED

All RUN (READINGS1130, RULE1130):
- (a) `/(?<g>a${A})x/`: a label over text, `g.A.h` legal (WHOLE `a3x` HOLDS, `a7x` FAILS), `g.h` an error. Printed
  as a marked reading in group-node.
- (a) hits' `(?<:hit>${[(=) = r]})` does not move: the walker judges `H.hit.g` legal; MECH129 cannot build `(?>`, so
  the answers are the library engine's (unchanged, CENSUS1130).
- (b) `Y.a.h` stays legal (WHOLE `3xx!` HOLDS).
- (b) `B([a = A] SEQ "x")`: the label is structure; the body's `rx.a.g` legal (WHOLE `3x` HOLDS), `rx.g` an error.
- (b) `M([x = [date = isodate]])` and `M(D)`, D := `[date = isodate]`: the body's `rx.date.year` legal (WHOLE
  `1999-01-01` HOLDS, `2200-01-01` FAILS); `rx.x.date.year` an error.
- (b) sent-over-body-label re-derived: the ruled words name a label written directly on a use; `l` sits over the
  body's `p`, so `x.p.h` legal and `x.h` an error stand. The other reading (the sent label the caller's name, `x.h`
  legal) RUN as `B([x = A]) & (x.h: <5)` (WHOLE `3xx` HOLDS). Left open (below).
- (b) `identity([a = A])`: `identity.h` legal (WHOLE `3` HOLDS), `identity.a.h` an error; `pair([x = A])`: the
  caller's `x.d` stands (WHOLE `7,3` HOLDS).

## ANSWERS CHANGED

No three-mode answer of a program that stays legal moved (SWEEP1130: moved 0). The answers that changed are
legality moves (WHAT MOVED). New three-mode lines (13, SWEEP1130 ADDED) carry the answers RUN this lane:
`g.h` (`3x` HOLDS), `g.A.h` over `a${A}` (`a3x` HOLDS), the writer's spelling (`3`, `a3` HOLD), `X.y.c.p.h`
(`3xx!;` HOLDS), `B.p.h`, `a.h`, `c.p.h`, `pub.p.h` (`3xx` HOLDS), `Y.c.p.h` (`3xx!` HOLDS), `identity.h`, `[a = A]`
`a.h`, `p.a.h` (`3` HOLDS), the reference line (`2200-01-01 1999-01-01` HOLDS).

## WHAT MOVED

Census at 8354e1746 (predfold1130_census.out): 547 printed programs (469 in base files); 159 the evidence reader
cannot parse (135 in base files); 260 three-mode or compile-error lines with no program read (2 carry a path read,
neither touched by these rulings). Legality moves, each declared (CENSUS1130):
- base, error to legal (4): core.md `g.h`, `B([a = A]) & (B.p.h)`, `Y.c.p.h`, the reference line.
- base, legal to error (10): `n.d` across `|`, `X.y.c.p.a.h`, `g.A.h`, `A.h`, `B.p.a.h`, `Y.c.p.a.h`, `c.p.a.h`,
  `identity.a.h`, `pub.p.A.h` (twice).
- details, 2 (history fields, not edited): `Y.c.p.h` error to legal, `B.p.a.h` legal to error.
- three-mode lines whose run answers move: 10 (the lines above that were three-mode lines).
SWEEP1130 at the tip: 9 programs' three-mode lines gone, each declared (GONE1130); ERRSWEEP1130: 149 compile-error
lines refused (151 at the tip), the new ones carrying the ruled phrase (MSG1130).

## DRAFT READINGS ADDED

- A label over a literal written as the whole argument (`B([f = /(?<d>\d)/])`) is the caller's name of the level
  too: `B.p.d` legal, `B.p.f.d` an error (gates details; no printed line reads through one).
- "Parentheses aside" read as any number of `(` or `(?:` pairs around the hole alone (group-node details).
- `pair.d` would read the last placement and `pair.x.d` be an error (export/arguments details; UNTESTED, the walker
  cannot read `pair`).

## OWNER QUESTIONS LEFT

- sent-over-body-label (still open): under argument-level-names, is the label a caller sends into a body's slot
  (`Rs(x:, A)` over `[l = [p = v]]`) the caller's name of the place's one level (`x.h` legal) or still an upper label
  over the body's `p` (`x.p.h` legal, `x.h` an error, printed)? Both RUN (READINGS1130).
- (from the lean "labels set on bindings") the rule sentence names bindings, calls and parameters; whether it reaches
  a label on a literal written as a whole argument is the draft reading above.

## EVIDENCE AND COMMANDS

- Model: docs/dev/lanes/predfold1130_evidence/predfold1130_model.py (CLAUDE.md beside it); outputs
  predfold1130_model.out, predfold1130_sabotage.out, predfold1130_census.out, predfold1130_succ_decl.tsv.
- `timeout 14000 env PREDFOLD1130_SUCCDIR=DIR python3 -I -B docs/dev/lanes/predfold1130_evidence/predfold1130_model.py`
  (run at the delivered tip, a fresh empty DIR): `predfold1130_model: 9 checks, 0 failed`; SUCCESSOR1130: 25
  models read, 113 reds, each as declared (113), CANON1130 order-blind on 41 keys with a list.
- `PREDFOLD1130_SABOTAGE=all PREDFOLD1130_SUCCDIR=DIR PREDFOLD1130_LIGHT=1 python3 -I -B ...`: `PLANTS1130: 15 plants, caught 15`; `predfold1130_model: 9 checks, 0 failed`.
- `python3 -I scripts/pred_doc_lint.py`: checks passed 10962, failed 0.
- `make -s test-plan-lint`: 2 passed, 0 failed; `make -s test-doc-lint`: 18 passed, 0 failed.
