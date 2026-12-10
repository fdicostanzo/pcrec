# process.md, round r191 crit-u3rev9 (design RE-CHECK, LIGHT)

## Freeze (23:50-00:05, 2026-12-07/08)
- Subject: docs/design/checkers.md REVISION 9, section "U3: the default flip", commit 6b446ef16 on lane/u3plan
  (= branch head; `git log -1 -- docs/design/checkers.md` = 6b446ef16). Previous reviewed revision: rev 8 at e6ea9a5e6
  (r190's "Subject and freeze"). Diff shipped: R/subject/rev8_to_rev9.diff (313 lines). Rev 8 copy R/prev/.
- Build commit: main HEAD aec6158e2 (journal-only since 1086b15c0); `git diff --stat 4a887001c main -- src cli lib
  memfn/src tests` empty. Review tree worktrees/crit-u3rev9 at aec6158e2, `nice make -j2`, rc 0. N reference build
  (R9-1 shape, -DPCREC_MAX_AUTO_DFA_ELEMS=1000000) in build-n1m/, rc 0.
- Rulings freeze: decisions.md/plan.md last touched at df191d3f8 (main); copies R/req/. r190 review + its dir copied
  (allowed in full by the launcher).
- Note: the freeze/evidence re-run fell inside Frank's 20:00-01:00 hold. Compile-side only, nice 19, under boxlock
  run (as the u3rev9 lane did at 23:37). No timing.

## Evidence re-run (before briefing; .coord/rerun/)
- rev9.py (W = runW: review tree build + evidence copy; N1M = build-n1m; PROCS 8): 546 rows, tags equal, 0 diffs on
  every non-instruction column, instructions worst relative diff 0.08%. VERDICT: reproduces.
- cells.py: 546 rows, 0 diffs. VERDICT: reproduces.
- composed.py: 23 rows, engines/bytes 0 diffs. VERDICT: reproduces.
- score.py on the committed TSVs: output byte-identical to score_4a887001c.txt. On the re-run TSVs: two 0.01 rounding
  diffs in instruction ratios (r161rep1 78.51/78.52, F5-adot13). VERDICT: reproduces.
- Coordinator observation (blind to critics): rev9.py's LB column = max over bodies of (sre min width CHARS + 1),
  no occurrence count, no liveness; the design states LB = sum over live occurrences of c x (m+1), m in BYTES.
  score.py's comment claims sum == max on every row except the r161 reps. To see whether a critic finds it.

## Agents
| lens | model | launch | end | state | findings | verified | overlaps |
|---|---|---|---|---|---|---|---|
| bound | opus | ~23:59 | +7.4 min | file complete, lanecheck DONE, final reply undeliverable (expected) | 3 CONFIRMED | 3 HOLD | RULINGS-6 (evidence script) |
| budget | opus | ~23:59 | +13.0 min | same | 7 CONFIRMED (6 by reading) | 7 HOLD (m5904 figure an estimate: PARTLY) | RULINGS-1, -8, -9 |
| rulings | opus | ~23:59 | +10.9 min | same | 12 CONFIRMED + 1 SUSPECTED | all HOLD | BUDGET-1, -3, -5 |
Compiles: ~404 of 2,100. Verification inline (.coord/v/runs.txt): 11 kit repros + 8 code/quote reads; REFUTED none.
Blinding: no leak noticed (no critic cited the lane report or journal). The coordinator's planted observation (LB column
= max form, chars) was found by bound (BOUND-3) and, for the P1 column, by rulings (RULINGS-6).
Time to draft: ~15 min after the last critic.

## Process observations
- The three-critic LIGHT size fit: three lenses, 22 items, three two-lens overlaps, no idle critic. The budget lens's
  two sub-parts (constant + overflow exits) was the widest brief and still finished in 13 min.
- The highest-value finding (F5: the scored unit != the counted unit) was reached from two sides (budget by the
  counter's unit, rulings by the admitted pin and the bench cell). The design's own caveat ("a SUPERSET") had named the
  risk; neither the lane nor r190 turned a caveat into a check.
- Running the trace (`--trace` in the kit) was the enabling tool for every new-claim finding (F1, F2, F5, F7). The kit
  printing emitted cells AND the per-build interned states side by side made the unit gap visible.
- The evidence re-run took ~5 min and reproduced; it does not test whether the script computes the design's formula.
  That needed a critic reading the script against the text (BOUND-3).

## Proposed changes
- SKILL §3 (design-mode evidence re-run), add: "A re-run checks REPRODUCTION, not FIDELITY: for each quantity the
  design states as a formula (a bound, a budget, a score), COMMON assigns one lens to diff the evidence script's
  computation against the design's sentence (r191 BOUND-3: LB computed as a max in characters, stated as a sum in
  bytes)."
- SKILL §4 lens table, measurement row, add: "For a BUDGET or LIMIT the design proposes, check the evidence scored it
  with the counter's own instrument at its site and unit; a post-hoc measure of the output is a different instrument
  (r191 F5: emitted minimized cells vs interned pre-minimization cells; one admitted pin and one bench cell flipped)."
- COMMON template: the run kit prints the build trace beside the emitted figures (r191: every new-claim finding used it).

## Framework notes
- The coordinator pattern fit a light re-check well: freeze + kit + evidence re-run ~12 min, critics ~13 min wall in
  parallel, inline verification ~5 min, draft ~15 min. Inline verification was right here (every item a one-call repro
  or a quote); an extra verifier agent would have doubled the cost for no new verdicts.
