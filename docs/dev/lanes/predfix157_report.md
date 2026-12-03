# predfix157 — review r157 (predfold1203b) dispositions applied (design only)

Lane predfix157 (opus), branch lane/predfix157 cut from lane/pred-rev28 at 05e78dac4. Source: the record
(COND-FAMILY.md) entry "2026-12-03 MANAGER — review r157 (predfold1203b): dispositions ruled; label-paths to ask"
(it carries no owner words) and the manager's dispositions file it names (scratch crit-predfold1203b/dispositions.md,
quoted whole in docs/dev/reviews/2026-12-03-r157-predfold1203b.md). Design documents only: nothing under src/ cli/
lib/ memfn/ tests/ scripts/.

## STATE AT HANDOFF

STATE: delivered.
OWED: none
Last commit on lane/predfix157 is this report's commit (WIP commits 0b625151f, 24082df81, 99fdf4d06 before it).
Rulings file docs/dev/lanes/predfix157_rulings.md: empty at every read (before each commit and before this report).
Last R-n applied: none (no R-n written). label-paths is therefore written UNDECIDED. No box jobs, no suites.

Premise at the cut (passed): predfold1203b_model "9 checks, 0 failed"; pred_doc_lint "failed 0". The record ends at
the MANAGER entry above and agrees with the brief: no stop. The model pins END = that entry; a later entry (a
label-paths ruling) would be reported by CITES157.

## RULINGS FOLDED

