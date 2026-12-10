# Lane predfix115 — review r115's ruled dispositions applied; the review filed

Plan row [COND-FAMILY], DESIGN ONLY. Branch lane/predfix115, cut from lane/pred-rev28 at 7fd1c4f03. Sources: the
review draft and the manager's ruled dispositions (scratch crit-predfold1131, read only; now filed as
docs/dev/reviews/2026-11-28-r115-predfold1131.md and its directory), the record
docs/design/plan_row_bodies/COND-FAMILY.md, and the rulings file docs/dev/lanes/predfix115_rulings.md.

## STATE AT HANDOFF

OWED: none

- Rulings file: R-1, R-2 and R-3 arrived during the lane; all three are applied. The LAST ENTRY APPLIED is R-3
  (gate-beside-optional, "the sentence"). The manager's record-only commits were cherry-picked unchanged: f7f5a332d,
  64b6f17e2, d192a415d, 67c99d5f0 (here b7a9cf146, c7bc5809e, 94921e0e6, 99f837801). The file was re-read before
  each commit, before each run over two minutes, and before this report.
- Premise: at 7fd1c4f03 predfold1131's model re-ran in full to `predfold1131_model: 9 checks, 0 failed`.
- At the tip: `pred_doc_lint` failed 0; `make -s test-plan-lint` and `make -s test-doc-lint` are green; the model's
  verdict is in EVIDENCE AND COMMANDS.
- No STOP-RULE case: no disposition contradicts the owner's words.

## DISPOSITIONS APPLIED

Every item, with the commit, is in the review's closing section APPLIED. In short:
- EXAMPLES-1 (FIX-NOW): `hits.g` and `occurrences.n` are compile errors naming `hits.hit.g` / `occurrences.hit.n`.
  The legal spelling sits beside each, and both are RUN. library_details' two readings are marked REVISED by
  group-over-hole. `pair.x.d` is printed as the compile error (core/labels/paths/call-prefix), and its details
  reading is DECIDED and modelled.
- RULING-1..9, GRID-3, GRID-4, GRID-6, GENERAL-4, GENERAL-1's pointer, and FREEZE DRIFT (sent-over-body-label is now
  `reading 2026-11-28`, the derivation): all FIX-NOW as ruled. The `$a` symbol line is printed as the manager's
  reading ("legal, like `$` on any label"), RUN by hand translation. The chain's trigger quotes his words first, then
  the narrowed sentence as the manager's reading.
