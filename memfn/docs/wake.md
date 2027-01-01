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

## STATE (2027-01-01 04:25)
- **R-72 (D258, the owner: "Yes turn on the new loop by default") is AT LANDING.**
  - Branch: lane/memfn-r72 at 53ab65fc0. Source last moved at the merge of main d1e7c3b83 (8972998f1); since then only the script and report changed.
  - The form: a file-scope macro RX_MF<h>_PFWALK. `#if defined(__GNUC__) && !defined(__clang__)` gives the rotated hinted loop (R-71's exp1, timed); `#else` the plain loop. One use in the walk's body. The forced option (`--memfn=walk-rotated`) gives the rotated line alone; the deny gives the pre-R-70 text. abi 124 (K290 is 123).
  - Shape check: run_landmark_walk.sh section 5. S6074 is the hint drop; S6033 the #if lost.
  - Main's critic round r454 is ruled and fixed (origin/lane/r454-review 54579c0df).
  - Main's Linux objcheck at 53ab65fc0 is COMPLETE: 684 rows, differ 0, text-fail 0, landmark-walk 2/2.
  - Main is running test-codegen and regen_pins now.
  - Cloud at 71d2649d8 (same src): test, recidentity, axes and mechrows (S6030-34, S6072-74, S6076, S68, S693) are running; the landing waits on them.
  - PUSH NOTHING to lane/memfn-r72 unless main reports a red.
  - WHEN GREEN: post `[responses] done: R-72` (branch and tip, reports r72_report.md, r72fix_report.md and r72merge_report.md, the Linux objcheck, the cloud verdicts) on lane/memfn-r64, open ONE PR into main, and message main.
- **R-70 and R-71** (lane/memfn-r70 be94f8968, lane/memfn-r71 59d2b693a) are superseded by R-72; prune them after R-72 lands. Their timing results are on lane/r70time-linux and lane/r71time-linux; the causes are in r70why 22ad231cc and r71c ce20a6edb.
- **U3** is on main (b7e963b89).
- **NEXT REQUEST: R-69's mend**, after R-72: design round r447 and code round r448, plus the owner's comment, check and planted row (S6075 is reserved). Its lane r69why is at a0458d586.
- **OWED:**
  - a D252 note beside memfn/CLAUDE.md line 7 (a compiler #if in a form's text is allowed; a CPU #if is not);
  - the r444 addendum (verifier HOLDS 11/11; the dual sweep is in the review dir of crit-memfn-lmrot-code);
  - pruning worktrees r64u3, r68a, r68b, r68whyx, r67design, r68design, r69why, r70why, r71c, r71, r70, and r72 after landing; their scratch (~1 GB or more; scratchprune and borrowtree refuse on the Mac, so file both to main);
  - archive lane/memfn-r68a;
  - take main's locale mends (check_targets.sh:142, run_g2.sh:352) at the next merge of main.
- **Lanes running: NONE.**

## Lessons (2026-12-31/01-01)
- Check the COMMITTED pins with git show before announcing a freeze sha. Never run a job's --dry-run in the tree a freeze commits from (a1e823574 put the jobs back).
- A lane's "same source" claim is checked by diffing src yourself before a PASS is quoted as covering a tip.
- A timing gate's reader must be validated on the WHOLE population on the target compiler before the freeze (the Mac pre-check held only the 128 fresh rows).
- Every leg's rule sha is checked by the reader, so a re-freeze re-runs every leg.
- The Mac is not Linux: sort locale (LC_ALL=C), /proc, borrowtree, and the codegen scripts' bare mktemp (K287).
- Lanes idle on background runs: tell them to poll in the foreground.
- My prediction for R-71 (losses only on dense texts) was REFUTED: write predictions, and record refutations.
