freeze: SUBJECT ed307c247288da00ce12f0c54f3a6d78514a8881 BASE 9b85e4d4f361d1a2ab5e65fefea4db224c585a0a main 3a152f5d933ac1b9c994fdf498e9994badec94b6 decisions 111992e5a plan ef9493a3a Sat Dec  5 02:14:21 AM EST 2026
critics briefed 2026-12-05T02:19:11-05:00; lenses answers floor general checks structure (all opus, general-purpose, unnamed). Plants built ~3 min; REACH: S4193 prints on BOTH plant and unplanted (GATE-1 shape, told to checks lens as a fact); S4194 plant REACH prints the internal error (compile refused). product_check base vs subject output identical (792 passed).
- setup 02:14-02:19: review tree + BASE (git archive) built unlocked nice -j2 rc 0 (~4 min); kit reused from crit-u2e2b4c
  (repointed) + mx.sh (r173 memory lens's exact-size driver), pp.sh (r173b poisoned-prefix driver), poprun.sh (NEW: r172
  population runner, empty-field-safe, hex subjects; proposed in r173's process notes). Kit checks: pair.sh x3, mdrv
  basepe/subjectpe, SAN=1 mdrv, mx.sh, pp.sh clean at B / red at B=0.
- plants: 8 rows + VSRC + SAN0 + SANE built in ~3 min; verification plants VREV/VNB/VIDX ~3 min more.
- critics (all opus, general-purpose, unnamed, synchronous launch, one message): structure 6.1 min (71 tools), floor 6.6
  min (34), general 12.0 min (45), checks 15.0 min (75), answers 16.9 min (40). Every final reply undelivered (expected);
  every file complete + lanecheck .done. No resends, no nudges.
- per lens: answers 0, floor 0, general 6 (2 check FIX-NOW verified, 1 doc, 1 design PLAN verified by plant VREV, 1 unlock,
  1 doc), checks 5 (all verified; 2 by coordinator plants VNB/VIDX), structure 3 (1 remodel, 1 PLAN verified, 1 doc).
- overlaps: CHECKS-3 / STRUCTURE-1 (the triplicated spacing rule: one copy's failure, and the shared helper);
  GENERAL-6 / CHECKS-2 (gate item 8's bound and its net).
- budget: general ~912 invocations vs 600 (a 886-row lookbehind sweep); checks 20 suite runs vs 16. Disclosed by both.
- coordinator jobs: default identity 0 DIFF (crafted 30, look 1,650, unique 6,554); r172 population lever 3,360 -> 0;
  default compile cost 1.0000 x9; product_check identical. Freeze drift: none (main 3a152f5d9 throughout).
- draft 02:45.

**Process observations:**
- The two "nothing found" lenses (answers, floor) were the most expensive in cells and the cheapest in reading time; both
  produced exact, reusable instruments (floor's depth instrumenter `floor/bin/instr.pl` + `ddrv.c` measures the max read
  depth below search_from directly, a better net than poisoning).
- Every new check gap was found by EMULATING the wrong edit on emitted C, then confirmed by a coordinator plant in ~1 min
  each: the emulate-then-plant pairing worked well and kept critics from needing builds.
- r173b's fix lane shipped an ASan net (RESOLVE section) that cannot see below-subject reads (argv storage); r173b's closure
  did not catch it because its plants were all ABOVE the subject.

**Proposed changes:**
- Skill §4 check-adequacy row: "A sanitizer net for reads outside the subject: check the driver owns an EXACT-SIZE heap
  copy of the subject, and plant a one-byte under-read (r174 CHECKS-2: the RESOLVE ASan driver read argv)."
- Skill §4 check-adequacy row: "Classify a plant red through the generated-code -Werror compile as LOUD-WERROR, and check
  the row's header names that route (r174 CHECKS-1)."
- Skill §3 (code mode, a DELETION subject): "grep the test simulators (tests/core/product_check.c) for the mirror of every
  deleted emitter mechanism; brief it to the general lens (r174 GENERAL-2)."
- Run kit: adopt floor's depth instrumenter as `kit/depth.sh` (max read depth below search_from per cell).

**Framework notes:** five narrow opus critics finished in 6-17 minutes with zero resends; the coordinator's sweeps ran
during the critics' turn and three verification plants settled every SUSPECTED claim before drafting, so no verifier
agent was needed.