- DOC: GENERAL-5 (`(?<g>${X})` is `[g = X]`), and GENERAL-7 (a) (the array argument's trigger).
- The owner questions arrived as rulings, so each became a ruled piece and none is left undecided:
  - R-1 symbol-through-call: `S.a` and `W.l.h` are errors, sent or declined, naming the symbol sent.
  - R-2 two-caller-names: `x.h` and `A.h` are both legal; the manager's readings on `W(x=, [a = A])` are printed
    marked.
  - R-3 gate-beside-optional: the piece is now "A read never passes a gate". It prints the sequence, the
    alternation, the optional (an error naming `n.P.d`, with the labelled spelling and `n.P.d` beside it), the loop
    (the manager's reading) and `&` (legal, the direct `d`). The sentence is quoted in gates, and one-path's headline
    names the exception.
- Construct grep (EXAMPLES-1). Printed-use lines in all six documents, start -> tip:

  | construct | start | tip |
  |---|---|---|
  | (a) a group exactly around a hole, or a `hits(`/`occurrences(` call | 100 | 103 |
  | (b) a caller's label on a whole argument | 158 | 165 |
  | (c) a symbol `x=` | 72 | 97 |
  | (d) a reference argument | 42 | 50 |

  Every base program using one of them is judged: walker 81, the in-force engine's fallback 71, by hand 1, unjudged
  0 (CENSUS115). Each was re-derived from the ruled words. The further lines that had to move:
  - (a): the two library lines above. core_details group-node's reading (a) is marked REVISED IN PART.
  - (b): core_details call-prefix's r86 reading `identity.a.h` legal is marked REVISED by argument-level-names (now
    an error, RULE115).
  - (c): lib/json/members (`row` takes `_=`, RULING-1). parked_details' play-out reading is respelled `v=`; the widened
    SPELL115 found it.
  - (d): no line moves. The open cells are respelled and re-derived (RULING-6).

## ANSWERS CHANGED

Two printed lines moved from legal to a compile error, both in library.md, old text verbatim from 7fd1c4f03:
- library.md:446
  - old: "The argument's group, through the door: WHOLE `a1b3` HOLDS, `a3b1` HOLDS, `ab` FAILS / SEARCHED `x1 3`
    `x1 3`@0 / FIND-ALL `a3 b1 3` [`a3 b1 3`@0] (`occurrences(/(?<n>\d+)/) & (occurrences.n: "3")`): a reading (the
    door and one-path: `hit` and the list skipped, one `n` in view; the last hit's)"
  - new: "The argument's group, `hit` skipped: modes: a compile error (... `occurrences.n`: an `n` sits behind a
    gate ...: write `occurrences.hit.n`, the line "The argument's group, through the hit")"
- library.md:475
  - old: "Through the door, `hit` skipped: WHOLE `aax` HOLDS (hits [`a`, `ax`]), `axa` FAILS (...) / SEARCHED `axa`
    FAILS / FIND-ALL `aax axa` [] (`hits(/a(?<g>x)?/) & (hits.g: "x")`: a reading, the door and one-path: `hit` and
    the list skipped, one `g` in view; the hit list is the whole subject's)"
  - new: "Through the door, `hit` skipped: modes: a compile error (... `hits.g`: ... write `hits.hit.g`, the line
    above)"

No line moved from an error to legal. The undecided cells that the WIP commit 0ff7b2621 printed were replaced, after
R-1..R-3, by the ruled lines. None of them was in the documents at the start.

## WHAT MOVED

Lines added (each RUN; SWEEP115 lists 7 new three-mode keys, ERRSWEEP115 168 error lines):
- call-prefix: `pair.x.d` (error).
- reference: "Read with `$`".
- label-variables: "Read with `$` by its body" (manager's reading, hand-run).
- core/operators/bindings/symbol-through-call: 4 errors, each beside its legal spelling (ruled, R-1).
- core/operators/bindings/two-caller-names: 2 legal lines, plus 3 marked readings (ruled, R-2).
- core/labels/rule/gate-beside-optional: sequence, alternation, optional, labelled optional, `n.P.d`, loop and `&`
  (ruled, R-3).
- core/labels/paths/warning-count: one line, the answers of both readings; it stays open.

Text moved:
- Statements: one-path; label-kinds ("at its definition").
- Bullets: label-variables, label-omitted, gates (the second label; the sentence), group-node, the kinds row, the
  names table, caller-label, sent-over-body-label (status), reference-call (open cells).
- Parked text: label-parameter, and the chain and array triggers.
- Details: history lines in every touched entry, with the old texts verbatim.

## OWNER QUESTIONS LEFT

- warning-count: does the last-placement warning count placements in the caller's text or where the label is set?
  The open piece core/labels/paths/warning-count prints one line; the answers are the same under both readings.
- symbol-through-call, two-caller-names and gate-beside-optional are ruled (R-1..R-3). No other is left.

## PLAN ITEMS LEFT

- GENERAL-2: the warning's count, with its other open parts (above).
- GENERAL-3 + GRID-5: one defining sentence for "level" and its sides in core/labels/rule/gates, with pointers from
  the about nine copies. This is the next fold: a simplification unit, and its open cells are now ruled.
- GENERAL-6: "the last placement" stated once (core/labels/flow).
- GENERAL-7 (NOTED): (b) the path-implicit-name as a default-name row; (c) the call form of an omitted symbol.
- Unmodelled and stated:
  - `&` between patterns (HAND115).
  - `$` on a symbol (HAND115).
  - GRID-3's path and forwarded reference (refused by the front end; READINGS115 runs their readings).
  - The warning.
  - R-2's one-path count (no program reaches it).
  - The binding `Y := S(x=) SEQ "!"` that exports `Y.x` (the engine refuses a symbol call in a binding body; not
    printed).

## EVIDENCE AND COMMANDS

All runs are from the worktree, under `timeout`, with python3 `-I` and scratch under
/var/tmp/pcrec-pcrec/scratch/predfix115/.
- Model: `PREDFIX115_SUCCDIR=<empty dir> timeout 3000 python3 -I -B
  docs/dev/lanes/predfix115_evidence/predfix115_model.py` -> `predfix115_model: 10 checks, 0 failed` (committed
  output predfix115_model.out).
- Sabotage: `PREDFIX115_SABOTAGE=all PREDFIX115_LIGHT=1` (SUCCDIR the full run's) -> `PLANTS115: 16 plants, caught
  16`; predfix115_sabotage.out.
- In-force models: predfold1131 re-ran in full inside SUCCESSOR115, to `predfold1131_model: 9 checks, 3 failed
  (SWEEP1131, ERRSWEEP1131, SUCCESSOR1131)`. Each red is declared with its own FAIL-line key in
  predfix115_succ_decl.tsv (list literals sorted):
  - SWEEP1131 and ERRSWEEP1131: this lane's moves, which predfold1131 does not know.
  - SUCCESSOR1131: predfold1130's keys move with the same documents, plus a document quote QUOTES1130 cannot place.
- `python3 -I scripts/pred_doc_lint.py` -> `failed 0`; `make -s test-plan-lint`, `make -s test-doc-lint` green;
  `scripts/lanecheck` -> DONE rc=0.
- Pinned: START115 7fd1c4f03, REC115 99f837801. The model reads no branch by name. Its dumps go under scratch.
