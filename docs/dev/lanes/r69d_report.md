# r69d: the design of R-69's mend (the gcc one-loop byte walk, second version)

Lane r69d (opus), branch `lane/memfn-r69`, off main c51bc6c0a. Design only: no kit source changed, nothing built, nothing timed.
Design: `docs/design/memfn/walk_bound.md` rev 1. Evidence: `r69d_evidence/predictions.txt` (written before reading the kit's
code, the timing records or any probe), `r69d_evidence/probe.txt` (DIRECTIONAL, gcc-16 arm64 on r69why's nine texts).

## Decisions (the design's §0)
1. Loop: R-67's gcc arm with the limit at the stop byte's bound (`S + N` at d = 0) and `if (!(C + w < N)) break;` on the stop
   path, the `#else` arm's own bound text (one writer). At d = 0 this is r69why's N.bnd byte for byte.
2. Bit test: threshold T in {3, 4, none} fixed by a frozen rule on a calibration draw A (40 + 40 fresh candidates), judged
   with T fixed on a disjoint verdict draw B (R-67's strata); one seed, both drawn before any run; lever row `walk-loop-bits`.
3. D252: clang reads today's tokens; object check on R-72's model (clang default == deny == main, -O2/-O3); one shared `#if`
   constant with R-72's walk; R-67's D252 check lands and covers R-72's site too.
4. Rows: `walk-loop` (deny, R-67's), `walk-loop-bits` (pair). Abi event: WT and WL are new macros on main (number by main).
   Spec: new tuning.md section after §2.66, registry.md §6¶8a rows, match_api.md abi sentences.
5. Protection: the owner's comment at `wf_loop_define`; a shape check in R-67's walk-loop form; S6075 plants R-67's fold
   (answer-identical). LIMIT stated: it reads our text, not a later compiler's work; a one-time fold census at landing.
6. Timing: R-67's rule word for word on draw B; failure sends the figures back and main takes an off-by-default form.

## Findings while reading
- PR5 was wrong as written: WL and WT are not on main (R-67 never landed), so the landing is an abi event (§5.3).
- U3 landed before R-67: R-67 §4's WL pair at a vector level is now R-69's build to write.
- R-67's rows S5990-S5999 and S6017 exist only on lane/memfn-r67 (question Q1 to main).
- DIRECTIONAL: gcc-16 arm64 keeps the stop-path compare in N.bnd on 9 of 9 texts, the bit-test loser g0075 included.

## Patterns for the suite
None: no pattern was compiled or run here; no answer was questioned.

## Validation
Mac, at the commit: `make -s test-plan-lint` 2 passed 0 failed; `make -s test-spec-history` 11 passed 0 failed;
`make -s test-doc-lint` 20 passed 0 failed (summary drift on docs/summary/testing.md, full_suite_ledger.md: not this lane's).

## STATE AT HANDOFF
STATE: done (design rev 1 committed; critic round r447 is main's).
OWED: none. Last ruling read: R-0 (r69d_rulings.md).
