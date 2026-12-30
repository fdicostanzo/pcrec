# CHECKS: findings, round tagt2 (r418)

## Findings

### CHECKS-1 Four one-line mistakes in the new emitter give wrong groups and every new test I could ask stays green
CONFIRMED. Severity: answer (a hole in the tests; the subject itself answers all of these right). Effort: a few lines. Blast radius: tests/captures/finish_pops.py `NAMED`.
Tool: 80 mutants in one build (checks/mkmut.py, mut.json, log/mini.txt), chosen by PCREC_MUT. Asked: the `named` patterns (what the `moving` arm asks), then from the default set `anchored:61:60` and `utf8:7:24` (for the second mutant `empties:1:60` too), every pattern of moving.rxt and of slice `corpus:3:7` that holds an anchor or a lookaround, and the six `moving` rows of fixed_cases.tsv.

| mutant (src/gen/emit_finish.c unless said) | witness, all libpcre2-checked | mutant answers | right |
|---|---|---|---|
| 21, `write_end`: `c == nl && read[c] < 0 ? last : read[c]` becomes `read[c]` | `(?:(a)$\|(a)(?!\n))` on `a\n` | group 2 = 0,1 | group 1 = 0,1 |
| 56, src/gen/emit_dfa.c `pcrec_emit_dfa_retry`: `.length` is the match's end, not `subject_length` | `(?:\|(a)$\|a)` on `aa`, find-all | second match 0,1 sets group 1 | group 1 unset |
| 39, `write_start`: `same` does not compare the list | `(?:^()\|)[ab]*c` on `c` | group 1 unset | group 1 = 0,0 |
| 62, src/gen/emit_comb.c `emit_span_match_def`: the start-position guard left out | `(?m)^(.*),(.*)$`, `-e utf8`, `rx_match` at byte 1 of `é,b` | -1 | -7 (PCREC_ERR_STARTPOS) |

- 56 changed the text of 18 named, 134 other default and 9 corpus artifacts and no answer: no test has a retry whose reading depends on what stands after E. The search's and match-here's `.length` are guarded (mutants 57, 58 are red).
- 21 and 39 change no artifact at all: no pattern of those sets reaches the line's second half.
- 62 cannot be seen by design of the driver: fixed_drv.c skips each start inside a character (`continue` under `utf`), and `emit_span_match_def` is a new copy of the guard. With `-futf-check` the same mutant also loses -9 on an ill-formed text. No suite asks that option, or a start inside a character, of an artifact with moving groups.
Fix: the first three patterns go into `NAMED`; one check that `rx_match` and `rx_match_caps` answer what `rx_search` answers at a start inside a character, for one match-here-by-search pattern in UTF-8, with and without `-futf-check`.

### CHECKS-2 Five more wrong mutants are seen only by random patterns; the `moving` arm, and so a sabotage row, would miss them
CONFIRMED. Severity: maintenance. Effort: five lines in `NAMED`. Design section 8 asks that a mistake be red "by a pattern NAMED in the suite, not only by chance".
Green on all 58 named patterns; red in the default set by the one random pattern shown:
| mutant | what caught it | a pattern to name |
|---|---|---|
| 24, the step over the last byte is not asked to be a newline (`write_state`, `own`) | utf8, `(((?:b\|(?:\A[^a]\|[^a]))\|.)){0,3}?$\n?` | `(?:(a)$\|(a))(\n\|b)` on `ab` |
| 20, `write_end`: the reading at the text's end not looked at (`ncls + 1`) | anchored, `(?im)((b\|((?<=\n)))\|\z)` | `(a)(?:\z()\|)` on `a` |
| 27, `own` compares only the lists, not the states | anchored, `(a)?(?:(.)$\n(a)?\|a\n)(b)?` | `(?:a$\n(b)?\|a\n(b)?c)` on `a\n` |
| 32, `find_used`: the reading at the text's end not looked at | anchored, does not build | `(?:(a+)c*\z\|a+c*)` |
| 35, `find_used`: the retry's starts not looked at | anchored, does not build | `(?:\|(a+)b*)` |
The step over the last newline (`own`) stands in ONE named artifact (`step-nl=1`, finish_clean.log), `(?:(a)$|(a))(\n)?`; nothing but a newline can follow there, so its byte test is never the one that decides.

