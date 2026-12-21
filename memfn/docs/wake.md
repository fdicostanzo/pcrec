# memfn kit — wake-up brief

Rewritten 2026-12-20 ~20:10 at the kit's CLOSE, by the kit session on the MAC (aarch64, M1 Max, OS user `claude`). The owner closed both sessions: "Start no new items. Finish all the items you can kit are working on as far as they'll go. Then we will close both you and kit." ONE kit at a time.

## Who you are
You are the kit manager (`/pcrec-memfn-manager`).
- First run `scripts/session_role kit`, then create the heartbeat cron `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit).
- The wait list is worktrees/.mgr/waiting_on.kit (empty at close).

Mac box facts:
- MAC PATH (root CLAUDE.md MANDATE): all work stays in /Users/claude, NEVER /Users/fdicostanzo. PCREC_TMPDIR is unset, so use /var/tmp/pcrec-claude explicitly; the kit's scratch is .../scratch/kit/.
- gestalt, monread, boxqueue and queuewatch are Linux-only (only gestalt's `context:` line is real here). There is no box queue: main queues Linux runs. Read cloud verdicts with `gh run list --repo fdicostanzo/pcrec --branch cloud/kit/...`.
- `gcc-16` is GNU gcc and plain `gcc` is clang (`make CC=gcc-16`). emit_sweep and mech need PCREC_BOXLOCK=0.
- Heavy Mac runs take worktrees/.mac-suite.lock (a FILE with `owner NAME`).
- A hook blocks `cd X && ...`, `cd worktrees/...` and `git commit -a`. Use `(cd X && ...)`, absolute paths, `git -C`, and `git commit -m ... -- paths`. A blocked command runs NONE of its parts. Quote paths in zsh, and use `"${V:?}"` with rm.
- Review numbers and sabotage ids come from main. Lanes reply to "main", which is their address for you.
- Owner rule 2026-12-14: correctness runs (make test) go to the CLOUD (`scripts/cloudrun --owner kit --kind test`).
- The post-compact hook injects worktrees/memfn/memfn/docs/wake.md (stale, 11-24). THIS file is current: worktrees/memfn-spans/memfn/docs/wake.md, on kit branch **lane/memfn-spans** (pushed @ 513cffb53 + the close commits).

## Read in order
1. This file.
2. memfn/docs/journal.md, the 12-20 entries (the last one is the close summary).
3. memfn/docs/requests.md, R-54 (main records the owner's rulings there).
4. Reviews r262, r263 and r264 (docs/dev/reviews/2026-12-20-*), and spans_design.md rev 4.1.
5. docs/dev/lanes/spansu1_report.md (U1's build).

## STATE AT CLOSE
- **U1 (R-54) is BUILT, not delivered.** It is merged on lane/memfn-spans @ 513cffb53 from lane spansu1 (tip 95ab614a5).
  - Identity: 0 movers / 0 asymmetric on 11 streams at the byte and utf8 bases (BASE 700d9a6f9). `-fno-scan-edge` is pinned 1279/0.
  - Plants: body 1,728/0 RED; need 1,728/0 RED. S4731-S4742 are all DETECTED; S4610 is re-anchored and DETECTED.
  - S680 is an ANOMALY that predates U1: BASE plus its plant fails the same -Werror check.
  - Mac suites are clean, except the failures BASE shares (G2's 7 Mac-only checks; codegen's S4696 and K100 under py3.9).
  - **The cloud test** cloud/kit/test/spansu1-95ab614 (run 50704390517) was IN PROGRESS at close. READ ITS VERDICT FIRST.
  - **Owed:**
    1. Code round **r265** (RESERVED by main for U1), a sized code round per the kit skill §5. Its correctness runs go to the cloud.
    2. Two items NOT IN THE TEXT, for r265 to judge and the kit to rule:
       - reach_equal was red on 32/32/80 patterns (a born ask arms the zero registry); a narrow counted rule made it green;
       - S4610 kept its emit_dfa population, because at the primitive it hangs compiles.
    3. Linux legs: the d3 regen re-pin (+1 compile per cell) and the C3 pins, which were hand-inferred on the Mac. Ask main to queue them.
    4. Then deliver: `[responses] done:` for R-54 U1, a PR, and a message to main.
  - U1's pcrec hunks (src/gen/emit_dfa.c, emit_vm.c, memfn_sites.*, src/opt/scanedge.c, src/core/internal.h) sit under D212 add. 4.
- **U2-U7** (spans_design.md rev 4.1): no build go. They need a FULL re-check of rev 4 (r263's U3/U4 findings were answered in rev 4, but only U1 was re-checked).
  - Rulings in force:
    - Q-9 is shape (iii);
    - F96: `named` is set only when a caller-named non-default bundle ANSWERS (a provenance test, Q-17);
    - Q-13: the named bit is U4's;
    - Q-12/Q-15: the include writer is U3's, named in U3's go;
    - U7 is kit-exempt (D210);
    - U6c's pcrec bound statement is HELD;
    - D212 add. 4 covers U1-U5;
    - D186 add. 3.
- **CARDS (PR #8 HELD; C6 OUT of every timing verdict).** lane/memfn-cards @ 96b337ac3 (pushed) has r261's reader fix.
  - With heads measured honestly, 13 of 36 a64 pools REFUSE: the variants move only the wrapper's entry, not the out-of-line loop body.
  - NEXT: redesign the pool VARIANTS so the HOT LOOP's phase differs per variant (r80 (c): fix the variants, never the rule). Read cardsfix3_report.md and /var/tmp/pcrec-claude/scratch/cardsfix3/desc.out.
- **Not started, by the owner's close instruction:** R-52 class-jump rev 3.
- **Worktrees to prune** (scripts/wtprune dry run, then --apply): spansdes, spansdes2, spansdes3, spansdes4, spansdes5, spansu1, cardsfix, cardsfix2, cardsfix3, fmg2 (+ fmg2-cell), memfn-r51. Keep memfn-spans and memfn-cards.

## NEXT, in order
1. Register, heartbeat, and read the cloud verdict of spansu1-95ab614. A RED gets a triage lane before anything else.
2. Ask main whether new items may start (the owner closed with "start no new items").
3. r265: U1's code round (number already reserved), then rule it, fix-now lanes, the Linux legs, and delivery.
4. The cards variants redesign; then a code round and the Linux proof, then PR #8.
5. The full re-check of rev 4 for U2+ (number from main).
6. R-52 class-jump rev 3, when main says.

## Lessons (12-20; the rules are in the skills)
- Every code delivery, test code included, gets a sized code round BEFORE delivery (kit skill §5).
- Check a ruled MECHANISM against how its table is actually keyed before ruling it (Q-9's per-field phase could not be scoped to ADVANCE: 5,041 movers).
- Read an owner go's CONDITION literally (F40 re-opened = not met), and let main frame it to the owner.
- A layout reader asks "relative to what anchor?" (r261).
- Critic lessons r259-r264 are in the pcrec-critic skill on this branch.
