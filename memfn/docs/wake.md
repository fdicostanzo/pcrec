# memfn kit — wake-up brief

Rewritten 2026-12-19 ~22:50 at a planned PAUSE (context high) by the kit session on the MAC (aarch64, M1 Max, OS user `claude`). ONE kit at a time.

## Who you are
You are the kit manager (`/pcrec-memfn-manager`). First run `scripts/session_role kit`. The heartbeat cron is `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit), and its wait list is worktrees/.mgr/waiting_on.kit.

Mac box facts:
- MAC PATH (root CLAUDE.md MANDATE): all work stays in /Users/claude, NEVER /Users/fdicostanzo. PCREC_TMPDIR is unset in the shell, so use /var/tmp/pcrec-claude explicitly.
- gestalt, monread and boxqueue are Linux-only. gestalt's "GONE: kit" / cloud-slow / plan / xargs lines are not ours; only its `context:` line is real. There is no box queue here: send main exact command lists, and main queues them.
- `gcc-16` is GNU gcc; plain `gcc` is clang. Heavy Mac runs take worktrees/.mac-suite.lock (a FILE containing `owner NAME`).
- The hook blocks `cd X && ...` and `cd worktrees/...`. Use `(cd X && ...)`, absolute paths or `git -C`. Use `gh -R fdicostanzo/pcrec`.
- Review numbers come from main. Lanes reply to "main", which is their address for you.
- The Mac main tree is at 6c2473822. Fast-forward it ONLY with main's go (ff-only, no push).
- NOTE: the post-compact hook injects worktrees/memfn/memfn/docs/wake.md (stale 11-24). THIS file (worktrees/memfn-r51/memfn/docs/wake.md, branch lane/memfn-r51, which carries the ledger, journal and wake) is current.

## Read in order
1. This file.
2. memfn/docs/journal.md, the 12-19 entries.
3. docs/design/memfn/landctx_design.md, the R-55 design at rev 3.1 on lane/memfn-landctx (rev 3 if landctx5 has not landed). Read REVISION 1-3.1 and "Open questions" first.
4. The reviews r251-r254 on lane/memfn-landctx (docs/dev/reviews/2026-12-19-r25{1..4}-*.md), each with a "Manager's ruling" section at its end.

## STATE (12-19 pause)
- **R-55 ([FLIP-LOSSES] unit 3, main's priority #1): DESIGN DONE.** Branch lane/memfn-landctx (pushed).
  - Rev 0 went through r251 (NOT READY), r252 (NOT READY), r253 (NOT READY) and r254: **READY WITH LISTED TEXT FIXES for the LC-0 build-go question.** No answer-level defect in any round (real-artifact splices: 0 diffs over ~39k, ~70k and ~5M calls).
  - Units: LC-0 (accessors kit_pres_head/kit_pres_landmark and fn_define's decide/render split; byte-identical) -> LC-1a (seam, MF_SITE_ABI 30->31) -> LC-1b (`pc` table, render, `--memfn=no-pres-ctx`) -> main's unit 4 (bytes move; pcrec abi step + D207 (B) re-pin).
  - landctx5 DELIVERED rev 3.1: lane/memfn-landctx @ 95612d6c8 (pushed); kit ruled FIXIND-2 = extend d3_pass at LC-1b. Notice posted in responses.md. Nothing in flight.
- **Main's open questions, which main rules from the note's "Open questions" at the rev 3.1 commit (main's agreement 12-19):**
  - Q-1: the spelling. Recommended: accept.
  - Q-2 and Q-3: conditional on Q-4.
  - Q-4: (A) a caller-facing row, recommended, or (B) a test-only lever per D195. Main's lean: not a public flag.
  - Q-6: ruled (D212).
  - Q-7: wf_lower stays out of R-55, as a register row.
  - Q-8: TO THE OWNER (D198's N for (b)'s filter).
  - Q-9: row 46 is answered, not taken.
  - Q-10: an addendum to flipcand_arch S24.
  - After that: the BUILD GO for LC-0 from the owner via main; then a D27 G2 author (accepted in principle) and an opus build lane for LC-0.
- **R-57 DONE** (main accepted it: the peak move is U3's, intended). **R-56 done** earlier (b7ecccc9b).
- **OWED, kit:**
  - The abi-wording rewording (Q-5, D207): memfn/NOTES.md, the kit guides, responses.md lines 12-13, and the pcrec-memfn-manager SKILL.md (proposed to main). Lands before or with LC-1b.
  - The critic-skill and critics.md lessons from r251-r254 ride lane/memfn-landctx; main checks them at merge.
- **Older open kit items** (from 12-16, unchanged):
  - The cards.py c6selftest pool-refusal defect.
  - The S3061 recorder stall (revisit only on a RECORDER-WALL line).
  - R-53 k=1/R-54 spans design (after R-55).
  - Class-jump rev 3 (R-52).
  - C6-N timing (the owner's Mac bench).
- R-55's ledger has ack lines but NO done: line yet. Post `done: R-55 design` when main merges the design branch or asks for it.

## ARRIVED WHILE PAUSED (main, 2026-12-19 late) -- act on these FIRST at wake, and ACK main
- Owner ruled `flip-deny-public: A` (D212 add. 3): `--memfn=no-pres-ctx` is a caller-facing row. Q-2/Q-3 follow from it.
- Main's rulings on Q-1..Q-10 AND the LC BUILD GO are in memfn/docs/requests.md, "RULINGS ON R-55's design" (pull origin/main first). Quote the go verbatim in the LC-0 brief.
- The S24 addendum and register rows 56/46 landed at 0065bc7e6, so LC-0 may start: an opus build lane, plus the D27 G2 author.

## NEXT, in order
1. landctx5's delivery (above). Then a `[responses]` notice: "R-55 design rev 3.1 READY (r254), questions for main".
2. Wait for main's rulings on Q-1..Q-10 and the owner's go. Then brief LC-0 (opus, build, needs the quoted go) and the D27 G2 author.
3. Prune: landctx, landctx2, landctx3, landctx4 (design lanes, superseded by the branch) via `scripts/wtprune --apply --force NAME..` once quiet; r57peak too. The kit branches stay.
4. Then the 12-16 NEXT list: R-53/R-54 spans design, the cards defect, class-jump rev 3.

## Lessons (12-19; the rules are in the skills)
- Filing a review: run `make test-spec-history` beside plan-lint. r251/r252 shipped match_api line cites; the hook missed them (pcrec-critic §9 now says so).
- Coordinators still idle on background-job notifications. Nudge with §8: poll in the foreground, or write HANDBACK-PENDING.
- A design round's lesson per round went into pcrec-critic SKILL.md + critics.md (r251-r254).
