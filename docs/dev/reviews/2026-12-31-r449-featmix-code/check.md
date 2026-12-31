# check findings

## Findings

### CHECK-1 (CONFIRMED by reading; doc; trivial) the matrix header names the wrong rows
tests/mech/run_sabotage_matrix.sh, the `mixed, factproof` paragraph: "the `facts` arm missed both fact bugs S6055 and S6056 plant".
The two fact bugs are S6054 (distance) and S6055 (width); S6056 plants in fact_proof.py. Fix: "S6054 and S6055".

### CHECK-2 (CONFIRMED; maintenance; small; a next row only, the 246 committed texts are right) `convert` answers three legal shapes wrongly instead of stopping
Spec 7.13 p2/p2a/p3 against `Oracle` (check/adv.py, my own matcher check/ref.py):
  `^a+$&aa` on `xaay`: oracle no match, spec table [1,3)  (`^`/`$` in the LEFT operand are put on the subject, not the stretch; also `(?:a+$&aa)b` on `aab`)
  `(?:~b&[ab])` on `ba`: oracle no match, spec table [1,2)  (parts[0] is taken as the left operand though it is a complement; `~b` is then a literal)
  `(?:\w+&(?:.{2,}&~ab))` on `abc`: oracle no match, spec [0,3)  (a grouped chain in a filter goes to libpcre2 with `&~` as characters)
pcrec compiles all three. A row of these shapes gets a wrong committed answer and the corpus line then blames pcrec ("wrong answers"); with texts
that do not separate the two readings it is green and the row's intent is untested. mixed_set.py `convert`/`chain`. Smallest fix: raise SystemExit there
(as the back-reference guard does) when parts[0] starts with `~`, holds a bare `^`/`$`/`\A`/`\z`, or a filter holds a grouped `&`.
Also `(?i)x(\d)`: OPEN does not know `(?i)`, counts it as a capture group, IndexError (loud; same guard).

### CHECK-3 (CONFIRMED; answer; small) a group wrongly said never to be set (`=dead`) is only counted, though the method can prove it
fact_proof.py `group_claims` yields `=dead` as "cannot be said"; the header lists it as unjudgeable. The marks already in that function do it:
put \x01..\x02 around the group and ask `(?:MARKED)&(?s-i:.*\x01.*)`; `empty` = the group can never be set. check/dead.py over the corpus:
of the 16 dead claims the suite reaches 14 are proved, 2 refused (`conditionals` missing from the features line). A listing that turns every
`tracked` group into `dead` is the plant (see the all7 run below). Fix: about 3 lines in group_claims, its header sentence, one floor line.

### CHECK-4 (CONFIRMED; answer; one line) a claim that pcrec refuses to parse is counted "refused" and never red: an impossible length passes
Plant (check/wrap.py `all7`, FACTS_PCREC): the shortest length one too large. For a pattern of ONE length the fact becomes `[5,4]`, the filter `.{5,4}`, the answer
"refused: numbers out of order in {m,n} quantifier": two such wrong facts in the asked part gave no FAIL line (check/w.all7.out, `refused claim` 2; no width line in w.all7.err).
So the width kind cannot name a wrong shortest length on a fixed-length pattern, the commonest shape. The clean count of refused claims is 0 in every kind.
fact_proof.py main: `if what == 'refused': count[...]`. Fix: append that line to `fails` (print nothing else).

### CHECK-5 (CONFIRMED; answer; small) pcrec dying on a pattern reads as "the pattern itself is refused"
`one()` takes any non-zero return code of the listing as a refusal, a known reason with no bound. Plant: the listing ends by SIGSEGV on 92 corpus patterns
(check/w.crash.*): rc=0, `checks failed: 0`. `ask1` has the same reading for the prover (a crash gives `refused: ` and an empty message).
Fix: raise/FAIL when returncode is negative, or stderr does not start with `pcrec: `.

### CHECK-6 (CONFIRMED; answer/coverage; small) the sweep reader is checked on helper functions, not on the sweep: main() can drop `&` and stay green
Plant P1 (check/P1.patch): `main()` turns every row back to plain bytes, so the whole sweep reads `&` as a character, and compile_stream_ir,
compile_stream_ir_auto and compile_stream_stderr pass `--features all`. mixed_check: 12 pass, 0 fail, "94 rows, 61 with `&`" (check/p.P1.*).
Only compile_stream_c (default, vm) and compile_stream_facts are called; main's own path and three streams are not. This is S6050's defect one call later.
mixed_check.py `sweep()`. Smallest fix: run the program itself once over the set (a short sweep, tree against itself) and read its
`rows compiled with their own features: 61` line, and add the three functions to the ones `one()` calls (their output holds the module stamp or the refusal).

