# memfn kit — wake-up brief

Rewritten 2026-12-28 ~21:55 by the kit session on the MAC (aarch64 M1 Max, OS user `claude`), as a safety rewrite. ONE kit at a time.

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
  - EVERY brief exports TMPDIR and forbids output in the repo root or /tmp: r411 left an untracked /Users/claude/pcrec/clang in the main tree. Main has put it to the owner; do not remove it yourself.
- The owner's rules: timings in cycles or ns with the noise beside them. The owner has given a standing yes for timings after 01:00 (main queues them).

## STATE (12-28 ~21:55)
- **R-64 U1: LANDED** on origin/main (b281cb58b).
- **R-62: DELIVERED** (lane/memfn-r62 @ 794c3c778, PR #13, done line 94d84d220; every cloud kind green). Main lands it from lane/stack5 @ 66e4d9d65 (with the one-pass `^` search and K277), probably 12-29, and sends the main sha. On main, R-62's tuning §2.64 is §2.65.
- **R-66: WITHDRAWN** (D246). PR #12 is closed; lane/memfn-r66 is kept unmerged as a record.
- **R-64 U2 (the walk function, branch 1): lane/memfn-r64u2** (worktrees/r64u2), cut from 794c3c778.
  - Built at 348333ee0: movers byte 407 / utf8 120; the deny equals BASE; every cloud kind green (S5667's plant fixed to keep R-62's table referenced).
  - Code critic **r411 FILED AND RULED** (lane/memfn-r64 1b029f5b5): LAND WITH FIXES.
  - **Fix lane r64u2fix (opus) is RUNNING**: every FIX-NOW, plus ruling R-1, SLOT-1's witness (it fails to compile without the decline). It ends with cloud test, axes and mechrows S5665-S5667.
  - **THEN THE TIMING PREP, owed to main by 22:00 on 12-29** (or the next night; no hurried freeze). Commit on the branch the §7.1 rule FROZEN, the job script and its key `PRIO-kit-REST`; push; send main the sha and path. The rule takes EMIT-1's -O3 row BY NAME, and states per compiler and level whether the timed loop was vectorized (D210). The script is self-contained: its own worktree at the sha, build steps named, a raw file and a last line `VERDICT ...` under the temp root's scratch/, the wall time in its header, pass patterns from real output. Main dry-runs it and queues it not-before 01:05. The objdump census command is in docs/dev/lanes/r64u2_report.md (OWED).
  - After R-62's main sha: rebase U2 (main gives the rebase a short look), renumber the tuning cites 2.64 -> 2.65, then deliver U2 (PR, done line).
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
