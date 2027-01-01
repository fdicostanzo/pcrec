# r69d2: R-69's design, rev 2 (review r447 as ruled)

Lane r69d2 (opus), branch `lane/memfn-r69`, worktree `worktrees/r69d`, on 22db76656 (rev 1 f1de0fd1f + rulings). Design only:
no kit source changed, no kit built, nothing timed. Design: `docs/design/memfn/walk_bound.md` rev 2. Rulings applied:
`r69d_rulings.md` R-0, R-1 (as R-2 amends it), R-2. Predecessor: `r69d_report.md` (rev 1). Evidence:
`r69d2_evidence/` (README there; DIRECTIONAL Mac probes, gcc-16 16.2 arm64, on review r447's prototype binaries).

## What rev 2 changes (its §11 maps every r447 finding, with a by-id check: 27 of 27 plus 2 NOTED)
1. The bit test leaves R-69 (R-2 item 1): no `wl_bits`, no `walk-loop-bits`, no draw A, no T, S5994/S5998 not carried; the
   `memfn` floor 26 -> 27; the idea and figures in `memfn/docs/ideas.md` (trigger "a measured loss at a four-compare site").
2. F1: the stop-path bound at EVERY covered site, w = d included, one form; rev 1's "gcc drops it at w = d" corrected. Counts on
   R-67's 606-row census (`r69d2_evidence/wdcensus_mend.txt`): 365 covered rows = w = d = 0 280, w = d > 0 3 (c0084, n0535
   d = w = 2; n0553 d = w = 1), w > d 82 (d = 0 76, d > 0 6). The w = d > 0 class is reported apart in §7 (D8).
3. F2: the stop-path bound census (§4.3) counts the bound on the stop path per function and per inlined copy, from a pair of
   texts that differ only in the bound, w = d = 0 rows the positive control, S6075's object read red. Prototype
   `r69d2_evidence/stoppath.py` (arm64): mend -O2 w > d KEPT 80 of 82 (2 UNREAD, 0 merged); control w = d = 0 MERGED 252 of 280
   (10 KEPT, 18 UNREAD); S6075 -O2 and -O3 red on 80 of 82 w > d rows (2 UNREAD). -O3 mend: 62 KEPT, 20 UNREAD.
   A first prototype (`stopbound.py`, whole-function delta) was REJECTED: it misread c80410's rx_next_n (kept bound) as merged.
4. F3: the x86 jump scan is a listing, not a gate (§4.4).
5. F12: R-67's rule VERBATIM (Appendix A, sha256 f6b062c1...) plus diffs D1-D11; "Different matches between arms fail it,
   whatever the times" kept word for word.
6. F17: one draw, every input written (pins, seeds 69/69, the sha256 order key's bytes, pick caps, exclusions, scratch
   dependencies that stop the draw if missing, planted-known controls on every named list).
7. F20/F27 (1): `kit_compiler_block` in its own commit before the build; its byte-identity proof designed over R-72's 684 rows
   (default, forced, denied) and R-67's 606 (default, deny), 3,264 pairs, no normalisation, with a planted one-byte control;
   F19's READERS clause follows from it.
8. F27 (2): plan row [PROTECTED-FORMS] filed (Backlog), trigger the third protected loop.
9. Also: F4-F11, F13, F18, F21-F26 as ruled (see §11 of the design).

## Findings while working
- gcc-16 arm64 keeps the bound's compare and branch on the stop path at 10 of the 280 w = d = 0 rows (e.g. c0127
  `(*UCP)\b\d`: `cmp x1, x2; bls` before the TEST's first load): the "merged at w = d = 0" price is not universal (design §2.2).
- At w = d > 0 gcc keeps add, cmp and a branch on 3 of 3 rows (the LIM clamp hides the implication): the mend's full stop-path
  price there; never timed by r69why (its nine ids are d = 0).
- A whole-function count of compares or branches cannot isolate the bound: removing it changes other code (c80410). The
  census must read the stop path structurally; written into §4.3.
- New question Q6 to main (§10): does an UNREAD w > d census row block the run?

## Patterns for the suite
None: no pattern's answer was computed or questioned here (compile-only listings of R-67's census rows on r447's prototype).

## Validation
Mac, at the commit: `make -s test-plan-lint` 2 passed 0 failed; `make -s test-spec-history` 187 + 11 passed, 0 failed (after
re-wording one cite of tuning.md by the number R-69's section will take, a section that does not exist at main, to "the section R-69 adds");
`make -s test-doc-lint` 20 passed 0 failed (summary drift on docs/summary/testing.md <- full_suite_ledger.md: not this lane's).
No tests/codegen script run (K287). The Mac suite lock was free ("released" last line) and not taken: only gcc-16 -S compiles.

## STATE AT HANDOFF
STATE: done (rev 2 committed and pushed; the fresh critic re-check under r447 is main's, then main's word on the build).
OWED: none. Last ruling read: R-2 (r69d_rulings.md).
