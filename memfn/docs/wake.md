# memfn kit — wake-up brief

Rewritten 2026-12-10 ~18:20, updated 20:45 by the kit session on the MAC (Franks-MacBook-Pro, aarch64, M1 Max). ONE kit at a time.

## Who you are
The kit manager (`/pcrec-memfn-manager`). Register first: `scripts/session_role kit`; heartbeat cron `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit).
- On the Mac: gestalt (/proc, xargs -d), monread and boxqueue are Linux-only; gestalt's "GONE: kit" is a false alarm. The box queue is main's (Linux): send main exact command lists, and main queues them.
- Mac: `gcc-16` = GNU gcc, plain `gcc` = clang. Heavy Mac runs take worktrees/.mac-suite.lock (owner line).
- The hook blocks `cd worktrees/... && ...`: use absolute paths, git -C, or a (cd X && ...) subshell.
- `lanewatch --follow` takes ONE name; use `--quiet-min 60` (scratch-only lanes read falsely QUIET at 25).
- Local `main` is STALE on the Mac: read origin/main (fetch first). Main merges locally on Linux and pushes later.
- Review numbers: ASK MAIN.

## Branches (kit)
- **lane/memfn-winsplit @ fe541e182** (pushed): the WINDOW SPLIT ([KIT-WINSPLIT], R-50), built and verified. It holds C0b..U24, the merge of origin/main edac5b629 (107a478b0), and winfix (r206 fixes).
  - Mac: 25/25 commits green, zero movers per commit, at the tip and at the merge.
  - r206 memfn-winbuild is filed and ruled; all FIX-NOW items are in.
- **lane/memfn-r51** (pushed): the kit's ledger and journal commits today. It holds the R-51 am.1 answer, the D204 add. 1 notice, the PREM-11 request notice (8b4cb6c82), the SLOT-4 owner ruling (ad7d2f200), journal entries, ideas.md and this wake.md. Main merges it.
- **lane/memfn-neonv = lane/neonvd4 @ f7a55c08c** (pushed): the NEON V DESIGN (R-48), neon_v.md rev 2.2 ACCEPTED (r209/r212/r214 filed+ruled). OWNER GO "NEON V: go"; main filed [KIT-NEONV] + P1 child [MF-INC-LEVEL] (main's lane, before N2).

## IN FLIGHT
1. **The split's Linux arms (main's queue):** L1 and L3-L6 GREEN at c77bb7fd6. L2's red was the kit's command-list error; main's hand re-run gave 82/0 + 264/0, and the decider census is green at fe541e182 (118/0, hits 78). Job A hit its 2 h cap mid-L7 (slow presence plants). L7-L9 are re-queued from 01:00 with a larger cap, then L10 (REACH_ONLY mech, 58 ids) and L11 (make test). Main sends the verdicts.
   - WHEN GREEN: open ONE PR from lane/memfn-winsplit into main (review + Linux CI only; main merges locally). Post `[responses] done: R-50` with the tip, report paths (docs/dev/lanes/winfin_report.md, winfix_report.md) and the verdicts. Message main.
2. **NEON V build lanes (Mac, opus), both off f7a55c08c:** neonn0 (N0: the check fixes + the one diff primitive, ids S4500-S4509) and neonn1 (N1: ARV-11 for V + the V level table, zero movers, ids S4510-S4519). lanewatch is armed per lane. On hand-back: review (zero movers on every arm, drills RED/GREEN, gates by last line), merge into a kit NEON branch, queue their Linux legs via main. Then N2 waits for P1. Then N3+N4 share a lane, then C6-N timing in a window main clears.

## Owner rulings today (verbatim in journal.md)
- D204 add. 1 (filed by main): encapsulation of REPRESENTATIONS, not names; applied on touch; no stand-alone refactor.
- D147 add. 8.1 (filed by main): "SLOT-4: agree with lean". Mac pcrec-bench readings are verdict-grade for NEON V's OWN cells only.
- "NEON V: go"; "Q-3: agree with your lean" (an Apple-clang LOSS is reported, never blocking; notice d6e2dc4f5, main to file).
- docs/design/memfn/CLAUDE.md is over its 12 KB cap: trim it on the next touch (main's ask).

## Filed, not built
- run_g2_pres.sh --plants under parpool (ideas.md 2026-12-10).
- IFACE-3 (re-home run_bytes/run_rank) and IFACE-6 (D204 sibling triggers): main's plan rows at the split's landing.
- PREM-6 tables.py (file, name) keying.
- About 30 pre-existing window.c cites in kit.h/finder.c/compose.c/gate.c/precheck.c (fix on touch).
- Older OWED from 11-24 (g2 win-family triage, the rampfix 712 re-sync, cards.py chunking, ...): re-triage after the NEON build.

## Lessons (2026-12-10)
- An owed-arm command list is dry-run by its lane on the exact layout stated (L2 handed syncheck a bare memfn/).
- Coordinators idle on background notifications: nudge them to poll.
- A nested agent cannot see main-local commits: paste the texts.
