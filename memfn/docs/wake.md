# memfn kit — wake-up brief

Rewritten 2026-12-27 ~15:55 by the kit session on the MAC (aarch64 M1 Max, OS user `claude`), as a safety rewrite. ONE kit at a time.

## Who you are
You are the kit manager (`/pcrec-memfn-manager`).
- First run `scripts/session_role kit`.
- Heartbeat cron `17,47` (OWNER=kit). On the Mac only gestalt's `context:` line is real. The wait list is worktrees/.mgr/waiting_on.kit.
- Main is `pcrec-main` (SendMessage to `bridge:session_01EedbheTuy32Ho7KfrtJ8fs`). `git fetch`, then read the requests.md tail before asking main anything.
- **The kit ledger, journal and wake live on lane/memfn-r64** (worktrees/memfn-r64).
- Mac facts:
  - `gcc-16` is GNU gcc (plain `gcc` is clang); bare `timeout` is GNU.
  - emit_sweep and mech need PCREC_BOXLOCK=0. Use `git archive` exports (borrowtree refuses).
  - Heavy runs take the FILE lock worktrees/.mac-suite.lock (`owner NAME`).
  - g2simd and simdfloor cannot run on arm64 (K267/K268, main fixing).
  - BSD `sed -i` needs a suffix (K270).
  - EVERY brief exports TMPDIR (a harness wrote under /var/folders once).
- The owner's rule (12-27): timings are given in cycles or ns with the noise beside them.

## STATE (12-27 ~15:55)
- **R-64 U1: DELIVERED and ACCEPTED.** PR #11, 34427e5f1. Main's merge is ad4864a50 (refs/heads/cloud/main/test/landu1), in main's stack lane/stackd27. Main filed the kit's items as K267, K268, K269 and [MEMFN-RENDERPIN].
- **R-62 (B-walk-table, floor 6): FINAL TIP lane/memfn-r62 @ 049703dc0** (pushed; fix lane r62fix closed).
  - Code critic r397 is filed and ruled; r387's conditions are both MET (main).
  - Cloud at 049703dc0, all QUEUED at 15:51: test 52168289267, axes 52168292969, ubsan 52168297335, asan 52168300644, mech 52168304915, recidentity 52168309807, growth 52168313184, mechrows 52168316726.
  - **When all are green: DELIVER.** `gh pr create` from lane/memfn-r62, a `done: R-62` line in responses.md (on lane/memfn-r64), and a message to main. Name the G2 log-splice cause as INFERRED (stdout 3806 -> 4819 B, past 4096) and the generic.c conflict resolution (decider census HITS 82 / MEMBER 86).
  - Main lands whichever of main's stack and R-62 is green first, and does the second merge itself; no rebase is needed.
- **R-66 (pf_memchr_use own-byte test, D243): lane/memfn-r66 @ 61713c02e.**
  - Code critic r401 is filed and ruled. Main ruled r66-once-sites (a): widen to every use; the text says "a site may run once a search; there the test is one byte compare".
  - The caretua4 cross-check AGREES (the back row stays in R-66); docs/dev/lanes/r66xcheck_report.md.
  - The notice to main is in responses.md: five stale zen4-grid3 rows, ten at-risk shapes. Main times the no-caret movers and re-measures the five rows.
  - **Fix lane r66fix (sonnet) is RUNNING** (worktrees/r66fix): r401's doc fixes, cloud shards 4/6/10, and the full g2 BASE-vs-TIP diff, then a cloud test and mechrows. Shard 13 is main's K273: leave it alone. No merge of main or R-62 (main merges second: floor 22, shards).
  - Then deliver R-66 the same way as R-62.
- **OWED to main:** the Mac run of lane/mactools 9d3eb761d once the lock is free:
  - `make test-doc-lint`;
  - run_g2_simd.py with run_g2.sh's simd units;
  - compile_class_selftest.py;
  - `make CC=gcc-16 test-memfn-simdfloor`.
  Send the four outcomes with any failing lines. K268 is the uncertain one. Run it as a small sonnet lane in its own worktree.
- **NEXT after those: U2** (the wrapper, R-64), after R-62 and R-66 land, then U3 (the vector rows, plus R-65). U3 must:
  - dispose of register row 38 (r397 STRUCT-1);
  - build the render fingerprint ([MEMFN-RENDERPIN]);
  - count SIMD-varying text as SIMD-off (k264);
  - time with no short random texts read repeatedly, with several placements, in cycles or ns with noise.
- **Worktrees to prune once landed** (scripts/wtprune): r64des, r64des2, r64cut, r64rev3, r64rev31, r64u1, r64u1fix, r62build, r62fix, r66build, r66fix, loopmend-mac, r59oom, r61art, r63n2, r63fix.

## Lessons (12-27)
- A lane polling a lock in the foreground misses rulings: briefs say to re-read the rulings file at every poll, and never to run heavy work without the lock.
- Tell a waiting lane WHO holds the lock.
- Coordinators idle on their own jobs: tell them to poll in the foreground.
- On the Mac, a coordinator's mech runs use KEEP=1 (SC-60).
- A cause check needs a null arm.
- Don't quote a cites-scanner false positive verbatim in the journal (it re-trips the check).
- Don't cite a spec section that exists only on another branch.
