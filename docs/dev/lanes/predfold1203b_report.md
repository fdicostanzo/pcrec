# predfold1203b — the owner's ruling no-shadowing folded (design only)

Lane predfold1203b (opus), branch lane/predfold1203b cut from lane/pred-rev28 at 9d1d5d06c. Source: the record
(COND-FAMILY.md) entries "2026-12-03 OWNER DISCUSSION — no-shadowing: scope of the ban (imported functions' argument
names out; label symbols in)" and "2026-12-03 OWNER RULING — no-shadowing: yes (no name in scope is reused;
naming-pass (5) reversed; relaxable)", plus "2026-12-01 OWNER RULING — naming-pass: adopt the set" item (5), which the
ruling reverses. Design documents only: nothing under src/ cli/ lib/ memfn/ tests/ scripts/.

## STATE AT HANDOFF

STATE: delivered.
OWED: none
Last commit on lane/predfold1203b is this report's commit (WIP commits daaee05b3, f60f589e0, 77a2fbb56, 6c145346b,
the merge of lane/pred-rev28 at 5e6791d8d, 23b76a600 before it). Rulings file docs/dev/lanes/predfold1203b_rulings.md:
empty until the first report draft. At the check before the final lints it held R-1 (fold binding-names-own-group;
merge lane/pred-rev28 for its record entry). R-1 is applied: the merge, fold3.py, and the model's range extended to it.
Re-read before this report's commit: R-1 is the last entry. Last R-n applied: R-1. No box jobs, no suites.

Premise test at the cut (passed): predfix152_model last line "predfix152_model: 9 checks, 0 failed"; pred_doc_lint
"checks passed 13334, failed 0". The record ends at the no-shadowing RULING entry and agrees with the brief: no stop.

## RULINGS FOLDED

- no-shadowing (2026-12-03), his words verbatim: "no-shadowing: yes. It's a ruling that can be relaxed." Cited in
  `rulings:` at all four tags of the entry (core/operators/bindings, core/operators/bindings/label-variables,
  core/modules/default-set, core/diagnostics/errors). Slug no-shadowing placed at core/operators/bindings.
- The DISCUSSION the same day, his words verbatim: "no-shadowing: this does not include argument names provided by
  imported functions correct? It would include label symbols". Cited `(class: DISCUSSION)` at its three tags.
- naming-pass item (5), "users may shadow any name, the inner one winning (ordinary scoping)": cited at
  core/operators/bindings (it had no item there) and marked REVERSED 2026-12-03 by no-shadowing, not deleted; its last
  clause (the examples name a pattern parameter `x`) stands.
- Base restatements:
  - core/operators/bindings: "A name may be shadowed: … hides the outer one inside its scope (ordinary scoping; …)"
    is now the no-shadowing bullet: in any scope a binding, a parameter (`->a`, `<-r` too) or a label may not reuse
    a name in scope where it is written (a program binding, a macro's name, a `{*}` name, an enclosing parameter); a
    callee's parameters and a named argument's name are out of the caller's scope; one label set twice, and a
    recursive macro's own name in its body, are no reuse. Two printed lines added: his example as the compile
    error, and the parameter renamed `p` (run). Status date 2026-12-03.
  - core/modules/default-set: the clash-spread-names line "… hides it, by the shadow rule (the inner name wins, …):
    legal, and not the two-spreads error" is now the compile error, not the two-spreads error. `pcrec` alike is
    marked a reading. Status date 2026-12-03.
  - core/diagnostics/errors: the one-kind row gains the no-shadowing case and its two pieces. It is appended to that
    row rather than added as a new row, because the piece is at the 40-line cap.
  - core/operators/bindings/label-variables: a bullet: a symbol is a parameter, so `->a` may not reuse a name in
    scope; the caller's `->x` stays under one-label-rule and one-kind-per-name; two symbols sent one name set one
    label twice, which is not shadowing. Status date 2026-12-03.
  - parked/ideas/namespace-node: "a library `rx` hiding pcrec's" is restated (no hiding is left: an error in a file
    that spreads pcrec, or two spreads in a program that spreads both; the manager's reading).
- R-1: binding-names-own-group (2026-12-03), his words verbatim: "binding-names-own-group: error" (record
  "2026-12-03 OWNER RULING — binding-names-own-group: error (a binding's own name is in scope in its body for name
  clashes)"). It is cited at its four tags (core/operators/bindings, lib/builtin/pattern,
  core/labels/paths/argument-default, core/diagnostics/errors), and the slug is placed at lib/builtin/pattern.
  - lib/builtin/pattern: the UNDECIDED sentence "… and a binding naming its own group (`year := /(?<year>\d{4})/`,
    binding-names-own-group, a question for the owner)" is now the ruled error, with the manager's three readings.
    Status date 2026-12-03.
  - The no-shadowing bullet's last line and the errors table's one-kind row gain the case.
  - argument-default's r152 A6 UNDECIDED readings item is marked RULED.
