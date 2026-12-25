# capdesign5: captures step 4's design repaired after r365

## Summary

Text only, no build, in `docs/design/dfa_engine/fixcap_design.md`. U4d is now four units; section 6 judges only the switch.

| finding | where in the design |
|---|---|
| F1 | 4.1 condition 7 and witnesses; 4.2 "A split that fails, or has a counter loop"; reader table; 4.7 |
| F2 | 5.2 bullet; section 9 U4d-i; section 6 long-line guard; the page; non-goals |
| F3 | the page; 5.2 bullet; section 6 two guards, row 2, 72 patterns, 1.8 to 4.0 h |
| F4 | 4.1 condition 5; 4.5 row; 4.7 sabotage |
| F5 | 4.5 "THE DENY FLAG" (a, b, c) |
| F6 | 4.7 floors on both identity gates and the edge check; REACH sweep |
| F7 | 4.5 "THE NEED OF MATCH-HERE" (second reading); 4.2 tie scan with no accept |
| F8 | 4.1, 4.2 (built rows, `gf_none`, `product.dfa`, `FIT_L_BROKEN`), 4.7 U4c rows |

## Decisions

Not ruled in words; main to check.
1. Flag `-fno-vm-free-search` with force twin `-fvm-free-search` (2 of 26 free bits). Rejected: `-fno-fixed-groups`, `-fno-dfa-search`.
2. A tie scan with no accept returns `PCREC_ERR_INTERNAL`.
3. F3: the review's "every pattern the window search takes" is not used; 12 of the 26 window-search patterns lose (`capdesign5_evidence/scan_forms.out`).
4. 5.1's argument against MIXED now says condition 7 also costs a second attempt where a counter loop is live.
5. Unit sizes are estimates; U4d-i's movers are left to its gate.

## Checks run

- `test-doc-lint`, `test-claudemd-size`, `test-spec-history`, `test-plan-lint`: pass. No other suite (text only).
- Summary lint: `captures_tdfa.md` updated. Remaining drift in `checkers_lookaround.md`, `search_kit.md` is not this lane's.
- Re-run on the review's trial binary: the two unroll witnesses (K 8 -> 1 at `--tune=-1`, 1 -> 8 by default; `unroll.out`). Other figures are read from the review's evidence.

## State at handoff

Delivered and committed. Rulings applied: R-1. `scripts/lanecheck` rc=1 for one item only: the review file sits untracked in the
worktree, R-1 forbids committing it, and the deliver file has no `dirty-ok` line.
