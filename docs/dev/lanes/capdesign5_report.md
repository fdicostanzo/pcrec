# capdesign5: captures step 4's design repaired after r365 (text only, no build)

Subject: `docs/design/dfa_engine/fixcap_design.md`. Evidence: `capdesign5_evidence/`.

STATE AT HANDOFF: delivered. Rulings applied: R-1 (the review file is not committed here). No suite run (text only).

| finding | lines changed in the design |
|---|---|
| F1 | 4.1 condition 7 and its witness table; 4.2 "A split that fails, or has a counter loop"; the reader table; 4.7 identity and sabotage |
| F2 | 5.2 new bullet; section 9 unit U4d-i; section 6 long-line guard; the page; goals' non-goals |
| F3 | the page; 5.2 new bullet; section 6 two guards, rows 2 and counts (72 patterns, 1.8 to 4.0 h) |
| F4 | 4.1 condition 5; 4.5 row; 4.7 sabotage |
| F5 | 4.5 "THE DENY FLAG": (a) name and reach, (b) mask, dial, axis row, (c) `--size-cap=refuse` |
| F6 | 4.7 floors on both identity gates and the edge check; REACH sweep |
| F7 | 4.5 "THE NEED OF MATCH-HERE" (second reading); 4.2 tie scan with no accept |
| F8 | 4.1, 4.2 (built rows, `gf_none`, `product.dfa` comment, `FIT_L_BROKEN`), 4.7 U4c rows |
| units | section 9: U4d-i to U4d-iv; section 6 judges only the switch |

Choices main should check (none ruled in words):
1. The flag is `-fno-vm-free-search` with a force twin `-fvm-free-search` (the review's pair; 2 of 26 free bits; rejected `-fno-fixed-groups`, `-fno-dfa-search`).
2. An inline tie scan with no accept returns `PCREC_ERR_INTERNAL`, the code generated matchers already have for their own contradiction.
3. F3's ruled wording is kept, but not the review's "every pattern the window search takes": 12 of the 26 window-search patterns lose (`capdesign5_evidence/scan_forms.out`).
4. 5.1's argument against MIXED now says condition 7 also costs a second attempt, only where a counter loop is live.
5. Unit sizes (S, S-M, M, S) are estimates; U4d-i's movers are not counted (its gate counts them).

Re-run here: the two unroll witnesses on the review's trial binary (K 8 -> 1 at `--tune=-1`, 1 -> 8 by default; `unroll.out`). Other figures are read from the review's evidence.
