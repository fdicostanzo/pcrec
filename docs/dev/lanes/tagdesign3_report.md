# tagdesign3: review r413's text fixes in the group-marks design (2026-12-29, sonnet)

## Result

`docs/design/dfa_engine/tag_design.md` is rev 3: A1-A9, B1-B9, C1, D1, D3 are in, D2 re-run; the document's section 13 says where each is closed. No build go; no edit under src/, cli/, lib/, memfn/, tests/.
- D2 (`lab.py pop`, `verify.py pop`, `ratio.py`, 8 processes): 0 wrong; 3,663,140 matches, 333,307 retries, 20 of 375 left out; ratio 354 study patterns, 334 unchanged counts. The review's figures. No number on the owner's page moved.
- C1 (`drill.py`, `instr_sparse.txt` from r413's count): all made-up outcomes read as written, including the two new ones (rare-only 0.90: ON; rare-only 1.02: STAYS). On the study's counts the large patterns read **HIS**, plain and with a third given back: sparse middle 0.823 / 0.882, no-match 0.999, both under 1.00; row 6 finds comma-only 1.22, 1.23 and words 64K 1.07.

## Choices to check

- The ruling says "row 3's limit on single losers"; the table's per-pattern rule is row 6 (row 3 is decline on size). Both are unchanged and apply in every regime.
- Row 4 now judges the no-match regime (it was judged by no middle before) and drops "with matches" from its count condition.
- Section 3a said 17 of the 375 are left out; with the guard it is 20, so that row now says the 17 are those left out by the parser or libpcre2.
- The B7 and B8 lines are bullets under section 7's table. Section 1's pipeline sentence now says "one value for each edge" (B2).
- `docs/design/dfa_engine/CLAUDE.md`: the rev number.

## STATE AT HANDOFF

Done and committed on lane/tagdesign3. Rulings file: empty. Owed runs: none.

## Lanes history index line

- `tagdesign3_report.md` (evidence shared: `tagdesign_evidence/`) — review r413's text fixes to the group-marks design, rev 3, the pop and ratio scripts re-run, the rare-regime bar drilled (2026-12-29, lane tagdesign3, sonnet).
