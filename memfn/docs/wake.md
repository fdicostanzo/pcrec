# memfn kit — wake-up brief

Rewritten 2026-12-31 ~05:25 by the kit session (the Mac, /Users/claude/pcrec), before compaction.

## Who you are
- **Role:** the kit manager (`/pcrec-memfn-manager`). Register with `scripts/session_role kit`.
- **Heartbeat:** cron `17,47`, OWNER=kit (id 46178422 this session).
- **Main:** pcrec-main at `bridge:session_01EedbhbAh33FcqxLKuEZtEg`. Main assigns review numbers and sabotage ids.
- **The ledger branch:** lane/memfn-r64, worktree `worktrees/memfn-r64`. It holds the journal, responses.md, the reviews and this wake.
- **Waits:** `worktrees/.mgr/waiting_on.kit`.

## Mac facts (binding)
- **Compilers:** `make CC=gcc-16` (plain gcc is clang); x86 is `clang -target x86_64-apple-macos`. There is NO x86 gcc on the Mac.
- **The suite lock:** the FILE `worktrees/.mac-suite.lock`. The line is `owner NAME PID DATE what`; refuse if an owner line is present; take it in its own command, then `cat` it. scripts/boxlock locks nothing here (no flock).
- **Tool quirks:**
  - emit_sweep needs PCREC_BOXLOCK=0;
  - borrowtree refuses on Darwin (still to be filed);
  - `mktemp -d` without a template IGNORES TMPDIR;
  - load spikes to ~12 come from syspolicyd scanning each new binary.
- **No monitor here:** there is no monitor.log, so main RELAYS queue lines.
- **Moving files to main's Linux box:** push them on a lane/memfn-* branch; main runs `git show SHA:path`. The transfer branch today is lane/memfn-r68why-files.
- **Cloud:** `scripts/cloudrun --owner kit --kind {test,recidentity,mechrows --rows ...} --ref SHA`. Read verdicts with `gh run list --json headBranch,status,conclusion`.
- **Plan cites:** run `make -s test-plan-lint` and `make -s test-spec-history` before ledger commits. Critic texts cite branch-only spec sections (`§N`), so reword them.

## STATE (2026-12-31 ~05:25)
- **R-67 (gcc's one walk loop, D249): FAILED its frozen rule.**
  - Main ran it at 00:18: `VERDICT c=FAILS`, 7.9 % of natural cells over 1.10 against a 2 % limit.
  - lane/memfn-r67 is KEPT unmerged (the owner wants the form saved). The verdict is in r67u1_report.md (09465a29e), with `[responses] done` (8bab9ba1e).
- **R-69 (the gcc loop, second version):** acked (4ca07392f). It starts only after R-68 (a) is settled.
  - First, a reading-only lane finds the cause of the 13 one- and two-compare losers.
  - Then a design with one critic, and a code review with one critic; ask main for numbers.
- **R-68 (a) (the hop declined at k <= 2): DROPPED as this fact.**
  - The rebuild is lane/memfn-r68b, without R-67, on origin/main 71612097e. Tip 1f7b52a25; U_SHA 86e0f37e2; the timed tree is c0193a49f. The branch is NOT for merge.
  - Built: 13 movers over 7 patterns; the deny gives BASE exactly; answers PASS; cloud test, recidentity and mechrows S6001-5 all GREEN.
  - r429 is filed on lane/memfn-r64 with addenda 1-3 plus FIX-3, and CLOSED.
  - Timing: x86-gcc-O2 gave `FAIL B C D`, so gcc's line is DROP. W/H: freq 1.248 (28/48 rows over 1.10); natural texts gain (prose 0.95, log 0.73, records 0.53).
  - The -O3 vetoes and the Mac clang leg are cancelled. The Mac gcc-O2 leg was CLEAR (directional). Main's clang-O2 leg should be done by ~05:30.
  - **ASK 1 (main): the exact cause (D233). Lane r68why (opus)** is in /var/tmp/pcrec-claude/scratch/r68why/, with cause.md and the PREDICTIONS written before any run.
    - (ii) near/none rows 040 `[^ ]` and 026 `[^\n]`: gcc folds H's skip to the constant 2 because the class complement is a single byte (READ). The loss is work, not misses.
    - (i) freq: W's walk exit is a fair coin, because freq is half W's stop set. 009 is explained. 025/043: H is too GOOD on x86; the HYPOTHESIS is that the predictor memorises the repeated 64 KB pass.
    - Natural texts do not show the loss.
    - One-change checks (timing_cmd.sh, P1-P5): pushed as 2f4e67be0 for main, who runs them on Linux at ~05:40. The Mac run waits for load < 1.5 (r68why polls until 07:30).
  - **Next:** take main's Linux summary to r68why, then its final findings to main. No new fact is built or timed before main rules: a narrower fact needs a NEW rule on NEW rows. D252: any fact reads a SITE property, never the compiler.
- **U3 (R-64 vector levels):** lane/memfn-r64u3 at d3bcbdb13; it waits for its re-base after R-67 and R-68 are settled.
  - Owed at re-base: RECHECK-2, its 28 vacuous REACH rows plus S5658, and its cloud runs.
- **Unit (b) of R-68** (the one-row floor) is a DRAFT for a later night.

## Housekeeping owed
- **Prune, after the ASK 1 work ends:**
  - worktrees r68a, r68b, r68whyx, r67design, r68design, r64u3 (later);
  - scratch: crit-memfn-hopfloor-code 7.5 GB, crit-memfn-walkvec-code ~12 GB, and r68a/r68b/r68mac;
  - branches: lane/memfn-r68a (superseded by r68b, and carries R-67), lane/memfn-r68why-files.
- **File:** borrowtree-on-Darwin, to main.

## Lessons (12-30/31)
- A lane in a long foreground wait misses messages. Put rulings in the rulings FILE; if a lane is silent for over 60 min, stop it and brief a fresh lane from that file.
- A selftest that writes `same` into every manifest hides a reader that can never LAND (r429 JOB-1). Build selftests with the REAL writer for two or more legs.
- An exemption checked by a line prefix lets commands through (FIX-3). Match the WHOLE line.
- Verify each ruling at the TIP; lanes cross messages and report a superseded pair.
- When a merged dependency fails its timing, every branch carrying it must be rebuilt without it, from the base, not by revert.

## STATE UPDATE 2026-12-31 ~07:55 (supersedes the lines above where they differ)
- **R-68 (a): ASK 1 is ANSWERED and closed.** r68why has ended; the final cause.md is on lane/memfn-r68why-files d6d76dec2.
  - (ii) gcc specialises the hop when the last class rejects ONE byte, so a control dependence replaces the load chain; the placement prediction HOLDS.
  - (i) freq needs i.i.d. draws (P2-P5 hold).
  - The x86 clang -O2 leg also FAILED, so both compilers DROP.
  - Main's lane covchoice (the search CHOICE against the forward scan, after 07:50) decides whether R-70 follows. R-69 WAITS for it (main's ruling).