### CHECKS-3 The early end can be taken out of the emitted C and nothing is red
CONFIRMED. Severity: speed (D247's "wider stopping rule" is what it writes). Effort: one line.
Mutant 29: `write_state` and `find_used` ignore `regs.settled`. 21 of 58 named artifacts change, all answers stay right, and the REACH shape `early` is still found 33 times (44 on the subject). Its expression in moving_check.py, `\ns\d+:\n    goto end`, also matches every state that has no step out, which is written the same way. finish_check.py's `early` counts the listing's early ends, not the emitted ones. So the emitter could walk every match to its end and stay green.
Fix: one named pattern with its own text check, for example that in `(\w+)=(\d+)` the state after `=` is a bare `goto`; or a count floor between 33 and 44.

### CHECKS-4 Three times the registers on the 28 large patterns, and nothing is red
CONFIRMED. Severity: size, speed. Effort: small.
Mutant 77, src/opt/mark_regs.c `colour`: each set gets a new register (`c = g->r->nreg`). Named: 4 artifacts change, answers right. `finish_check.py .. fields big` on it: 32 passed, 0 failed, while its own print says `registers 65` for the largest (21 on the subject) and `cycle=0` (4633). finish_check.py reads the number (`d['regs']`, line 96) and only prints it (line 153). r416's F14, carried to this step, asks to PIN the register copies run for the 28; I found no pin of copies or registers in tests/captures. The step changed `colour` itself (both orderings dropped), so this is the line that needed one.
Fix: a ceiling on registers and on `copy` for `big` in finish_check.py.

### CHECKS-5 moving_check.py says "every group right" where nothing was compared
CONFIRMED by feeding it. Severity: maintenance (a check that cannot fail on these paths). Effort: about six lines. All in tests/captures/moving_check.py.
(a) Where libpcre2 gives up, the forced VM is the only judge, and the comparison is `zip(subs, got[0], vm[0])` with `'rc-' not in y`. checks/judge.py makes libpcre2 say `error -47`, damages the DFA's answers, and gives the VM (i) no lines at all, (ii) `rc-2`, budget spent, in every column. Both print `PASS: page:61:4: 4 patterns, 1746 matches in five ways of asking, every group right (.. for 4 alone)`, 0 failed. (ii) is the likely real case: a pattern that exhausts libpcre2 is one that exhausts the VM. Fix: require equal line counts, count the columns really compared, and call a pattern with none `unjudged`, which has a ceiling. No ceiling exists for "for N alone" either.
(b) The whole-text column goes missing in silence. `F.answers` returns whether the `(?:P)\z` artifact compiled; fixed_check.py holds that to a floor (`FLOOR['whole']`), moving_check.py never reads it. With a pcrec that refuses every `-p wh` compile (checks/fake/pcrec, FAKE=wh): `PASS: page:61:6: 6 patterns, 14942 matches in five ways of asking`, though four were asked. Fix: count `got[1]`, with a floor.

### CHECKS-6 The new `--emit-ir` refusal row has no test
CONFIRMED. Severity: maintenance. Effort: one line.
Mutant 65, src/core/compile.c `irr_moving` answers false: `--engine=dfa --emit-ir --pattern '(a)|b'` then says `internal error: --emit-ir met a DFA artifact with captures verdict 4`. A grep of tests/ for the row's words ("second walk over the match", "finds its capture slots") finds no test. Its neighbour `fixed` has one (tests/core/run_core_tests.sh:916); this needs the same line.

### CHECKS-7 Two more changed lines of `pcrec_mark_finish_attach` that the named patterns do not reach
CONFIRMED as to `named` only; I did not run the other suites on them. Severity: maintenance. Effort: two rows in `DECLINED` / `NAMED`. src/opt/mark_finish.c.
- 66, the `PF_NEVER_MACHINE` test dropped: `(a)?(?!)b` under `--engine=dfa` compiles on the subject and is refused on the mutant ("a lookaround that is not a plain test of one byte").
- 67, `pcrec_is_part` dropped: `(?:^|,)((a)|ab){0,4000}c$` gives a clean refusal on the subject and `internal error: compound part 'q' was refused where its whole pattern was not` on the mutant. No `DECLINED` pattern is a compound with a part whose finish is declined.

### CHECKS-8 The rows' REACH line is one and the same test for all 17
CONFIRMED by reading. Severity: maintenance, low. Effort: small.
Each SAB_REACH of S5904..S5920 greps `__groups(const`: the pattern has a finish. That does not show that the changed line writes anything. The arm's own header says so for `finish`; for `moving` it says nothing. Two could be exact at no cost: S5916 `int found = rx__span(ctx->`, S5919 `int r = rx__\w+__span(ctx->` (moving_check.py's own shapes). The red answers are the evidence today; see below, they hold.

## PROBED-AND-HELD

