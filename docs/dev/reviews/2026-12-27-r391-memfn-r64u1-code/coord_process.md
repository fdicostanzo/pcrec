# r391 memfn-r64u1-code: coordinator process record

## Freeze (05:10)
- SUBJECT df45cb0e7 (lane/r64u1 == origin/lane/r64u1, git rev-parse). BASE a36a61e9c (launcher's; = 966ccccd3 + one journal line).
- U1-only check: lane parent e48edfdb0 is an ancestor of BASE (70 base commits); merge 53913badd = merge-tree(6757f0be2, a36a61e9c) with ONE conflict (docs/dev/history/claude_md/docs__dev__lanes.md, lanes-index text). The +/- lines of `git diff e48edfdb0 6757f0be2` equal those of `git diff a36a61e9c 53913badd` exactly (diff rc 0; only hunk offsets and context differ); 53913badd..df45cb0e7 is the report + evidence only. FREEZE NOTE: no non-U1 code hunk; the diff's non-code extras are the lane report (denied), r64u1_evidence/, and two lanes-index lines.
- Rulings frozen at df45cb0e7: decisions.md D207 :10452, D239 :10892, D240 :10899; requests.md "R-64: the five items of the r395 notice" :1334. These equal lane/memfn-r64 (00232c5ff) except the denied journal/responses. main (feb75f7a4) does NOT yet carry D239/D240 or the R-64 sections (kit branch unmerged to main) — FREEZE NOTE, not drift. The kit manager's r396 rulings (AGG-1, AGG-3, R6) are recorded in walk_vector.md rev 3.1 §3.2/§10 (H2, H6, `vector-loop-v-vany-walkers`), not as their own record beyond that and the denied responses.md: FREEZE NOTE.

## Setup
- review worktree built (gcc-16, ~3 min); BASE git archive built CLEAN in round dir (~3 min, concurrent); denied files deleted from BASE and plant trees.
- jobs.sh (suite lock taken 05:15): render diff 0/96 files (05:15, < 1 min); sweeps default 05:15-05:20, x86-64-v3 05:20-05:27, armv8-a/x86-64 after; test-memfn-g2 base/subject queued after.
- compile census (m6read --compile) base and subject, 05:15-05:29: base 3 pre-existing red (S-U11, S3912, S3602), subject 4: + S794 (`'fn_in' has no member named 'p'`): COORDINATOR FINDING (no critic reported it; CHECKS read the subject log while it was still empty).
- 23 plant trees (18 rows + S9901-S9905 per-reader), seeded build, ~5 min total at -j2, all built; plants/REACH built and run: 18 files differ, all four members.
- mech over the 23 rows (MECH_SAB_DIR) queued behind jobs.sh.
- r62build lane was running its own emit_sweep concurrently (no lock held by it when I took mine): CPU contention only.
- PAUSE: the launcher's path is .coord/PAUSE, which critics are denied; COMMON told critics to watch round-dir PAUSE. Never needed.

## Critics (launched 05:31, all four returned in the launch turn)
| lens | model | wall | tools | file | findings |
|---|---|---|---|---|---|
| emit | opus | 12.5 min | 93 | complete, lanecheck run | EMIT-1 (SUSPECTED), EMIT-2 |
| checks | opus | 10 min | 65 | complete, PENDING mech | CHECKS-1..4 |
| struct | opus | 9.8 min | 66 | complete | STRUCT-1..7 |
| par | sonnet | 1.1 min | 12 | complete | PAR-1..4 (PAR-3/4 no action) |
- Final replies: none delivered (expected); files were the delivery.
- Overlaps: CHECKS-1 = PAR-2 (renderer rc not read, vacuous PASS); PAR-1 (Only-in lines) is a sibling of the same root. CHECKS-2 rests on the coordinator's S9901-S9905.
- Blinding: no leak noticed. emit cited r64u1_evidence/sweep_tip.txt (not denied).

## Verification (inline; every CONFIRMED item is a quote claim or a one-call repro)
- EMIT-1: generic.c:151-177 + window_text.c:80-84 quoted; memfn.h:735/751 (offset lower bound only, run_len "no cap"); HOLDS by reading (kit-API inputs only).
- EMIT-2: BASE window_vform.c:294-298 closes before `if (!top) return -1`; SUBJECT levels.c:149 returns before simd_close: HOLDS.
- CHECKS-4: both regexes `^MF_FORMLV\(` quoted: HOLDS. STRUCT-1: vany.c:118/271/307, window_vform.c:265 quoted: HOLDS. STRUCT-2: `grep -rnw insn memfn/src` shows declaration/X-macro/comment only: HOLDS. STRUCT-3: kit.h fn_in, ofsskip.c:530, no offsetof assert: HOLDS. STRUCT-6: window_vform.c:378-380: HOLDS. PAR-1: run_g2_render.sh's `sed -n "s|^Files ...|p"` reads Files lines only: HOLDS.
- S794 (coordinator): the compile census line quoted; the AFTER reads `x->p->rank_n`, `x->k`: HOLDS.
- Sweeps: armv8-a 05:27-05:39, x86-64 05:39-05:45: movers 0 / asymmetric 0, self-check passed, all four arms.
- test-memfn-g2: base 05:45-06:06 rc 2, subject 06:06-06:27 rc 2; FAIL lists identical (7 lines).
- mech (23 rows): started 06:27; no row verdict at 06:37 (clean reach tree first). Handed back PENDING at ~06:40 on the launcher's nudge (do not idle; hand back if > ~60 min). The review worktree is still in use by mech (it archives the worktree's HEAD), so it was NOT removed: the launcher removes it after mech ends (`scripts/wtprune --apply --force --quiet-min 1 crit-memfn-r64u1-code`). The suite lock is held by .coord/mech.sh and released at its end.
- Time to draft: critics back 05:43; draft 05:55; results folded 06:40.