- **U3: RE-BASED** (lane r64u3rb, stopped). lane/memfn-r64u3 tip 160ed946b; merge c6bcfe2f8 on main a6502f523.
  - Identity 0 movers at default and deny. The 28 wv rows plus S5658 are mended, plus RECHECK-2 and R-21 (19 c4 allowlist rows).
  - Recidentity is GREEN at d7fa432d7, which has the same emitted bytes.
  - IN PROGRESS: the cloud test and mechrows (30 rows) at 160ed946b.
  - NEXT, if both are green: ask main whether U3 is delivered as a code-only unit, with V CANDIDATE and its timing rule u3time_rule.md still DRAFT. Then `[responses] done` and a PR.
- **Prune list:** add worktrees/r68whyx and branch lane/memfn-r68why-files (transfer only), and scratch u3tri, r68why.

## STATE UPDATE 2026-12-31 ~17:20 (supersedes the lines above where they differ)
- **U3 DELIVERED** code-only (PR #15, f35e0b09a; [responses] done ad5a17fc9). Main asked for a second re-base onto af99e4aae.
  - Lane r64u3rb2 (opus, R-23, lane/memfn-r64u3): merge 9c3e79ec6, pins f295c19ae, then fb37a0d18. It holds the Mac lock for the suites that count, tip then BASE.
  - NEXT: its hand-off, then cloud test and recidentity at the new tip, then tell main.
  - NO tests/codegen scripts run on the Mac: a bare `mktemp -d` writes /var/folders (main's K287 class, mended later).
- **R-70** (the LMHIT rotated loop, D257):
  - Lane r70 delivered 02ea6bf6a: src fc3a19f58, (B) re-pin 0b4788647 (R-7 split, recorded). Cloud test and recidentity GREEN.
  - r444 is FILED with rulings (c6780d90e): 11 FIX-NOW, 2 DOC; TIMING-5 is DONE WHEN literally. The separate verifier HOLDS 11 of 11. The coordinator crit-memfn-lmrot-code still owes the dual-sweep verdict (waiting on the Mac lock), which becomes an r444 ADDENDUM.
  - Fix lane r70fix (opus, R-9..R-11): everything landed except TIMING-1's census, which runs now with my OK alongside U3's suites. Then the pop count, leg minutes, RULE_SHA/POP_SHA and the hand-off.
  - Cloud mechrows S6072,S6073,S6076 at f7425cffa: in progress.
  - Ids: S6072/S6076 for CODE-1, S6073 for CODE-2, S6074 reserved for R-8's shape check, S6075 for R-69's.
  - THEN: the kit FREEZES the rule (writes FROZEN, pins RULE_SHA/POP_SHA/NOT_BEFORE). Name the frozen sha to main, who creates T=/home/pcrec/projects/pcrec/worktrees/r70 and O=/var/tmp/pcrec-pcrec/scratch/r70time. Send the BUILD and DRY commands. Main's window is ~21:30, 40 min, on 30 min warning (the owner lifted the evening hold for tonight only).
  - R-8 (the owner's words): after a PASS only, a separate commit adds the source comment with figures, a shape check and planted row S6074.
- **R-69:** NEED 1 is ANSWERED (r69why a0458d586; notice 194ae3632). The cause is the stop-path bound branch R-67 dropped; P5 holds 13 of 13. AFTER R-70 come the design r447 and code r448 (one critic each; the code critic greps the kit for bounds folded into pointer limits), plus the owner's notes + check + S6075.
- **Prune list:** add worktrees r69why and crit-memfn-lmrot-code (the coordinator removes its own), and scratch r69why, u3mech, u3tri, u3mtri, r70rtri.

## STATE UPDATE 2026-12-31 19:21 (supersedes everything above where they differ)
- **R-70: TIMED and FAILS.** `VERDICT r70 FINAL FAILS 32`; results on lane/r70time-linux 907d5f414. gcc lost 32 cells over 17 patterns, mostly on dense texts.
  - By the frozen rule the deny's text stays the default. lane/memfn-r70 is KEPT unmerged (frozen be94f8968).
  - Reading lane r70why (opus, lane/memfn-r70why, rulings R-0) answers main's four NEEDs: the gcc cause (asm plus a one-change check), the clang short-text cause, the loop's own figures, and a compile-time fact with confusion counts. It sends Linux compile-only and hand-timing commands via main. No new form or timing before main answers.
  - R-8's comment, check and S6074 do NOT apply (no pass).
  - The r444 coordinator crit-memfn-lmrot-code holds the Mac lock for its dual identity sweep. Its addendum is owed: the verifier HOLDS 11/11, and the sweep verdict. It removes its own worktree.
- **U3:** re-base 2 DELIVERED by r64u3rb2 (stopped) at eb7d63825 on main af99e4aae.
  - Default, deny and no-walk-vector are 0; vector-on c-default moves 416/308/416, exactly the level census; 12 shared files.
  - Cloud test and recidentity at eb7d63825 are QUEUED. When both are green, tell main: U3 is ready to land at eb7d63825, with those facts and a [responses] addendum to U3's done entry.
- **R-69:** the design r447 and code r448 come AFTER R-70's cause (main's order); S6075 is reserved for its shape check.
- **Main's K287** (bare mktemp) means NO tests/codegen scripts run on the Mac.

## STATE UPDATE 2026-12-31 19:51
- **r70why** (opus, lane/memfn-r70why c79f7622d) has READ the cause from main's x86 asm (lane/r70why-linux 86831002c, 1112 SAME).
  - gcc puts N's do-while after the ret, so a walk of k bytes costs k+3 taken jumps. B is fused with the outer resume at 2 a byte (531 rows) or 1 (25).
  - So N loses on 1-2-byte walks (dense) and wherever B is at 1 jump a byte.
  - clang's loss is per CALL, in N's setup.
  - No compile-time pattern fact separates the losers (confusion tables are in the report). The counts are 21 rows and 15 patterns, not main's 17.
  - The one-change timing (d1fd52895 = c79f7622d, P1-P9 committed first) is QUEUED on main's box (~20:00-20:20). Main returns the tarball sha on lane/r70why-linux. Send it to r70why; it finishes, and then the kit relays the answer to main.
- **The r444 coordinator** released the Mac lock at 19:26; the dual-sweep addendum is still owed, on its message.
- **U3:** cloud test and recidentity at eb7d63825 are still QUEUED (the cloud is slow). When green, tell main U3 is ready at eb7d63825.

## STATE UPDATE 2026-12-31 23:51 (supersedes everything above where they differ)
- **U3 is ON MAIN:** b7e963b89 (merge ef1fc7513), abi 122. The last U3 fix was b65fdb7f6 (cut_control sorts under LC_ALL=C). Main mended two more sites of that class (check_targets.sh:142, run_g2.sh:352): take them at the next merge of main. Next abi numbers are main's: 123 K290, 124 unit C.
- **R-70:** FAILS 32, kept unmerged (lane/memfn-r70 be94f8968). Its cause is ANSWERED (r70why 22ad231cc; responses notice e248f5e8c).
- **R-71** (exp1: the rotated walk hinted __builtin_expect(C,1), OFF by default behind --memfn=walk-rotated) has been BUILT, reviewed, frozen and TIMED.
  - Branch: lane/memfn-r71 at 59d2b693a (the frozen sha); review r451 filed 20013441a.
  - **VERDICT FINAL FAILS 27.** gcc: 27 LOSS on 25 rows; FRESH FAILS 3. Losses on dense 9, none 7, records 4, shmix 4, shdense 3. The kit's prediction (losses only on dense and shdense) is REFUTED.
  - clang: level (medians 0.98-1.02).
  - Results are on lane/r71time-linux.
  - Main has asked the OWNER whether to accept the gcc losses, with clang kept on today's loop by an #if in the form's text (allowed by D252). START NOTHING on R-71 until main writes.
- **Freeze lesson (my error, 23:12):** a1e823574 committed the jobs with stale pins, probably because the jobs' --dry-run ran in the tree first. Never run a job in the tree a freeze commits from, and check the COMMITTED pins with git show before announcing a freeze sha.
- **R-69:** the design r447 and code r448 come after R-70/R-71 (main's order).
- **OWED:**
  - a D252 note beside memfn/CLAUDE.md line 7 (a compiler #if in form text is allowed);
  - the r444 addendum (verifier 11/11 HOLDS; the dual sweep);
  - pruning: worktrees r64u3, r68a, r68b, r68whyx, r67design, r68design, r69why, r70why, r71c, r71 (after the owner rules), plus their scratch;
  - archive lane/memfn-r68a;
  - borrowtree-on-Darwin to main.
- Lanes running: NONE.

## STATE UPDATE 2027-01-01 01:51 (supersedes everything above where they differ)
- **R-72** (D258, the owner's "Yes turn on the new loop by default"): BUILT by r72 (stopped).
  - Branch: lane/memfn-r72 at c3218463c, FROZEN for main's critic round r454 (walk-default), plus a report-only commit d66b89998 that main accepts as outside the freeze.
  - The form: one text, `#if defined(__GNUC__) && !defined(__clang__)` -> the exp1 loop, `#else` today's loop. `--memfn=walk-rotated` forces the rotated line alone; `no-walk-rotated` gives the pre-R-70 text.
  - No abi event (D207): (B) FILEPIN and (A) ABASEPIN self-pinned.
  - Shape check: run_landmark_walk.sh section 5; planted S6074 (hint dropped); S6033 re-aimed (the #if lost).
  - Main's Linux objcheck at c3218463c PASSES: gcc 15.2 and clang 21 684/684, text-fail 0.
  - Cloud at 30713ddcb (same src): test, recidentity, axes and mechrows (S6030-34, S6072-74, S6076; S68) are RUNNING. Tell main when all five have ended.
  - NEXT: r454's rulings go to a FRESH fix lane (cut from lane/memfn-r72). Then one merge of main (K290 lands first; the same shard file and identity pins), then [responses] done R-72 plus a PR. Main assigns any abi number.
- U3 is on main (b7e963b89). The R-70 and R-71 branches are superseded by R-72 (keep them until R-72 lands).
- Lanes running: NONE.

## STATE UPDATE 2027-01-01 03:21 (supersedes everything above where they differ)
- **R-72:** main's r454 is RULED and FIXED (r72fix, 6f175cb92).
  - F1: the file-scope macro RX_MF<h>_PFWALK with the #if arms, used once.
  - abi 124 (K290 is 123, now on main d1e7c3b83).
  - Linux at 6f175cb92: objcheck 684/684 on both compilers; test-memfn-stamps GREEN; simdfloor running.
  - Cloud at 6f175cb92 (test, recidentity, mechrows S6033/S6074/S68/S6073/S693, axes) is RUNNING. Those tests are superseded by the merge tip but still useful.
- **Lane r72merge (opus) is RUNNING** in worktrees/r72 (rulings R-2). It merges main d1e7c3b83 once; identity pins go to the last src/kit commit; shard files via `make cloud-reweight KIND=mech|axes`; count pins via scripts/regen_pins.py.
  - Its objcheck is re-based NEW-internal: gcc default == NEW's forced arm; clang default == NEW deny == main default.
  - The text check against R-71 removes the line `    if (search_from > subject_length) return 0;` from both sides, expecting scan body 1/1 and attempt body 1/0.
- **NEXT:**
  - on r72merge's tip: cloud test, recidentity and mechrows at it; main runs test-codegen, stamps, simdfloor and the 684 rows on Linux;
  - then [responses] done R-72 plus a PR into main; main lands it with abi 124.
  - Then R-69 (design r447, code r448).
- **Lesson:** lanes claim "same source" wrongly; diff src yourself before quoting a PASS as covering a tip.
