# r126 crit-graphform process record (coordinator only)

Launch 10:17 EST 2026-12-01. Mode design. Subject docs/design/graph_form.md @ 398cdf8c0 (identical at main d56d3b9aa).
Build tree: main HEAD d56d3b9aa; worktrees/crit-graphform (detached), denied graphdesign_report.md deleted from it.
Built once `timeout 900 nice make -j2` rc=0 (~1 min).
Design base B = 2930c53ba; `git diff --stat 2930c53ba d56d3b9aa -- src cli lib memfn/src tests` empty.

## Freeze of rulings
- decisions.md last commit 12162d5ea; plan.md last bcfd4fc7d; COND-FAMILY.md last 38ca36f13 (all at freeze d56d3b9aa).
- graph-design-go "go": plan.md [GRAPH-FORM] status line (2026-12-01).
- lookaround-pause-lift "confirm": plan.md [STREAM] row waits line (`owner 2026-12-01, lookaround-pause-lift: "confirm"; S1-S2 lifted`); also arch note owner-questions item 1. No decisions.md record (FREEZE NOTE).
- vm-scope RULED wide: COND-FAMILY.md entry "2026-12-01 OWNER RULING — vm-scope" (commit 7764378e2, NOT an ancestor of the subject commit -> landed after the subject: hand mapping needed).
- size-policy: COND-FAMILY.md entry "2026-12-01 OWNER — size-policy answered" (38ca36f13, AFTER subject commit).
- open: e2-placement, compare-means, vm-fallback-regex-text.

## Evidence re-run (design has no evidence scripts; its R-1..R-3 runs)
- R-1: all 10 patterns re-run on build tree: engine/why exactly as stated; --engine=dfa refusal text exact. HOLDS.
- R-2 sampled via kit/tri.sh: a(?=bc)b? abc 0 2; a(?=b+c)|ab abd 0 2; (?<=foo)bar 3 6 — all three-way AGREE. HOLDS.
- R-3 not re-run (left to premise lens).

## Coordinator suspicions (blind to critics)
- `(?:a(?=a*b))*` and `a+(?=a?b)`... `(?:a(?=a*b))*` has an UNBOUNDED lookahead body (`a*b`) yet is named as a U2 oracle case and as the subsumption sabotage witness; row 3 admits bounded bodies only -> witness unreachable? `a(?=b+c)|ab` likewise unbounded.
- Exponential state product in number of consumed-side checkers (gchk tuple)?
- Anchor map: S746_look_erasure_unrecorded (nfa.c compile_ast), S1640 kindrow_look_erase_dropped, S3355 pcrec_ast_row, S1638 path transparent, S882/S1307/S69 make_state not in the design's binding lists.
- vm-scope/size-policy landed after the subject.

## Agents
- setup end 10:40ish: main moved to e5128a7a5 (ea003384b plan [GRAPH-FORM] status, e5128a7a5 review r124 vlb5 ruled + K164/K165). No src/tests/subject change.
- critics launched ~10:45 (5, opus, background, unnamed); all returned with files complete + lanecheck DONE rc=0 (lanewatch rc=0); final replies undelivered (expected). Durations 10.6-18.5 min. simulate 5, premise 16, conform 18, readiness 17, complexity 5 = 61 findings.
- overlaps: PREMISE-4=CONFORM-7=READINESS-8; PREMISE-13=CONFORM-5; PREMISE-2=READINESS-7; PREMISE-7=READINESS-2+17; SIMULATE-4=READINESS-11; PREMISE-12=READINESS-13; PREMISE-8~READINESS-9/10; PREMISE-1~COMPLEXITY-4; PREMISE-6/14 doc. CONTRADICTION: PREMISE-10 (PR-4 fires at U2) vs CONFORM P&H (PR-4 fires at U5, consistent).
- coordinator suspicions all found by critics (unbounded witnesses: SIMULATE-4/READINESS-11; anchor gaps: READINESS-1/6; post-subject rulings: CONFORM-15/16). gchk product: COMPLEXITY-2/3.
- verifier (opus) launched ~11:10, 4.8 min, 12 items: 11 HOLD, 1 PARTLY (V2). Contradiction PREMISE-10 vs CONFORM held line resolved for PREMISE-10 (V10). lanecheck done.
- draft review.md written; critic texts + VERIFY + COMMON copied to review/. Freeze drift at hand-back: main 6460ba642, plan.md [DFA-MIN-FAST] GO (hand-mapped in draft); no src/tests/subject/rulings-record change.

## Per lens
| lens | found | verified (by V) | top severity | overlaps |
|---|---|---|---|---|
| simulate | 5 | V1, V2 | answer (reverse pass) | SIM-4=READ-11 |
| premise | 16 | V3-V10 | answer (atomic, wrap, memo, bytes, island) | with conform/readiness on A6, A8, A9, A10 |
| conform | 18 | V8, V10 | design/answer (island) | CONF-5/7 |
| readiness | 17 | V6, V9, V11 | answer-class (memo), maintenance | READ-2/7/8/9/11/13/17 |
| complexity | 5 | V12 | speed (chain minimization) | COMP-4~PREM-1 |

## Process observations
- All five critics wrote incrementally into pre-created files and passed lanecheck; final replies undelivered as expected. Critic Agent calls returned in the launch turn, so no monitoring loop was needed.
- The simulate lens's literal model of Part 3 was the round's highest-yield instrument: the reverse-pass holes were invisible to every forward/from-0 witness.
- Overlap: about 10 findings found by 2-3 lenses. PREMISE-7 vs READINESS-2/17: premise reached cited sabotage rows as "existing X already does Y" claims.
- Complexity lens calibrated its own model against today's table (34 vs 33 states): cheap and convincing.

## Proposed changes
1. Skill §4 simulate row: a design claiming SYMMETRY under direction gets the reverse machine simulated as its own case (accept value, scan rule, scan bounds) with nonzero start offsets (r126 SIMULATE-1/2).
2. Skill §4 premise row: a builder or walk REUSED on a sub-machine (body, checker, part) is grepped for reads of compile-global facts and superset (erasing) arms (r126 PREMISE-9/15/1/16).
3. Skill §5: the per-FUNCTION anchor map (row -> enclosing function) is a standard design-mode readiness kit item (r126 READINESS-1/6).
4. COMMON template: a sabotage row the subject cites is READINESS's to check; other lenses report only a false premise sentence (r126 PREMISE-7 duplicate).

## Framework notes
- Coordinator pattern held on a 364-line design against a 430-line note: setup ~25 min (copies, build, kit, anchor map), critics 11-19 min in parallel, verifier 5 min, draft ~15 min; the manager's context never saw 61 findings' raw text.