## Process observations
- The compile census found the round's only row that is dead outright (S794). No critic saw it: CHECKS read the SUBJECT log while it was still empty. The §9.1 list of `mf_lvin` rewrites named only rows whose BEFORE moved, and S794's stale text is in its AFTER.
- Coordinator jobs serialised behind one lock: sweeps ~7 min per arm, test-memfn-g2 ~21 min per side, then mech. With 4 sweeps + 2 g2 runs + mech, the hand-back waited ~1 h for jobs the critics did not need. The per-reader plants' mech verdict was the one result a finding hinged on, and it came LAST in the queue.
- All four critics finished in 1-13 min, in the launch turn; pre-created files and one kit made that possible again.
- The launcher's PAUSE path (.coord/PAUSE) is inside a dir the critics are denied.

## Proposed changes
1. Skill §3 (code mode), after the whole-ledger compile census sentence: "Post the census verdict in STATUS BEFORE launching the critics: it takes ~15 min, and a row it reds is a finding no critic sees while its log is empty (r391 COORD-1: S794's AFTER read `x->p` after `mf_lvin` moved it)." And the pcrec-manager brief template for a lane changing a struct: run `m6read_check_sab_anchors.py --compile` before delivery.
2. Skill §3: "Order coordinator jobs by what a FINDING hinges on: the mech run of per-reader or suspected plants goes FIRST, and identity sweeps after it (r391: the per-reader mech verdict landed after hand-back, behind ~1 h of sweeps and g2 runs)."
3. Launch template (§2): put the QUIET WINDOW flag at the round dir's top level (`<round>/PAUSE`), not `.coord/`, which the critics are denied.

## Framework notes
- The coordinator pattern held: four blinded critics, all complete, the overlap (CHECKS-1/PAR-2) found from two sides, verification inline. The weak point is the coordinator's own long jobs. Hand-back with a named PENDING kept the draft from waiting on a mech run that took more than an hour.
