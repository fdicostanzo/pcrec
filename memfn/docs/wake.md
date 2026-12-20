# memfn kit — wake-up brief

Rewritten 2026-12-20 ~12:20 by the kit session on the MAC (aarch64, M1 Max, OS user `claude`). Updated ~13:50: r261 and r262 are filed; lane spansdes4 (rev 3) is running; F52/Q-6 and Q-1 are with the owner. ONE kit at a time.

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
4. The reviews r259, r260 and r262 under docs/dev/reviews/, and docs/design/memfn/spans_design.md rev 2.

## STATE (12-20 ~12:20)
- **R-53 k=1 / R-54 spans DESIGN** is on kit branch lane/memfn-spans @ 0b2b8e84b+.
  - rev 0: r259 NOT READY. rev 1: r260 found U1's identity HOLDS, U3+ not ready. rev 2: lane spansdes3, whose U3 prototype passes.
  - Rulings in force:
    - r259: F13 general form ADOPTED; F12.
    - r260: F47 (D144 item 4; a per-scope deny per widening); F60 (the past-bound result per op).
    - Q-8: keys fd-scope-vmspan/-stay/-prime.
    - The d27_frame.c case 14 walker edit is MECHANICAL.
  - The D27 G2 reference is memfn/tests/g2/forms_oracle (lane fmg2, merged).
  - **r262 FILED and RULED** (bee68378c): rev 2 NOT READY. U1 is BLOCKED by F76 (the cap's home is D211 DIS-3's: a named constant, not a limits.def row). U3 is ready with text fixes; U4/U5/U6c/U7 are not ready. Ruled: F64 (narrow PAIR by the renderable set), F62 (admission excludes counter sites), F77 (U6b's two-tree OFF arm; main then narrowed memfn/CLAUDE.md's deny rule to D195's caller-effect rule, d3e03226d), F76 (r260 ERRATUM 2).
  - **Rev 3 MERGED** (lane spansdes4, f36027db2, pushed): F76 is DIS-3's home; F64 is the renderable set; F62 is Q-9 (DEFINE-phase statement). Kit ruled Q-13: the `named` bit on the byte-rate kind (U4). Q-12 (U5's DFA include writer) was asked of main.
  - **r263 FILED and RULED** (e541f8452): rev 3 NOT READY. READYU1: F41-F46 and F76 hold and U1's design is identical, BUT F40 is re-opened (F84), so the owner's U1 go condition is NOT met. Q-9 re-ruled to shape (iii) (no fields.def phase change). F96: --analysis=default is not caller-named. F103: U7 kit-exempt (asked main to confirm). The kit proposed a SHORT U1-only re-check after rev 4 and asked main for its number; also asked about c206fff4e (did not resolve on origin).
  - MAIN on r263: agreed. The U1-only re-check of rev 4 is **r264** (0 movers at both bases, U1's plant red); the owner's go re-attaches on it. U7 is kit-exempt (D210 applies). F96's reading is agreed. The records are on origin/main 8dacf2778 (D212 add. 4, D186 add. 3).
  - **Rev 4 MERGED** (lane spansdes5, 0bf5e02aa, pushed). U1: 0 movers at both bases, plant RED 1,728. U3 shape (iii): 116/116, deny = BASE. Q-15 AGREED by main (the include writer is U3's, named in U3's build go); Q-17 (`named` by provenance) is FYI.
  - **r264 FILED** (ddda7069d): U1 READY WITH LISTED TEXT FIXES (F106-F110, doc). Main's condition is MET (blind text build: 0 movers at both bases; plant red 1,728). Main ACCEPTED it; the owner's go re-attached. **U1 BUILD lane spansu1 (opus) RUNNING**, worktree worktrees/spansu1. Its last act is `scripts/cloudrun --owner kit --kind test` (owner 2026-12-14: correctness runs in the cloud); read the verdict with `gh run list` (queuewatch is Linux-only). r265 is RESERVED for U1's code round. The lane's plan: F106-F110 as text first (F108/F109 bind the build), then code, the identity sweep at both bases (any mover a STOP), the plant, G2, make test-codegen; then a sized code round (number from main), then delivery (PR).
- **OWNER'S U1 GO** ("spans u1 go: go"): its condition FAILED on F76. Main: it RE-ATTACHES once rev 3 fixes F76 and r263 confirms F40-F46 + F76; main tells the owner, who can object. After that, U1's build lane (opus); any identity mover is a STOP.
- **OWNER 2026-12-20: "spans-hold-exception: approved through u5."** (D212 add. 4, main c206fff4e): the pcrec hunks of U1-U5 are out of the hold. It is NOT a build go (each step: re-checked design, own go, deny/OFF arm, code round). Not covered: U6c's pcrec bound statement, U7, Q-2/Q-4. Q-1 RULED: "spans-rate-source: agree B" (D186 add. 3): only a caller-named --analysis bundle states a regime for PAIR-r/V1-r/SF_STOP_SPARSE.
- **OWNER, via main**:
  - spans-u1-go: U1's build go, once rev 2's F40-F46 are in and the identity sweep re-runs on the build.
  - F52: U3/U5's pcrec hunks under the D212 add. 1 hold.
  - Q-1: the rate source; rev 2 leans B.
  - No U1 build lane launches before the owner's go.
- **Cards c6selftest DEFECT: PR #8 HELD.** lane/memfn-cards @ 96b337ac3 (pushed) carries r261's FIX-NOW (lane cardsfix3: heads measured from their own function; mutants M1-M4, M5e, M6, M14, M18 each red). Mac: c6selftest 188/0 with 2 SKIP; selftest 222/0.
  - THE REAL DEFECT, now exposed: on real a64 builds 13 of 36 pools REFUSE (c6_hex32 off-a64 + on-a64; c6_hexb32 and c6_dig32 on-a64-clang). The VARIANTS only move the wrapper's entry; the out-of-line rxa__search body is byte-identical and lands at the same own-function layout. Earlier passes rested on the wrapper-to-body distance.
  - MAIN 2026-12-20: keep the C6 cards OUT of every timing verdict until the variants are redesigned and proven; main runs no Linux job until the kit asks.
  - NEXT (kit measurement design): redesign the pool VARIANTS so the HOT LOOP's 64-B phase and layout differ per variant (r80 ruling (c): fix the variants, never the rule). Read cardsfix3_report.md (per-function descriptors) and /var/tmp/pcrec-claude/scratch/cardsfix3/desc.out. Likely an opus design-then-fix lane; then a sized code round (number from main), the Linux proof via main, then tell main PR #8 may land.
- **Waits** (worktrees/.mgr/waiting_on.kit): none. Main took F52/Q-6 and Q-1 to the owner (2026-12-20).
- **Kit worktrees**:
  - memfn-spans (CURRENT kit branch) and memfn-r51 (lane/memfn-lc0, merged).
  - Delivered lanes to prune with scripts/wtprune: spansdes, spansdes2, spansdes3, cardsfix, cardsfix2, and fmg2 (+ fmg2-cell, removed by its own printed commands).
  - Older: memfn (lane/memfn-arch, stale), memfn-plantcheck, tt6fix, etc.
- **Pending after spans**: R-52 class-jump rev 3 (main: after (a) goes to review, which it has). The S3061 recorder stall stays bounded.

## NEXT, in order
1. (done) Rev 3 merged.
2. (done) r263 filed. spansdes5 is writing rev 4; then the U1-only re-check (number from main). If it passes, main confirms the owner's U1 go re-attached; then launch U1's build lane.
3. Cards: the variants redesign (see the cards entry above); C6 stays out of timing verdicts.
4. R-52 class-jump rev 3: ask main whether to start it.
5. Prune the delivered lane worktrees (wtprune dry run, then --apply): spansdes, spansdes2, spansdes3, cardsfix, cardsfix2, cardsfix3, fmg2.

## Lessons (12-20; the rules are in the skills)
- Every code delivery, test code included, gets a sized code round BEFORE delivery (kit skill §5).
- Prototype the first ROUTING unit on a re-check after an adopted re-wiring; a deny of a widened row must be checked BASE vs BASE-with-deny (critic skill, r260 lessons).
- Check the attribution of owner quotes: flip-flag-budget's owner words are "agree with lean. In particular we should do the flag cleanup next session."
- lanewatch --follow takes ONE name; QUIET (rc=10) fires during long runs.
- mk_d27_cell.sh validates its allowlist against the MAIN tree; a branch-only file cannot be allowlisted.
