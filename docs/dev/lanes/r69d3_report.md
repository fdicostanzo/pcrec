# r69d3: R-69's design, rev 3, the last (r447's re-check as ruled in R-3)

Lane r69d3 (opus), branch `lane/memfn-r69`, worktree `worktrees/r69d`, on 86febc349 (rev 2 2a9f6a388 + rulings). Design only:
no kit source changed, no kit built, nothing timed. Design: `docs/design/memfn/walk_bound.md` rev 3. Rulings applied:
`r69d_rulings.md` R-3, with R-2 and R-1 as R-3 amends them. Subject answered: review r447's fix-induced re-check
`fixind_rev2.md` (FI-1 to FI-16) and the review's addendum 1, read on `worktrees/memfn-r64` (not written there).
Predecessor: `r69d2_report.md`. Evidence: `r69d3_evidence/` (README there; DIRECTIONAL Mac probes, gcc-16 16.2 arm64).

## What rev 3 changes (its §11.2 maps FI-1 to FI-16, with a by-id check: 16 of 16)
1. The stop-path census (§4.3) is a LISTING with no red condition, no floor and no ruling before the run (R-3 item 1). Rev 2's
   S6075 run is dropped (CUT = SUBJ read MERGED by construction, FI-1), and the w = d = 0 MERGED count is reported only.
2. Its reader's control is a selftest of two small planted listings (one merged, one kept), literals in the reader, nothing
   per compiler (FI-1). Copies are paired by the marked loop's index (FI-2). MERGED dominates UNREAD (FI-3). D6 of the rule
   says neither blocks the run (FI-4 / Q6).
3. The draw: `REFS` gains `r447='c03b369ac'` (FI-5); `fresh69.tsv` gains `d w bits`, written at draw time (FI-6).
4. §3.1 lists the four missed bit-test readers: p94 deleted, two comments re-worded (FI-7).
5. §4.1: a witness carries its form (FI-8); the identity counts are per macro at BASE, NEW equal to BASE, floors above zero
   (FI-9); `kit_compiler_block` takes two finished arm strings, writes by one `kit_out`, and a NULL `gnu_arm` writes the one
   arm for the PLACE CLAUSE, plus a vector-level leg (FI-10, FI-11); pffind.c's riding rows are re-checked in that commit
   (FI-15). §5.2 names the §2.66 edit and test-spec-history (FI-13). Three text gaps fixed: §6.2, D4, a new D12 (FI-14).
   The merge is gated, not step (1) (FI-16, NOTED).
6. §12, THE BUILD PLAN: units B0 (re-base), A (`kit_compiler_block` with its byte-identity proof), B (the mend), L (the list
   lane, side by side), P (compile-only pre-runs), T (timing), R (r448 and landing), each with its files, checks and
   witnesses, planted rows and ids, abi event, spec hunk and DONE WHEN, plus the blinding rule (FROZEN TEXT = BUILD's sha
   that main records; BUILD never reads LIST's branch before then).

## Findings while working
- The index rule of FI-2 has a price at -O3 (DIRECTIONAL): on 20 w = d = 0 rows MARK's listing holds a different number of
  loops of the signature than SUBJ's (the marker moves gcc's unrolling), so those rows go MERGED -> UNREAD. No w > d verdict
  moves at -O2 or -O3. It blocks nothing (R-3 item 1); it is named in §4.3.
- Prototype on rev 2's texts (`r69d3_evidence/stoppath3_mend_O{2,3}.txt`): -O2 w > d KEPT 80, UNREAD 2 (n0536, n0539);
  w = d > 0 KEPT 3; w = d = 0 MERGED 254, KEPT 10, UNREAD 16. -O3 w > d KEPT 62, UNREAD 20; w = d = 0 MERGED 234, KEPT 9,
  UNREAD 37. The -O2 differences from rev 2's rule are exactly the critic's FI-3 rows (n0557, n0559). Selftest 2 of 2; rev 2's
  rule reads the `merged` plant UNREAD.

## Patterns for the suite
None: no pattern's answer was computed or questioned here (compile-only listings of R-67's census rows, already in the tree).

## Validation
Mac, at the commit: `make -s test-plan-lint` 2 passed 0 failed; `make -s test-spec-history` 187 + 11 passed, 0 failed;
`make -s test-doc-lint` 20 passed 0 failed (summary_lint and doc_census DONE rc=0). test-spec-history first went red on rev 2's
OWN report (`r69d2_report.md`, its Validation line quoting a tuning.md section number that does not exist at main: a dangling
cite written after rev 2's lint run); that one phrase is re-worded in this commit, nothing else of that report changed. No tests/codegen script run (K287). The Mac suite lock was free and not taken: only gcc-16 -S compiles.

## STATE AT HANDOFF
STATE: done (rev 3 committed and pushed; the build and the list lane are main's to brief from §12).
OWED: none. Last ruling read: R-3 (r69d_rulings.md).
