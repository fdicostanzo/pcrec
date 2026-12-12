# memfn kit — wake-up brief

Rewritten 2026-12-11 ~00:45 by the kit session on the MAC (aarch64, M1 Max). ONE kit at a time.

## Who you are
The kit manager (`/pcrec-memfn-manager`). Register first: `scripts/session_role kit`; heartbeat cron `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit).
- On the Mac: gestalt (/proc, xargs -d), monread and boxqueue are Linux-only; gestalt's "GONE: kit" is a false alarm. The box queue is main's (Linux): send main exact command lists, and main queues them.
- Mac: `gcc-16` = GNU gcc, plain `gcc` = clang. Heavy Mac runs take worktrees/.mac-suite.lock (owner line). Critic COORDINATORS take it for their critics (adopted 12-10).
- The hook blocks `cd worktrees/... && ...`: use absolute paths, git -C, or a (cd X && ...) subshell.
- `lanewatch --follow` takes ONE name. Lanes that wait on the lock or work in scratch read falsely QUIET: use `--quiet-min 120`+ and check `ps` before acting.
- Review numbers: ASK MAIN. Main merges locally on Linux and pushes later: read origin/main after a fetch.
- NOTE: the post-compact hook injects worktrees/memfn/memfn/docs/wake.md (the stale 11-24 copy). THIS file (worktrees/memfn-r51/memfn/docs/wake.md) is current.

## Branches (kit; all pushed)
- **lane/memfn-r51**: the ledger and journal for 12-10/11 (R-51 am. 1, D204 add. 1, PREM-11 notice 8b4cb6c82, SLOT-4, the NEON go + Q-3 notice d6e2dc4f5, ack R-52), ideas.md, this wake. Main merges it.
- **lane/memfn-winsplit @ fe541e182**: the WINDOW SPLIT (R-50), verified on the Mac. Linux L1/L3-L6 green, L2 green by hand; L7-L11 in main's 01:00 queue on 12-11.
  - WHEN GREEN: ONE PR into main; `[responses] done: R-50`; message main.
- **lane/memfn-neonv @ 41ff39f35** (worktree memfn-neon): NEON V (R-48, owner "NEON V: go"). Design rev 2.2 ACCEPTED (r209/r212/r214). N1 714729829 and N0 6786a1785 are MERGED (zero movers, Mac gates green).
  - Linux legs OWED, to send at delivery:
    - N1: test-memfn-targets/g2/simdfloor; run_g2_win.sh --v; mech S3535 S3534 S3515 S3525 S3526 S3536 S2996; make test.
    - N0: report §Gates 1-6.
  - NEXT: N2 (the NEON row; abi event, deny, spec hunks, card). P1 passed r220 and is landing; brief N2 on its merge sha. N2 also carries main's gfa-1 (match_api §6.3.10¶15 wording, the duplicate <string.h> at region-less targets) and gfa-2 (target_text.py aside() keyed on t['open']). N3 carries region_placed (write-only since P1: read it, or use pcrec_memfn_target_has_region; the field is dropped in that change). See journal 12-11. Then N3+N4 share a lane, then C6-N timing in a window main clears, then the bench.
  - Sabotage ids S4500-S4519 reserved (none used yet). Q-3 is answered (an Apple-clang LOSS is reported, never blocking: D147 add. 8.2).
- **lane/memfn-classscan**: the owner's class-run scan STUDY (non-binding). B (the scalar jump) ~30x on text, 250x near-miss, but it LOSES where runs pass. Table-vs-range is labelled MAC-ONLY (owner).
- **lane/memfn-classjump = lane/classjump @ 72ac356ea**: R-52 [KIT-CLASSJUMP] design rev 1 (four arms; R-52 am. 1-3; R-8 caveat).

## IN FLIGHT (updated 02:50 12-11)
1. **cjl0fix** (sonnet, worktree cjl0fix off c5f7a1bdf): fixes the QUEUED L0 job's defects (r217 F1-F8; F1 = the REGISTERED floor). Due 15:00. On hand-back: check the drills and the Rosetta rehearsal (DONE rc=0, no 0-case arm), push, and send main the sha. Main re-points worktrees/classjump (`checkout --detach`), dry-runs it and confirms; it PULLS the job at 18:00 if no sha has come.
2. **L0** 300-classjump-dirtime: 12-12 01:00 on Linux, cap 9000. Verdict and out/ paths via main. Then re-run decide.py's post-run fixes (F7, F9-F13) on the raw lines.
3. **Rev 3 of class_jump.md** starts AFTER L0 (r217 RULING at f532da23d on lane/memfn-classjump: U2 items fix-now, U3 items PLAN, F11 text). Then a light re-check, then the BUILD-GO question to the owner (with Q-2 on L0's numbers, and F14).
4. **Main's open items:** F32 (may [COVER-WIDTH-KIT] read L0 cells in place of CJV?); push the pcrec-critic splice lens row. The split's L7-L11 overnight; then the R-50 PR. P1 for NEON N2.

## Owner rulings 12-10 (verbatim in journal.md)
D204 add. 1; D147 add. 8.1 ("SLOT-4: agree with lean"); "NEON V: go"; "Q-3: agree with your lean" (add. 8.2); the class-run scan idea and "Yes raise it with main. Then do a study ... (so three versions)"; "class-jump-design: yes with the fourth arm"; R-52 am. 1/2/3 (V reuse; a derived backward cut-over; three compositions); "For the table lookups vs range: make sure you note that's Mac measurements...".

## Filed, not built
- run_g2_pres.sh --plants under parpool; IFACE-3/IFACE-6 (main's rows at the split's landing); PREM-6 tables.py keying; ~30 stale window.c cites (fix on touch); the run-END hand-off (R-52 am. 3 trigger); older OWED from 11-24 (re-triage after NEON).

## Lessons (2026-12-10/11)
- An owed-arm command list is dry-run by its lane on the exact layout stated.
- Coordinators and lanes idle on background notifications: nudge them to poll.
- A nested agent cannot see main-local commits: paste the texts.
- A study's "hit-dense" can be failure-dominated: name pass-dominated regimes (exact-K, solid) explicitly.
- A design proved on a study harness must be spliced into the REAL artifact (r216 F1-F3).
