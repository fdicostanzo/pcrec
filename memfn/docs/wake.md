# memfn kit — wake-up brief

Rewritten 2026-12-28 ~21:55, U2 section updated 12-29 ~02:55 by the kit session on the MAC (aarch64 M1 Max, OS user `claude`), as a safety rewrite. ONE kit at a time.

## Who you are
You are the kit manager (`/pcrec-memfn-manager`).
- First run `scripts/session_role kit`.
- Heartbeat cron `17,47` (OWNER=kit). On the Mac only gestalt's `context:` line is real. The wait list is worktrees/.mgr/waiting_on.kit.
- **Main is a NEW session since the 12-28 power outage.** It writes from `bridge:session_01EedbhbAh33FcqxLKuEZtEg`; ListAgents shows it as `pcrec-main [346ad7]`. The old bridge:session_01EedbheTuy32Ho7KfrtJ8fs is dead. If main goes silent, use ListAgents.
- **The kit ledger, journal and wake live on lane/memfn-r64** (worktrees/memfn-r64).
- Mac facts:
  - `gcc-16` is GNU gcc (plain `gcc` is clang); bare `timeout` is GNU.
  - emit_sweep and mech need PCREC_BOXLOCK=0. Use clean `git archive` exports (borrowtree refuses).
  - Heavy runs take the FILE lock worktrees/.mac-suite.lock (`owner NAME`).
  - g2win and simdfloor are red at base here, so a Mac matrix verdict on their rows reads ANOMALY; the cloud decides.
  - BSD `sed -i` needs a suffix.
  - EVERY brief exports TMPDIR and forbids output in the repo root or /tmp (r411 left a stray /Users/claude/pcrec/clang; deleted 12-28 on the owner's word).
- The owner's rules: timings in cycles or ns with the noise beside them. The owner has given a standing yes for timings after 01:00 (main queues them).

## STATE (12-28 ~21:55)
- **R-64 U1: LANDED** on origin/main (b281cb58b).
- **R-62: DELIVERED** (lane/memfn-r62 @ 794c3c778, PR #13, done line 94d84d220; every cloud kind green). Main lands it from lane/stack5 @ 66e4d9d65 (with the one-pass `^` search and K277), probably 12-29, and sends the main sha. On main, R-62's tuning §2.64 is §2.65.
- **R-66: WITHDRAWN** (D246). PR #12 is closed; lane/memfn-r66 is kept unmerged as a record.
- **R-64 U2 (the walk function, branch 1): lane/memfn-r64u2 @ 6ca3c31b9** (worktrees/r64u2), cut from 794c3c778.
  - The code: 2ec23723d (r411's fixes in). Every cloud kind is GREEN there (test, axes, mechrows S5665-S5667). r411 is filed and ruled.
  - **x86 TIMING DONE: VERDICT HOLD** (rule docs/dev/lanes/u2time_rule.md FROZEN at e280d2219; main's run 12-29 01:05-01:54, valid, null at most 3.3 %; evidence docs/dev/lanes/u2time_evidence/x86/).
    - Natural texts gain (gcc -O2 none 0.774 ... records 0.889). `near` 1.063 and `freq` 1.007 lose, with the worst near 1.5-1.7x.
    - Marks 1 and 2 fail in all four cells. Every x86 mover is scalar. U2 does NOT land as it is.
  - **Cause lane u2cause (opus) is RUNNING:** it reads the x86 machine code; one hypothesis per class, each with a one-change variant OFF by default and a null; a cause rule (DRAFT, the kit freezes it) and tests/memfn/timing/u2cause_job.sh (key 300-kit-u2cause, under 30 min, header like u2time's).
  - Then: FREEZE the cause rule, re-pin the job's SHA to the freeze commit, and send main the sha and path. Main runs it on the night of 12-30 at 01:05.
  - A confirmed cause leads to a new form under a NEW frozen rule with UNSEEN patterns; no exceptions picked from this run's losers. A refuted one leads to a stop or the next hypothesis.
  - The re-time after the rebase is moot until there is a new form. Rebase only after R-62's main sha.
- **OWED after R-62 lands:** one class commit so that IDENT_MEMFN holds every options.def row or names it exempt (span-loop, span-vector, span-vector-q16), held by the S5845 population check (main's ruling).
- **NEXT after U2: U3** (the vector rows, plus R-65). U3 must:
  - dispose of register row 38;
  - build the render fingerprint;
  - count SIMD-varying text as SIMD-off;
  - follow the timing rules above.
- **Worktrees to prune once landed** (scripts/wtprune): r64des*, r64cut, r64rev3*, r64u1, r64u1fix, r62build, r62fix, r62axfix, r66build, r66fix, loopmend-mac, r59oom, r61art, r63n2, r63fix; later r64u2.

## Lessons (12-27/28)
- A deny row a new unit adds goes into MEMFN_CLASS, IDENT_MEMFN with DIFFER_PINS, and the shard tables in the SAME change. run_class_population.sh (S5845) now holds the first.
- Regenerate the mech shard table at main's shape (`--shards 120 --setup 70`); the default 90 hits the 180-minute wall.
- A new test script needs a K37 bound, a TT-9 san list entry and its CLAUDE.md line.
- A plant that drops the only reader of an emitted static fails -Werror (S676, S4093, S5667): keep a dead reference.
- An always-on look needs ordinary-text figures before it is built (R-66).
- Check an at-risk shape's reach before handing it over.
- Ask a lane about a killed run; never assume.
- Review numbers are main's; a design's named number may already be taken.