No owner ruling is new in this lane. The rulings in force, quoted from the record, are the ones r157 reviewed:
no-shadowing ("no-shadowing: yes. It's a ruling that can be relaxed."), its DISCUSSION ("no-shadowing: this does not
include argument names provided by imported functions correct? It would include label symbols") and
binding-names-own-group ("binding-names-own-group: error"). The MANAGER entry is cited in a history item at all five
tags of its `tags:` line (core/operators/bindings, core/operators/bindings/label-variables, lib/builtin/pattern,
core/diagnostics/errors, core/modules/default-set).

Dispositions applied (the RULED ones, each by fix.py unless named):
- A1: a symbol's own setting in its body is not a reuse, "a symbol being the label its body sets": in the
  no-shadowing bullet, label-variables (the exemption names no-shadowing too) and label-needs-mark.
- A2: a binding's own name is in scope in its body (the error, ruled for the example); what a use of it there
  means is binding-own-name, "not stated". "only" and "under construction" dropped.
- A3: RULED marked as the example only; "One label set twice is no reuse (ruled, as asked)"; "his example" restated
  "the asked example, the manager's" at both sites; "symbol" dropped as a synonym of the label-only group.
- A4: the full outer-name class in every base list (bindings bullet, errors row, default-set).
- A5: ASKED as label-paths; written UNDECIDED (see OWNER QUESTIONS LEFT).
- A6: census applied: five rulings lines marked APPLIED, the 2105 cite marked REMOVED, the 4813 reading marked
  ANSWERED, 11 program lines renamed (renames.tsv), one dated readings item for the residue (nine tags; fix2.py added
  core/operators/bindings/reference), the cost sentences and parked spread-names-yield widened. GEN-3: the manager's
  reading in default-set; `padded`'s parameter renamed; no provided head left that cannot be renamed.
- A7: the errors row's no-shadowing clause for bindings and parameters only; call-forms names no-shadowing; the
  same-scope example; statements' "no keyword is reserved, and `pcrec` can never be reused".
- A8: PLAN, not built (no name-clash table, no relaxation record).
- A9: two `modes: a compile error` lines (default-set, lib/builtin/pattern).
- A10: the successor model (EVIDENCE AND COMMANDS); A11: two UNDECIDED items, five decided grid rows; A12: the
  19 extra parentheses removed; U1 the `rx` consequence sentence; U2 NEGSWEEP157.

## MANAGER READINGS TESTED

- A1, symbol own setting not a reuse: SUPPORTED by the documents' words (the asked "one label, two settings, not
  shadowing"; symbol-two-names). The printed line "Read by its body and by the caller" RUN: WHOLE `3` HOLDS, as printed.
- A2, a binding's own name in scope in its body: SUPPORTED by the documents' words (lib/builtin/pattern's ruled
  example). The meaning of a use there: not stated, not tested.
- A7, one name bound twice is the error: SUPPORTED by the documents' words (statements: "each is in scope over the
  whole program, before its own line as after"). No run (a compile error).
- GEN-3, pcrec's own library file has its own names in scope: tested by census. NEGSWEEP157 allows a provided name's
  own definition there (17 hits) and finds no parameter reusing a provided name.
- The sibling-hole cell (a binding in one hole, another of its name in a sibling hole, legal): the constructed
  `/${ x := /a/ ; x }-${ x := /b/ ; x }/`, as `(?:a)-(?:b)` in python3 -I re: WHOLE `a-b` HOLDS, `a-a` FAILS / SEARCHED
  `x a-b` `a-b`@2 / FIND-ALL `a-b b-b a-b` [`a-b`@0, `a-b`@8].
- The 51 label cells (spelling x occurrence x read kind) and "The caller's own label" re-run as predfold1203b ran them
  (arm A python3 -I re, arm B libpcre2 10.46): all equal to their printed lines.

## ANSWERS CHANGED

No printed answer moved. Two printed lines are new, both compile errors: "A binding named like a brought name"
(core/modules/default-set) and "A binding naming its own group" (lib/builtin/pattern). The six printed lines that rest
on label-paths keep their answers; NAMEGRID157 RUNs each as printed, and each now rests on an UNDECIDED cell (the
predecessor model counted that cell as "one label set twice", legal). The 11 renamed program lines change names only,
and RENAME157 re-runs each one that carries answers.

## WHAT MOVED

- core.md: core/operators/bindings (no-shadowing bullet: the outer list, the exemptions, label-paths UNDECIDED, the
  same-scope example, the `rx` sentence, the own-name scope line), label-variables, label-needs-mark, call-forms,
  core/operators/statements, core/modules/all-symbols, core/modules/default-set (the list, GEN-3, the cost, a new
  error line), core/diagnostics/errors (the row).
- library.md: lib/builtin/pattern (the own-group sentence, a new error line); lib/records/records (the statement's
  parameter `x`).
- parked.md: parked/ideas/spread-names-yield (the Today bullet widened).
- core_details.md, library_details.md, parked_details.md: the readings and rulings items above, the renames, the
  history items (24 from fix.py, one from fix2.py), the 19 parentheses.

## DRAFT READINGS ADDED

At core/operators/bindings (core_details): A1 (the manager's reading, to tell); A2 (the manager's reading, to tell);
UNDECIDED label-paths naming the six lines ("A part label over an expression in an argument", "A loop around an
alternation, the array form", "Across `|`", "Across a sequence, the full path", "Through a part label inside the
binding", "One alternative labelled"); UNDECIDED a parameter of a nested definition over an enclosing parameter;
UNDECIDED a label named `pcrec`; A7 one name bound twice; the dated item for readings read renamed. Restated: no-shadowing
reading 2 ("SUPPORTED by the documents' words (no run)", the grid cite removed) and reading 4 (the GEN-3 census);
binding-names-own-group readings 1 and 2 at lib/builtin/pattern (no "only", no "under construction", no grid as
support).

## OWNER QUESTIONS LEFT

- label-paths (ASKED by the manager): are two labels of one last name under different parents in one definition two
  labels, neither a reuse? The manager leans yes, a label being in scope by its full path. Six printed lines rest on it.
- To tell (no question): A1, a symbol's own setting in its body is not a reuse (the manager's reading). A2, a
  binding's own name is in scope in its body, and the record's "under construction" phrasing for binding-own-name was
  the manager's.
- Not asked, written UNDECIDED (A11): a nested definition's parameter named like an enclosing parameter; a label
  named `pcrec`.
- Open, unchanged: binding-own-name (what a use of a binding's own name in its body means); own-name recursion (UNDER
  CONSTRUCTION). The GEN-3 reading (pcrec's file has its own names in scope) is the manager's.
- Planned (A8): the name-clash table and the relaxation record, for the next predicate fold lane.

## EVIDENCE AND COMMANDS

Evidence: docs/dev/lanes/predfix157_evidence/ (its CLAUDE.md lists each file).
- `python3 -I -B fix.py` → "fix.py: 65 operations, 11 renamed lines, 24 history lines"; `python3 -I -B fix2.py`
  → "fix2.py: 2 operations, 1 history line" (each run once).
- `timeout 900 python3 -I -B docs/dev/lanes/predfix157_evidence/predfix157_model.py` → last line
  "predfix157_model: 10 checks, 0 failed" (exit 0, about 16 s; predfix157_model.out). It re-runs predfold1203b_model,
  whose last line "predfold1203b_model: 9 checks, 4 failed (SUCC1203B, BASE1203B, READINGS1203B, NAMEGRID1203B)" is
  declared line by line with reasons in predfix157_succ_decl.tsv.
- Sabotage: `PREDFIX157_SABOTAGE=<plant>` for s1..s7, s6v, s9, s10, w1..w11. All 21 fail exactly their own check, and
  the sweep plants fail by their own arm (predfix157_sabotage.out).
- Mutation gate (the brief's acceptance gate): the r157 grid critic's drive.py, adapted (predfix157_mutate.py, run
  in scratch), 48 mutants: 47 CAUGHT, Q2 SURVIVED. Q2 is named: no readings item cites the grid since A10
  (READINGS157 asserts none does), so a grid flip moves no reading; the same code mutation is N9, CAUGHT by
  NAMEGRID157 (predfix157_mutation.out). Its first run found three more gaps: N9 (the (A2) verdict was not compared to
  its key), and W17 and W18 (an arm removed was visible only under its own plant). Guards were added for all three:
  the (A2) polarity, a per-arm witness scanned on every run, and an unparsed-parameter FAIL. That last guard found one
  more residue reading, which fix2.py handles.
- `python3 -I scripts/pred_doc_lint.py` → "checks passed 13367, failed 0"; `make -s test-plan-lint`,
  `make -s test-doc-lint` before the final commit.
