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

## STATE (2027-01-01 08:25)
- **R-72 LANDED** (main c51bc6c0a, abi 124). `[responses] done: R-72` is at lane/memfn-r64 3815e05d3. Cloud axes at 71d2649d8 was red by time only; main owns the re-run.
- **R-69 is BUILT, and round r448 is RUNNING.**
  - The design is walk_bound.md rev 3 (b100ce22b): r447 plus its addendum 1, ruled. The bit test is out of R-69 (T = none, in ideas.md).
  - Worktree worktrees/r69d, branch lane/memfn-r69. Rulings r69d_rulings.md R-0..R-9 (R-6 abi **126**; R-7 PLACE CLAUSE option 2; R-9 the shape check reads the WV in force).
  - Units: B0 8d8f652e1 (R-67 cherry-picked); A cfb49dfdf (kit_compiler_block, 3,870 pairs identical); B to **2e68a0b40 = the FROZEN TEXT, recorded by main**. The abi readers are in their own commit 2449bb2f3, so main renumbers if unit C's 125 does not land first.
  - The list side (worktrees/r69list, lane/memfn-r69list): the draw e3927fb12 (main ran it on Linux; 190 picked), the rule 025c384f8 (sha256 5ccb72b2...). The builder and critics stay BLIND to it.
  - Cloud at 2e68a0b40: test, recidentity and mechrows (S5990-93, S5995-97, S5999, S6017, S6075, S693) are QUEUED behind the planted-bug suite.
  - r448: coordinator crit-memfn-walkbound-code. Draft at /var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-code/review.md -> file it under docs/dev/reviews/ with its INDEX line -> send main the draft PLUS the exact Linux commands for the identity (A)/(B) pins, the rxtsource pins, and the x86 vector answers with gcc. Main runs those once on the final tip.
  - TIMING: after unit C's 01:05 slot the same night IF r448 is closed by 20:00. Send a queue job (gcc, one core, its minutes in the dry run, not-before 01:30). A byte-moving r448 fix makes a new frozen text; the draw stays.
- Main (07:50): rulings of this size in the kit's own build are the kit's (memory kit-build-rulings-own).
- **R-70 and R-71** (lane/memfn-r70 be94f8968, lane/memfn-r71 59d2b693a) are superseded by R-72; prune them after R-72 lands. Their timing results are on lane/r70time-linux and lane/r71time-linux; the causes are in r70why 22ad231cc and r71c ce20a6edb.
- **U3** is on main (b7e963b89).

- **OWED:**
  - a D252 note beside memfn/CLAUDE.md line 7 (a compiler #if in a form's text is allowed; a CPU #if is not);
  - the r444 addendum (verifier HOLDS 11/11; the dual sweep is in the review dir of crit-memfn-lmrot-code);
  - pruning worktrees r64u3, r68a, r68b, r68whyx, r67design, r68design, r69why, r70why, r71c, r71, r70, and r72 after landing; their scratch (~1 GB or more; scratchprune and borrowtree refuse on the Mac, so file both to main);
  - archive lane/memfn-r68a;
  - take main's locale mends (check_targets.sh:142, run_g2.sh:352) at the next merge of main.
- **Lanes running:** the r448 coordinator only.

## Lessons (2026-12-31/01-01)
- Check the COMMITTED pins with git show before announcing a freeze sha. Never run a job's --dry-run in the tree a freeze commits from (a1e823574 put the jobs back).
- A lane's "same source" claim is checked by diffing src yourself before a PASS is quoted as covering a tip.
- A timing gate's reader must be validated on the WHOLE population on the target compiler before the freeze (the Mac pre-check held only the 128 fresh rows).
- Every leg's rule sha is checked by the reader, so a re-freeze re-runs every leg.
- The Mac is not Linux: sort locale (LC_ALL=C), /proc, borrowtree, and the codegen scripts' bare mktemp (K287).
- Lanes idle on background runs: tell them to poll in the foreground.
- My prediction for R-71 (losses only on dense texts) was REFUTED: write predictions, and record refutations.
