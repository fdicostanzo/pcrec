# memfn kit — wake-up brief

Rewritten 2027-01-01 04:25 by the kit session (the Mac, /Users/claude/pcrec), before compaction.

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

## STATE (2027-01-01 15:25)
- **R-72 LANDED** (main c51bc6c0a, abi 124).
- **R-69 v1 does NOT land.** It sits at lane/memfn-r69 9bfb41d76 (Linux pins, all green). Its verdicts, as recorded: 111 (w>d) FAILS (valid), 113 (w=d=0) VOID twice. Main (R-3): those were read with an instrument that PINNED N. The mkso pad at the file top is absorbed by gcc's tight `.p2align 6`, and the __builtin_expect hint puts rx__match first (r69pl 9560f91ff). Nothing lands from them. The cloud runs were cancelled.
- **R-69 v2: the OWNER'S GO**, verbatim: "Go on trying a new thing with the loop. Time when available". abi 126 is kept. Jobs: **107-kit-r69v2build** (must END before 19:45) and **114-kit-r69v2time-gcc** (not-before 2027-01-02T01:05). After a HOLDS: main's code critic round, then the Linux pins and the cloud runs.
  - **The text is P2**, on lane **r69b**, lane/memfn-r69b: the #else walk where WT is (1), today's N loop elsewhere. P1 failed the bar on arm64 (87).
    - The P2 code is 6def6554c. The tip is 38d77fe89: the package in part, plus r69b's duplicate placements.py, which main does NOT run, plus an in-build byte move at vector-level one-arm sites.
    - **r69b does not read its inbox**; it holds the Mac lock for simdfloor/rows. Its rulings file: R-0..R-3, R-3k.
    - **THE FREEZE:** once r69b stops writing, emit all 593 rows at the frozen tip and compare them byte for byte with 6def6554c. 0 movers means main's reading stands; any mover gets its own x86 line before 107. Then send main the sha and the mover count.
  - **The bar** (no row takes more taken jumps a byte in N than in O) is read on x86 by jumps_all.py.
    - Today's N on x86: fresh69 fail 0; fresh69z fail 2 (z0098, z0101, which P2 mends).
    - P2 on arm64: 1 fail (z0090, a wt TEST row).
    - **Main's P2 run** (linux_p2_cmd.sh a2c3a7f2 from lane/memfn-r69br 3faa96825) plus smoke_place.sh plus z71_time.sh: the outputs come at about 15:45, in one message.
  - **The history loss** (main, R-3 (e), REAL): after a hit, N costs +0.5 c/B at every place, on z0071 and g0060. Main's hypothesis: N's taken branch is the BYTE test, O's the END test. r69br built the tk column (END/BYTE) and the one change (endback.py, z71_time.sh). On arm64 P2 is BYTE on 577 of 593, but O is BYTE on 425, so only x86 counts. If P2 has it: counts by class go to main BEFORE the rule, for the marks to judge (no mend by guess).
  - **THE TIMING**, on lane **r69bt**, lane/memfn-r69bt bb2de964b:
    - the draw fresh69b.tsv (fc6e8b9b, 270 rows: wd 140, z 130);
    - timed69b.tsv of 593 rows (240 judged);
    - place69b.py: padding right before the function, with 107's `place` step PROVING four offsets per row and arm; text-pinned rows are counted, not failed;
    - the null ACCEPTED (R-5): per placement the median of 4 rounds, then the mean of 4 placements; today's figure printed beside it; the two-level shares printed;
    - a per-class VERDICT line for c.wd and c.z, the combined line last (a class may land alone).
    - **The rule is NOT committed**; it waits for the P2 x86 reading. Then the rule, then the jobs via mkjobsb.py with N_SHA = the frozen tip.
  - Data: lane/memfn-r69data (9777f02cf, 919f5e5f1).
- **Lanes running:** r69b (unresponsive), r69bt (holding). Stopped: r69zwhy, r69pl, r69br, r69zero, r69shape.
- **Worktrees to prune** after R-69 settles: r69d, r69list, r69job, r69zero, r69zwhy (+r69zwhy-o/-n), r69b, r69bt, r69pl, r69br, .claude/worktrees/agent-aa306e2edc13be55b, plus the older list under OWED.
- Lessons (today):
  - write rulings into the lane's rulings file;
  - test an explanation before stating it (--emit-main was wrong);
  - repeated short texts hide losses;
  - an instrument can pin one arm, so PROVE placement per row and arm;
  - a lane deep in a long foreground run reads no messages: reassign urgent work to a fresh lane.
- **R-70 and R-71** (lane/memfn-r70 be94f8968, lane/memfn-r71 59d2b693a) are superseded by R-72; prune them after R-72 lands. Their timing results are on lane/r70time-linux and lane/r71time-linux; the causes are in r70why 22ad231cc and r71c ce20a6edb.
- **U3** is on main (b7e963b89).

- **OWED:**
  - a D252 note beside memfn/CLAUDE.md line 7 (a compiler #if in a form's text is allowed; a CPU #if is not);
  - the r444 addendum (verifier HOLDS 11/11; the dual sweep is in the review dir of crit-memfn-lmrot-code);
  - pruning worktrees r64u3, r68a, r68b, r68whyx, r67design, r68design, r69why, r70why, r71c, r71, r70, and r72 after landing; their scratch (~1 GB or more; scratchprune and borrowtree refuse on the Mac, so file both to main);
  - archive lane/memfn-r68a;
  - take main's locale mends (check_targets.sh:142, run_g2.sh:352) at the next merge of main.


## Lessons (2026-12-31/01-01)
- Check the COMMITTED pins with git show before announcing a freeze sha. Never run a job's --dry-run in the tree a freeze commits from (a1e823574 put the jobs back).
- A lane's "same source" claim is checked by diffing src yourself before a PASS is quoted as covering a tip.
- A timing gate's reader must be validated on the WHOLE population on the target compiler before the freeze (the Mac pre-check held only the 128 fresh rows).
- Every leg's rule sha is checked by the reader, so a re-freeze re-runs every leg.
- The Mac is not Linux: sort locale (LC_ALL=C), /proc, borrowtree, and the codegen scripts' bare mktemp (K287).
- Lanes idle on background runs: tell them to poll in the foreground.
- My prediction for R-71 (losses only on dense texts) was REFUTED: write predictions, and record refutations.
