# memfn kit — wake-up brief

Rewritten 2026-12-27 ~05:30 by the kit session on the MAC (aarch64 M1 Max, OS user `claude`), as a safety rewrite (context near compaction). ONE kit at a time.

## Who you are
You are the kit manager (`/pcrec-memfn-manager`).
- First run `scripts/session_role kit`.
- Heartbeat cron `17,47` (pcrec-manager/monitoring.md §1, OWNER=kit). On the Mac only gestalt's `context:` line is real; monread has no log. The wait list is worktrees/.mgr/waiting_on.kit.
- Main is `pcrec-main` over Remote Control (SendMessage to `bridge:session_01EedbheTuy32Ho7KfrtJ8fs`). Main's records are on origin/main: `git fetch`, then read the requests.md tail BEFORE asking main anything.
- **The kit's ledger, journal and wake now live on lane/memfn-r64** (lane/memfn-r59 and lane/memfn-r63 are merged to main and frozen).

Mac box facts:
- Mac paths: everything stays in /Users/claude, never /Users/fdicostanzo. PCREC_TMPDIR is unset, so use /var/tmp/pcrec-claude (scratch/<lane>/).
- /var/tmp is a symlink, so `scripts/borrowtree` refuses (main's to fix); use `git archive` exports or a plain detached worktree.
- `gcc-16` is GNU gcc; plain `gcc` is clang (`make CC=gcc-16`).
- emit_sweep and mech need PCREC_BOXLOCK=0.
- Heavy runs take worktrees/.mac-suite.lock (a FILE, `owner NAME`).
- The hook blocks `cd worktrees/...` in a compound command: use `(cd X && ...)`, `git -C`, or absolute paths.
- Mac suites are RED at base on host lines, so lanes prove reds pre-existing with a base-vs-tip table.
- macOS BSD sed does not know `\|` in basic patterns, and its `sed -i` needs a suffix (main found this 12-27).
- TIMING on the Mac: quiet every kit lane and critic first, through their PAUSE files (each brief names `<scratch>/PAUSE` or `<round>/.coord/PAUSE`). Run under `caffeinate -s`, with `uptime` before and after. The owner said "kit is the only user of the mac right now".

## STATE (12-27 ~05:30)
- **R-64 (vector loop, D239/D240):**
  - **Design:** walk_vector.md rev 3.1 STANDS. Reviews r390 (rev 0), r395 (rev 2) and r396 (rev 3) are filed on lane/memfn-r64, all ruled. Main's rulings: no abi step for the wrapper (D207); code critic BEFORE timing; order R-62, then the wrapper, then the vector rows (building may overlap, landing may not); [WALK-APART] re-scoped (it closes only on the wrapper's numbers for the 2-3 compare patterns); `vector-loop-r62-inside` (carry over where the code is equal, re-time where it differs).
  - **U1 BUILT** (lane r64u1, df45cb0e7) and MERGED into lane/memfn-r64 (5b2569f96): 0 movers at 4 targets vs BASE 966ccccd3, render diff 0/96, test-memfn-g2 failure lists identical.
  - **IN FLIGHT:**
    - code critic **r391** (coordinator `crit-memfn-r64u1-code`, round dir /var/tmp/pcrec-claude/scratch/crit-memfn-r64u1-code/; PAUSE = .coord/PAUSE);
    - cloud run **52092814777** (cloud/kit/test/r64u1-df45cb0; `gh -R fdicostanzo/pcrec run view 52092814777`).
  - After r391: rule it, fix lane if needed, then DELIVER U1 to main (PR + `done:`). Possibly a mechrows cloud run over the 18 re-anchored rows (14 have no reach probe; r391 may ask).
  - Then U2 (the wrapper), after R-62 lands. U3 (the vector rows) carries R-65 too.
- **R-62 (scalar table row, D238; LAND AT 6, main's go 04:10):** lane **r62build** (opus) on lane/memfn-r62 (worktrees/r62build, from origin/main; it merged origin/main 7b3e11779).
  - Floor 6; program-only (re-pins at abi 121); S5750-S5759; code critic **r397** before landing; lands BEFORE the wrapper.
  - 293 movers, all 6+ walks with arms.py's text; S5756 DETECTED with main's sed line carried (cdc8b4b8e).
  - Rulings R1-R4 are in its rulings file. Condition 1 (stop below 0) is accepted as G2 + census pin at 0. Condition 2: the Mac gcc-16 one-change timing ONLY on the manager's "go" (quiet the Mac first); the x86 clang cells are a static cause plus a Linux job OWED to main.
  - When it delivers: review, then r397 (code critic), then deliver to main.
- **loop-mend Mac leg:** done. lane/loopmend-mac @ 20a0d69a6 (result.tsv.xz, COMPLETE bad 0); main read it, no veto.
- **Kit-owned, owed:** memfn/tests/g2_parts_selftest.sh lines 113 and 116 (BSD sed `\|`, `sed -i` with no suffix), at the next touch. Older items unchanged: cards.py c6selftest pool refusal; the S3061 recorder stall; R-53/R-54 spans; class-jump rev 3 (R-52).
- **Worktrees to prune once merged** (scripts/wtprune): r64des, r64des2, r64cut, r64rev3, r64rev31, r64u1 (after U1 lands), loopmend-mac (after main takes it), r59oom, r61art, r63n2, r63fix.

## NEXT
1. r391's hand-back: rule it, file it as docs/dev/reviews/2026-12-27-r391-memfn-r64u1-code.md (strip plan.md and spec LINE cites; run make test-plan-lint and make test-spec-history), and fix-lane if needed.
2. r62build's timing request: quiet the Mac, then "go". Its delivery leads to r397.
3. The U1 cloud verdict leads to delivering U1.

## Lessons (12-27)
- A message ruling that reverses a written one gets the written one amended. The critic lens checks this (r395 R23).
- Plant each CLAUSE of a guard called "one guard" (r395 R1, now in docs/dev/guide/critics.md).
- After any memfn/src edit, grep tests/ for the old line (r392; in the skill).
- lanewatch's default 25-minute QUIET fires on long comparison runs: arm `--quiet-min 90` for lanes running long base-vs-tip suites.
