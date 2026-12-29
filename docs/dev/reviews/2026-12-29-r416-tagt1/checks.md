# checks: findings, round tagt1 r416

## Read and run
- Read whole: finish_check.py, finish_pops.py, finish_replay.c, run_finish.sh, mark_regs.c, mark_finish.c, R/jobs/finish_clean.log.

- 74 mutants and 1 repair (switch 64) in ONE build, chosen by the environment variable PCREC_MUT: source R/checks/mkmut.py, diff R/checks/mut/all.diff, names R/checks/mut/names.json, logs R/checks/mut/log/. `a.N` = POPS 'named declined fields' (the mech arm), `b.N` = the default slice (`make test`), PCREC_MUT=0 is green.

## Findings

### CHECKS-1 A step over the LAST NEWLINE that is the only one to write is invisible to the minimizer: two states merge and a group is wrong
CONFIRMED on the unmutated SUBJECT. severity: answer (T1's listing; T2's emitted C). effort: one bound. blast radius: patterns whose only operations sit on the last-newline cell.
- Input: pattern `(?:a$(\n)|b$\n)`, subject `b\n`, S=0 E=2. Observed: walk by registers 0..2, group 1 = 1..2. libpcre2: group 1 unset. The origins walk is right, so the fault is after the origins.
- Command: `. R/checks/env.sh; python3 R/checks/ask.py R/subject/build/pcrec-harness R/checks/w/s 'ab\n' '(?:a$(\n)|b$\n)'` -> bad_reg 121, bad_fast 121 of 242 matches (every string over a, b, \n to length 6).
- Cause: `pcrec_dfa_has_ops` (src/ir/dfa.c, new) looks at `c < d->ncls` only and not at the cell `ncls`, the step over the last newline. It answers "no operations", `pcrec_minimize_dfa` then labels the cells plainly, and the state after `a` (whose last-newline list writes the position) merges with the state after `b` (whose list writes unset).
- Why the tests are green: no pattern of NAMED writes on that cell alone; S5856 (lists left out of the label) is caught by patterns whose ordinary bytes write; the random populations do not form the shape at the slice. Wanted: the bound `pcrec_dfa_ncell(d)`, this pattern in NAMED, and a row for the bound.

### CHECKS-2 The 32- and 64-field patterns are never judged: libpcre2 gives up on every subject, and the run is green
CONFIRMED. severity: maintenance (a named check that checks nothing); effort: small; tests/captures/finish_pops.py `fields`, finish_check.py.
- Observed (R/jobs/finish_clean.log): `fields: patterns 4 .. matches 6 .. groups set 72, libpcre2 gave up 6`. Per pattern (R/checks/fields2.py): 8 and 16 fields 3 matches each; 32 and 64 fields 0 matches, 3 of 3 subjects given up. So "a chain of 63 registers" (docstring of `fields`), the largest register count of the whole suite, has been walked zero times; only its slot-work ratio is read. The reach words `shift copy` are met by the two small patterns.
- `gave_up` is printed and nothing judges it, and nothing asks that each PATTERN had a match: `match` is asked of the population. In the default slice 10 patterns with a finish have no match at all (2 here, 6 of anchored, 2 of utf8: `-v` run, R/checks/w/v.log).
- They are right today: judged with `^(.*),([^,\n]*),..$`, which has the same groups and which libpcre2 finishes, 32 and 64 fields give 3 of 3 matches and no fault in the three walks. That judge pattern is also the repair. Wanted: red when a pattern of `named`, `fields` or `big` has no judged match.

