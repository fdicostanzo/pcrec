# r201 crit-u3fixd2 coordinator process record

## Freeze (12:34-12:55, 2026-12-09)
- Subject: docs/design/checkers.md REVISION 12.1 at 8e212cb9a74a (lane/u3fixd2 tip rev-parsed 7ab6d4515e89 = +report commit). Previous reviewed: REVISION 12 at f70e30c3c (lane/u3fixd). Diff rev12->12.1 shipped (R/subject/diff_rev12_to_12.1.diff, 244 lines).
- Build tree: lane/k182fix 987aaf1b2 (rev-parsed). Review worktree worktrees/crit-u3fixd2 at 987aaf1b2, `nice make -j2` rc=0 (~1 min).
- main HEAD at freeze: baa8a049c. decisions.md last change on main 5ffdd98e5 (D207); plan.md baa8a049c. D206 addendum 4 exists on lane/u3fixd2 only (8e212cb9a).
- FREEZE NOTE: Manager R-2 (floor-source x1.044; WINDOW_RESEED cost row; sibling count ten) has its only record in the denied rulings file; quoted from the launch prompt. Subject's acceptance text says "Floor source: manager to confirm" -> R-2 settles it after the subject commit (hand-mapping to the ruling lens).
- Evidence re-run at review tree (diffed outputs): F-1 plt_census (rows 17+ with --features all): IDENTICAL; F-2 fresh_fact (driver loop reconstructed from fact_list.tsv; no script ships the loop): IDENTICAL; F-3 hazard.txt: IDENTICAL; F-4 primed_cond.txt: IDENTICAL.
- Kit: run.sh (first match vs libpcre2), run_all.sh (find-all with the artifact iterator vs libpcre2 /g), oracle, oracle_all, anchor_map_src.tsv (0 STALE).

## Agents
- 12:58 launch soundB (opus), fixind (opus), ready (opus); synchronous parallel (no background mode available); budget 2,000 compiles
- critics returned 13:00 (soundB 21m, fixind 13m, ready 16m): all files complete, .done present; final replies undeliverable (expected)
- 13:01 verifier (opus) launched over 8 items; returned 13:06 (5.5 min), 13 compiles. 6 HOLD, V-4: READY-6 REFUTED, READY-7 PARTLY (readiness critic read the entry pre-check byte as the NEXT row's start byte); coordinator re-read req_start_set/req_landmark_admits (emit_dfa.c:9955-10018): verifier right.
- Coordinator inline: SOUNDB-3's "every primed K<0 artifact fails to compile" REFUTED by the subject's own DELETED item (line 1463 rewrites pf_emit_handoff's internal error); its comment-sentence half folded into READY-4.
- Freeze drift at hand-back (13:08): none (main baa8a049c, k182fix 987aaf1b2, u3fixd2 7ab6d4515 unchanged; decisions/plan/src unchanged).
- Compiles: soundB ~980, ready ~110, fixind 25, verifier 13 = ~1,130 of 2,000.
- Time to draft: setup 12:34-12:38 (build ~1 min, evidence re-runs <2 min), critics 22 min, verify 5.5 min, draft ~10 min.

## Process observations
- Overlaps: the fourth reader (pf_emit_ofs_land) found by soundness (prototype) AND fix-induced (reading); 3d-D's accept-skip premise by fix-induced AND readiness; the check_entries kept-name clash by readiness (mechanism) AND fix-induced (as the enc.c family). Three overlaps on three critics: the briefs' split (rule soundness / additions / per-unit readiness) still let the code read reach the same sites; acceptable for a light round.
- The readiness lens's one wrong claim (READY-6/READY-7 admission) came from reading the m input off the emitted stamps instead of the admission code; the verifier caught it by reading `req_start_set`. A selection claim ("row X is/is not admitted on cell Y") must cite the admission's inputs from the code.
- No background agent mode in this harness: the coordinator waited synchronously; it cost nothing here (the round fit in 35 min).
- Lens table: 3 opus critics were right-sized for a 244-line diff; the acceptance sub-part fitted fix-induced well (M-1 is a fix).

## Proposed changes
1. Skill §4 soundness row, append: "When the subject's rule lives in a SHARED emitted body (one reseed/landing body called by several rows), the prototype is run in EVERY loop shape that body is emitted into (plain order, view/by-class order, scan-edge entry), not only the shape of the subject's witness (r201 SOUNDB-1: the accept re-test was right on plain-order loops and read the end-of-subject bit on view loops)."
2. Skill §4 fix-induced row, append: "For a fix that names a PREDICATE's readers, grep the predicate's NAME over src/ and classify every hit; a reader list built from call sites misses a guard inside a callee (r201 FIXIND-1/SOUNDB-2: `pf_emit_ofs_land`'s own `pcrec_dfa_needs_seed`)."
3. COMMON template, add: "A claim that a row IS or IS NOT admitted on a cell cites the admission function's inputs from the code (file:line), never from stamps alone (r201 READY-6/7, refuted: the NEXT row's start byte is not the entry pre-check's byte)."

## Framework notes
- The coordinator pattern held on a light re-check: blind critics re-found r199-class defects in the FIX text itself (fix-induced), and a short opus verifier settled the one critic disagreement with code.