### CHECK-7 (CONFIRMED; coverage; one line) the sweep's facts stream can lose every row of the set as "too large"
`one()` accepts any `too large` on the facts stream and prints it. Plant (check/wrapm.py): `--emit-facts=byte,utf8` always answers "pattern too large":
0 rows of 94 reach that stream; all 12 checks pass (check/w.tl.*). Today 2 rows are too large (password, ucp-short-and).
Fix: count the rows on the facts stream and hold it at a floor (today's number), as the kinds are; or name the two rows.

### CHECK-8 (CONFIRMED; coverage; small) "cannot be said" has no known list: a spelling the reader stops reading is green below the 2 % slack
Plant `spell`: group places and runs written in another way, and an unreadable width, on one pattern in 60 (124 facts): rc=0 (check/w.spell.*). `spelling not read` is 0 today
and an unmatched `width` yields nothing at all, not even a count. floors.tsv holds names for `not asked` reasons only.
Fix: hold the names of `cannot be said` as `reason` lines too (same loop, 7 lines), and yield "spelling not read" for a derived width that does not match.
Consequence of the slack, for the record: 2 % is 73 byte, 55 distance, 40 width, 40 first, 18 run, 8 group claims and 51 patterns.

CHECK-4, shown by the lane's own row: S6055 (built and run whole) makes 13 WRONG lines, while three more patterns of the same bug end as `refused claim` with no FAIL.
CHECK-3, the plant: `all7` turned 569 more groups into `dead` ("a group said never to be set" 16 -> 585): no FAIL line names a group.

### CHECK-9 (CONFIRMED; answer; small) three filters written too weakly stay green: their twins only test one side
Plant P2 (check/P2.patch, whole suite): has_run drops the FIRST set, `length` drops the UPPER bound, `place` SS drops the group's END.
rc=0, 11801 proved, no floor crossed. From then on a wrong upper length, a wrong run head or a wrong group end is "proved". The code says
"a filter written too weakly loses its twins"; true only for the part the twin changes (run: tail; width: lower bound; SS: both at once).
Fix: a second twin for those three (`[\x01]`+sets; hi-1 where hi is finite; end alone moved), counted by the same `twin` lines.

## PROBED-AND-HELD
- Expected answers: my own matcher written from spec 7.13 (check/ref.py, no libpcre2, no mixed_set) agrees with `Oracle` on all 246 committed texts,
  spans, groups and find-all counts (check/judge_ref.py: 0 differ), and on 24 further cases (check/adv.py), all outside the shapes of CHECK-2.
  No expected match comes from pcrec. From pcrec's mouth: the three `perr` offsets, and the kinds groups-*, engine-vm, can-be-empty, needed-byte, search-*, refused.
- S6050-S6053, S6056, S6057 run whole, S6054 and S6055 built and run whole: all red, FAIL lines as each header says (S6054 4 WRONG; S6057 the twin floor 893 of 2638).
- Not planted by any row: mixed's `--list prints other kinds`, `a kind with no line`, `other answers under --engine=dfa`, `wrong answers`; factproof's `REASON not in floors.tsv`,
  the plain floors, the byte/run/first/group writers. Not findings by themselves; CHECK-9 is the one with an effect.
- One wrong fact per kind in the untested part (patterns with a lookaround or \b): 9,915 spoiled facts with the dead groups; the only 7 FAIL lines are 2 patterns where `\b`
  is a plain character, i.e. asked. All others unseen. The suite's header says so and prints the counts; accepted as declared.
- Moved pins: S2 auto and forced lose one row each, the same pattern and options re-keyed to tests/mixed/groups.rxt:144; d3 census and rxtsource counts only grow (+88 compiles,
  +5 files, +94 blocks); cloud mech table: S6050-S6057 added, no row or weight lost, 2669 rows = 2669 sabotage files.
- Lists: TEST_SECTIONS, .PHONY, cloud_test_shards, san_excluded, tests/CLAUDE.md, docs/testing.md, the matrix's arms all name both suites. SKIP needs a missing 10.46; CI pins it.

## End
CRITIC COMPLETE