### CHECKS-3 A decline or refusal in a population other than `named`/`declined` is never red, and a compile that dies after a decline line is counted as a decline
CONFIRMED with a stand-in harness. severity: maintenance; effort: small; finish_check.py:51-66, 137-143.
- R/checks/fake1: for each pattern over 60 bytes it prints `finish-listing declined its machine is over a limit`, then a `runtime error:` line, then dies on SIGSEGV; else the real program. Result: big 15 of 28 patterns lost, anchored 19 more, every population WRONG 0. (R/checks/w/fake1.log)
- R/checks/fake2: refuses every pattern of odd length (exit 1, no listing). big loses 15 of 28, page 136 of 250, anchored 126, family 364 of 693: WRONG 0 everywhere.
- Both runs are red by ONE word, `big never reached: loop`, because a single one of the 28 patterns (loops-3) reaches it. Take the loss anywhere else and it is green. The code comments call the run a reach control; the number of finishes is not in it.
- `listing()` returns `declined:` when j >= 0 before it looks at `returncode` or `runtime error:`; those two are looked at only when a listing began. Under the san jobs (san_scripts.txt line 99) a UBSan report on any declined pattern is therefore silent unless the run aborts it another way.
- Wanted: `big` and `family` in `expect` as "all have a finish" (28 and 693 today), a floor of finishes for the generated ones, `refused` red outside `declined`, and the exit code and `runtime error:` read before the decline line.

### CHECKS-4 A register that is never written reads as "unset" in the replay: a finish that forgets to write unset at its start passes everything
CONFIRMED (mutant 78). severity: answer in T2 (an uninitialised C variable), invisible today; effort: one constant; tests/captures/finish_replay.c, `walk_regs`, `r[i] = -77`.
- The comment there says "a register read before it is written shows". It does not: `groups()` turns every value below 0 into unset, so -77 is the CORRECT answer wherever the right write was "unset".
- Mutant 78: a start's list leaves out its PCREC_MO_CONST writes. `(a)??`, `(?:(a)|b)*`, `(?:|(a)(b))` lose their only initialisation. Row arm green, whole default slice green.
- With the poison changed to 1000000 (R/checks/w/replay77.c) the same mutant is wrong on all 769 matches of `(a)??`; the unmutated SUBJECT stays green on named, fields, big, family, empties, page, anchored, utf8 at the default slice (R/checks/w/t2). So the repair is known to be clean.
- S5850 (writes left out) does not cover this: it drops the position writes too, and those are what goes red.

### CHECKS-5 Eight one-line faults that give wrong groups pass the whole default run; none has a row or a named pattern
CONFIRMED, each with a pattern on which the SUBJECT is right and the mutant wrong (command: `PCREC_MUT=n python3 R/checks/ask.py R/checks/mut/build/pcrec-harness R/checks/w/s 'ab\n' PATTERN`). severity: maintenance, each guards an answer; effort: 8 lines in NAMED. FULL=1 was not run.
| mutant | site | pattern that shows it |
|---|---|---|
| 36 early end: a write over the last newline not seen | mark_regs.c find_settled, first loop `c < ncell` | `(?:a$(\n))??` |
| 53 label: the last newline's list left out | minimize.c op_labels | `(c)*(?:a$(\n)|b$\n)` (letters abc\n) |
| 54 the last-newline step left out of the refinement | minimize.c, the `ncell` loop over tails | `(?:(?:b$\n|(?s:.)|(a)$))??a$\n` |
| 55 retry starts built only if offset 0 can match empty | dfa.c origins_build, `empty |=` | `(?:(?<=a)|(b))` |
| 56 retry starts: an empty accept at the newline or the end not seen | dfa.c org_accepts, `natoms + 2` | `(?:$|(\n))` |
| 66 X+ greedy: the last required pass is a copy | nfa.c `once` | `(?:\b()|(a))+b` |
| 75 a state first met at the text's end, later with a byte to come, gets no row | dfa.c org_enter | `(?:$\n|(a).a)` |
| 78 | CHECKS-4 | `(a)??` |
- Four of them (36, 53, 54, and CHECKS-1) are one hole: the cell of the last newline as a STEP with its own list. The reach word `nl` only counts that such a step was walked, not that it wrote anything. A counter "a list ran on the last-newline step" and one "the retry's start is the only start that accepts at the end" would be the population form.
- 66: all four `X+` patterns of NAMED are lazy inside (S5867 is red on lazy ones); the greedy half of ruling R-1 has no named witness and the 1-in-12 slice of `empties` misses it.

