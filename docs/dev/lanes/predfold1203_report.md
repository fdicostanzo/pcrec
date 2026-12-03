# predfold1203 — successor evidence model for the 2026-12-03 direct folds; the manager's readings tested

## STATE AT HANDOFF

STATE: done. Branch lane/predfold1203, cut f6015320e (lane/pred-rev28). Rulings file: empty at every checkpoint
(before each commit and before this report); no R-n applied.
Premise at the cut, verified: predfix151_model ended "predfix151_model: 20 checks, 4 failed (F1_151, PLACEMENT151,
HELD151, SPREAD151)"; pred_doc_lint ended "checks passed 13294, failed 0".
At the tip: predfold1203_model "predfold1203_model: 9 checks, 0 failed" (exit 0); 9 plants, each failing exactly its
own check, exit 1 (predfold1203_sabotage.out); pred_doc_lint "checks passed 13311, failed 0";
`make -s test-plan-lint` and `make -s test-doc-lint` green.
OWED: none.

## RULINGS FOLDED

The manager folded the four 2026-12-03 record entries directly (commits 457f901f3, a12b459f4, f6015320e). This
lane completed the citations and folded the readings:

- Citations. Each in-range entry is now cited at EVERY tag its `tags:` line names, his words verbatim. That is 12
  of 12 tags (CITES1203). The direct folds had cited only argument-default and lib/builtin/pattern. Added here:
  - default-set and the errors index: named-group-binding-name and one-label-rule;
  - core/principles/meaning-not-spelling: the DISCUSSION and one-label-rule;
  - core/holes/pattern and core/holes/value: bare-name-in-hole.
  - Slugs: named-group-binding-name and one-label-rule at argument-default; bare-name-in-hole at lib/builtin/pattern.
- bare-name-in-hole in the base files:
  - a bullet in core/holes/pattern;
  - a clause in core/holes/value;
  - two printed lines in lib/builtin/pattern, "A bare label in a hole" and "Its text in a hole".
- one-label-rule applied where the documents still assumed the old rule: the clash bullet in lib/builtin/pattern,
  the `pcrec.label.hidden` sentence in core/operators/statements, and the warnings row (WHAT MOVED).

## MANAGER READINGS TESTED

one-label-rule (record "2026-12-03 OWNER RULING — one-label-rule: yes (a label may not share a binding's name in
scope, however it is set; named-group-binding-name reversed)"):
- (1) The error names the binding and offers a rename or naming the imports: UNTESTABLE. There is no build, and no
  sentence or ruling gives the message for a named group or a spread name. The only message stated is
  label-rhs-binding's "write B(A): the placed binding is read as A" (core/diagnostics/errors). Kept as a reading.
- (2) bare-label-clash keeps a case only where the label is not set in the binding's scope: SUPPORTED, and a case
  REMAINS (constructible, not printed). It is a hole's own binding, whose scope is the hole:
  - core/operators/statements prints `${ d := /\d/ ; d .. "-" .. d }`;
  - core/operators/bindings says "an inner binding or parameter of any name, a provided one included, hides the
    outer one inside its scope".
  - Example: `[x = /\d+/] .. "," .. /${ x := /\w/ ; x }/` is the clash compile error.
  - The other candidates leave no case:
    - a later top-level binding: a program's bindings are its namespace, in scope throughout;
    - a library binding's labels: written in the library's definition, not the program's;
    - a body's parameter: in scope over the whole body.
  - So the rule is NOT idle. My recommendation: no retirement question for the owner.
- (3) The label-only group `(?<:x>…)` is covered alike: SUPPORTED by the documents' words, no run (it is a compile
  error). core/labels/label-only-group says "It is to rx text what `[x = A]` is to the expression level: a label,
  no capture" and "it is a label under every label rule"; the question as asked said "however the label is set".
- (4) A name a later release adds can break a `{*}` program through a named group too: SUPPORTED by the record.
  clash-spread-names ("a name a later release adds can so break a `{*}` program") plus one-label-rule covers it.
  Hand-worked example: `/(?<items>\d+)/ & (items: <5)`.
- Sweep (SWEEP1203). I scanned 1,513 label settings in the base files with this regex:
  `\[\s*(\w+)\s*=(?!=)|\(\?<:?(\w+)>|\(\?P<(\w+)>|\(\?'(\w+)'|(?<![\w(])->(\w+)`.
  The first-level names (49) were read from default-set's own text. 9 settings are named like a first-level name or
  like a binding on the same line:
  - 2 printed lines that ARE the compile error: call-prefix's `[hits = …]` line and argument-default's "Written out"
    line;
  - 6 prose sentences about the error;
  - his quoted `[ hits = occurences(...) ]`.
  No printed program with answers sets such a label, so the count of moved answers from the sweep is 0 and no line
  was respelled.

bare-name-in-hole (record "2026-12-03 OWNER RULING — bare-name-in-hole: agree (a bare label in a pattern-position
hole is its pattern)"):
- The run told with the question: SUPPORTED. The two printed lines re-run from their program text (python3 -I re)
  and from their PCRE spelling (libpcre2 10.46, both option sets). Both are equal to the record's run (HOLE1203).
