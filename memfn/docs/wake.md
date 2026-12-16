# memfn kit — wake-up brief

Rewritten 2026-12-16 ~10:2x at /close by the kit session on the MAC (aarch64, M1 Max, OS user `claude`). ONE kit at a time.

## Who you are
The kit manager (`/pcrec-memfn-manager`). Register first with `scripts/session_role kit`. The heartbeat cron is `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit), and its wait list is worktrees/.mgr/waiting_on.kit (empty at close).
- MAC PATH (root CLAUDE.md MANDATE): all work stays in /Users/claude. NEVER /Users/fdicostanzo. PCREC_TMPDIR is unset in the shell, so use /var/tmp/pcrec-claude explicitly.
- On the Mac, gestalt, monread and boxqueue are Linux-only, and gestalt's "GONE: kit" / "cloud-slow" / plan lines are not ours. The box queue is main's: send main exact command lists; main queues them and relays each verdict. When a job's output is too big to paste, ask main to commit it on a fresh branch and push it (done 12-16: lane/memfn-spanspike-linux).
- Mac: `gcc-16` is GNU gcc, plain `gcc` is clang. Heavy Mac runs take worktrees/.mac-suite.lock (a FILE `owner NAME`).
- The hook blocks `cd X && ...` (use a `(cd X && ...)` subshell, absolute paths or `git -C`) and `git commit -a`. Use `gh -R fdicostanzo/pcrec`.
- Lanes reply to "main" (their address for the manager). Review numbers: ask main.
- The Mac main tree stays at c6cb5cd08. Fast-forward it ONLY with main's go (ff-only, never push from it).
- NOTE: the post-compact hook injects worktrees/memfn/memfn/docs/wake.md (stale 11-24). THIS file (worktrees/memfn-r51/memfn/docs/wake.md, branch lane/memfn-r51 = the ledger/journal/wake branch) is current.

## Read in order
1. This file.
2. memfn/docs/journal.md, the 12-15/12-16 entries (owner words verbatim).
3. memfn/docs/responses.md, from "ack R-53" on.
4. On origin/main: memfn/docs/requests.md R-53, R-54 (+ Amendment 1), R-55 (parked), R-56; decisions.md D211 (+ add. 1) and D212 add. 1.
5. docs/design/spans_arch.md (rev 3, ACCEPTED) and the r238/r239 reviews' "Manager's ruling" sections.

## STATE (12-16 close)
- **K187 + S3061 DELIVERED:** PR #6, lane/memfn-fix1215 @ ba5bb6d36 (k187fix, k187b, s3061fix, archwords, fixreds, armctl). `done:` is posted.
  - Main merged it on its lane/kitland (239072e93; one emit_sweep.py seam resolved).
  - The landing on main waits on cloud test + the S3061 row and on main's esfloor re-pin (not ours).
  - Linux legs: 210-kit-fix1215legs had 3 reds, and ALL THREE reproduce identically at the pre-K187 base (210-kit-legbase), so none is ours.
- **R-56 DELIVERED:** lane/memfn-r56 @ 66c006900 (the pres-set-lead help text, plus the two stale -fno-run-overlap comments). Text only. Main lands it with PR #6; ack+done are posted.
- **Spans (R-53 k=1 / R-54):**
  - The architecture note is ACCEPTED, and its DIS items are ruled (D211; add. 1 exit-set-form CONFIRMED). R-54 Amendment 1 holds.
  - The owner ruled the kit's work NOT held by flip-build-go ("kit-design-under-hold").
  - [PRIME-SPAN] is IN the spans unit ("prime-span-in-unit"): the R-54 design covers the priming walk as a walker kind. The owner's design input (journal 12-15 late, verbatim): candidate-first, i.e. memchr('c'), a 1-byte check at p-1, and a backward span only if needed. The forward span is dropped for `(?<!x{300})c+`. Which lookbehinds admit that check is a pcrec fact to ask main for.
  - **Spike DONE on both machines:** lane/memfn-spans @ c6bf75fc2 (pushed), with arch_compare_{cells,xover}.txt.
    - Arch finding: crossovers are PER-TARGET parameters. glibc memchr is much stronger: the M crossover is 1-2 on Linux vs 32 on the Mac, and R8 is 24 vs 48. The qs WM x1.045 loss reproduces on Linux; raise it under flip-recovery-bar in the design.
    - eq/at :bench rows on Linux time an early exit: excluded.
- **R-55** (landmark context): PARKED behind pcrec's census gate. Do no design work until main relays the verdict.
- **Open kit defects (in responses.md):**
  - (a) cards.py c6selftest Linux red, pre-existing: the real PREPARE of c6_hex32 refuses a pool SILENTLY. Fix the refusal, make it name the pool and rule, and add an x86 host guard for the Mac. Main's log extract is in the 12-16 thread/journal.
  - (b) the S3061 recorder stall under mech load: bounded, root cause unnamed. Revisit ONLY on a RECORDER-WALL line in a green-tree mech after PR #6 lands.
- No lanes, no queue jobs, nothing waiting, heartbeat deleted.

## NEXT, in order
1. Confirm main landed PR #6 + R-56 on main, then prune the delivered worktrees (`scripts/wtprune` dry run, then --apply): k187fix, k187b, s3061fix, archwords, fixreds, armctl, legtri (detached), memfn-fix1215, memfn-r56, spanspike once merged.
2. **The R-53 k=1 / R-54 spans DESIGN lane** (opus). Inputs:
   - spans_arch.md rev 3; D211 + add. 1; R-54 am. 1;
   - the spike evidence (both machines);
   - the priming-walk kind with the owner's candidate-first shape (its arms: candidate memchr + p-1 check + backward span, vs today's three walks; ordinary text plus the grow-x subjects plus a dense-candidate control);
   - per-target crossover parameters;
   - the qs WM narrowing;
   - RM-5 (main's) before RM-1 (byte-identical).

   Then a design critic round (ask main for the number) before any build.
3. Defect (a), the cards c6selftest fix, in a kit lane.
4. Class-jump rev 3 (R-52; worktree classjump2): fold r217's ruling, the 18 partial ids, decide.py F7/F9-F13 and the L0 findings; a (?i)a{32} case-pair cell; then the BUILD-GO to the owner (with F14).
5. C6-N timing waits on the owner's Mac bench (I-186).
6. Of the ~36 kept worktrees, many are old (archrev*, wsplitd*, s3012*, plantri, ...): ONE read-only fact-finding agent before any cleanup.

## Lessons (12-15/16; the rules are in the skill)
- A fix brief names main's files (requests.md, known_issues.md, plan rows) as OUT OF BOUNDS; k187fix reached into them.
- A lane runs the make sections owning EVERY file it touches, plus run_arch_blind.sh for any text outside memfn/: three cloud reds slipped at 14252fe9a.
- A "host-dependent, same at base" claim is checked by running at base on BOTH hosts. The arm-control red was called host-dependent on the Mac and was a stale expectation everywhere.
- Lanes poll in the foreground; legtri was fine, but fixreds and armctl idled and needed a nudge.
- One file per [responses] commit (221517598 mixed journal + responses).
- An owner question about a design ("explain the optimization") is a design input: journal it verbatim and carry it into the brief.