### CHECKS-6 The mech arm runs three small populations; twelve faults are seen only by the random slice, most of the offset arithmetic by ONE random pattern
CONFIRMED. severity: maintenance; effort: name the patterns. Arm: run_sabotage_matrix.sh:4052 `POPS="named declined fields"`.
- Red only in the default slice: 21, 23, 24, 27, 29, 31, 35, 38, 51, 52, 76, 77. The constants k of operations and readings (`p`, `v`, `r = r + k`) hang on: a7.14 (23, 24, 27), a7.34 (29), log-dots (21). a7.14 is `((.){0,2})😀(?:(?:.b|.[é-ü])|(?:(.))+)(?:(...)?((?:[^a]){2,})|[é-ü])`; change the seed or the generator and the arithmetic is unchecked. NAMED has no pattern with a non-zero k in a copy.
- 77 (every start runs the list of offset 0) has the short witness `(?:(?<=a)()|b)?`; it belongs in NAMED.
- Mutant 35 undoes D247's wider stop. It is red by one word (`big never reached: early`), with `early` still 24,382 in named, 55,299 in family, 60,715 in empties. `(\w+)=(\d+)` ("the early end, one end left") is in NAMED for exactly this and is not asserted by itself.

### CHECKS-7 What the register allocation costs is not judged by anything; two of its choices change nothing in any tested pattern
CONFIRMED. severity: speed / maintenance; effort: small (a pinned count per named pattern, or an upper bound on copies run).
- Mutant 14, no sharing at all: green. Copies run: big 147,319 -> 163,504, empties 64 -> 4,916, anchored 1,183 -> 4,274; cycles in big 4,633 -> 7,787.
- Mutant 32, the loop takes the list the FEWEST bytes share: green. Mutant 33, the last newline never stays in a loop: green.
- Mutant 18, colouring without its copy-sparing choice (`colour`, the `want` loop with `first`/`next`): every printed count of every population is the same. Mutant 20, least crowded first: the same but for cycles of copies, which go away: big 4,633 -> 0, utf8 433 -> 0. So the two orderings have no measured benefit in this suite: either a witness, or less code.
- Mutant 39, the slot analysis charges no budget: green. No pattern reaches the decline "it is over a limit" from that pass; the DECLINED entry `((a)|ab){0,4000}c` stops at "its machine is over a limit", which comes before it.

### CHECKS-8 Decline rows without a witness
CONFIRMED for the tests, SUSPECTED dead for the code. severity: maintenance; mark_finish.c:22-66.
- No pattern of DECLINED meets "a program with '&'", "the character-stepped DFA", "a construct the DFA only approximates", or any of the five names of `unserved_reason`; removing each (42, 46, 41, 47) is green. The entries for \K, a callout, a backreference, a lookaround group and a called group all end at "needs the VM", the row before.
- '&' is reachable: `--features all,bool-ops --no-captures '(a+)b*&\w+'` says it; with the row removed the next row says "no moving group". `unserved_reason`: five patterns tried, none reached it. What would settle it: an assertion instead of a table, or one pattern per name.
- Mutant 62 (an NFA over its cap refuses the compile instead of declining, the changed line in `decline_arrival`) is green too. I found no pattern that reaches it: the automatic route gives up on its work budget first (7 sizes tried).

