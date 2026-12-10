# predfix152 — review r152's fixes and the one-kind-per-name fold (design only)

Lane predfix152 (opus), branch lane/predfix152 cut from lane/pred-rev28 at 2d53b18cd. Review r152
(docs/dev/reviews/2026-12-03-r152-predfold1203.md) on lane predfold1203; its dispositions ruled in the record entry
"2026-12-03 MANAGER — review r152 (predfold1203): dispositions ruled; one-kind-per-name to ask"; the owner's ruling
"2026-12-03 OWNER RULING — one-kind-per-name: yes (a binding may not be made where a label of its name is set; in any
scope a name has one kind)". Design documents only: nothing under src/ cli/ lib/ memfn/ tests/ scripts/.

## STATE AT HANDOFF

STATE: delivered.
OWED: none
Last commit on lane/predfix152 is this report's commit (WIP commits cb01c7b8f, 75916818a, and the
filing commit before it). Rulings file docs/dev/lanes/predfix152_rulings.md: EMPTY at every checkpoint (launch, each
commit, before the sabotage runs, before this report); last R-n applied: none. No box jobs, no suites; nothing owed.

Premise test at the cut (passed): predfold1203_model last line "predfold1203_model: 9 checks, 0 failed";
predfix151_model "predfix151_model: 20 checks, 4 failed (F1_151, PLACEMENT151, HELD151, SPREAD151)", its four FAIL
lines equal to predfold1203_succ_decl.tsv (predfold1203's SUCC1203 PASS: "4 FAIL lines, each declared"); pred_doc_lint
"checks passed 13321, failed 0". The record (COND-FAMILY.md) ends at the one-kind-per-name entry; it agrees with the
brief.

## RULINGS FOLDED

- one-kind-per-name (2026-12-03), his words verbatim: "one-kind-per-name: yes. I can't think of a legitimate need for
  shadowing names". Cited in `rulings:` at all five tags of the entry (core/labels/paths/argument-default,
  core/diagnostics/warnings, core/diagnostics/errors, lib/builtin/pattern, core/operators/bindings); slug
  one-kind-per-name placed at core/labels/paths/argument-default. Base: core/operators/statements states it (a label
  set where a binding of its name is in scope, and a binding made where a label of its name is set, are compile
  errors); argument-default, lib/builtin/pattern, core/diagnostics/errors, core/modules/binding-list,
  core/modules/default-set, core/conditions/form restated; the warning `pcrec.label.hidden` removed (warnings table,
  statements bullet, default-set, parked label-hygiene); bare-label-clash retired as a rule (no case left; its ruling
  kept in library_details); the bare-name-conditions "both" rows removed from the base (his table kept in the details).
  No tag was retired (bare-label-clash is a slug, `pcrec.label.hidden` a warning name), so no `was:` line was needed.
- NOT applied (his OBSERVATION): "I can't think of a legitimate need for shadowing names" against naming-pass item (5).
  core/operators/bindings ("A name may be shadowed") is byte-equal to the cut (BASE152); stated as NOT APPLIED in its
  details readings; listed below under OWNER QUESTIONS LEFT.
- The r152 MANAGER entry (no owner words): cited in `history:` at all five of its tags.
- Earlier rulings restated, not changed: one-label-rule and bare-name-in-hole (A4 (a), A5).

## MANAGER READINGS TESTED

Each by docs/dev/lanes/predfix152_evidence/predfix152_model.py (last line "predfix152_model: 9 checks, 0 failed").

- one-kind-per-name: the asked example `[x = /\d+/] .. "," .. /${ x := /\w/ ; x }/` is a compile error whose message
  names the label and asks to rename the binding — the error STATED (core/operators/statements,
  lib/builtin/pattern, argument-default, errors); the message UNTESTABLE (no build), kept the manager's reading.
- bare-label-clash has no case left — SUPPORTED: NAMEGRID152's 161 cells (5 spellings x 6 name states x 5 read kinds,
  + symbol, unmarked parameter, caller against callee, own name) contain no cell where a bare name is both a label and
  a binding: every such cell is a compile error at the setting (one-label-rule) or at the binding (one-kind-per-name).
- `pcrec.label.hidden` is retired — SUPPORTED: its one remaining case was a hole's own binding (predfold1203's reading
  (2)), now the error. RETIRE152: the old trigger words in the base files: 0.
