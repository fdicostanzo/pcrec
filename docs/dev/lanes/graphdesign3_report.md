# graphdesign3 report: [GRAPH-FORM] design rev 2 (`docs/design/graph_form.md`)

Lane graphdesign3 (opus), 2026-12-01, branch `lane/graphdesign3` cut from main 9753d0e8f. Design only: no edit
under `src/`, `cli/`, `lib/`, `memfn/src/`, `tests/`. Inputs: r129 (`docs/dev/reviews/2026-12-01-r129-graphform2.md`,
its "Manager rulings" win over the draft) and r130 (`docs/dev/reviews/2026-12-01-r130-gfdesign-pred2.md`, as ruled).

## STATE AT HANDOFF

OWED: none

STATE: done. `docs/design/graph_form.md` rev 2 committed (REVISION 2 block above REVISION 1; changes marked
inline `[r129 <ID>]` / `[r130 <ID>]`; new section 3.11, the size-bound table). The committed model gains
`docs/design/graph_form_model/gfmin.py` (imports `gfmodel.py` unchanged; minimized machines), the pools `a1.txt`
and `growth.txt`, and rev 2's outputs in `out/`; its CLAUDE.md lists them. Rulings file
`docs/dev/lanes/graphdesign3_rulings.md`: empty at every read (before each commit and before this report); last
R-n applied: none. Neither STOP RULE fired: the twin as a minimization input brings the minimized model to 0 wrong,
and every bound is charged to an existing cap (the RESOLVE quadratic to the reverse build's 32,000-state cap)
with no new seam.

Numbers (each with its command; `boracle` built in `$PCREC_TMPDIR/scratch/graphdesign3/` from the model's
`boracle.c`, libpcre2 10.46; `M=docs/design/graph_form_model`; `O="rev1=True rev_scan=min rev_accept=min
rev_lower=past"`; every run `BORACLE=<scratch>/boracle python3 -I $M/gfmin.py POOL 5 $O ...`):
- PREMISE TEST (A1): r129 REVSIM's `minim.py` copied to scratch unchanged, `python3 -I minim.py p1.txt 5` ->
  `wrong {'first': 228, 'last': 228, 'none': 0}`; `TWINKEY=1` -> 0. Committed model, `$M/a1.txt twin=rep
  switch=all` -> `cases=48427 wrong=228` (witness `(?<=ba)d|ba[cd]` on `bad` from 1: nomatch vs libpcre2 `2 3`);
  `minimize=False` -> `wrong=0`. Reproduced.
- Rev 2 rules, minimized (`twin=joint switch=tent`): a1 48,427 / all1 149,240 / wide 90,739 / all2 222,395 /
  rand1 120,300 cases, 0 wrong each (631,101 total). Skipped as not admitted (unbounded bodies): 2 in all1, 2 in
  all2, 7 in unb.
- Plants: `twin=rep switch=all` a1 228, all1 0, all2 28, rand1 28 wrong; `fkey=truth` all1 521, all2 1,356,
  rand1 1,178 wrong (minimum witness `a+?(?=a?b)` on `aab`, planted `0 2`, libpcre2 `0 1`).
- Growth (`GFMIN_CAP=200000 ... $M/growth.txt 0 $O count=1 switch=all|tent`): `(?<=ab{n})b*` n = 2..64: ADMIT
  5/7/11/19/35/67, RESOLVE (tentatives only) 8/17/47/155/563/2,147, minimized 13/24/58/174/598/2,214;
  `(?:(?<!ab{n})a|b(?<=aab{n}))+` RESOLVE 513 (all) vs 461 (tentatives) at n = 16.
- Cited, not re-run: r129 COMPLEXITY's model counts and today's-binary RSS (3.11), r130's span counts (3.4).
- Witnesses checked against libpcre2 with `boracle` this session: `ba*r(?=baz)` barbaz 0 -> `0 3`, barbax ->
  nomatch; `(?<=foo)ba*r` foobar 3 -> `3 6`, xoobar 3 -> nomatch; `(?<!foo)ba*r` xoobar 3 -> `3 6`;
  `(?<=ab)c|^d` xabc -> `3 4`; `\G(?<=ab)c` abc 2 -> `2 3`; `(?:(?<=ab)xy)??` abxy 2 -> `2 2`;
  `(?:a|ab)(?!ab)` ab -> `0 1` (search); `xa+(?=b)|ya+(?=bb)` xaab and yaabb -> `0 3` each;
  `(?<=ba)d|ba[cd]` bad 1 and `(?<=ba)c|ba[cd]` bac 1 -> `2 3`; `ab(?=c$)`/`ab(?=c\Z)` abc -> `0 2`, abcd ->
  nomatch.

## FINDINGS APPLIED

r129 (one line per id; "where" = rev 2's section):
- A1 FIX-NOW: the twin is a minimization input: phase in `init`, the switch a labelled transition `SW`, joint
  ADMIT+RESOLVE partition (3.9; 3.2 item 5's contract); M2-0/M2-1 evidence; twin-partition plant (6.3).
- A2 MANAGER'S CALL applied: `adfa` and `nedfa` PRIME from the shared per-direction table with their own
  start-index columns; ENG_ATTEMPT and its `\G` arm DECLINE by a 6.1 row with the reason (3.6, 3.8, 3.10, 6.1).
- A3 FIX-NOW: `adist` value readers listed with S-rows; truth-key plant witness (3.2 item 5, 6.3).
- A4 FIX-NOW: per-build-site lowering-record table (3.1).
- A5 FIX-NOW: `primed` found by object; emit_dfa.c:15031's positional read replaced; seed axis delta declared (3.6, U2).
- A6 FIX-NOW: priming table = unprojected joint closure; projection at the start-index column (3.6).
- A7 FIX-NOW: PR-2 sub-position quoted; C-63 `a(?=(b))` --no-captures cell at U4 (2.2, U4).
- A8 FIX-NOW: `primed` conjunct precedes the hat's assertions; witness `(?<=ab)c\b` (3.10, 6.3).
- D1 FIX-NOW: "at most twice" corrected: RESOLVE C(n+2,2)+O(1), not removed by minimization; charged to the
  reverse build's state cap (binds n ~ 250); tentatives-only switch; CPU witnesses; cheaper-RESOLVE PLAN row (3.9, 3.11, Part 8).
- D2 FIX-NOW: DECLINE as the machine fact `dfa_primed(d)` read by every listed site; the kit's window RESEED
  withheld as a FACT event (3.10).
- D3 FIX-NOW: start-index column as the `s1u` generalization behind one accessor; 79-line reader grep (3.6, 3.10, Part 8).
- D4 FIX-NOW: forward lookahead O(2^after) stated, charged, witness `x(?=.{15})`; 6.2 size column (3.11, 6.2).
- D5 FIX-NOW: priming/product O(prod(w_i+1)) stated; "never the product" withdrawn; charged (3.6, 3.11).
- D6 FIX-NOW: payload cells charged to K7 at interning; witness `(?:a(?=a{0,1000}b))*` (3.2 item 3, 3.11).
- D7 FIX-NOW: sparse walk/tuples charged to K7; witness `(?:ab(?<=ab)){512}` (3.2 item 4, 3.11).
- D8 FIX-NOW: owner question 1's other-answer cost restated (1.1, open question 1).
- D9 FIX-NOW: row 19's walker is U1's first commit with its own plant (U1, register rows).
- D10 FIX-NOW: PR-4 interim shape declared as a departure completed at U5 (3.2 item 5, U2, U5, open question 5).
- D11 FIX-NOW: first-default obligations (minimizer, abi, D195) on U3 or U4, whichever lands first (3.3, 6.3, U4).
- D12 FIX-NOW: U1-U4 keep today's three-value messages; new refusals are the restriction unit's (3.7).
- D13 FIX-NOW: altnf.c:471 presence guard required at U8 with its cell (1.2, U8).
- D14 FIX-NOW: the 6.2 classifier by a separate D27-style author lane (6.2, U3).
- D15 FIX-NOW: E2's `$` stated per host (6.4).
- D16 FIX-NOW: 51 single-occurrence rows; ceiling named empirical; two-sided exact pins (U2).
- D17 FIX-NOW: CPU pin calibrated after B2, with a REACH line; U2 needs B2 (3.3, U2).
- D18 FIX-NOW: plants re-aimed to variable-width witnesses with row-naming REACH (6.3).
- D19 FIX-NOW: `Mach.noacc` named as RESOLVE's sibling; accept-admission field row, trigger U2 (3.9, Part 8).
- P1 PLAN: named as a pre-existing hazard and a manager K-candidate (3.11, open question 7).
- Readiness READYU1-1..-7, READYU2-3, READYU2-4, READYU3-1, READYU3-6, READYU3-7: applied (2.1, 2.3, 2.4, 6.3, units).
- DOC REVSIM-3 (as FIX-NOW): twin and `primed` keyed on the checker list (3.6, 3.9); FIXIND-7: row names, not
  numbers; FIXIND-9: whole-library scope labelled LEAN (Bound-by, 7.2); SEEDSIM-8: retry/rev-end/landmark rows corrected (3.10).

r130:
- N1 FIX-NOW: formability query by reach, seeing `A_CTX`, `\b` and consumed-side reach; r130's witnesses (7.2, 1.3).
- N2 FIX-NOW: host-side anchors as span-relative members; `/\d+/ & /^\d$/` in U7's scope (1.3).
- N3 DOC: WHOLE row with the end anchor inside the machine; `(?:a|ab)(?!ab)` WHOLE `ab` oracle cell; FIND-ALL retry a machine property (3.4, 6.3, 7.2).
- N4 FIX-NOW: room per machine ROLE; per-node check over exact roles (Bound-by IDEA, 3.7, 7.6).
- N5 REQ-OPEN: default-target-extras with both sides and the lean (REQ-OPEN, 3.7, open question 6).
- N6 FIX-NOW: dead span rows (in: thread dies; out: discharged) (3.4).
- N7 DOC: WHOLE conjunct only where the program fixes the mode; no WHOLE-only artifact (7.2).
- N8 DOC: whole-library scope labelled the LEAN (7.2).
- N9 DOC: widened-labels decided by construction side (a), routed, side-(b) seam named (7.5).
- N10 DOC: subsumption needs the other members equal (3.4).

## OPEN QUESTIONS

- compare-means (REQ-OPEN, unchanged).
- vm-fallback-regex-text (REQ-OPEN, unchanged).
- r130 N5 default-target-extras (REQ-OPEN; the predicate manager's owner question, lean "include both").
- r125 F4 (iii) and F12's PLAN (queued by the predicate manager, unchanged).
- D196 add. 2: the MANAGER READING, stated as a reading; the other answer's cost now stated (open question 1).
- PR-4's interim shape as a named departure (manager's to rule; recommendation: accept).
- U6 vs client 8 for the unbounded path-final lookahead (unchanged).

## READINGS TO TEST

- The ENG_ATTEMPT branch of compile.c can return the overflow decline result (else a per-pattern `analyses[]` row).
- The WHOLE row with the end anchor inside the machine is exact (hand-worked; r130's post-filter mismatch counts not re-run).
- The by-reach formability walk on `/(?<=a)b/ & /b/` (error) and `/a(?<=a)b/ & /ab/` (formable): hand-worked.
- The `primed` start-index column's projection (gfmodel builds no projection; argued, not run).
- The seed-site PRIME rows for `adfa`/`nedfa` and the DECLINE readers (not modelled; r129 SEEDSIM's 16,800-case truncation run is the window's evidence only).
- Each 6.3 plant's REACH reaches its named row (the U2 lane's REACH check).
- The `xa+(?=b)|ya+(?=bb)` truth-key pair fails a truth-keyed minimizer (r129 hand-derived; correct answers checked here, planted side unrun).
- K7's RESOLVE charge binds only at n ~ 457 (hand-computed, ~n^3/2).
- E2's `$` per host (6.4): U4's oracle cells.

## SELF-CHECK

- Every r129 id (A1-A8, D1-D19, P1, readiness and DOC lines) and every r130 id (N1-N10) has a line above and an
  inline tag in the design (grep `r129[^]]*\bID\b` / `r130[^]]*\bID\b`: each >= 1).
- No edit under `src/`, `cli/`, `lib/`, `memfn/src/`, `tests/`; scratch only under `$PCREC_TMPDIR/scratch/graphdesign3/`.
- No plan.md line cites, no spec line cites; plan rows by TAG.
- The model's `gfmodel.py` defaults unchanged (gfmin imports it); the "Not modelled" list restated with what rev 2 covers and what it still does not (3.9).
- Rulings file re-read before each commit and before this report: empty.
