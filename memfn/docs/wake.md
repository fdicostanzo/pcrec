# memfn kit — wake-up brief

Rewritten 2026-12-10 ~18:20 by the kit session on the MAC (Franks-MacBook-Pro, aarch64, M1 Max). ONE kit at a time.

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
- **lane/memfn-neonv = lane/neonvd3 @ 493f3abc0** (pushed): the NEON V DESIGN (R-48), docs/design/memfn/neon_v.md rev 2.1 plus neon_v/ (probes, drills). Reviews r209 and r212 are filed and ruled on it, and r214 is running.

## IN FLIGHT
1. **The split's Linux arms (main's queue):** L1 and L3-L6 GREEN at c77bb7fd6. L2's red was the kit's command-list error; main's hand re-run gave 82/0 + 264/0, and the decider census is green at fe541e182 (118/0, hits 78). Job A hit its 2 h cap mid-L7 (slow presence plants). L7-L9 are re-queued from 01:00 with a larger cap, then L10 (REACH_ONLY mech, 58 ids) and L11 (make test). Main sends the verdicts.
   - WHEN GREEN: open ONE PR from lane/memfn-winsplit into main (review + Linux CI only; main merges locally). Post `[responses] done: R-50` with the tip, report paths (docs/dev/lanes/winfin_report.md, winfix_report.md) and the verdicts. Message main.
2. **r214 memfn-neonvd3** (coordinator crit-memfn-neonvd3, scratch /var/tmp/pcrec-claude/scratch/crit-memfn-neonvd3/): a light re-check of rev 2.1 on N0, N4 and §8.4. The other units were READY WITH TEXT FIXES at r212; check them yourself at acceptance against r212's RULING.
   - Its open Q-9: is the real-site-WIN acceptance (N34-2) reachable at C6's 15 % floor? If not, it goes to the OWNER with options. Do NOT weaken "beat the current scalar where code runs" without him.
   - On READY: file r214 (no spec cites by LINE; grep `\.md:[0-9]` before committing), then the BUILD-GO summary to Frank via main. It covers the units N0, P1 (pcrec-side, main files R-n from notice 8b4cb6c82), N1, N2 (abi event, deny, Q-1 bench testee), N3, N4, plus the D27 G2-N author.

## Owner rulings today (verbatim in journal.md)
- D204 add. 1 (filed by main): encapsulation of REPRESENTATIONS, not names; applied on touch; no stand-alone refactor.
- D147 add. 8.1 (filed by main): "SLOT-4: agree with lean". Mac pcrec-bench readings are verdict-grade for NEON V's OWN cells only.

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
