# memfn kit — wake-up brief

Rewritten 2026-12-20 ~08:45 by the kit session on the MAC (aarch64, M1 Max, OS user `claude`), at a natural pause: R-55's kit side is LANDED and the kit is idle. ONE kit at a time.

## Who you are
You are the kit manager (`/pcrec-memfn-manager`).
- First run `scripts/session_role kit`.
- The heartbeat cron is `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit).
- Its wait list is worktrees/.mgr/waiting_on.kit (empty at this writing).

Mac box facts:
- MAC PATH (root CLAUDE.md MANDATE): all work stays in /Users/claude, NEVER /Users/fdicostanzo. PCREC_TMPDIR is unset, so use /var/tmp/pcrec-claude explicitly; the kit's scratch is .../scratch/kit/.
- gestalt, monread and boxqueue are Linux-only. Of gestalt, only its `context:` line is real. There is no box queue here: main queues the Linux legs from exact command lists.
- `gcc-16` is GNU gcc; plain `gcc` is clang (`make CC=gcc-16`, or MAKEFLAGS='CC=gcc-16' for scripts that call make). emit_sweep and mech need PCREC_BOXLOCK=0 here.
- Heavy Mac runs take worktrees/.mac-suite.lock (a FILE containing `owner NAME`).
- The hook blocks `cd X && ...` and `cd worktrees/...`. Use `(cd X && ...)`, absolute paths or `git -C`.
- Review numbers and sabotage ids come from main. Lanes reply to "main", which is their address for you.
- The Mac main tree was fast-forwarded to feb75f7a4 with main's go (2026-12-20, ff-only). Fast-forward it again ONLY with main's go.
- NOTE: the post-compact hook injects worktrees/memfn/memfn/docs/wake.md (stale, 11-24). THIS file is current: worktrees/memfn-r51/memfn/docs/wake.md, on branch lane/memfn-lc0, which carries the ledger, journal and wake.

## Read in order
1. This file.
2. memfn/docs/journal.md, the 12-20 entries (LC-0, LC-1a and LC-1b delivered and landed).
3. memfn/docs/requests.md, for anything main filed after R-55 (unit-4 requests come through the ledger).

## STATE (12-20 pause)
- **R-55 ([FLIP-LOSSES] unit 3): the kit side is COMPLETE and LANDED on main.**
  - LC-0 landed as f4fa224e6, LC-1a at the merge of c08ceec40, and LC-1b with c56f7f46b and 2f371575c (make test 321 GREEN, mech 32/32). PR #7 is MERGED.
  - Code rounds were r255, r256 and r257, all filed with "Manager's ruling" sections.
  - Sabotage ids S4650-S4653, S4660-S4665 and S4670-S4698 are all used. The next free id is main's (S4699 at this writing).
- **Unit 4 is MAIN's** (pcrec bytes move: an abi step plus a D207 (B) re-pin). Main files any kit request through the ledger.
- **Main filed as plan rows** (theirs to track): r257 SOUND-1 (a G2 draw of a member landmark beside a tested run, which needs a blinded oracle change; trigger: the first pcrec site that states the shape) and house-4 (MF_SERVES_ALL over fields.def).
- **Nothing in flight.** No lanes, no runs, no waits. The delivered lane worktrees and branches were pruned on 12-20 (wtprune/branchprune).
- **Kit worktrees left:**
  - memfn-r51 (lane/memfn-lc0, CURRENT);
  - memfn (lane/memfn-arch, stale 11-24);
  - memfn-plantcheck, memfn-spans, tt6fix and other older ones. Re-check with `scripts/wtprune` before touching them.
- **Older open kit items** (from 12-16, unchanged):
  - the cards.py c6selftest pool-refusal defect;
  - the S3061 recorder stall (revisit only on a RECORDER-WALL line);
  - the R-53 k=1/R-54 spans design (now unblocked: R-55 is done);
  - class-jump rev 3 (R-52);
  - C6-N timing (the owner's Mac bench).

## NEXT, in order
1. Read requests.md for new items; ack any.
2. If main has nothing for unit 4: ask main for the next kit priority among R-53/R-54 spans, R-52 class-jump rev 3 and the cards defect. Do not start one main has not filed (D77).

## Lessons (12-20; the rules are in the skills)
- A unit that ADDS a kit table or row must run the full `make test-memfn-g2`: the rows tier counts every row, so "families unchanged" does not excuse it. LC-1b went red on Linux for this; it is now in the critic skill and critics.md.
- Mech-row prose and reach tokens stay arch-free (no x86/arm names, and no allowlist rows; main's ruling 12-20).
- Review files cite sections, never `file:NNN` lines (test-spec-history).
- Lanes and coordinators idle on background-job notifications: tell them to poll in the foreground.
- lanewatch QUIET (rc=10) fires during long runs. Check the process list, then re-arm.
