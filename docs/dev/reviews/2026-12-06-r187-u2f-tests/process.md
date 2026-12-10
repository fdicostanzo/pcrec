# r187 u2f-tests process record
- setup start 2026-12-06 20:52:55; SUBJECT 08cc6ed53, lane BASE 37d630cd5, main at freeze 1087f49cc (decisions/plan last touched d7e26f1ff, ancestor).
- review tree built unlocked nice make -j2, rc 0 (~1 min). Denied lane files deleted from the review tree (11 *u2f* files incl. u2fix/u2ftri/bsu2fix/gfu2fix by glob, over-deny).
- Box: launched ~20:55, inside the owner's 20:00-01:00 hold; launcher ordered the round. Kept generator runs at -j4 (cap 8) in COMMON.
- kit verified: P6 full 0 red; engine-swap plant -> 21 red exit 1. Note: P7-ucp lever is '?' (engine not checked).
- coordinator pre-notes (blind to critics): run script mktemp uses TMPDIR (tmpdir.sh exports it -> fine); gen.py SCR default hard-codes /var/tmp/pcrec-pcrec/scratch/u2fd27 and falls back to tempfile.mkdtemp(); test-checkers-d27 absent from the .PHONY list at Makefile ~2427 where test-subst-d27 is present; launcher brief said measured_test.tsv was touched — the diff does not touch it; gen.py:112-113 unexpected refusal gets a note but ok stays True; gen.py:128 'both error' acceptance; P9 size-band give-up acceptance; lib.P2 never checks the libpcre2 version.
- critics launched ~21:00 together (opus checkadequacy, sonnet wiring, sonnet extract), background unnamed; all three returned in the launch turn: extract 5.3 min/19 tools, checkadequacy 9.6 min/35 tools, wiring 13.5 min/38 tools. All files complete with CRITIC COMPLETE; all final replies "not delivered" (expected).
- findings: CHECK 8 (7 CONFIRMED, 1 SUSPECTED), WIRE 10, EXTRACT 7 (some multi-part). Overlaps: unpromised-refusal/broken-compile-on-'?' found by all three (CHECK-1, WIRE-6, EXTRACT-2); default engine ungated by two (CHECK-3, EXTRACT-1); P1 stale files by two (CHECK-4, EXTRACT-7 last bullet); crash handling by two (CHECK-7, WIRE-4).
- verification inline (no verifier agent): re-ran plants factall/refuseprop/p1stale -> SILENT as claimed; ran tt9_audit function read-only on the review tree -> "UNLISTED tests/checkers_d27/run_checkers_d27.sh" (WIRE-5 HOLDS: make test-codegen red on the branch); libpcre2 on (?<=é)x / éx no UTF -> rc 1 [2,3) vs extract §3.3 row "nomatch" (EXTRACT-5 HOLDS). Quoted cases.py:225 dfl="?" (CHECK-3/EXTRACT-1). Critics' lib.py line numbers were off by ~20 (run_subjects is lib.py:111-122); corrected in the draft.
- coordinator pre-notes: all caught by critics (.PHONY = WIRE-1, version = WIRE-2, SCR path = WIRE-3, gen.py:112 = CHECK-1, both-error = EXTRACT-6 (fired 0 times per CHECK)); the launcher's "measured_test.tsv" wiring claim is false (file not touched) — a FREEZE NOTE, not a finding (shard row honestly ESTIMATE).
- freeze drift: none (main, decisions/plan, extract unchanged at hand-back).

## Process observations
- The fake-build wrapper kit (mkplant.sh: real binary + sed on the emitted C/stderr/exit code) made a harness-only subject pluggable with zero rebuilds; checkadequacy ran 17 plants in under 10 min. It generalises to every generator-style test section.
- Three lenses converged on the same top defect from three sides (acceptance rule, population count, promise coverage). For a LIGHT round on a spec-first test generator, two lenses (check adequacy + wiring) would have found every code finding; the extract lens added the extract-text defect (EXTRACT-5) and the coverage gaps (EXTRACT-3/4) no other lens could.
- Nobody was told to run the repo's OTHER audits over the new files (TT-9 san manifest); the wiring critic found it by curiosity. WIRE-5 would have gone red on the lane's own make test.

## Proposed changes
- Skill §4 lens table, check adequacy row, add: "For a NEW TEST SECTION or runner script, run every tree-wide audit that enumerates tests (tt9_audit's run_*.sh manifest, check_shards, .PHONY/section lists the sibling is on) against the review tree, read-only (r187 WIRE-5: an unlisted run_*.sh reddens test-codegen)."
- COMMON template, code mode for a harness-only subject: ship a fake-build plant wrapper (real binary + transform of output/stderr/exit) instead of compiler plants (r187: 17 plants, 0 builds).
- Lens table, check adequacy: "for an expectation of 'not checked' ('?', None, info), plant the BROKEN outcome (refusal, crash, timeout, compile failure) on those cells and count the population that silently drops (r187 CHECK-1/WIRE-6: half the P2 answer cells vanished green)."

## Framework notes
- Coordinator-built kit + pre-created files + inline verification: setup ~12 min, critics 5-14 min, draft ~15 min. Inline verification was enough because every CONFIRMED finding carried a plant re-runnable in seconds.
- hand-back 2026-12-06 21:11:38; worktree pruned
