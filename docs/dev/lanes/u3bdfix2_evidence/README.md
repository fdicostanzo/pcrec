# u3bdfix2 evidence (r207 fixes to checkers.md 3d-B / 3d-D)

- `scripts/patch5.py` = u3bdplan's `patch4.py` with the pin/pinb landing models searched at the ROW'S OWN signed
  offset K (r207 U3BD-6 (a): patch4/row4 passed offset 0 on every row). `row5.sh`/`drill5.sh` = row4/drill4 with only
  the pin and pinb legs, each control reported `IDENTICAL` where its text equals the subject's (r207 lesson 2).
  `gK.tsv` adds one K > 0 primed row (the critic's `(?<=ab)xy?(?=zz)` shape). Job `200-u3bdfix2-drill5` (boxqueue,
  green, 2026-12-10). Raw rows `out/drill5/*.out`, tabulated by `tab5.py` -> `table.txt`, verdicts by
  `verdict5.py` (rule in its docstring, fixed before the run) -> `verdict.txt`.
  Re-run: `scripts/boxqueue add --name 200-u3bdfix2-drill5 scripts/200-u3bdfix2-drill5`, then
  `python3 -I scripts/tab5.py <out>/{g5,g4,gW,gK}.out <outf>/gF.out > table.txt; python3 -I scripts/verdict5.py table.txt`.
- `scripts/fresh_fact3.py` = review r207's critic instrument (kept as written): `fresh_fact2.py` plus the LENGTH-FOLD
  branch. `out/fact3_lengthfold.tsv` (RUN inline, lane build of main 5c286f04c's src): pattern, count of
  `rx_prime_fwd_class`, fresh_fact2's reading, fresh_fact3's reading, for the three `census-unread` artifacts and the
  control `(?<!item )done`.
