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
  - NEXT: N2 (the NEON row; abi event, deny, spec hunks, card) WAITS on main's P1 [MF-INC-LEVEL] lane. Then N3+N4 share a lane, then C6-N timing in a window main clears, then the bench.
  - Sabotage ids S4500-S4519 reserved (none used yet). Q-3 is answered (an Apple-clang LOSS is reported, never blocking: D147 add. 8.2).
- **lane/memfn-classscan**: the owner's class-run scan STUDY (non-binding). B (the scalar jump) ~30x on text, 250x near-miss, but it LOSES where runs pass. Table-vs-range is labelled MAC-ONLY (owner).
- **lane/memfn-classjump = lane/classjump @ 72ac356ea**: R-52 [KIT-CLASSJUMP] design rev 1 (four arms; R-52 am. 1-3; R-8 caveat).

## IN FLIGHT
1. **classjump2** (opus, worktree classjump2, branch lane/classjump2 off 7eb9ec929): rev 2 answering **r216** (filed + RULED at 7eb9ec929: NOT READY).
   - F1 is ANSWER-level: the uniform-window fact over plan positions admits an untested hole; 6,421/36,994 real-artifact mismatches. Today's code is unaffected.
   - On hand-back: check every id and the F1 splice (0 mismatches + control), then ask main for a RE-CHECK round number (soundness with the real-artifact splice, now a pcrec-critic lens; plus measurement).
   - L0 (job 300-classjump-dirtime) is queued only AFTER rev 2 (F27-F31, F6). The owner's `classjump-window` question reads "01:00 on 12-12 if rev 2 is in".
   - Main's answers are in its rulings R-10: F22 broader D207 reading; F20 withdrawn until rev 2 names the cells; F17 derived iff scripted.
2. **Owner-deferred:** F21 (NEON arm 4 under add. 8.1, at U3's trigger), F14 (a Mac reading filling the arm64 membership column, at U1's build go; lean yes for arm64 only), Q-2 (K-1 at \d, with L0's numbers).
3. **Main's overnight queue (01:00 12-11):** the split's L7-L11. P1 for NEON N2 after it.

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
