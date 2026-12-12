# r224 memfn-neonn2 process record (coordinator)

Freeze (2026-12-11 ~20:15): SUBJECT 61e7aeafa (lane/memfn-neonv), BASE acc98ced1 (launcher). Rulings:
decisions.md/plan.md at SUBJECT == origin/main 69f1fdddc (last ruling commit 03926d9ba). Local `main` ref in
this checkout is STALE (e11c5f4ef, 2026-11-24): the launcher's gitStatus snapshot and any `main`-based
freeze would read a 17-day-old ruling set (no D147 add. 8.2, no [KIT-NEONV]).
FREEZE NOTE: main's two naming conditions ((a) span-vector denies q16, (b) a test cell shows it) have no
record in decisions.md / plan.md / requests.md / neon_v.md at the freeze; quoted to critics as the launcher's.
Design header still "STATUS: PROPOSED, rev 2.2" (build go recorded in D147 add. 8.2).

Setup: review tree + BASE archive built with gcc-16 -j4 in parallel (~1 min, under the Mac suite lock,
released after). Plants: V1-max-any (q16 block any-member via vmaxv; first attempt `!= 0` was a NO-OP mutant,
tst lanes are 0/255 so min!=0 == min==255: caught by the kit self-test before briefing), V2-deny-null (q16
row's deny column NULL). Kit self-test: subject ORACLE-SAME 53 subjects; V1 ORACLE-DIFFER; abidiff default
SAME, armv8-a DIFFER, armv8-a+deny vs BASE SAME; V2+deny DIFFER.

Launcher Q1 (abi readers) done inline by the coordinator: see draft.

## Agents
| agent | model | launched | ended | final state | findings |
|---|---|---|---|---|---|
| emitted | opus | 20:20 | ~20:32 | file complete, lanecheck run; final reply undeliverable (expected) | 1 suspected (speed) |
| contract | opus | 20:20 | ~20:26 | complete | 3 (1 merged into COND-B) |
| slot | opus | 20:20 | ~20:29 | complete (findings appended above the PROBED heading's position: pre-created template put PROBED-AND-HELD before the appends; critic re-added it at the end) | 10 |
| check | opus | 20:20 | ~20:30 | complete | 7 |
| measure | sonnet | 20:20 | ~20:27 | complete | 8 |
All five returned inside the launch turn (12 min wall); no resends, no nudges, no stalls. Verification inline
by the coordinator (all CONFIRMED items were quote claims or one-call repros), verify.md. Draft at 20:40.
Overlap: COND-B found by contract, slot and check (three lenses, same root; the launcher's Q3 was put in the
contract brief, and the slot brief's N2-row walk plus the check brief's (a) both reached it too).
Blinding: no leaks noticed; the slot lens correctly stopped at the denied lane report for SLOT-6.

- **Process observations:**
  1. My first plant V1 (`== 255` -> `!= 0`) was a NO-OP mutant over 0/255 lanes; the kit self-test (require
     plant DIFFER) caught it. Cheap, decisive.
  2. The pre-created findings template places `## PROBED-AND-HELD` directly under `## Findings`, so an
     append-only critic's findings land under PROBED-AND-HELD; one critic noted it and re-headed. Pre-create
     with PROBED-AND-HELD LAST is impossible with append-only; instead pre-create only `## Findings` and let
     the critic append PROBED-AND-HELD (lanecheck still checks both).
  3. COMMON told the check lens to run m6read_check_sab_anchors.py from the review tree with the MAIN
     checkout's script path; the script roots at its own file, so that checks the stale main checkout. The
     critic caught it and ran the review tree's copy. COMMON should name the review tree's copy.
  4. Local `main` is 17 days stale on the Mac; the launcher's gitStatus snapshot shows it as "main". Rulings
     were frozen via the subject's identical copy of origin/main.
  5. Three lenses on one root (COND-B) because the launcher's Q3 sat naturally in contract, slot's row walk
     and check's plants. Acceptable (each took minutes); a brief line "Q3 belongs to contract; others cite it"
     would save a little.
- **Proposed changes:**
  - Skill §3.2 (plants): "run each plant through the round kit once before briefing and require a DIFFER
    against the subject; a plant over a lane mask changes the quantifier, not the comparison" (r224 V1).
  - Skill §5 (pre-create): pre-create `## Findings` only; the critic appends `## PROBED-AND-HELD` and
    `CRITIC COMPLETE` (r224 slot).
  - Skill §5 (COMMON): name scripts that root at their own file by the REVIEW TREE's path (r224 check).
  - Skill §3.1: "freeze rulings from origin/<main> or the subject's identical copy; compare a local `main`
    to origin before reading it" (r224).
- **Framework notes:** a code round whose subject is a staged unit with an explicit "what is N3/N4's" list
  in COMMON ran clean: no critic spent its top finding on staged absences (CHECK-3 recorded V1 as by-design).
  Five critics in parallel, 12 min wall, inline verification: the coordinator pattern at its cheapest when
  every finding is a quote claim.
