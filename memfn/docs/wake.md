# memfn kit — wake-up brief

Rewritten 2026-12-20 ~12:20 by the kit session on the MAC (aarch64, M1 Max, OS user `claude`). Two critic rounds are in flight (r261, r262), and two answers are with the owner. ONE kit at a time.

## Who you are
You are the kit manager (`/pcrec-memfn-manager`).
- First run `scripts/session_role kit`.
- The heartbeat cron is `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit).
- The wait list is worktrees/.mgr/waiting_on.kit.

Mac box facts:
- MAC PATH (root CLAUDE.md MANDATE): all work stays in /Users/claude, NEVER /Users/fdicostanzo. PCREC_TMPDIR is unset, so use /var/tmp/pcrec-claude explicitly; the kit's scratch is .../scratch/kit/.
- gestalt, monread and boxqueue are Linux-only (only gestalt's `context:` line is real here). There is no box queue: main queues Linux runs from exact command lists.
- `gcc-16` is GNU gcc and plain `gcc` is clang (`make CC=gcc-16`). emit_sweep and mech need PCREC_BOXLOCK=0. `clang -target x86_64-linux-gnu -S` emits x86 asm (directional only).
- Heavy Mac runs take worktrees/.mac-suite.lock (a FILE with `owner NAME`).
- A hook blocks `cd X && ...`, `cd worktrees/...` and `git commit -a`. Use `(cd X && ...)`, absolute paths, `git -C`, and `git commit -m ... -- paths`. A blocked command runs NONE of its parts.
- Review numbers and sabotage ids come from main. Lanes reply to "main", which is their address for you.
- The Mac main tree is at feb75f7a4. Fast-forward it ONLY with main's go.
- The post-compact hook injects worktrees/memfn/memfn/docs/wake.md (stale, 11-24). THIS file is current: worktrees/memfn-spans/memfn/docs/wake.md, on branch lane/memfn-spans. That branch carries the ledger, the journal and this wake (lane/memfn-lc0 is merged into it).

## Read in order
1. This file.
2. memfn/docs/journal.md, the 12-20 entries.
3. memfn/docs/requests.md, for anything main filed after R-57.
4. The reviews r259, r260 and (once filed) r262 under docs/dev/reviews/, and docs/design/memfn/spans_design.md rev 2.

## STATE (12-20 ~12:20)
- **R-53 k=1 / R-54 spans DESIGN** is on kit branch lane/memfn-spans @ 0b2b8e84b+.
  - rev 0: r259 NOT READY. rev 1: r260 found U1's identity HOLDS, U3+ not ready. rev 2: lane spansdes3, whose U3 prototype passes.
  - Rulings in force:
    - r259: F13 general form ADOPTED; F12.
    - r260: F47 (D144 item 4; a per-scope deny per widening); F60 (the past-bound result per op).
    - Q-8: keys fd-scope-vmspan/-stay/-prime.
    - The d27_frame.c case 14 walker edit is MECHANICAL.
  - The D27 G2 reference is memfn/tests/g2/forms_oracle (lane fmg2, merged).
  - **r262 re-check RUNNING**: coordinator crit-memfn-spans-design3, round dir /var/tmp/pcrec-claude/scratch/crit-memfn-spans-design3/. On hand-back:
    1. File it as docs/dev/reviews/2026-12-20-r262-memfn-spans-design3.md (+ dir, INDEX line).
    2. Strip `plan.md:N` cites; run make test-plan-lint and test-spec-history.
    3. Rule each finding; accept the lessons into the pcrec-critic skill.
    4. Then tell main, which takes F52 + Q-1 to the owner together.
- **OWNER BUILD GO for U1 (via main, 2026-12-20), verbatim "spans u1 go: go"** (recorded in requests.md under R-54 on main). CONDITIONS: r262 is filed with NO NEW U1 finding, and the identity sweep re-run on the BUILD shows 0 movers (a mover is a STOP). U3+ are NOT covered. Launch the U1 build lane (opus) only after r262 is filed; quote the go verbatim in its brief.
- **OWNER, via main**:
  - spans-u1-go: U1's build go, once rev 2's F40-F46 are in and the identity sweep re-runs on the build.
  - F52: U3/U5's pcrec hunks under the D212 add. 1 hold.
  - Q-1: the rate source; rev 2 leans B.
  - No U1 build lane launches before the owner's go.
- **Cards c6selftest DEFECT: PR #8 HELD.** lane/memfn-cards @ 96b337ac3 (pushed) carries r261's FIX-NOW (lane cardsfix3: heads measured from their own function; mutants M1-M4, M5e, M6, M14, M18 each red). Mac: c6selftest 188/0 with 2 SKIP; selftest 222/0.
  - THE REAL DEFECT, now exposed: on real a64 builds 13 of 36 pools REFUSE (c6_hex32 off-a64 + on-a64; c6_hexb32 and c6_dig32 on-a64-clang). The VARIANTS only move the wrapper's entry; the out-of-line rxa__search body is byte-identical and lands at the same own-function layout. Earlier passes rested on the wrapper-to-body distance.
  - MAIN 2026-12-20: keep the C6 cards OUT of every timing verdict until the variants are redesigned and proven; main runs no Linux job until the kit asks.
  - NEXT (kit measurement design): redesign the pool VARIANTS so the HOT LOOP's 64-B phase and layout differ per variant (r80 ruling (c): fix the variants, never the rule). Read cardsfix3_report.md (per-function descriptors) and /var/tmp/pcrec-claude/scratch/cardsfix3/desc.out. Likely an opus design-then-fix lane; then a sized code round (number from main), the Linux proof via main, then tell main PR #8 may land.
- **Waits** (worktrees/.mgr/waiting_on.kit): the owner's spans-u1-go (asked by main 11:39).
- **Kit worktrees**:
  - memfn-spans (CURRENT kit branch) and memfn-r51 (lane/memfn-lc0, merged).
  - Delivered lanes to prune with scripts/wtprune: spansdes, spansdes2, spansdes3, cardsfix, cardsfix2, and fmg2 (+ fmg2-cell, removed by its own printed commands).
  - Older: memfn (lane/memfn-arch, stale), memfn-plantcheck, tt6fix, etc.
- **Pending after spans**: R-52 class-jump rev 3 (main: after (a) goes to review, which it has). The S3061 recorder stall stays bounded.

## NEXT, in order
1. r261 is FILED (cardsfix3 fixing). File and rule r262 when it hands back.
2. Tell main: r261 for PR #8; r262's verdict for the owner's F52 + Q-1.
3. If r262 finds rev 2 ready (or ready with text fixes): a fix lane for any text, then wait for the owner's spans-u1-go before U1's build lane.
4. R-52 class-jump rev 3: ask main whether to start it now.
5. Prune the delivered lane worktrees (wtprune dry run, then --apply).

## Lessons (12-20; the rules are in the skills)
- Every code delivery, test code included, gets a sized code round BEFORE delivery (kit skill §5).
- Prototype the first ROUTING unit on a re-check after an adopted re-wiring; a deny of a widened row must be checked BASE vs BASE-with-deny (critic skill, r260 lessons).
- Check the attribution of owner quotes: flip-flag-budget's owner words are "agree with lean. In particular we should do the flag cleanup next session."
- lanewatch --follow takes ONE name; QUIET (rc=10) fires during long runs.
- mk_d27_cell.sh validates its allowlist against the MAIN tree; a branch-only file cannot be allowlisted.