- The bare-name-conditions "both" rows go — SUPPORTED (no case), removed from core/conditions/form's base.
- The errors-table cell restated to the one-kind rule — done; label-rhs-binding's message ("write B(A): …") kept to
  `B([A = A])`, the named group's message "not stated" (r152 RUL-6).
- r152 A1 (the manager's, to tell): a symbol `->l` is the label its body sets, not a binding at that setting —
  SUPPORTED as run: the printed lines "His example" (`A(->x) & (x: 5)`) and "Read by its body and by the caller"
  re-run by arm A (python3 -I re) and arm B (libpcre2, the label-only group non-capturing), equal to the printed
  answers. An unmarked parameter set as a label is label-needs-mark's error, one-label-rule's row with the mark's
  message — STATED (no run: a compile error).
- r152 A4 (b): a program's bindings are in scope throughout the program; a hole's own binding inside its hole only —
  STATED in the base (core/operators/statements), the manager's reading; no run.
- r152 A4 (c): MOOT (no warning row); the line "The caller's own label" (lib/control/when) re-run, equal.

## ANSWERS CHANGED

1. His words of 2026-11-22 (record "2026-11-22 OWNER RULING — helper-captures: …", class REQUEST to validate): "3.
   validate: you can label the results [ hits = occurences(...) ] & (hits.hit: <5)". Where: lib/search/occurrences
   (base, his example), and library_details' reading "is legal … SUPPORTED". What it becomes: under `{*} := pcrec`
   (every printed program's stated convention) `hits` is a first-level name, so `[hits = …]` is the one-label-rule
   compile error (clash-spread-names, 2026-12-02, made this so; r152 A3 found it). His words kept and marked in the base,
   with the relabelled form `[found = occurrences(…)]`; the reading marked NOT SUPPORTED. No printed answer line
   carries this program, so no WHOLE/SEARCHED/FIND-ALL line moved.
2. The asked example of one-kind-per-name, `[x = /\d+/] .. "," .. /${ x := /\w/ ; x }/`: the question called it
   "today legal with `pcrec.label.hidden`" (run: WHOLE `12,a` HOLDS, `12,345` FAILS); the documents after predfold1203
   (lib/builtin/pattern's clash bullet) printed it as bare-label-clash's compile error. Now: the one-kind-per-name
   compile error (at the binding). Not printed with answers anywhere.
3. core/labels/paths/binding-prefix: "A part label written in the definition with the binding's own name wins, with
   the hide-label warning" (the manager's DES-6 and r83 A5, `[A = A] SEQ A` legal with the warning) now the compile
   error (label-rhs-binding, one-label-rule). No printed line.
4. His bare-name-conditions table ("agree with your table", 2026-12-02): the "both" rows (left of `:` the placement;
   on the value side the clash compile error) have no case; removed from the base, kept in the details. No printed
   line.

No other printed answer moved: SWEEP152 finds no printed program with answers that gives a name two kinds (20 hits,
3 printed lines, each `modes: a compile error`).

## WHAT MOVED

- docs/design/predicates/core.md: binding-prefix (A2); argument-default's clash bullet (A1, A3, one-kind-per-name);
  core/conditions/form ("both" rows); core/holes/pattern and core/holes/value (RUL-5 qualifier);
  label-variables and label-needs-mark (A1); core/operators/statements (the warning out, one-kind-per-name in, the
  scope bullet, A4 (b)); binding-list x2, all-symbols, default-set (A3); errors cell (RUL-6, one-kind rule); warnings
  table (the `pcrec.label.hidden` row removed).
- docs/design/predicates/library.md: lib/builtin/pattern (the clash bullet, RUL-4, RUL-5, RUL-7, the own-name
  bullet, two UNDECIDED cells); lib/search/occurrences (his example marked).
- docs/design/predicates/parked.md: label-hygiene, spread-names-yield (A3, GEN-8).
- core_details.md, library_details.md, parked_details.md: rulings items (one-kind-per-name x5), the share/set
  qualifier on four RULED summaries (A4 (a)), the asked qualifier on three bare-name-in-hole summaries (RUL-5),
  readings verdicts and marks, a history item per base change with the replaced text verbatim (fold.py: 29 items in 18
  entries); fold2.py marked four details readings items the census found carrying the retired trigger words
  (argument-default R-4 item (3), core/conditions/form's grid item, statements' r83 D11 item, default-set's shadow
  item).
- Filed: docs/dev/reviews/2026-12-03-r152-predfold1203.md and its directory (COMMON.md, coordinator_process.md,
  rul.md, grid.md, gen.md); docs/dev/reviews/INDEX.md (the r152 line); the lanes history index entry.
- Evidence: docs/dev/lanes/predfix152_evidence/ (fold.py, fold2.py, predfix152_model.py, predfix152_succ_decl.tsv,
  the .out files, CLAUDE.md).

## DRAFT READINGS ADDED

All marked "the manager's reading" in the documents:
- one-kind-per-name's message names the label and asks to rename the binding (argument-default, lib/builtin/pattern,
  errors).
- bare-label-clash has no case left; `pcrec.label.hidden` has no trigger; the "both" rows have no case.
- A symbol `->l` is the label its body sets, not a binding there (label-variables, label-needs-mark, argument-default);
  an unmarked parameter set as a label is one-label-rule's row, label-needs-mark's message (A1, to tell).
- A program's bindings are in scope over the whole program, before their line as after; a hole's own binding inside
  its hole only (core/operators/statements, A4 (b)).
- His `[ hits = occurences(...) ]` is the compile error under `{*} := pcrec` (lib/search/occurrences).
- A path through a hole's own binding beside a label of its name: the binding is the error first (argument-default
  details, A6).
- The label-only group `(?<:A>…)` covered by one-label-rule (marked a reading at lib/builtin/pattern, RUL-4; already a
  reading elsewhere).

## OWNER QUESTIONS LEFT

- no-shadowing (pending, NOT ruled): his observation "I can't think of a legitimate need for shadowing names" reaches
  naming-pass item (5), "A name may be shadowed" (core/operators/bindings: binding over binding, a parameter over a
  provided name, `{*}` names, and default-set's "a program's own binding … hides it, by the shadow rule"). Left as
  written.
- binding-names-own-group (planned, NOT ruled): is a binding in scope inside its own definition, so that
  `year := /(?<year>\d{4})/` and `x := [x = /\d/] .. "," .. x` are one-label-rule's error, or legal? Printed UNDECIDED
  (lib/builtin/pattern, argument-default details, NAMEGRID152's 25 cells).
- Still UNDECIDED, not asked: a label's own name in a hole inside its own setting (`[x = "a" .. /${x}/? .. "b"]`), and
  `$x` read inside x's own setting (printed by NAMEGRID152 only).
- To tell (no question): A1's symbol/parameter reading; RUL-7's restated told reading (the message cannot offer `$x`
  in the other hole positions); one-kind-per-name's message reading; his quoted `[ hits = … ]` is now an error.

## EVIDENCE AND COMMANDS

- `timeout 900 python3 -I -B docs/dev/lanes/predfix152_evidence/predfix152_model.py` — last line
  "predfix152_model: 9 checks, 0 failed" (docs/dev/lanes/predfix152_evidence/predfix152_model.out). SUCC152:
  predfold1203_model "9 checks, 6 failed (SUCC1203, READINGS1203, NAMEGRID1203, SWEEP1203, HELD1203, PLACEMENT1203)",
  each FAIL line declared by its text with a reason in predfix152_succ_decl.tsv; tracked tree unchanged by the run.
- Plants s1..s10 (`PREDFIX152_SABOTAGE=sN`), each run once on a clean tree: each fails exactly its own check
  (docs/dev/lanes/predfix152_evidence/predfix152_sabotage.out): s6 the spelling-difference plant (arm B's `(?P<x>…)`
  body altered), s8 r152's M1 (an unmarked parameter's label on a printed line), s9 r152's M3 (a printed line with
  answers carrying the words "compile error").
- `python3 -I scripts/pred_doc_lint.py` — "pred_doc_lint: checks passed 13327, failed 0".
- `make -s test-plan-lint` — "checks passed: 2, checks failed: 0"; `make -s test-doc-lint` — "checks passed: 18, checks failed: 0" (both before the final commit).
- r152 A7 fixes in the model: NAMEGRID152 arm B passes each rx-text spelling to libpcre2 verbatim (no shared
  rewriting), the label-only group non-capturing (span by callouts; callout runs use the no-auto-possess option set:
  with the default set PCRE skipped callouts and gave a different FIND-ALL, `[5@0, 5@8]` for `5 7 56 15`), the
  left-of-`:` expectations pinned by hand, every deciding sentence looked up in its own piece; SWEEP152 exempts only
  symbols (M1), a printed line only if it IS `modes: a compile error` (M3), reads whole bullets, and checks the mirror
  direction.
