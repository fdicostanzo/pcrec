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

## STATE (2027-01-01 15:55)
- **R-72 LANDED** (main c51bc6c0a, abi 124).
- **R-69 v1 does NOT land** (lane/memfn-r69 9bfb41d76). Its timings were read with an instrument that PINNED N (r69pl 9560f91ff). They stay recorded as they are.
- **R-69 v2: TIMING QUEUED.** The owner's go: "Go on trying a new thing with the loop. Time when available". abi 126 is kept.
  - **The FROZEN TEXT is lane/memfn-r69b ba9473e618c0906ee73cc4acad4ce42fde5b3655**: P2, the #else walk where WT is (1), today's N loop elsewhere. It has 0 movers against 6def6554c over 593 rows. P2 passes the x86 bar (fail 0 on all three lists). Main timed P2 against O on fresh69z: END->BYTE 1.95 -> 1.28, no real losses. The branch hypothesis is refuted.
  - **THE RULE:** lane/memfn-r69bt 8107d6875, docs/dev/lanes/r69btime_rule.md, sha256 35acdbb2...61f4, ACCEPTED by main.
    - The null is the mean of the per-placement medians.
    - The classes are judged apart: `VERDICT c.wd=`, `VERDICT c.z=`, then the combined `VERDICT c=X (wd=Y z=Z)` last. A class may land alone.
    - Today's figure and the two-level shares are printed.
  - **JOBS** at lane/memfn-r69bt fcfa5df67:
    - 107-kit-r69v2build (ae772ff8) is GREEN in 194 s. PLACE PROOF PASS on 593 rows; census 0; artifacts df0109d0. Text-pinned rows: O 133, N 212. The kit asked main to split the verdict by text-pinned vs moved if a class turns on them.
    - **114-kit-r69v2time-gcc** (4b9ce0b0) is CLEARED for after 2027-01-02T01:05. Main sends verdict.txt plus the two-level lines in the morning.
  - AFTER 114:
    - HOLDS (both classes) -> main's code critic round on the kit's branch, then the Linux pins and the cloud runs, then landing. The kit owes the P2 PACKAGE on lane/memfn-r69b: simdfloor/rows/G2 reruns, the spec hunks, walk_bound rev 4 (a WIP draft is at 5cbd99db8), the G2 rows, the report. r69b was STOPPED; a FRESH lane finishes the package with 0 movers against ba9473e61.
    - One class HOLDS -> main rules a one-class landing.
    - FAILS -> the figures go to main.
  - Data: lane/memfn-r69data.
- **No lanes running.** All were stopped: r69b (unresponsive), r69bt, r69br, r69pl, r69frz, r69zwhy, r69zero, r69shape.
- **Worktrees to prune** after R-69 settles: r69d, r69list, r69job, r69zero, r69zwhy (+ -o/-n), r69b, r69bt, r69pl, r69br, r69frz-n, r69frz-o, .claude/worktrees/agent-aa306e2edc13be55b; the older ones under OWED.
- Lessons (today):
  - write rulings into the lane's rulings file;
  - test an explanation before stating it;
  - repeated short texts hide losses;
  - PROVE placement per row and arm (the pad at the top of the file was absorbed);
  - a lane deep in a long foreground run reads no messages: reassign urgent work to a fresh lane, and generate small artifacts yourself when a lane cannot hear.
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
