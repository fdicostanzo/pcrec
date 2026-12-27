# memfn kit — wake-up brief

**FIRST: R-64: cut rev 1 to (A), then r395; order U1, wrapper timed on default output, vector rows.** (main, 2026-12-26 ~23:40)
- Main's answers (D240, the owner to main, verbatim: "vector loop placement: yes. this is what i thought we were doing."): vector-loop-need LIFTED -> placement (A), the byte loop in its own always-inline function in the DEFAULT output too, landing only after a timing of the default output; DROP (B'), (C) and their arms. General rule with it: each planned search step is its own function, exceptions only by measurement.
- vector-loop-hold: no conflict, D239+D240 cover the pcrec hunks (list them). vector-loop-body-line: does not arise under (A); no SIMD-only line inside a function body (D155 item 6 read strictly). vector-loop-drift-k: filed as K264 (main's). vector-loop-groups: out of this unit; the function must be callable later by E-stmt's walks.
- Ids: review r395 = R-64 re-check (on rev 1 cut to (A)). Code rounds r392 (R-59), r393 (R-61), r394 (R-63) are main's; sabotage R-59 S5700-S5719, R-61 S5720-S5729, R-63 S5730-S5749 (main writes the S-TBD rows). PRs #9/#10: main takes them from here (rounds, Linux legs, mapping, local merge); never merge on GitHub.
- R-62: timing after 01:05 on Linux; main sends verdict + word in the morning; do not build before.
- Main is reachable as `pcrec-main` over Remote Control (SendMessage); main's records are on origin/main (git fetch; requests.md tail).

Rewritten 2026-12-26 ~23:35 by the kit session on the MAC (aarch64, M1 Max, OS user `claude`), at a natural point (context high). ONE kit at a time.

## Who you are
You are the kit manager (`/pcrec-memfn-manager`).
- First run `scripts/session_role kit`.
- The heartbeat cron is `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit; on the Mac only gestalt's `context:` line is real, and monread has no log).
- The wait list is worktrees/.mgr/waiting_on.kit.

Mac box facts:
- MAC PATH (root CLAUDE.md MANDATE): all work stays in /Users/claude, NEVER /Users/fdicostanzo. PCREC_TMPDIR is unset: use /var/tmp/pcrec-claude explicitly (scratch .../scratch/<lane>/). /var/tmp is a SYMLINK here, so `scripts/borrowtree` refuses: use `git archive` exports.
- gestalt, monread and boxqueue are Linux-only. No main session is reachable from the Mac (ListAgents shows none): the ledger (responses.md, pushed) is the only channel to main.
- `gcc-16` is GNU gcc; plain `gcc` is clang (`make CC=gcc-16`, MAKEFLAGS='CC=gcc-16'). emit_sweep and mech need PCREC_BOXLOCK=0.
- Heavy Mac runs take worktrees/.mac-suite.lock (a FILE `owner NAME`). Three lanes on one lock queued for hours tonight: a correctness run niced at -j2 may run outside it when nothing times (ruled tonight).
- Mac suites are RED at base on host lines (ld --wrap, <malloc.h>, python 3.9 re, x86 floors on arm64, SABCOMPILE, K100, K255 /private/var). A lane proves every red PRE-EXISTING by the same command at its base (a base-vs-tip table) — the rule given to every code lane tonight.
- The hook blocks `cd worktrees/...`: use `(cd X && ...)`, absolute paths or `git -C`. `gh -R fdicostanzo/pcrec`.
- The Mac main tree stays at feb75f7a4; kit branches are cut from origin/main. Fast-forward main only with main's go.
- The post-compact hook may inject an old wake (worktrees/memfn/...): THIS file, on lane/memfn-r59, is current.

## Owner's words today (verbatim, all in journal.md 12-26)
- "proceed on both items" (R-59, R-61 build go). "fix the bug" (R-63 go). "as discussed with main, proceed on loop mend design and build" (= R-64 / D239). "i like question slugs so we don't lose track of what we're talking about." (every question carries a slug).

## STATE (12-26 ~23:35)
- **R-59 (K222) DONE** and **R-61 (K223) DONE**: lane/memfn-r59 @ HEAD, PR #10. Both `done:` lines posted. Main owes: the pcrec mapping patch (r59oom_evidence/main_mapping.diff), make alloc on Linux, mech S3250/S5213, sabotage ids for S-TBD plants.
- **R-63 (K229)**: lane/memfn-r63 @ 72370ae95, PR #9. Repair 6ed2ae8fd; n2sample rc 0; 0 movers; G2 = base; S668/S689 DETECTED locally. **Cloud run `cloud/kit/mechrows/HEAD-c215849.rows.S668_S689` (run 52050598766) was QUEUED at 23:30**: when green, post `done: R-63` (`gh -R fdicostanzo/pcrec run view 52050598766`). Kit ruling on the 132 (rows wrong, census right) is in responses.md.
- **R-64 (vector loop, D239)**: lane/memfn-r64 @ f8dadb34a. walk_vector.md rev 1 (after r390 NOT READY, filed and ruled on that branch). Recommendation: NEED kept -> (C) (the kit's own pre-advance STMT line); NEED lifted -> (A). WAITS on main: a review number for the re-check (ruling lens, aggregation, one readiness critic per unit), and `vector-loop-need`, `-hold`, `-body-line`, `-drift-k`, `-groups`. Then the owner's `vector-loop-placement` and `vector-loop-mac-verdict`. My error to remember: I briefed "D239/D210 forbid (A)"; they do not (r390 F1). Cite the RECORD for a constraint.
- **R-62 (scalar loop row, D238)**: main's timing 290-loopmend-timing ran 12-27 after 01:08; main sends the word. If yes, the scalar row is built first on its own branch and R-64's build is cut over it.
- Asked of main and unanswered: review numbers + sabotage ids for R-59/R-61 (offered S5690-S5699 from R-64's block), whether a filed bug request is a build go, the slug proposal for /q.
- **Nothing in flight** except the cloud run. No lanes running. Lane worktrees to prune with `scripts/wtprune` once main merges: r59oom, r61art, r63n2, r63fix, r64des, r64des2.

## NEXT, in order
1. The R-63 cloud verdict -> `done: R-63` (or a triage lane on red).
2. Read requests.md on origin/main for main's answers (R-62 word, R-64 questions, numbers). Ack each.
3. R-64 re-check round once its review number arrives (pcrec-critic, design mode re-check, as r390 recommended).
4. Older kit items (unchanged): the cards.py c6selftest pool-refusal defect; the S3061 recorder stall; R-53/R-54 spans design; class-jump rev 3 (R-52).

## Lessons (12-26; rules to fold into the skill)
- A lane that "stops on a held lock" is the brief's fault: say "poll the lock in the FOREGROUND with this command" in the brief, and say which runs may go outside the lock.
- One base tree serves every lane cut from the same commit: name the shared base in the briefs.
- Rulings sent by message only reach a lane at its next turn: write them in the rulings file FIRST.
