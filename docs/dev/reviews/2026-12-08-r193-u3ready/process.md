# process.md, round r193 crit-u3ready (design READINESS, 3 critics)

## Freeze (01:05-01:20, 2026-12-08)
- Subject: docs/design/checkers.md REVISION 10.1, U3 section (1151-1418), commit 0291f49b3 on lane/u3plan (= branch
  head = last commit touching the doc). Previous reviewed: rev 10 at 8a8f17cfe (r192). Diff shipped: R/subject/rev10_to_rev101.diff (207 lines).
- Build commit: main HEAD 47293a7e2 = merge-base of lane/u3plan. `git diff --stat 628cdb9fd 47293a7e2 -- src cli lib memfn/src tests scripts` empty.
- Review tree worktrees/crit-u3ready at 47293a7e2, nice 19 make -j8 build/pcrec build/pcrec-harness, rc 0 (01:07; outside the evening hold; box lock free).
- Counter build reused from r192 (crit-u3rev10/cnt/tree/build; src unchanged).
- Rulings frozen: decisions.md/plan.md last touched df191d3f8 at freeze; copies R/req/ from 47293a7e2.
- Kit: r192's arms.sh repointed to crit-u3ready; sanity: (?<=a{300})c+ --budget 16384 trace acells 4521 (= rev10 row), (?<!日)本 -e utf8 D vm 30,084 / L dfa 20,626.
  NOTE: the design quotes `(?<!日)本` as vm 30,082 / dfa 20,624 (R10 spot): kit's basename differs by 2 bytes, not a finding.

## Evidence re-run (.coord/rerun/)
- rev101_check.py: identical to committed. rev101_spot.sh: identical to committed. VERDICT: reproduces.
- rev10/cost10/score10/rev10_spot: reproduced in r192 at code-identical 628cdb9fd; not re-run.

## Lenses
- footprint (opus): fit-row footprint (r192's process change).
- steps (opus): step order / gates / owed measurements; owns plants.
- builder (opus): steps 0(a), 1, 3 as the builder.

## Agents
| lens | model | duration | state | findings | verified | overlaps |
|---|---|---|---|---|---|---|
| footprint | opus | 11.7 min | file complete, lanecheck DONE, final reply undeliverable (expected) | 13 + SQ | blocking items inline HOLD | FP-2=B-3, FP-3=B-4, FP-12=B-5 |
| steps | opus | 8.7 min | same | 13 (2 SUSPECTED) | blocking inline HOLD | S-1=B-1, S-6=B-2 |
| builder | opus | 7.4 min | same | 9 | blocking inline HOLD | as above |
Compiles ~97 of 900 + ~6 coordinator. Verification inline (.coord/v/runs.txt): V1-V11, REFUTED none.
The three agents returned inside the launch turn (synchronous); files read at once.
Blinding: no leak noticed. Spec line cites in footprint.md rewritten to section cites in review/ copy (pre-commit hook).
Freeze drift at hand-back: main 47293a7e2 -> c1b261e4b, journal only. None.
Time to draft: ~10 min after the last critic.

## Process observations
- Every BLOCKING finding was reached by two lenses from different sides (5 of 5). The builder lens (hand-execute on
  the counter arm) overlapped both other lenses heavily: it is the integrating lens; for a 3-critic readiness round
  that is acceptable redundancy (it confirmed each blocking item independently, reducing verifier work).
- Three rounds (r190-r192) were re-checks of text against rulings; this was the first round that COMPILED every arm the
  pins name under the lever. F1 (-fprefilter refuses) is a one-call finding that no earlier round ran.
- The footprint lens (r192's proposal) produced the most items (13), 9 of them `make test` reddeners no prior round saw.

## Proposed changes
- Skill §4 readiness row, add: "Compile one small mover under the LEVER in EVERY arm the design pins (each flag in
  an arm list), first: an arm that refuses at selection never reaches the mechanism (r193 F1)."
- Skill §4 readiness/fix-induced, add: "A predicate defined by where a BIT is SET: list its readers in pass order and
  check the setter runs before each (r193 F2)."
- Footprint lens (adopt r192's proposal as a lens-table row): "a new table row's observable is traced through the
  attribution reader that decides it on every pin whose today's stamp is not `selected`; a mirrored carry is traced to
  its consumer's guard (r193 F3, F4)".

## Framework notes
- A readiness round with three opus lenses (footprint / gates / builder) on a design already re-checked three times:
  ~12 min wall for critics, ~45 min total, 28 items, 5 blocking. Re-checks verify the text answers rulings; only a
  readiness lens that BUILDS-in-the-head (hand-execute on the real binary) finds where the text and the code disagree.