- Earlier rulings in force, unchanged: one-label-rule, one-kind-per-name, bare-name-in-hole, clash-spread-names.
- Still not ruled: own-name recursion stays UNDER CONSTRUCTION. binding-own-name (what a binding's self-reference
  MEANS) stays as it was. binding-names-own-group was UNDECIDED at launch and is ruled by R-1.

## MANAGER READINGS TESTED

Each is checked by docs/dev/lanes/predfold1203b_evidence/predfold1203b_model.py (last line "predfold1203b_model: 9 checks,
0 failed"). The verdicts are in core_details (core/operators/bindings, label-variables).

1. The message names the outer name and asks for a rename: UNTESTABLE. There is no build, and a diagnostic's wording
   is the D26 tier. It is stated as the manager's reading at bindings, default-set and the errors row.
2. A recursive macro's own name in its body is not shadowing: SUPPORTED by the documents. The rule is about a name
   that is WRITTEN in a scope (a binding, a parameter, a label); a use in a body writes none of these. The errors
   table already reads a parameterised recursion as legal. lib/builtin/pattern's own-name sentence (under
   construction) is unchanged. NAMEGRID1203B's own-name row prints UNDECIDED for a pattern binding naming itself
   (binding-names-own-group) and "a use" for a macro.
3. Printed programs that shadow are renamed and no answer moves: SUPPORTED. RENAME1203B checks 47 lines: each is the
   cut's line with `ymd` for `date` and nothing else, and `ymd` was free at the cut. The 11 renamed lines with answers
   are re-run from their program text by the interpreter in BOTH spellings (22 runs), and each run equals the printed
   answers. SWEEP1203B finds no printed program left that reuses a name in scope.
