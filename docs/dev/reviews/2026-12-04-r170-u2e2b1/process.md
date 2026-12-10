# process — round u2e2b1 (r170), coordinator log
- setup start 2026-12-04T17:13:29-05:00; SUBJECT d9786acc8 BASE 8fa35b0e7; main 8ca575853; rulings freeze decisions/plan at 3fdf6f7c1 (main).
- builds: subject + base clean ~1 min each (unlocked, box held by queue:260-rxtcomp2-test).
- plants: 38 SUBJECT plants (17 new + 21 re-anchored) all BUILT; 21 BASE-shape plants building; core suite on core plants (coord job).
- sweeps launched ~17:17: bs_look, lever_look (basep vs subjectp), bs_look_facts, bs_unique.
- static: start_readers PASS (9 decline sites), harness_levers PASS, m6read 1 STALE ANCHOR (S3654, known base issue).
- product_check: base 724/66, subject 791/80; core.sh subject 23/0 (26 s).
- critics launched 2026-12-04T17:19:19-05:00: identity (opus), checksnew (opus), checksmoved (opus), memstruct (opus).
- critics: launched together ~17:20 (the Agent tool ran them synchronously in one message, so the four ran in
  parallel and all returned in the launch turn); ended identity ~9.8 min, memstruct ~10.1 min, checksnew ~17.8 min,
  checksmoved ~20.4 min. All four wrote CRITIC COMPLETE and passed lanecheck (identity.done etc. present). Final
  replies all undeliverable ("ended without SubagentHandback"), as expected; files were the delivery. No resends,
  no nudges, no stalls.
- findings: identity 1 (design), checksnew 7 (design/maintenance; one dark-answer exposure CHECKSNEW-3), checksmoved
  1 (nit), memstruct 6 (maintenance; MEMSTRUCT-1 pre-existing). Overlap: MEMSTRUCT-4(ii) and IDENTITY-1 are one
  general form (merged as PLAN). No contradictions.
- verification inline (all quote/one-output claims): CHECKSNEW-1 (diff of the coordinator's core outputs S3997 vs
  S3999: exactly the two `- 0` DSET lines), -4 (lines 1631/1962/2013 + S3990/S3996 outputs), -7 (S3991 output),
  -2/-3/-5/-6 (grep/quote), CHECKSMOVED-1 (row texts BASE vs SUBJECT), MEMSTRUCT-2/-3/-1 (quotes). All HOLD.
- freeze drift: main 8ca575853 -> 4ebfe1338 during the round; plan.md 11 lines, none touching CHECKERS; subject ref
  unchanged at hand-back.
- review worktree removed with wtprune --apply --force --quiet-min 1 (it saved the deleted-report diff).
- time to draft: ~25 min after the last critic.

**Process observations:**
- KIT DEFECT (mine): plant trees are `git archive` exports, so tests/core/start_readers_check.py (`git ls-files src`)
  throws in every `kit/core.sh plant:*` run: 11-13 collateral FAIL lines in EVERY plant's core run. Two critics lost
  time detecting it and building git-free/git-initialised copies; my own blind core sweep over plants was polluted
  the same way. The u2ecode kit never ran the core suite on plants, so the gap was new with core.sh.
- The BASE-shape plant (plant:BS<ID>) for each re-anchored row made the checksmoved lens fast and precise (it compared
  deltas row by row); worth making standard for any re-anchor-heavy subject.
- Splitting check adequacy into new rows vs re-anchored rows (38 rows) kept both critics under ~20 min with no
  overlap.
- Four critics for a "light-to-normal" request: the 38-row sabotage load justified the split; identity + memstruct
  finished in ~10 min.

**Proposed changes:**
1. SKILL §3.2 (plant trees): "A plant tree built from `git archive` gets `git init -q && git add -A` (no commit
   needed for `git ls-files`) before its first check run: tests that list files through git (start_readers_check.py)
   otherwise fail collaterally in every plant (r170: 11-13 FAIL lines per plant core run)." Same for BASE archive
   trees.
2. SKILL §3.2: "For each RE-ANCHORED row, also plant the row's BASE text on the BASE tree (`plant:BS<ID>`) so a
   critic compares old and new deltas; r170 checksmoved compared 21 rows in ~20 min with it." (extends the existing
   RE-AIMED sentence to re-anchors.)
3. Lens table, check adequacy: "For a COMPOSED row, diff the composed plant's red lines against its first half's
   plant: the composed-only lines are the row's witness, and the matrix's DETECTED cannot see them (r170
   CHECKSNEW-1)." And: "a floor's enabling condition read after a loop must be a run-level fact (r170 CHECKSNEW-4)."

**Framework notes:**
- The coordinator pattern worked with synchronous critics: one message, four parallel critics, all files complete in
  ~20 min, inline verification sufficient because every finding was a quote or an existing-output claim. A verifier
  agent would have cost more than the checks (as r14 predspec12).
- The coordinator's own blind core run over all plants is a cheap cross-check (26 s each) worth keeping, provided the
  plant trees are git-initialised (proposal 1).