### CHECKS-9 Rows whose header names a pattern that stays green, and a reach line that proves only that a finish exists
CONFIRMED. severity: doc; effort: small.
- S5865 and S5872 are "Meant for `(a*)(b*)`". On both plants that pattern is right (769 matches over a, b to length 6). They are red through others: `(a??)(b*)`, `(a)??` for S5865; `(a+)(\s*$)?`, `(a)?(.)*.` for S5872. S5850 and S5851 are red on theirs, as are the 16 others that name one pattern.
- S5851 is described as "one byte late"; the plant subtracts 1, so the value written is one byte EARLY.
- S5858: the header says "a thread that reaches a state another thread has passed", SAB_DESC says "at an accept two threads reach"; the header names `(a)?(.)*.`, the reach line asks `(.)?.*`.
- SAB_REACH of all 23 rows is `finish-listing end` for a pattern: true on the clean tree and on the plant. It does not say the planted site ran. S5869 and S5870 ask it of `(a+)(b)?`, which has neither a lookaround nor \G; S5868 of three fields, while the check it needs starts at eight.
- S5869 is red as an internal error of the build, not as a wrong group; S5872 partly as a crash (4 BROKEN compiles). Red all the same.

## PROBED-AND-HELD

- 74 mutants of the finish's code and 1 repair (75 switches). Row arm (named, declined, fields): 24 red, 50 pass. Those 50 through the default slice: 12 red, 38 pass. The unmutated switch build is green in both.
- Survivors that are equivalent, with the reason: 8 (the hash still parts the sets; the real form, 71, is red 14 times); 9 (an offset that moves without its set moving changes z, so the set splits as well); 16 and 17 (`pot` is a free label, the same one is used by lists and readings); 40 (a loop step r = r + k would run past the finitely many old values, so it cannot exist); 60 (the list is cut at the first accept, and the retry drops its accept); 63 (record identity only); 5, 44, 59 (work only); 69 (a finish is never copied by the memo); 73 is 36 again.
- 28 (one mark of a pair unset alone): 0 listings differ in 323 patterns with a finish. The clause in `reading` looks unreachable, and `groups()` of the replay applies the same rule itself, so the replay could not see it either.
- Survivors WITHOUT a witness, not claimed equivalent: 2, 12, 22, 25, 26, 49 (hunted, except 49, over up to 616 patterns with a finish; listings differ for 12 and 26 only, no wrong group).
- Generated patterns against libpcre2 on the unmutated code: 1,310 patterns, 1,186 with a finish (grammars: newlines and assertions, long separators, X+ over empty bodies, copy cycles, assertions behind S). No wrong group. Exhaustive subjects over a, b, \n to length 6 or a, b to length 7, plus 150 random ones to length 39. CHECKS-1 was found by reading, not by these: the shape is rare.
- The 32- and 64-field listings are right when judged by an equivalent pattern (6 matches).
- The three walks: no fault hid another. Registers-only faults show at `registers`, loop and early-end faults at `as it will run` only, construction faults at `origins`.
- Reach table: every word asked is non-zero in the clean run, so an inverted clause is red; a DELETED clause is not noticed by anything (the table has no reader). Lowest counts: `fields` shift 6 and copy 6 (two patterns), `big` loop 10 (one pattern), `cycle` in named one pattern. Counted but not asked: ctx and cycle in big, cycle in family, ctx in empties, copy in page, shift, copy, nl, ctx, cycle in utf8.
- An empty or truncated listing: no `end` line is BROKEN, no `registers` line is BROKEN, an unknown key is a red line number. Not read by the replay: how a state is entered (second number of `state`).
- Lists: run_finish.sh is in the Makefile's test-anchored-match group, in san_scripts.txt and in cloud_san_shards.tsv; the 23 rows are in cloud_mech_shards.tsv; populations.tsv moved its source-file counts. It has no row for the finish's own populations (39 named, 22 declined). The anchor check: the coordinator's run, `anchors ok` for all 23.

## Not reached

- FULL=1 (a quarter of an hour at 8 jobs) on the survivors: some of CHECKS-5 may be red there. `make test` does not run it.
- scripts/m6read_check_sab_anchors.py was not run by me. No mutant of compile.c, frame.c, kset.c, scanedge.c, select_engine.c.
- UCP, `-i` outside `anchored`, and compile options have no population and were not probed.
- Compiles used: about 100,000 small ones, nearly all by the suite's own default run on 51 switches (brief (b)); the hunts took about 12,000, over the 6,000 of COMMON.md.

## End

CRITIC COMPLETE