4. A macro defined in another file is checked against that file's names only: SUPPORTED by the documents. The ruling
   puts names inside another definition out of the caller's scope, and a library keeps its own options. The provided
   bodies printed in library.md (`some(@d, S) := at_least(@d, S, 1)`, `atomic(X) := …`) define pcrec's own names in
   pcrec's file; under the caller's `{*}` they would all be errors otherwise. The sweep allows exactly these 10
   definitions. The open edge (a library sees pcrec's names bare only by its own `{*}` line) is printed as the
   manager's reading in parked/ideas/namespace-node.
5. A symbol `->l` named like a binding or label in scope at its definition is the error, and the caller's `->x`
   stays under one-label-rule and one-kind-per-name: SUPPORTED for a binding and a `{*}` name. The evidence is his
   "It would include label symbols", the RULING's "(symbols included)" and the grid's symbol rows. The LABEL half is
   UNTESTED: no printed program writes a head where a label is in scope, because at program level labels are set
   inside definitions. The grid prints that cell as NO PRINTED CASE.

Readings of R-1 (binding-names-own-group; verdicts in library_details lib/builtin/pattern):
6. The binding's own name is in scope in its body for name clashes only; what a self-reference MEANS stays
   binding-own-name (under construction): SUPPORTED by the record (the RULING's class line) and by the grid's A2
   block (the binding being defined, 5 spellings x 5 read kinds, each the error). The own-name use row stays UNDER
   CONSTRUCTION.
7. A part label `[year = …]` in the body and a symbol or label-only group `(?<:year>…)` are the same error:
   SUPPORTED. one-label-rule covers every label spelling, and the grid has all five spellings.
8. The message names the binding and asks to rename the group or the binding: UNTESTED (no build; the D26 tier).

## ANSWERS CHANGED

1. His example in the record, `n := /\d+/`, `pair(n) := /${n}-${n}/`, `pair(/[a-z]/) .. ":" .. n`, was legal
   (WHOLE `a-b:12` HOLDS / SEARCHED `x-1:2 a-b:34` `a-b:34`@6 / FIND-ALL `a-b:1 c-d:x e-f:22` [`a-b:1`@0,
   `e-f:22`@12]). It is now a compile error at `pair(n)`, printed as the line "A parameter reusing a binding" at
   core/operators/bindings. The renamed form `pair(p)` keeps those answers, run in python3 -I re:
   `(?:[a-z])-(?:[a-z]):(?:\d+)` WHOLE `a-b:12` HOLDS, `a-b:x` FAILS, `1-2:12` FAILS / SEARCHED `a-b:34`@6 /
   FIND-ALL [`a-b:1`@0, `e-f:22`@12]. It is printed as the line "The parameter renamed".
2. `count := /\d+/` under `{*} := pcrec` was legal (the shadow rule) and is now the compile error (default-set). No
   printed line carried it.
3. The census of printed programs that shadow (`{*} := pcrec` assumed, as every printed program states): 47 lines
   were renamed `date` → `ymd`: the program bindings `date := …` and their paths, the parameter `Y(date)`, and the
   reference parameter `<-date` wherever it is printed. The 16 pieces touched are core/patterns/sequence,
   core/labels/rule/one-path, core/labels/rule/kinds, core/labels/export/flat-read-outside,
   core/labels/export/export-list, core/labels/paths/placed-part, core/holes/bare-condition/bound-condition,
   core/operators/bindings, core/operators/bindings/label-kinds, core/operators/bindings/reference,
   core/operators/bindings/reference-call, core/operators/bindings/macro-types, core/modules/names,
   core/spellings/placeholders, parked/ideas/reference-kind and parked/ideas/placed-path-name. A history item is on
   each of their entries. Every renamed line with answers gives the same answers in both spellings; no
   WHOLE/SEARCHED/FIND-ALL value moved.
4. R-1: `year := /(?<year>\d{4})/` was legal (the record's run: `year & (year.year: < 2000)` WHOLE `1999` HOLDS,
   `2025` FAILS / SEARCHED `1999`@5 / FIND-ALL [`1999`@0, `1850`@10]) and is now a compile error. The census
   (SWEEP1203B's own-group arm over the base files) finds no printed program with answers that has a binding setting
   a label of its own name. Its 3 hits are the sentences stating the error. No printed answer moved.
5. Kept verbatim and NOT renamed, because they are his words: `date := isodate & (year: < 2100)` (part-of-argument
   line 3), `=date` (argument-kinds line 5), `Y(date)` in his questions in the details, `A(l:,A)` (label-doors; already
   printed as `P`), and `any_case(rx)`, `padded(rx)`, `startsWith(rx)` (his sketches). Under the ruling, each of
   these reuses a name in scope. The placed-part bullet says his `date` is printed `ymd`.

## WHAT MOVED

- docs/design/predicates/core.md: core/operators/bindings (the bullet, two printed lines, the date);
  core/modules/default-set (the bullet, the date); core/diagnostics/errors (the one-kind row);
  core/operators/bindings/label-variables (a bullet, the date); core/labels/paths/placed-part (a sentence); 44 lines
  renamed across 14 pieces (rename.py).
- docs/design/predicates/library.md, library_details.md (R-1): lib/builtin/pattern (the own-group sentence, the date;
  rulings, slug, readings 6-8, history).
- docs/design/predicates/parked.md: parked/ideas/namespace-node (the statement and a bullet); 3 lines renamed
  (reference-kind, placed-path-name).
- docs/design/predicates/core_details.md: bindings (slug, the RULING, the DISCUSSION, the naming-pass item marked
  REVERSED, readings 1-5, the predecessor's NOT APPLIED item marked SUPERSEDED, history with the replaced text
  verbatim); label-variables, default-set, errors (rulings, readings, history; default-set's shadow item and its R2
  "hide a family" sentence marked REVERSED); placed-part; one history item on each renamed piece.
- docs/design/predicates/parked_details.md: namespace-node (history with the replaced texts verbatim; its GENFORM
  readings item marked); history items on the two renamed parked pieces.
- library.md and library_details.md: no renames. Their sweep hits are provided names' own definitions or his words.
- Evidence: docs/dev/lanes/predfold1203b_evidence/ (rename.py, fold.py, fold2.py and their .out files, the model, the
  succession table, the model and sabotage .out files, CLAUDE.md); the lanes history index line
  (docs/dev/history/claude_md/docs__dev__lanes.md).

## DRAFT READINGS ADDED

All are marked "the manager's reading" in the documents:
- The no-shadowing error names the outer name and asks for a rename. Under `{*}` it suggests a rename or a named
  import list.
- `pcrec` itself is covered: a binding `pcrec := …` is the error (default-set).
- A recursive macro's own name in its body is a use, not a reuse. One label set twice is not shadowing, and neither
  is a call that sends two symbols one name.
- A library binding `rx` is an error in a library file that spreads pcrec. In a program that spreads both files it
  is the two-spreads error, because each file is checked against its own names (parked/ideas/namespace-node).
- Grid readings (printed in the model output, not in the base): one name bound twice in one scope is no-shadowing's
  reuse; a parameter of a nested definition over its enclosing parameter is the error; a hole's own binding over a
  program binding or an enclosing parameter is the error.

## OWNER QUESTIONS LEFT

- binding-names-own-group: ruled by R-1 during this lane; no question is left on it. binding-own-name (the meaning of
  a self-reference) waits for recursion's build, as before.
- Still printed UNDECIDED, not asked: a label's own name in a hole inside its own setting (`[x = "a" .. /${x}/? ..
  "b"]`), at lib/builtin/pattern.
- A label in scope where a macro head is written (a definition inside a hole beside a label): no printed case.
  Reading 5's label half is untested; ask only when a printed program needs it.
- To tell (no question):
  - his printed examples that now reuse a name in scope stay verbatim as his words: part-of-argument's
    `date := isodate & …`, the `=date` / `<-date` spelling, the sketches with a parameter `rx`;
  - the documents' `<-date` and `date` bindings are renamed `ymd`;
  - `pcrec` itself is covered by the reading.

## EVIDENCE AND COMMANDS

- `python3 -I docs/dev/lanes/predfold1203b_evidence/rename.py` and then `fold.py` and `fold2.py`, each run once from
  the cut. Then `git merge lane/pred-rev28` (R-1, run alone, clean) and `fold3.py`. Their output is in rename.out,
  fold.out, fold2.out and fold3.out.
- `timeout 900 python3 -I -B docs/dev/lanes/predfold1203b_evidence/predfold1203b_model.py` — last line
  "predfold1203b_model: 9 checks, 0 failed" (docs/dev/lanes/predfold1203b_evidence/predfold1203b_model.out).
  - SUCC1203B: predfix152_model "9 checks, 4 failed (SUCC152, BASE152, READINGS152, NAMEGRID152)". Each FAIL line
    is declared by its text with a reason in predfold1203b_succ_decl.tsv. Each one pinned either the shadow sentence
    (NOT ruled at the time) or the UNDECIDED own-group cell, and both are now ruled. The tracked tree is unchanged by
    the run.
  - CITES1203B: RUL is cited at 4 tags, DISC at 3 and BNOG at 4.
  - NAMEGRID1203B: 159 cells and 43 runs (python3 -I re; libpcre2 10.46); 71 compile-error cells, each with its
    deciding sentence in its piece; the UNDECIDED / NO PRINTED CASE cells are printed.
  - RENAME1203B: 47 lines, 22 runs.
  - SWEEP1203B: 654 units and 22 hits, all of them allowed (10 provided definitions, 7 his words, 1 the error line,
    4 prose about the error).
- Plants s1..s9 (`PREDFOLD1203B_SABOTAGE=sN`), each run once on the committed tree. Each fails exactly its own check
  (docs/dev/lanes/predfold1203b_evidence/predfold1203b_sabotage.out). s7 alters one renamed answer (`1-2`@8 → @9);
  s8 plants a printed line with answers binding `count := …`.
- `python3 -I scripts/pred_doc_lint.py` — "pred_doc_lint: checks passed 13351, failed 0".
- `make -s test-plan-lint` and `make -s test-doc-lint` were run before the final commit; their verdicts are in the
  handback message.
