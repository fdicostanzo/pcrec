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

## STATE (2027-01-01 11:55)
- **R-72 LANDED** (main c51bc6c0a, abi 124). `[responses] done: R-72` is at lane/memfn-r64 3815e05d3. Its cloud axes is GREEN.
- **R-69: built, reviewed (r447, r448), fixed; TWO timing populations; it lands only when BOTH verdicts hold (R-11).**
  - The design is walk_bound.md rev 3 (b100ce22b). Rulings: worktrees/r69d docs/dev/lanes/r69d_rulings.md R-0..R-10; R-11/R-12 are in worktrees/r69zero's copy. abi **126** (unit C is 125).
  - The **FROZEN TEXT is 2e68a0b40**. The r448 fix tip is 404c09230 (0 emitted movers).
  - **lane/memfn-r69 is FROZEN for main's lane r69pins**: it pins identity (A)/(B), runs regen_pins, vecans x86 and landwalk, and pushes ONE pin commit; then the cloud runs (test, recidentity, asan, ubsan, axes, mechrows; owner kit). WAIT for its sha.
  - **Population 1 (w>d):** the draw e3927fb12 and rule 025c384f8 (lane/memfn-r69list); the jobs at lane/memfn-r69job bda0ae18c (104 build, 105 unit P: both GREEN on Linux, outputs at d42e8a1b6; **111-kit-r69time-gcc QUEUED**, not-before 01:30, after 110). Its verdict covers the w>d shape ONLY.
  - r69shape (c587adfb4): MERGED = the w=d=0 class (WT is (1), so the bound becomes a csel); the build mode is not the cause. w=d=0 is 280 of 365 sites.
  - **Population 2 (w=d=0):** lane **r69zero** (opus) RUNNING in worktrees/r69zero (lane/memfn-r69zero).
    - The draw script fresh69z.py is frozen at 336b7d1e0 (sha 4df0a29e); main is RUNNING it on Linux and commits fresh69z.tsv back. The lane does not push until then.
    - R-12: R1-R5 ruled yes. Short is 4,096 unique pieces, judged in mark 1 and with its own 2 % line in mark 3, subject to a proof that the misses a call at 4,096 are within 5 % of 16,384's on 3 patterns (a step MAIN runs on Linux). Mark 2 is printed, not judged; if level, the landing says "no gain on find-first sites".
    - Jobs **106-kit-r69zbuild** and **113-kit-r69ztime-gcc** (not-before 01:45; after main's 112, perhaps 02:15). They run tonight if read-ready by 18:00, else tomorrow night. Do not hurry the rule.
  - AFTER BOTH VERDICTS: both PASS -> merge the job, evidence and pin commits, `[responses] done: R-69` plus ONE PR into main (abi 126 by main; the landing states the w>d and w=d=0 verdicts). Either FAIL -> the figures to main, with no automatic narrowing.
- **Worktrees:** R-69's r69d, r69list, r69job, r69zero. Older ones to prune after R-69 lands (OWED): r64u3, r68a, r68b, r68whyx, r67design, r68design, r69why, r70why, r71c, r71, r70, r72.
- Main (07:50): rulings of this size in the kit's own build are the kit's (memory kit-build-rulings-own).
- Lessons (today):
  - a lane can miss messages, so WRITE rulings into its rulings file;
  - my expectation about --emit-main was WRONG (refuted by a crossed probe): test an explanation before stating it;
  - repeated short texts hide losses (main's lesson): use unique pieces.
- **R-70 and R-71** (lane/memfn-r70 be94f8968, lane/memfn-r71 59d2b693a) are superseded by R-72; prune them after R-72 lands. Their timing results are on lane/r70time-linux and lane/r71time-linux; the causes are in r70why 22ad231cc and r71c ce20a6edb.
- **U3** is on main (b7e963b89).

- **OWED:**
  - a D252 note beside memfn/CLAUDE.md line 7 (a compiler #if in a form's text is allowed; a CPU #if is not);
  - the r444 addendum (verifier HOLDS 11/11; the dual sweep is in the review dir of crit-memfn-lmrot-code);
  - pruning worktrees r64u3, r68a, r68b, r68whyx, r67design, r68design, r69why, r70why, r71c, r71, r70, and r72 after landing; their scratch (~1 GB or more; scratchprune and borrowtree refuse on the Mac, so file both to main);
  - archive lane/memfn-r68a;
  - take main's locale mends (check_targets.sh:142, run_g2.sh:352) at the next merge of main.
- **Lanes running:** r69zero.

## Lessons (2026-12-31/01-01)
- Check the COMMITTED pins with git show before announcing a freeze sha. Never run a job's --dry-run in the tree a freeze commits from (a1e823574 put the jobs back).
- A lane's "same source" claim is checked by diffing src yourself before a PASS is quoted as covering a tip.
- A timing gate's reader must be validated on the WHOLE population on the target compiler before the freeze (the Mac pre-check held only the 128 fresh rows).
- Every leg's rule sha is checked by the reader, so a re-freeze re-runs every leg.
- The Mac is not Linux: sort locale (LC_ALL=C), /proc, borrowtree, and the codegen scripts' bare mktemp (K287).
- Lanes idle on background runs: tell them to poll in the foreground.
- My prediction for R-71 (losses only on dense texts) was REFUTED: write predictions, and record refutations.
