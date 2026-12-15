# process: r239 memfn-spans2 (arch re-check)
- start 2026-12-15 16:23:40. Subject aa09d449e (note), tip a9a38c13f (verified by rev-parse), T=bea851562.
- main HEAD at freeze: origin/main d2821e351 = T+8, no code changes (src/lib/cli/memfn/tests). decisions.md unchanged T..d2821e351.
- FREEZE DRIFT: plan.md +2 ruling lines on [FLIP-LOSSES] (flip-verify-home, flip-flag-budget) + [FLAG-DEMOTE] next line, all post-T; note rev 2 calls both OPEN. Given to RULING lens + hand map in draft.
- Reused r238's export tree (src unchanged) via symlink; sanity row '.*=.*' compiled, 4 stay0 hits.
- Suite lock (worktrees/.mac-suite.lock) held by k187b at setup; arch round runs no long job, lock NOT taken.
- Binding rows (coordinator): anchor_map over RM-1/FU-1 functions + pcrec_memfn_emit + state_acc_varies -> 12 rows, same set as the note's C17 list; the two extra functions carry 0 anchors.
- Lenses: FIXCHECK (opus, sole r238 holder), AGG (opus), RULING (opus; DIS list + owner quotes + drift), REGISTER (sonnet), FIRSTUNIT (opus; RM-1 NEW-SEAM booking).
- 16:25 all 5 critics launched (one message, background, unnamed). Final replies all undeliverable (expected); every file CRITIC COMPLETE + .done by 16:36. Durations: REGISTER 5.6 min, AGG 7.7, RULING 9.5, FIRSTUNIT 9.5, FIXCHECK 10.0. No resends, no nudges.
- Findings: FIXCHECK 11, AGG 11, RULING 14 (+ per-DIS table), REGISTER 9, FIRSTUNIT 7 = 52.
- Overlaps seen at read: attribution addendum 1 (RULING-11=FIXCHECK-5); missed D-rows (RULING-13~FIXCHECK-6); order key (RULING-4b=FIRSTUNIT-6c); reads_table (RULING-1 / FIRSTUNIT-2 / FIXCHECK F6 HOLDS row: compatible, code fact holds, booking and flipcand-difference not listed); K1 home (RULING-3 / FIXCHECK-1 / AGG-1); DIS-2 A missing in RM-1 gate (FIXCHECK-1 / FIRSTUNIT-6); H9 flags drift (RULING-14 / REGISTER-4).
- 16:37 verifier (opus) launched over 12 grouped items; VERIFY COMPLETE at 16:44 (7.1 min). Verdicts: HOLDS V2, V3 (code), V4 (code), V7, V8, V9, V11, V12; PARTLY V1 (FIRSTUNIT-1 overstated for VMSTRIDE / counted EDGE), V5 (FIXCHECK-2 quoted a stale header; conclusion holds wider), V6 (FIXCHECK-3's carve-out does not follow), V10 (REGISTER-6 wording is the guide rule's). 0 REFUTED, so no coordinator re-run of a refutation.
- Coordinator inline checks: PF_SCAN_BYTE count 16; scanedge.c cites 3; DELEG rows identical; addendum 1 text; D190 "current mask"; "BOOKED, not" source = r238 verify.md.
- 16:45 hand-back drift re-check: origin/main still d2821e351, tip still a9a38c13f; no drift since setup.
- Draft 16:50. 52 critic findings -> 47 items. Verdict READY WITH LISTED FIXES.

## Process observations
- Every critic finished in 5.6-10 min with no resend: narrow one-question briefs + pre-created files + a reused tree (0 build time) worked again.
- The previous round's review was cleanly held to FIXCHECK by putting its copies in FIXCHECK's own lens dir; the note's own `[r238 Fn]` marks still told every lens that a review existed (unavoidable; harmless).
- Overlap was low (7 pairs of 52), all between RULING and one other lens on quote/attribution items, because RULING owned owner-quote verification by COMMON but the fix-check naturally re-reads the same sentences r238 fixed.
- The ruling lens produced the round's most consequential DIS findings by the TRANSPOSED drill (unlisted differences) and by asking whether listed readings still differ.
- The coordinator did not take the Mac suite lock (held by k187b at setup): an arch round runs no long job; recorded.
- FIXCHECK quoted a stale file header as a check's rule (limits_check.sh 38-47 vs its D107 body); the verifier caught it. A critic quoting a check's rule should quote the code path that enforces it.

## Proposed changes
- Skill, lens table, ruling row: add "On a re-check of a disagreement list handed to another party, re-derive the list from the two documents (transposed) and test each listed item for readings that still give different answers (r239 G1, G9)."
- Skill, first-unit identity row: add "For a unit that moves a decision into a table every site of a class walks, list the sibling sites with the same DELEG shape and name the field that keeps the new row off them (r239 G5)."
- COMMON template: "When you cite a check's RULE, quote the code that enforces it, not the file header (r239 V5: a stale header)."

## Framework notes
- A re-check with 5 critics + 1 verifier finished setup-to-draft in ~30 min; the coordinator verified quick grep claims inline while the verifier took grouped semantic items, which kept verify.md to 12 sections for 52 findings.
- review/ copies: 3 plan.md:N cites rewritten to tags (PL14) in REGISTER.md/RULING.md copies; round-root originals untouched.
