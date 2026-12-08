# process.md, round r190 crit-u3design (design mode, normal size)

## Freeze (23:13-23:20, 2026-12-07)
- Subject: docs/design/checkers.md REVISION 8, section "U3: the default flip", held by e6ea9a5e6 on lane/u3plan
  (branch head 74ec11a18 adds only the lane report + a lanes index line: denylisted). Copy: R/subject/checkers.md;
  rev 8 diff vs its parent 4a887001c: R/subject/rev8.diff.
- Build commit: main HEAD 8b25f9942 (journal-only commits d9fdda913, 8b25f9942 since the subject's parent 4a887001c;
  `git diff --stat 4a887001c main -- src cli lib memfn/src tests` empty). Review tree worktrees/crit-u3design at
  8b25f9942, `nice make -j2` unlocked, rc 0, build/pcrec + build/pcrec-harness.
- Rulings freeze: decisions.md/plan.md last touched at df191d3f8 (main); copies R/req/.
- Owner direction 2026-12-07 quoted from the launch prompt only (record in a denied journal entry): FREEZE NOTE.

## Evidence re-run (coordinator, before briefing; .coord/rerun/)
- movers.py, corpus only (BENCH empty: pcrec-bench is out of this round's scope, read-only even): population 6,145
  corpus; vm->dfa 514, artifact movers 2 (`(?<=a{65535})x`, `(?<=(?:a{1000}){65})x`); the 516-row corpus set and
  every byte/stamp field EQUAL to the committed movers_4a887001c.tsv corpus rows (0 diffs). VERDICT: reproduces (corpus).
  Bench 6 rows not re-derivable here (FREEZE NOTE).
- cost.py on the committed movers TSV: 529 rows, 0 byte/engine/maxw diffs; instructions within 0.1%; median x0.64,
  p90 1.13, p99 3.02, max 5.70, 82 > x1; totals 2.38e10 -> 1.58e10. VERDICT: reproduces.
- charge.py on the re-run cost TSV: 529 rows, 0 diffs; median 2,283, p99 35,283, max 188,414; r161 rows 0 (void, as
  the design states). VERDICT: reproduces.
- Observation: artifact bytes depend on the output basename length (kit `D.c` vs census `123_D.c`: 5 bytes).

## Critics (launched together ~23:19, synchronous fan-out; all opus, unnamed)
| lens | duration | final state | findings | verified |
|---|---|---|---|---|
| sizepolicy | 9.9 min | file complete, lanecheck DONE | 6 CONFIRMED | 6 HOLD (inline) |
| decline | 10.6 min | file complete, lanecheck DONE | 6 CONFIRMED + 1 SUSPECTED | 6 HOLD; SUSPECTED -> PLAN |
| steps | 11.4 min | file complete, lanecheck DONE | 12 CONFIRMED | key repros/greps HOLD |
| deny | 6.4 min | file complete, lanecheck DONE | 8 CONFIRMED | key quotes/repros HOLD |
All four final replies undeliverable ("ended without SubagentHandback"), as expected; files were the delivery. No
resend, nudge or stall. Compiles about 1,220 of 3,000.
Overlaps: SIZEPOLICY-2=DECLINE-5, SIZEPOLICY-4=DECLINE-6, STEPS-9(b)=DENY-5 (same root, found from two sides each);
DECLINE-3/STEPS-7(b), DECLINE-4/STEPS-7, STEPS-11/DENY-2 adjacent. Blinding leaks noticed: none.
Verification: inline by the coordinator (every CONFIRMED item a one-call repro or quote/grep), calls under .coord/v/.
Draft at ~23:31. FREEZE DRIFT at hand-back: none (main a85c7d87f, journal only).

## Process observations
- KIT DEFECT (mine): kit/arms.sh wrote D.c and L.c into one dir, so each artifact's `#include "D.h"`/`"L.h"` line
  differs and `CMP D!=L differ` printed for every pair, identical or not. The decline critic caught it and diffed
  around it; no finding rested on CMP. The skill already says "SAME basename in two dirs" for code mode; I did not
  apply it to a design-mode kit.
- Assigning each launcher emphasis to exactly one lens worked: the overlaps that did occur were the SAME ROOT reached
  from two questions (a measure named by an option), which is corroboration, not waste.
- The re-run of committed evidence before briefing cost ~5 min and let COMMON state the population as reproduced,
  so no critic re-ran the census.
- Corpus-only population + the scope ban on pcrec-bench reads made the 6 bench rows unverifiable; acceptable here
  because the bench rows' patterns were in the committed TSV.

## Proposed changes
- SKILL §5 (run kit, design mode too): "A kit that compiles two arms writes them to TWO directories under ONE basename
  (`D/art.c`, `L/art.c`); a single-dir `D.c`/`L.c` pair differs in its own `#include` line and makes every CMP a false
  'differ' (r190 decline critic)."
- critics.md lesson: when a design OPTION names an existing lever/column as its measure, one lens re-scores it with
  that measure read through the lever's spec contract (r190 F2, F4: a warning lever used as a threshold; a
  per-direction, parse-time-pending reach column used as a two-direction width).
- critics.md lesson: a design that carries a review's numbered prerequisite list is checked item by item for an
  answer; the dropped item tends to be the caller-contract one (r190 F12).

## Framework notes
- Four narrow opus critics on a 100-line design section, with a pre-verified population and a two-arm kit, returned
  33 items in 6-11 minutes with no stalls; inline verification sufficed (no verifier agent), keeping coordinator cost
  low. The coordinator pattern fits "build-plan" reviews well when the launcher supplies its emphasis as four
  separable questions: the coordinator maps them 1:1 to lenses.