- The other hole positions (a count `{${x}}`, a class member, an option `(?${x})`) are a compile error naming `$x`:
  NOT SUPPORTED as worded, and restated in the base bullet and the details entry.
  - The compile error stands for a count: "A member that is not a count (text, a negative number) is a compile
    error".
  - It stands for an option: "several values, no value, or a value outside the set are compile errors".
  - For a class member it is a reading ("hole values are text").
  - But the message cannot offer `$x`: core/holes/value/other-positions says "A read `$y` in a count position is
    under construction; in a class member or a range end its meaning is not stated; in an option position it is the
    option hole's compile error".

Also tested here:
- The clash bullet's earlier reading "the clash keeps only names entering scope from outside the definition"
  (predfix151 R-4, reading (3), STATED): NOT SUPPORTED after one-label-rule, restated. A `{*}` name is in scope
  where the label is set, so the setting is the error first.
- named-group-binding-name's three readings: WITHDRAWN as moot (the ruling was reversed), never tested.

## ANSWERS CHANGED

- No printed line's answers moved. The two new hole lines are new.
- One grid answer moved: a named group with a binding of its name in scope, read left of `:`. The program is
  `/(?<h>\d)x/ & (h: <5)` with h := `/z/` in scope. At predfix151 (NAMEGRID151) it was the placement: WHOLE `3x`
  HOLDS / SEARCHED `a7x 3x` `3x`@4 / FIND-ALL `3x 7x 4x` [`3x`@0, `4x`@6]. Now it is the one-label-rule compile error
  at the setting. No document line printed it.
- Two grid cells keep their outcome, a compile error, under a different rule. Pattern position with a part label and
  the value side with a named group are now decided by one-label-rule at the setting, no longer by the clash.

## WHAT MOVED

- lib/builtin/pattern:
  - The clash bullet now says "however set (`[A = A]`, `(?<A>…)`, `(?<:A>…)`)". It cites one-label-rule. The clash
    keeps a hole's own binding as its one case today, with the example.
  - The hole bullet's other positions are restated (MANAGER READINGS TESTED).
  - Two new lines: "A bare label in a hole" and "Its text in a hole".
- core/holes/pattern and core/holes/value: the bare-label sentence.
- core/operators/statements and the warnings row `pcrec.label.hidden`: the warning fires only where the binding's
  scope does not reach the label's setting, a hole's own binding. A `{*} := sys.import(…)` name is in scope at the
  setting, so it is the compile error instead. Both pieces keep their old text in history.
- Details: the readings items the direct folds had written after `evidence:` moved into `readings:` (argument-default
  and lib/builtin/pattern), with their verdicts. The F11 PLAN's hole cell is marked RULED. Readings were added at
  statements, warnings, core/holes/value and core/conditions/form. Every touched entry gained a history item.

## DRAFT READINGS ADDED

- core/conditions/form: after one-label-rule, the table's "both" rows reach only a hole's own binding. Those rows
  are "left of `:` the placement" and "on the value side the clash".
- The hole-own-binding case (reading (2) above) and its `pcrec.label.hidden` consequence. It rests on "ordinary
  scoping" for a hole's bindings, which no piece states for holes in so many words.
- In the grid, with a hole's own binding, left of `:` is the placement by the "both" row. It was not run.
- The grid treats the label-only group as "a named group" in the bare-label-pattern sentence's sense (a reading,
  core/labels/label-only-group).
- An own name read in a hole, `[x = "a" .. /${x}/? .. "b"]`, is UNDECIDED. The model prints the cell instead of
  deciding it. By the letter of bare-name-in-hole and own-name recursion it is recursion.

## OWNER QUESTIONS LEFT

- No retirement question for bare-label-clash: a case remains (a hole's own binding).
- Still NOT RULED, and kept as such (HELD1203): a warning on a group named like a binding; the other hole positions'
  verdict (the manager's reading, now restated); the message text of the one-label-rule error (reading (1)).
- Others: binding-own-name stays "to ask when recursion's meaning is built". tuple-parts, zero-bound-alone,
  restriction-limit-spelling and the explicit-default spelling are unchanged.
- An own name in a hole is UNDECIDED (printed in the grid). It only needs asking once recursion is built.

## EVIDENCE AND COMMANDS

- Model: `timeout 900 python3 -I -B docs/dev/lanes/predfold1203_evidence/predfold1203_model.py`. Last line
  "predfold1203_model: 9 checks, 0 failed"; output in predfold1203_model.out.
- Checks: SUCC1203, CITES1203, READINGS1203, NAMEGRID1203 (44 cells), HOLE1203, SWEEP1203, HELD1203, PLACEMENT1203
  and LINT1203.
- Plants: `PREDFOLD1203_SABOTAGE=sN`, s1..s9. Each fails exactly its own check with exit 1
  (predfold1203_sabotage.out).
- Successor chain: SUCC1203 re-runs predfix151_model, which re-runs each predecessor in the chain in turn. Its 4
  reds (F1_151, PLACEMENT151, HELD151, SPREAD151) are each declared by their own text, with reasons, in
  predfold1203_succ_decl.tsv. Each is a text move of the 2026-12-03 folds, and its substance is re-checked here.
- Lints: `python3 -I scripts/pred_doc_lint.py` ("checks passed 13311, failed 0"), `make -s test-plan-lint` and
  `make -s test-doc-lint`.
- Edits: predfold1203_evidence/fold.py then fold2.py, each run once (the evidence directory's CLAUDE.md).
