# looklocarch2 report: revision 2 of the look_locate architecture note, from review r268

Lane looklocarch2 (opus), 2026-12-21. A document only: no product code, no test, no register edit.

## Summary

- The note is docs/design/memfn/look_locate_arch.md, now DRAFT rev 2. Its tree commit is T = 2e72a94bc (this branch;
  src, cli, lib and memfn are main's). Every finding F1-F28 is carried out.
- **One run value can cross the facts layer** (the F4 ruling). The walk ends with two candidates, private to it; the facts
  layer publishes one, chosen once the forward machine exists. No reader asks earlier, and the consumed part is the run's
  own extent. The choice sits in src/facts, not in the start table.
- **One remodel lands first**, not two: r268's RM-1 deleted nothing alone, so it is joined to RM-2 as unit RM. It moves
  nothing and keeps the option prediction as a row; the span unit deletes that row.
- **The census reproduces**, and at T it is 139 (byte) / 141 (utf8) DFA patterns changing run, 105 / 108 re-entering, 0
  losing a re-entry.
- **K192 stays a hazard** with a growth check at n, 2n, 4n handed to the design.
- No question for the owner is open.

Records that did not hold as written in the review (the note carries the corrected form):

| finding | the claim | what re-running showed |
|---|---|---|
| F2 | asking the real engine moves the 70 / 74 withheld VM patterns | only those with no prefilter move: 12 in each encoding at T. The other 57 / 61 are hybrids, which keep today's run |
| F1 | not containing the old landmark is rare (1 of 42 in a sample) | over all of T's corpus: 11 of 139 (byte), 11 of 141 (utf8) |
| F10 | [L3-BYTE-LANDMARK-WIN]: x6 win on English, x4.4 loss on `qz`-dense text | stale, from before U3: at T English is equal and `qz`-dense is x1.29 slower wide |
| COORD-1 | `(?<=ab)ab[a-z]*q`: 177 / 693 / 2,743 M | still quadratic, but 349 / 1,375 / 5,460 M on the text now committed. The other row reproduces |
| COORD-1 | five patterns emit the shape in byte mode, nine when wide | true on unit 4's tree; 4 and 8 on T's corpus. utf8 is 3 on both |
| F20 | the list of missing sabotage rows | also S3678-S3680, S3714 and S3716. The note gives a command, `anchor_rows.py` |
| F3 | storing the two answers is enough to reproduce today's | also needed: today's judgement that the consumed part has a landmark, since it reads a run below the listing floor |

## Fixes by finding

| finding | where in the note |
|---|---|
| COORD-1 | "The hazard"; design item 10 |
| F1 | finding 3; "The general form" (cost row, witnesses); siblings [L3-BYTE-LANDMARK-WIN], [L3-RUN-CAP], [L3-BACK-CLIP] corrected |
| F2, F3 | "Remodels that land first", unit RM |
| F4 | requirements (D191 item 3); question 6; seam row 2 |
| F5 | question 6, constraints 1-5 |
| F6 | S4 SHARED, S4b `decline_rows[]`; finding 2 names the fresh-start half |
| F7 | question 5: census, remodel, feature |
| F8 | question 1's census table (the ruled figures in bold, T's beside them) |
| F9 | question 4: D160's form amended, the two emoji cells as known misses |
| F10 | finding 2; requirements (D191 addendum 3); design item 9 |
| F11 | question 4 "The off switch"; design items 7 and 8 |
| F12 | question 4: the population defined by dependence, three kinds |
| F13 | finding F-1 cites [L3-BOUNDED-RUN-REFINE] |
| F14, F15, F19 | register rows 19, 23, 14, 30, 10, 24, 31, 32, 12, 2 |
| F16, F17 | "Proposed rows", in the register's columns: the byte-chooser family, and scanning from exact context with the gap clause dropped |
| F18 | "Seams": contract and test column; the rate offer as its own crossing |
| F20 | RM's "checks that bind it"; the rows the span unit retires |
| F21 | old census removed; `withheld_census.py` marked superseded by `primed_census.py` |
| F22 | S2b |
| F23 | question 1 rows i, j, k |
| F24 | question 4, spec bullet |
| F25 | "What the wide run costs and gains", four texts; the 5.6% stated |
| F26 | requirements rows for D212 addendum 5; the paraphrase in quotation marks is gone |
| F27 | S11 (eleven readers), S13 (5) |
| F28 | [LOOK-STARTSET] in the siblings; K189, D186 addendum 3, "designed together", D207 against D160 |

Site map: every row re-run at T. "What unit 4's landing moves" names S6, S7 and S3 (a fourth derived fact).

## Open questions

None for the owner. `loss-stays` is answered by D212 addendum 6, and the table's off switch is already in his 2026-12-15
words. For the manager: two proposed register rows, a re-aim of row 10, and a kit request at the table's landing (rows
31 and 32). REQ-OPEN: the bench's six-table run has no result on record; it touches the table's numbers only.

## Checks

- `make -s test-plan-lint` rc 0 (0 failed); `make -s test-spec-history` rc 0 (11 passed, 0 failed); `make test-doc-lint`
  rc 0 (20 passed, 0 failed).
- Every site-map command re-run last at T; counts as printed in the note.
- One build of pcrec at T (`nice make -j2`). Census, growth, four-text and `qz` counts run on it; probes too.
- `scripts/summary_lint.py --drift`: checkers_lookaround.md and pred_mapping.md drift on main; not caused here.
- Not re-run: r268's answer check (111,000 subjects) and its reach run of 91 utf8 sabotage probes; the note cites both as
  r268's. Of the tie witnesses, `ba`, `abcd`, `x.*abc`, S458, S1096 and §3.7c were re-run and moved as stated.
- The wide build is r268's (/var/tmp/pcrec-pcrec/scratch/crit-looklocate/kit/pcrec-wide), one line off unit 4's tree.
- Evidence added in docs/dev/lanes/looklocarch_evidence/: primed_census.py, grow.sh, grow.c, anchor_rows.py,
  signcheck_four_texts.c.

## STATE AT HANDOFF

- Branch lane/looklocarch2, committed, not pushed. T = 2e72a94bc.
- Last rulings entry applied: none (looklocarch2_rulings.md is empty).
- Next: the re-check (first-unit identity and ruling lenses), launched by the manager. Re-check S4 and S9 after
  lane k192fix lands.

OWED: none
