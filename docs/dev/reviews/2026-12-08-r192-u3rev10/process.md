# process.md, round r192 crit-u3rev10 (design RE-CHECK, LIGHT, 2 critics)

## Freeze (00:35-00:55, 2026-12-08)
- Subject: docs/design/checkers.md REVISION 10, section "U3: the default flip" (lines 1151-1386), commit 8a8f17cfe on
  lane/u3plan (= branch head; `git log -1 -- docs/design/checkers.md` = 8a8f17cfe). Previous reviewed revision: rev 9
  at 6b446ef16 (r191). Diffs shipped: R/subject/rev9_to_rev10.diff (343 lines), R/subject/evidence_rev9_to_rev10.diff.
- Build commit: main HEAD 628cdb9fd (journal-only past r191's freeze). `git diff --stat 4a887001c main -- src cli lib
  memfn/src tests` empty. Review tree worktrees/crit-u3rev10 at 628cdb9fd, make -j8 nice 19 under boxlock run, rc 0.
- Counter build: `git archive 628cdb9fd` -> cnt/tree, `patch_counter.py cnt/tree stop` (all three stages applied,
  asserts held), make build/pcrec-harness build/pcrec, rc 0, 0 warnings.
- Rulings: decisions.md / plan.md unchanged 6b446ef16..628cdb9fd (last touched df191d3f8); copies R/req/.
- FREEZE NOTE: setup and the re-run fell inside the 20:00-01:00 evening hold (00:35-00:55). Compile-side only,
  nice 19, under boxlock run, the same shape as the lane's own R10 runs (00:15-00:30) and r191's setup. No timing.

## Evidence re-run (before briefing; .coord/rerun/)
- rev10.py (W=runW, CNT=cnt/tree/build, PROCS 8): 580 rows, tags equal, 0 diffs on every non-instruction column;
  D/L instructions worst rel 0.011%. VERDICT: reproduces.
- cost10.py at 16,384 and 8,192: 34/37 lines; every column but pre_ins identical; pre_ins worst rel 0.036%. VERDICT: reproduces.
- score10.py on the committed TSVs: byte-identical to score10_4a887001c.txt. On the re-run TSVs: byte-identical too. VERDICT: reproduces.
- rev10_spot.sh: identical except instruction counts (rel < 0.01%). VERDICT: reproduces.
- Kit sanity (one compile per column class): default/lever/counter, `-e utf8`, `--budget` probe (rc 8 line printed),
  `--trace`: all as expected.

## Coordinator observations (blind to critics; to see whether a lens finds them)
- O1: rev10.py's `lb` = sum over DFACHK lines before the first non-checker build line. DFACHK is printed lazily, inside
  checker_build, one per checker as it is BUILT; the design says LB is read off `nfa->chks[]` before any intern. On
  `(?<=a{9000})x(?=y{9000})` the evidence's lb is 9,001, the design's 18,002 (the spot file admits it in a
  parenthetical). So the column is not the stated formula on rows where a checker refuses before the next is walked,
  and "no max ... THIS IS THE FORMULA THE DESIGN STATES (diffed)" in score10.py's header over-claims.
- O2: regime (b) says a decline's cost is measured by the two exit probes, "never by an upper bound"; score10.py costs
  SITE-C declines as L_ins + D_ins ("an UPPER bound"). Which stated figures rest on that?
- O3: the gap's lower end is 9,174 (layered4, a constructed witness), the upper 20,620 (an INTENDED decline the design
  chose): the derivation's endpoints are the designer's verdicts.

## Agents
| lens | model | launch | end | state | findings | verified | overlaps |
|---|---|---|---|---|---|---|---|
| fidelity | opus | ~00:43 | +11.9 min | file complete, lanecheck DONE, final reply undeliverable (expected) | 7 CONFIRMED + 1 mixed | all HOLD | RULINGS-4 (c) |
| rulings | opus | ~00:43 | +9.8 min | same | 9 CONFIRMED + coverage table | all HOLD | FIDELITY-4 |
Compiles: ~80 of 1,300. Verification inline (.coord/v/runs.txt): 4 kit repros + 9 code reads; REFUTED none.
Blinding: no leak noticed. O1 reached by FIDELITY-3 (cost side), O2 = FIDELITY-2, O3 named by RULINGS-4 (a) only.
Time to draft: ~10 min after the last critic.

## Process observations
- Two critics fit a light re-check: 17 items, one overlap, both done in ~12 min. The fidelity lens's evidence-vs-text
  brief produced 4 doc fixes and 3 design fixes; the r191 skill change (fidelity, not reproduction) paid off.
- The rulings lens's highest-value items (F9-F14) were FIX-INDUCED: each r191 fix to the fit row and step 4 added a
  cell or an edit whose READERS at the build tree contradict it. Two rounds missed the fit row's projection footprint
  because "mirror the K177 row" was checked against the initializer only.
- The run kit's counter arm (--cnt/--budget/--stop) was the enabling tool for F1, F5, F6 (each a one-call repro).
- Reusing r191's kit and COMMON shape cut setup to ~20 min including two builds and four re-runs.

## Proposed changes
- SKILL §4 fix-induced row, add: "When a fix adds or moves a row in a DECLARED TABLE (fit_rungs[], decline_kinds[],
  pcrec_look_rows[]), grep every READER of the table and of the row's key (act, enum, axlist projection, legal-sequence
  list, selfcheck) at the build tree; the mirror row's initializer is not its footprint (r192 F9-F12, F14)."
- SKILL §4 simulate/readiness rows, add: "A stamp-stripped identity compare is derived from the emitter's sites for
  that value (grep the emitted artifact for the value), not from the stamp's name (r192 F13: the WHY is a #define AND
  an rx_info field)."
- COMMON template (design rounds with a counter build): the kit carries the counter arm with its exit probes; name
  every route-specific cap (auto vs forced) so pin briefs ask per arm (r192 F5).

## Framework notes
- A light re-check with a fidelity lens + a rulings lens is the right split when the previous round's main finding was
  an instrument mismatch: one lens owns "does the script compute the sentence", the other "does the text survive the
  code it names". ~45 min wall from launch to draft.
