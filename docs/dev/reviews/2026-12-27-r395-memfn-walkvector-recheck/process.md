# r395 process record (coordinator)

## Timeline (EST, 2026-12-26/27)
- 23:49 freeze. Subject cac03afbe on lane/memfn-r64 @ cb806fa9b. origin/main 40db0b691; loopmend a7144654c. Round dir was absent (fresh).
- 23:49-23:50 review worktree added and built (`nice make -s -j2 CC=gcc-16`). About 1 min; rc 0.
- 23:51-23:55 evidence re-run (`.coord/rerun.sh`): premise, vfind2 (15 builds), a1_census, bytes_per_call/summary. All REPRODUCED.
- Denied files deleted from the review tree: lane reports and rulings, every *_deliver.txt, and the kit ledger (journal/responses/wake).
- Anchor map over the moved functions and files: 50 rows. The first try failed because zsh did not word-split $T; it was re-run with explicit args.
- About 23:56: 5 critics launched in one message (opus, background, unnamed).
- lanecheck pass times (UTC): ruling 05:04:55, aggregation 05:07:39, ready-u3 05:06:38, ready-u1 05:14:12, ready-u2 05:14:44.
- Agent durations: ruling 12.2 min, aggregation 13.1, ready-u1 10.1, ready-u2 20.3, ready-u3 19.9. All five returned inside the launch turn. No resend, no nudge, no stall.
- 00:16 inline verification (about 20 line reads, 2 compiles). Freeze-drift check after `git fetch`: lane moved by a ledger-only commit (00a877733). No drift.
- Draft written at about 00:25.

## Per lens
| lens | findings | verified | severity | overlaps |
|---|---|---|---|---|
| ruling | RULING-1..10 + ruling table | all HOLD by record lines | design (process) x4, doc x5, maintenance x1 | none (sole quote verifier) |
| aggregation | AGG-1..8, AGG-9 (a-e) NOTED | key cites HOLD | design | AGG-1 = READY-U1-1 (R2); AGG-2 ~ READY-U3-4/-6 (R4); AGG-9(b) = READY-U3-3 (R9) |
| ready-u1 | READY-U1-1..7 | -1, -3 HOLD inline | design, maintenance | -6 = READY-U3-9 (R19) |
| ready-u2 | READY-U2-1..6 | -1, -2 HOLD inline (plus 1 compile) | maintenance, doc/contract | -5 = READY-U3-2 (R21) |
| ready-u3 | READY-U3-1..10 | -5, -7, -8, -9 HOLD inline | one answer-if-folded (-5); check design | see above |

## Inline verification calls (no verifier agent)
`sed -n` at cb806fa9b:
- vany.c:16-18
- kit.h:1037-1038
- ofsskip.c:525-535
- run_g2_any.py:282
- g2_win_gen.c:1898-1904
- run_g2_win.sh:105 (grep)
- registry.md
- window.h:448
- span_vector_identity.py:60-62
- run_axes.sh:1376-1383
- simd_floor_check.py:258-262, :442-446, :520-552
- decisions.md:9106
- loopmend_rule.md:21 (a7144654c)
- generic.c:113-114
- window_ren.c:55-63
- R/a1/h33/p.off.c:70-80

Compile: `--memfn=no-span-vector '\d{30}'`; the B-walk loop is still present (1 hit, Pattern header checked).

Every finding checked HOLDS. No REFUTED verdict needed a re-run.

## Brief confusions / delivery
- None reported. Every findings file was complete with CRITIC COMPLETE, and every lanecheck passed (the `.done` seals are in RD).
- STATUS said bytes_per_call was RUNNING when the critics launched. The run finished at 23:54:58, before most critics needed it, but the STATUS line was updated only at 00:16. ready-u3 cited the committed Tables, which are byte-identical, so nothing was lost. Lesson: update STATUS in the job script itself, as the skill says (r256).
- No blinding leaks noticed. The kit's ledger commit landed mid-round (00a877733, denied files only).

## Process observations
- One readiness critic per unit again gave clean per-unit verdicts in 10-20 minutes. The U3 critic, as the sole plant owner, built a real-artifact splice kit from r390's (30 artifacts plus a candidate-terms harness) and produced the round's one answer-level shape (READY-U3-5). Reusing r390's splice kit (pointed to in COMMON) saved it the build.
- The aggregation and ready-u1 lenses found the same root (R2) from two sides: aggregation from neon_v.md §4.8's general form, ready-u1 from the columns. The overlap was useful, not waste: each gave half of the fix (table/owner/walk against member x column NULL rule).
- The ruling lens's "ruling table" was again the most usable output for the manager. Three items go to main.
- The complexity lens was rightly unstaffed (no new loop over a user-sized quantity).
- The PAUSE window (01:30-02:00) was never reached: the round finished before 00:30.

## Proposed changes
1. **Skill §4 readiness row** (motivated by R1 / READY-U3-5): add "A guard the design calls ONE guard is checked per CLAUSE: a line `A || B` gets a plant for each clause alone and the population where each is load-bearing (r395 R1: `C + d >= N` at d > 0 with search_from = N; the design planted only `B`)."
2. **Skill §4 readiness row** (motivated by R2): "A unit that 'builds the general form first' over existing members: the brief asks for the MEMBER x COLUMN table (each member's value or NULL per column, and the ONE walker per member). A row type shared by per-member arrays is not one relation (r395 R2: found by two lenses)."
3. **Skill §3, design mode** (motivated by R13): "A design that moves emitted text from a site's USE sink into its DEFINE sink: grep the kit's G2 generators and floors for `strstr` readers of each sink's text (r395 R13: `ef_walk` read the use text; its floor went red by construction)."
4. **COMMON template:** the coordinator's evidence job writes each verdict into STATUS itself, rather than the coordinator editing STATUS later (repeats r256's lesson; this round edited by hand and was late once).

## Framework notes
- A five-critic re-check of a 420-line design: about 20 minutes from launch to the last critic, and about 40 minutes freeze to draft. The coordinator's context stayed small because critics delivered files and verification was inline reads.
- Reusing the previous round's kit across a re-check (r390's splice kit) is a cheap pattern worth naming in §5: the previous round dir survives its worktree's pruning.