**The 17 rows (R/jobs/plants.txt, plants/*/finish.log).** All 17 red, CLEAN green, anchors ok. Each names its header's pattern or that pattern's shape among its failures, in the lines I could see (the log shows 8 a population). How each is red:
- a wrong group on a text: S5905, S5906, S5907, S5908, S5909, S5910, S5911, S5912, S5914, S5920.
- S5904 shows only "does not build" (gcc: `r0` may be used uninitialized, under -Werror). Built with `-w` it is wrong too: `(a)??` on the empty text gives 0,0 for an unset group. The reason holds.
- S5913 is red only because a register that is read is not declared; it never gives a wrong answer. Fine as a row, but its header speaks of writes left out.
- S5915 and S5916 are red by the trap in the finish (`ended with -4`), S5917 by pcrec's internal error, S5918 by the `unasked` check, S5919 by the shape `part-match-alone` alone (answers stay right, as they must).
- S5910 and S5911 each rest on one named pattern and one shape.
- T2's own plants of design section 8, `before` and `loopend`, are there (S5904, S5905), and `retry` and `ctx` in the emitted code (S5907, S5908, S5909). `unset0`, `oneread` and a lost copy constant have no row in the C, but my mutants 12, 49 and 9 of the same mistakes are red on `named`.

**My mutants: 80 in one build.** Mutant 0 writes the subject's text (4 of 4 artifacts equal); the control (80) is red. On `named`, first wrong pattern stops: 36 red, 44 green. Of the 44:
- wrong, with a witness: 20, 21, 24, 27, 32, 35, 39, 56, 62 (CHECKS-1, 2); 65, 66, 67 (6, 7).
- cost only: 29, 77 (CHECKS-3, 4). 48 (no collapsed loop) and 59 (match-here looks for groups) give right answers and are red by the shapes `loop`, `match-alone`.
- right by construction, or harmless: 4, 6, 13, 30, 36, 40, 43, 45, 46, 47, 52, 60, 61, 78, 81. Two notes: 13 turns the trap into a plain return and no test tells (only the label is looked for); 61 is equal because `__span` returned no negative code in my probe, with and without `-futf-check`.
- refusal texts: 71 turns the `&` refusal into an internal error, and run_fixed_captures.sh's `& refused` holds exactly that message; 72 changes a message that tests/reject/run_reject_tests.sh:1790 holds; 68 does not change the message; 69 changes it to a poorer one (`the character-stepped DFA`, offset of the group); 70 did not change the one refusal I tried.
- no change found: 34, and 53, 55, 64, 73, 74, 75, 76 (see Not reached).

**The checkers.**
- moving.rxt under a pcrec that refuses 12 of its patterns: the harness ends rc=1 with 544 failed, 181 passed. The `>= 100 cases` floor alone would not see it, the exit code does.
- A red of moving.rxt alone is not in the arm's `checks failed` count; the exit code makes the arm UNMEASURED, not green (by reading score_arm).
- An empty or short driver output is red against libpcre2 (`compare` counts lines); a compile that dies without `pcrec: ` text is red (by reading).
- The poison: mutants 50 and 51 (groups written with no match, NULL array) are red.

**Case counts.** About 4,700 pcrec compiles (harness runs of moving.rxt and two finish_check runs of 32 listings included) and about 600 gcc runs. Longest subject asked: 100 bytes on artifacts, 4,000 by the listing (`big`).

## Not reached

- The compile budget did not allow the real run_finish.sh on each mutant. I asked the same patterns, subjects and driver, without the whole-text artifact and without the forced VM. Not asked for 21, 39, 56: `page`, `family`, `big` (no assertion in the first two), corpus patterns without an anchor or lookaround, FULL=1. Nor `make test`'s other suites on any mutant; what I say of them is from a grep.
- 53, 55, 73 to 76 (src/gen/entries.c's new part references to `__span`, and the shape bits) changed no byte on 58 named patterns, nor on four patterns under `--tune=2`, `--tune=-2` and `--part-layout=find:shared`. I did not find what reads those references, so I cannot say whether a wrong one matters.
- The axes allowances, populations.tsv, rxtsource and startset counts, S5442, S5444, S5445: read in the diff, not run. run_axes.sh's allowance now accepts any refusal that says "cannot report this pattern's groups:", whatever the reason; the floor on answered cases (8,640, half of 17,288) is the only guard there.
- The corpus slice's floor is low: 390 / 7 * 0.75 = 41 patterns where 68 are answered, so 26 could turn into refusals unseen in `make test` (by reading).

## End

CRITIC COMPLETE
