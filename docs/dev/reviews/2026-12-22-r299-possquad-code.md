# r299: the possessive-loop pass reads the pattern once (K206, K210), code round

STATUS: RULED 2026-12-22 (manager); FIX-NOW items to lane possquadfix. SUBJECT: lane/possquad 7de1957d7. BASE: 62eb9066f (the lane's parent). Main at the freeze: 38c9b5efa; main moved to 501b421f3 during the round, decisions.md and plan.md unchanged.
Critic texts and the candidate: the directory 2026-12-22-r299-possquad-code/ (fix_candidate.txt is C, evidence only).

## Verdict

No wrong verdict and no wrong answer found. The replaced pass was built beside the new one and compared on every compile: 0 differences on the corpus (6,650 cells in each of four modes), on 19,100 generated patterns, and 669,794 answers of the new pass agree with libpcre2. No byte, message or status moves on the corpus. K206 and K210 are really linear now (K210 at 4,000 calls: 66.5 to 1.3 G instructions; K206 at 240 levels: 342 to 0.30 G).
But the change makes one shape about 7 times SLOWER than before (F1), two siblings of K206 remain in the same file (F2, F3), the new limit can be reached at default settings and can then refuse a pattern that compiled (F4), and the tests miss many edges of the new code, each a lost match when broken (F5 to F7). May land after a fix lane.

## Lenses

| lens | model | question | why chosen | found |
|---|---|---|---|---|
| SOUND | opus | is any verdict wrong or different from BASE | a wrong "possessive" changes answers | F4 |
| COST | opus | bound of each loop, measured by doubling | the promise is about growth; the owner's standing item | F1, F2, F3, F4, F8, F9, F13 |
| CHECKS | opus | can each check fail for its stated reason, and what does none see | 11 sabotage rows, two new test sections | F5, F6, F7, F8 |
| FORM (general form, house rules, contract, stack) | sonnet | is it the general form; does the rest of the tree still tell the truth | bug fix with siblings, a new limit | F10, F11, F12, F13, F14 |

## Findings

"Re-run" = the coordinator repeated it on the frozen trees. "Candidate" = a private build with the four small code changes of F1, F2, F3 and F8 (`fix_candidate.txt` in the round dir, 47 lines added). It agrees with BASE's pass on the corpus in two modes and on 5,500 generated patterns: 0 differences. It is evidence, not finished code.

| id | from | what | severity | proposed |
|---|---|---|---|---|
| F1 | COST-5 | A REGRESSION. `gk_link` now reads the successors before it asks whether there is any predecessor, so an item with no position (`\b`) costs up to 256 set reads at each level, where BASE spent none. 240 levels of `(?:..)?` around n `\b` and 120 two-byte branches: n = 16,000 in a DEFINE (34 KB), 1.0 s on BASE, 7.5 s on SUBJECT, 0.4 s with the candidate. A 3,084-character pattern that is emitted at default limits: 0.06 / 0.19 / 0.02 s. The critic's own shape showed x1.58; mine x7.4. Re-run | speed | FIX-NOW, one line (return when `lasts` is empty), with a cell in section 1h |
| F2 | COST-2 | `ps_node` sums an item with gates again at every level: depth x gates squared. 240 levels around 1,000 / 2,000 / 4,000 different lookbehinds (17 to 66 KB, accepted at default limits): 4.7 / 18.7 / 75.5 G on SUBJECT, 6.9 / 17.6 / 61.5 G on BASE, 0.4 / 0.7 / 1.7 G with the candidate. The new limit bounds the list, not this product; the critic measured 8.5 s in the pass. NOTES.md's "nodes times nesting depth" is untrue for it. Re-run | speed | FIX-NOW: K206's own defect (work repeated per enclosing loop) in the same file. Candidate: keep a group's or loop's summary by node. A nested-gates cell in section 1h |
| F3 | COST-3 | a caseless backreference's fold is computed again at every level. `(?i)(k)` and 1,000 / 2,000 `\1` under 240 levels, `-e utf8 --ucp`: 27 / 54 G on SUBJECT (54 / 108 on BASE), 0.16 / 0.30 G with the candidate. The step counter does not see it. Re-run | speed; pre-existing, halved by this change | FIX-NOW: same class, same file. Candidate: keep the folded set beside each group's set |
| F4 | SOUND-1, COST-1 (and the coordinator before launch) | the new limit binds at DEFAULT size limits, because gates in a group that is never emitted (`(?:...){0}`, DEFINE) still count. Three texts say it cannot: the limits.def row, the gate-list comment, and, by leaving it out, the promise "same answer, more work". Consequences seen at 4,097 to 4,200 gates: a loop keeps its frames; 380 such loops are REFUSED for size (BASE accepts); an atomic group is not removed, so the pattern moves from the DFA to the VM, and `--engine=dfa` is refused. The cost at the limit is about 35 ms on one loop. Answers held. All re-run | doc, and a refusal on patterns over 56 KB | FIX-NOW for the texts (limits.def, the comment, the spec sentence of F10, the K206 entry if it repeats the claim). Keep 4,096. Reading a `{0}` body as empty moves verdicts: PLAN |
| F5 | CHECKS-1 | S4972 and S4974 name `possdiff`, but that suite never runs run_possessify_tests.sh, whose section 12 is their detector. S4974 moves none of 335 strings of the suite's files, so the row will come out UNDETECTED. S4972 is caught by one manifest row, not by the check it names. Section 12 does see both. Re-run (the matrix's arm read, both plants compared) | tests | FIX-NOW: a mech arm that runs that script, both rows moved to it with a reach line; S1156 cites the same script |
| F6 | CHECKS-2, 3, 4 | parts of the new code no check sees, each losing a match when broken: half of the overlap test in `gk_link`; the ENCL cell of the call contexts (both places); nested groups; the restore after an atomic group; `(?R)` through a call; every gate-list step (`gu`, the join, the key's function, the kept list); the ANSWER past the new limit. 13 plants, 11 witness patterns, table in CHECKS.md. All 13 re-run: libpcre2 or, past the limit, BASE agrees with SUBJECT, the plant answers no match (one: a shorter match) | tests, answer class | FIX-NOW: the witnesses into k206, k210 and section 11's list; a no-possessive check at 4,200 gates; rows for the overlap half, the ENCL edge, the atomic restore and the wide arm |
| F7 | CHECKS-5, 6 | the last block of k210.rxt cannot fail: its call stands directly before `a+`. A repaired pattern goes red under S4973 and S587 (re-run). Seven more plants lose only a mark or a stamp unseen | tests | FIX-NOW for the block; the seven as section 12 patterns with an exact mark count |
| F8 | COST-4, 6, CHECKS-7 | the step counter leaves out FIRST, the fold of F3, class intervals and `cc_solve`; its comment names only FIRST and gives wrong figures for the unfixed code (2,297 and 18.8 steps a node were measured, "34 and 28" are written). An atomic nest is not covered. `cls_polarity` walks a wide class to its end after the gate's set is used up: 8% of the compile at 1,000 loops x 1,000 gates under ucp, gone with a one-line stop. Profile re-run; the critic's 4.7 s at 2,000 x 2,000 was not | tests, speed | FIX-NOW: count frames in `first_eval` and edges in `cc_solve`, correct the comment, an atomic nest cell, the one-line stop |
| F9 | coordinator | K165 is K210's defect under an older number and is still OPEN on the branch ("Left OPEN for the TIME"). Its ring of 1,000 / 2,000 / 4,000 calls: 4.7 / 18.0 / 70.7 G on BASE, 0.32 / 0.63 / 1.26 G on SUBJECT. K161 (possessive and star nests, 26 s at depth 250) reads 0.18 G on BASE already with my spelling of the nest | doc | FIX-NOW: close K165 here. K161: NOTED, main re-runs its own repro before closing it |
| F10 | FORM-3 | no spec line for the new limit: tuning.md 2.44 p1 says the gates are valued, with no bound (D80). No abi event is needed. Read by the coordinator | doc | FIX-NOW: one sentence, with F4's consequences |
| F11 | FORM-4, 5 | texts that still describe the fixpoint: atomic.c, internal.h at `pcrec_revdet`, run_atomic_diff.sh, poss_arms.md (three places). `pss_verdict`'s comment says it writes nothing but `P->hard`; it also writes the summaries, the position scratch and the step count. Four of the sites checked by grep | doc | FIX-NOW |
| F12 | FORM-1 | outside this change: resolving a chain of n definitions in a .rxt file is about cubic in time and memory (rxt_compose.c, `rc_derived_id` called for every definition at every lookup). n = 400 / 800: 0.33 / 2.5 s, 175 / 1,338 MB, same on BASE; the critic saw 28 s and 10.8 GB at 1,600 (47 KB of text). Re-run to 800 | speed, memory; pre-existing | a new K entry (D203), own fix lane |
| F13 | FORM-2, COST-7 | `--emit-ir` only: one survey of the whole tree per callout site, and one read of the whole continuation per loop; both quadratic, both in BASE. The first now also takes more memory: 1,280 MB against 774 at 1,600 callouts (re-run, raised limits) | speed, memory of a listing | NOTED, with a sentence at each site |
| F14 | FORM-6, 7, 8 | "is this node a gate" is spelled twice and `flat` is right only while both agree; register row 5 (kind defaults as a column) fires on the touched switches | maintenance | the shared predicate: FIX-NOW, two lines. Row 5: one line in the lane's report or the register |

Unlocks, no action now: one bottom-up record per node (FIRST, nullable, holds a gate, automaton fails) would replace `hard`, `flat` and the memo of F2; trigger: register row 4 or the next reader of FIRST. Settling backreference sets over `pcrec_scc` would answer cycles exactly and retire the depth limit of 64; trigger: a real pattern that loses a possessive loop to it.

## Probed and held

- Reading: `P->hard`, every restore of `P->dep`, every reader of a follow also joins ENCL, `gk_link` as one union, gate cells never written after linking, the order-dependent memo, both survey callers' use of order (SOUND; the coordinator read the same places first and found the same).
- Corpus, BASE against SUBJECT: C text, stderr and rc at the default engine and the VM, and the VM listing: 0 movers of 6,650 each.
- Old pass beside new, corpus: VM, default, utf8, utf8 with ucp: 0 differences; 1,272 to 1,468 patterns per VM mode hold a possessive loop.
- The limit compiled down to 2: 265,946 answers, 0 wrong.
- Limits of that evidence: random patterns rarely reach the call-context edges (S4975 only by a hand pattern); `(?|` is not built, so duplicate group numbers were read, not run; few answer runs needed arm B.
- C stack: `pss_rep` 208 to 256 bytes a level, `pss_atomic` 144 to 240; the smallest compile stack over 11 nests of depth 250 is unchanged for 10 and stays under half the budget.
- All 35 cases of the two new .rxt files agree with libpcre2. The cloud shard list holds every row. S4971, S4973, S4975 to S4980 and S587 are detected by the check they name (hand replay, not a mech run).

## Landing note

The branch conflicts with main 501b421f3 in 8 files, all tests, pins or known_issues.md (`git merge-tree`). Main has not touched possessify.c, select_engine.c or limits.def since BASE.

## By-id completeness

SOUND-1 F4. COST-1 F4, 2 F2, 3 F3, 4 F8, 5 F1, 6 F8, 7 F13. CHECKS-1 F5, 2 to 4 F6, 5 and 6 F7, 7 F8. FORM-1 F12, 2 F13, 3 F10, 4 and 5 F11, 6 to 8 F14.
COST also names a slow compile outside the pass (`pcrec_clskit_partition`, 2,510 characters, 8.7 s before a refusal), not re-run: main compares it with K212 before filing.

## Lessons for the guide

- A loop turned inside out must keep the old early exit: BASE did nothing for an empty outer set, the rewrite reads the inner one first.
- "Nothing within the limits reaches this" has to count what is written but never emitted.
- A new edge kind needs a witness per edge: no block of k210.rxt tests ENCL, one of the three cells.

## Rulings (manager, 2026-12-22)

Every proposed disposition is accepted. FIX-NOW: F1 to F8, F10, F11, F14's shared predicate, F9 (close K165; K161 only after its own repro is run again on the fixed branch).

- F1: the review is held on it. No shape compiles slower than BASE by more than x1.05 in instructions on the round's families, at three sizes each.
- F2, F3: taken here and not filed apart: same defect, same file (D203). The candidate is a guide; the lane judges its own shape and may keep it.
- F4: R-2's acceptance of the limit stands at 4,096, with the texts corrected. Its reason ("cannot be reached within the size limits") was wrong. A `{0}` or DEFINE body that costs a loop its verdict is a plan row candidate, not this fix.
- F12: K213, own lane.
- F13: NOTED, one sentence at each site.
- F14: the shared predicate now; register row 5 gets one line in the lane's report.
- COST's slow `pcrec_clskit_partition` compile: compared with K212 when lane classfold delivers.

Process: all four proposals accepted (briefs.md BR-15, setup_code.md SC-55, lenses_code.md, guide/critics.md). scripts/watchdog's memory and CPU sums miss a child that `timeout` put in its own process group: a tool bug, confirmed by reading (it sums `pgrp`), to its own small lane.
