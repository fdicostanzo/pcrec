# evidence (r434 onewriter-design)

## Findings

**Sources beyond the subject.** The recorded evidence has no raw cycles. I read the lane's raw files `/var/tmp/pcrec-pcrec/scratch/onewriter/r1..r3/time.*.tsv`, `r*/pop.json`, `r*/*/Z*.c` and `st2/` (not on the denied list; no report read). My programs: `R/evidence/{a,b,c,d,lim}.py`. `b.py` reproduces ana.py's counts exactly for all three runs (285/82, 1438/8, 1607/5). About 110 pcrec compiles. No cycle was timed by me.

**Verdict on unit C's gate: READY WITH LISTED TEXT FIXES** (the list is after the findings). As written it cannot be met (EVID-1) and cannot see a class that loses 10 % (EVID-2). None of the fixes needs a new design.

### EVID-1. G4 as stated cannot be met, and "about 11 %" is one family's figure. CONFIRMED. Severity: size (engine moves), design. Sections 1, 7, 8.
Quoted: "patterns near a limit whose `RX_ENGINE` moves: 0 on the list of section 7"; "A pattern within about 11 % of the limit whose states all loop can still cross it"; gate: "each family also at the largest count that is on this walker today".
Command: `python3 -I R/evidence/lim.py FAMILY..`: bisects the largest count on the walker today at default limits, counts code by a re-implementation of sb.c:163's rule (it reads about 5 KB over the 500,000 cap at that count), new text = the lane's own `short()`.

| family at today's largest count | today | group step's spelling | |
|---|---|---|---|
| `^(?:\d*[a-z]){2937}` | 505,063 | 622,330 | **+23.2 %** |
| `^(?:[^,;\n]*[,;]){2937}` | 505,067 | 563,594 | +11.6 % |
| `^(?:[^,\n]*,){2929}` | 503,740 | 562,107 | +11.6 % |
| `(?m)^(?:[^,\n]*,){2937}\Z` | 506,285 | 564,500 | +11.5 % |
| `^(?:[aeiou]*[xyz5]){2937}` | 505,068 | 560,658 | +11.0 % |
| `^(?:a*[bcx]){2937}\b` | 505,298 | 540,252 | +6.9 % |
| `^(?:[a-f]+\d){1468}$` | 505,326 | 507,822 | +0.5 % |
| `^(?:[a-f]\d?){1468}$`, `^(?:\w+ ){1468}\w+$`, `^(?:[^,]*,){2937}$` | | | -6.9, -10.2, -22.2 % |

- The gate's own list ("each family also at the largest count") holds `^(?:[^,\n]*,){N}`, so at least one pattern always moves: 0 is impossible. G4 says 0, the gate says "or named", section 10 says "may cross". Three rules.
- The reach is about 19 % below the limit, not 11: `^(?:\d*[a-z]){2500}` is 432,521 today and 532,308 new. The range of counts that move for this family is about 2,350 to 2,937.
- The counts in section 7's table do not reach the danger: `^(?:[^,\n]*,){1200}` is 211,987, 42 % of the limit. No recorded row is a family that grows AND is near the limit.
- Smallest fix: G4 = "no pattern of the corpus moves; each family's largest count is recorded before and after, and the lost range goes to the owner"; replace 11 % by "up to 23 % (`\d*[a-z]`), the worst found"; add that family; tell the owner in `walker-build`.

### EVID-2. The frozen rule passes a text that loses 10 % on a quarter of the cells, with "worse 0". CONFIRMED. Severity: speed, design. Section 8, VERDICT_RULE.md "Its band".
Quoted: "Pass: cells better at least 10 times cells worse; summed cycles .. under today's; every worse cell read". The band is the largest of 3 cycles, |u-t| and p95 of |u-t|/t, so a real loss inside it is counted as equal and nobody reads it. The rule run on run 3's raw cells with `s` replaced (`c.py`, band kept):

| constructed | cells changed | better / worse | rule |
|---|---|---|---|
| every pattern with three or more ways loses 10 % | 526 | 1199 / 1 | PASS |
| every pattern with a state that stays loses 10 % | 438 | 1252 / 1 | PASS |
| every VM artifact loses 10 % | 1,008 | 849 / 3 | PASS |
| every cell under 26 cycles loses 2.9 | 770 | 1130 / 4 | PASS |
| every pattern with six or more ways is 3 times slower | 90 | 1554 / 92 | PASS on the counts; the worse cells must be read |
| arm `l` as the new text | all | 194 / 52 | NO |
| `u` (no change) | all | 0 / 0, sum +2,054 | NO (by the sum only; on run 2 the sum is -312 and a no-op PASSES) |

It can say no: to `l` on every run, and to `s` itself on run 1 (285 / 82). But a class is seen only beyond 11 to 14 %, or 3 cycles of 9 to 12 (25 to 33 %) on short calls; 798 of 2,074 cells are ruled by the 3 cycles.
Smallest fix: keep the cell rule; add a CLASS rule: for each value of the listed facts (stay, ways, engine, one start or many, kind of text) the median of s-t must not be above the median of u-t by more than a stated amount, and instructions a unit above today's are listed for every cell (deterministic, already printed by drv.c).

### EVID-3. A class does lose, in all three runs, and the band hides it. CONFIRMED (loss), cause SUSPECTED. Severity: speed, doc. Head, sections 3, 6, 8.
Quoted: "No class of patterns loses, so nothing has to choose between the old form and the new one"; "The new form is slower nowhere it was measured".
- Literally false by the design's own head: 5 cells are slower.
- 57 cells of 46 patterns are slower than today by more than 5 % and by more than |u-t| in EACH of the three runs. Medians t / u / s: run 2 9.2 / 9.0 / 11.0; run 3 11.8 / 11.8 / 13.7 (about 2 cycles, 16 to 20 %). Instructions a call 32 to 33 (run 3), 32 to 35 (run 2). 54 have no state that stays, 53 can match at one start only. Examples: `^.`, `^a{2,4}$`, `^(a|ab)$`, `\Aa{0,4}$`, `^(a)(b)(?-1)$`. All but one or two are counted "neither".
- What they share: a short pattern with one start, a call that ends after a byte or two. Of the 193 cells under 14 cycles in run 3, `s` is slower in 102, better by the band in 2; their sum is +43 cycles.
- Cause, one variable: arm `l` equals `t` on these cells (9.0, 11.8), and run 2 had no one-start change, so it is the tests in place of the jumps, not the loops nor the start. Not traced to an instruction.
- Under the gate's own words ("A cause that is a class of patterns .. stops the landing and goes to the owner") this belongs before the owner now. It is about 2 cycles, against gains of 8 to 40: probably accepted, but he must be told, and "no deny flag, slower nowhere" needs another reason.

### EVID-4. "Two complete runs agree in every verdict": they timed two different texts, and they do not agree. CONFIRMED. Severity: doc, design. Section 9.
- `trial.diff` changed at 13:50 (one matcher a set; no loop where one start can match). Runs 1 and 2 (13:22 to 13:34) used the first form, run 3 (14:01 to 14:09) the second. 398 of the 492 `Zs.c` of run 2 differ from run 3's; 492 of 492 of run 3's equal the freeze's. So the final text has ONE run, and none of the three has the text unit C writes.
- 289 of 2,074 cells have another verdict in run 3 than in run 2; one goes from worse to better (`^[\h\v]$`, M1). Of run 2's 8 worse and run 3's 5, three are common. The fact row of arm `l` reads "tells" in run 2 (1.9 % worse) and "does NOT tell" in run 3 (7.0 %).
- Run 1 is mentioned only for its driver fault. Its count for `s` (285 better, 82 worse) is not in the design.
- Fix: "one complete run of the final trial text, one of an earlier text; both pass the rule for `s`".

### EVID-5. The head mixes two runs. CONFIRMED. Severity: doc. Head.
"1,607 of 2,074 .. slower in 5" is run 3; "from 23 to 15 .. from 78 to 39" is run 2 (medians.txt, kind M: 23.0 to 14.9, 78.4 to 39.1), an earlier text. Run 3's own medians: 29.4 to 19.4 and 99.6 to 57.2. Run 2's own count: 1,438 and 8. The best figure of each run was taken. Fix: both figures from run 3.

### EVID-6. `check` counted four arms, one of them today's twin; `S` was asked 8,065,628 times. CONFIRMED. Severity: answer (evidence for G1), doc. Section 2.
Quoted: "The trial answered 32,262,512 calls as today's text does, with these four conditions". drv.c `check` runs `for a = 1 .. NA`, `c++` in each: `u` (today again), `l`, `s`, `c`. Per arm: 8,065,628.
What it compared: `<p>_search`'s return value and span 0, against today's text in the same program. What it did NOT look at:
- the groups: only `o[0]` is compared, and 235 of 492 artifacts are VM ones;
- every entry but `_search`;
- the texts `T`: only the file `all` is checked (at most 60-odd bytes a text), while the frozen rule says "from every start of every text, else no verdict". 492 `T` cells were timed on unchecked texts;
- libpcre2 (the design says so in section 9);
- anything the trial kept from today: see EVID-7.
Fix: the number per arm; the gate's check adds `T` and the group spans.

### EVID-7. What unit C would write was never compiled, checked or timed. CONFIRMED (list from ow.inc, trial.diff against sections 2, 3, 7). Severity: design.
| rule of the design | trial `S` | effect |
|---|---|---|
| an end by the next byte is "a write on those ways"; `<p>_is_accepting_by_class[]` goes (sections 2, 4) | keeps today's `att_wide`: a class load and the accept table, in 39 of 492 artifacts | a new form for the hardest state kind: no answer checked, no cycle timed |
| `run`: single ways as one step | not written | untested in the walker; rows need "no fail", so rare there |
| group step's names, four spaces, labels only if jumped to | old names, a label each | size only; made by regular expressions in codesize.py, `gcc -fsyntax-only`, never run |
| class table "only if a `switch` reads it" | always written | 80 of 492 have a `switch`: 412 lose a table; size figures of section 7 understate the gain |
| `to-the-end`: `at = end;` | `while (at < end && 1) at++` | small |
| `T` "as in the group step today" | its own complement rule (`!(range)`) and set table | to be decided which |
| no loop where one start can match, rows `bot` and `gstart` | written for both (388 artifacts: 355 + 33) | as designed |
Section 7's object row (EVID-9) and every speed figure are the trial's. The head says "the new text". Fix: one sentence naming the text, and the first row as a named risk of unit C with its own tests.

### EVID-8. The rule's text kind `T` was made where the rule forbids it, and the fact "may start past 0" is a constant. CONFIRMED. Severity: design (rule not followed). VERDICT_RULE.md: "`T` .. only where the scan may start past 0".
pop.py `facts`: `multi=int('start_max = 0;' not in t)`. The text is `const size_t start_max = 0 /* fully ^-anchored */;`, so the test never fires: `multi` is 1 for all 492 (pop.json). The real bounds: 355 `0`, 33 `search_from`, 104 `subject_length`. So 388 of the 492 `T` cells are one call on a 2.5 to 12 KB text that mostly ends in the first bytes. Run 3 without them: 1,396 better, 4 worse, sum -42,763: the verdict stands. But one of six facts was never searched, and it is the fact that marks the losing class of EVID-3. Unit C's gate reuses "population, texts" as they are, so the fault would be frozen again. Fix: the test in pop.py, before the night run.

### EVID-9. Section 7's object row is of the earlier trial text. CONFIRMED. Severity: doc.
Quoted: "648 B less; 24 of 492 grow, by at most 2,328 B; the Unicode classes lose 178 KB". `size` (text + data) on run 2's objects: median -648.5, 24 grow, most 2,328, least -178,280. On run 3's: **-704, 11 grow, most 848, least -177,418**. The C-file row above it (206, 143,354, 3,461) is run 3's. No recorded program prints the object row (verdict files print `text` only: -520). "C file" is without comments (pop.py `body`).

### EVID-10. "The smaller text wins" points the other way. CONFIRMED. Severity: design (a form row), doc. Section 3.
Quoted: "the median difference to the `switch` is at most 0.3 cycles in every group of texts (`medians.txt`), so the smaller text wins". `S` and `C` write the same text for 418 of 492 patterns (1,742 of 2,074 cells), so those medians are near 0 by construction. On the 332 cells that differ (run 3): median c-s -0.29, by the band `c` better in 6, worse in 4: no difference, so the first half holds. But where they differ the compares are the SMALLER text: C file smaller in 66 of 74 (larger in 8), object text smaller in 68 of 74. The recorded medians say so too (-210 against -206; -584 against -520). Fix: give the true reason (one form fewer), or keep the row.

### EVID-11. "Better in 1,467 and worse in 6" changes two things. CONFIRMED. Severity: doc. Section 3.
Quoted: "against the same loops with today's jumps kept". In run 3 arm `l` also keeps the loop over starts, which `s` drops in 388 artifacts (mk_trial.py: `ow_nt` excludes `L`). Run 2, where both have it, says 1,295 and 9. Same conclusion; quote that.

### EVID-12. The regime of section 9 is not the one measured. CONFIRMED. Severity: doc.
- "short subjects (13 to 60 bytes)": the mean length of the short cells has quartiles 3, 11 and 22 bytes, least 0 (pop.json `len`). More than half are under 13.
- "one joined text of about 3 to 6 KB": 2.5 to 11.9 KB.
- "Texts of 4,000 different records were timed on the JIT study's five patterns only: 987 to 417": study.py timed **200** records a pattern (`st2/*/M`: 200 each; finish_big has 200). The 4,000 are the earlier jitsteps study's, another text. 200 records in a loop can be learnt by the branch predictor, the very doubt the sentence answers.
- "the new one never pays more than that": `switch` pays the class load, a range check and gcc's table jump; run 3 has 97 cells with more instructions than today (run 2: 168).
- "load 6 to 35": time.py prints the load, no recorded file holds it.

### EVID-13. "No worse cell without its cause" is not checkable for part of the cells. CONFIRMED. Severity: design. Sections 1, 8.
Run 3's worse cells: `^(?=([ab]+)+#)..` L (22.6 to 25.9 million cycles, instructions equal to 1 in a million, `u` 25.8 as well); `(?m)^a[^q]*q$` T (838,068 to 1,027,047, while run 2 has the cell equal and instructions fall by 40 %); `(?:^|\Gz|(?<=y))[a-z]+[^#]*\d` L and M1; `^(a)(b)(?-2)$` T. The first has no cause in the text. The design explains only the third. No record gives a cause for the others, though the frozen rule asks for it. The gate lacks the exit: "worse in the re-run too, else noise". Fix: a worse cell is re-timed once with new placements; only one worse twice needs a cause.

### EVID-14. Figures with no recorded source. SUSPECTED (not reproduced). Severity: doc.
"80 seconds" (mk_trial.py says 74); "403 KB to 952 KB" (only 402,885 is recorded); "70 or 98 cycles"; the object row; "234 VM artifacts" (pop.json: 235); "lost up to 1.6 times on word lists" (jumptab_report.md:37: `eqline` 1.64 is not a word list; `kw8` 1.45, one text 1.77).

### Table (a)
| claim (section) | recorded evidence | text measured | figure matches | is it unit C's text | verdict |
|---|---|---|---|---|---|
| 1,607 / 2,074, 5 slower (head) | verdict_run3.txt | final trial `S` | yes | no | true of `S` |
| 23 to 15, 78 to 39 (head) | medians.txt run 2, M | EARLIER trial `S` | yes | no | mixed runs, EVID-5 |
| no class loses (head, 3, 6) | none | | | | FALSE, EVID-3 |
| 32,262,512 calls (2) | pop.json, re-made | u, l, s, c together | yes | no | 4 times too many, EVID-6 |
| `[a-f]\d` 500: 1.9 to 0.4 s (2) | limits.txt | final `S` | yes | no | holds |
| 80 s with the loop (2) | mk_trial.py: 74 | earlier `S` | no | no | EVID-14 |
| 1,467 / 6 against `l` (3) | verdict_run3.txt | final `S` | yes | no | two changes, EVID-11 |
| at most 0.3 (3) | medians.txt | both | yes | no | true, reason wrong, EVID-10 |
| 94 of 126 (5) | jumptab_report.md:32 | jumptab's text | yes | no | holds; "1.6": EVID-14 |
| 35 of 403 (5) | jitsteps_report.md:83 | a model | yes | | holds |
| C file 24,796; -206, -143,354, +3,461 (7) | verdict_run3.txt | final `S`, no comments | yes | no | holds |
| object row (7) | none | EARLIER `S` | on run 2 only | no | EVID-9 |
| gcc 8.1 / 1.0, 1.2 / 2.4, 2.7 / 4.9 (7) | limits.txt | final `S` | yes | near | holds (shared box) |
| code-byte table (7) | codesize.txt, re-run equal | today, `S`, rewritten `S` | yes | nearest | holds |
| 488 less, 11 grow, 6,896 (7) | codesize.txt | rewritten `S` | yes | nearest | holds |
| about 11 % (7) | codesize.txt, one row | rewritten `S` | one family | nearest | FALSE, EVID-1 |
| two runs agree (9) | verdict_run2, 3 | two texts | no | no | FALSE, EVID-4 |
| first arm 3 cycles faster (9) | verdict_run1.txt | earlier `S` | yes | no | holds (6 against 9 on many cells) |
| 987 to 417 on 4,000 records (9) | study.txt | final `S`, 200 records | figure yes | no | FALSE, EVID-12 |

### Text fixes for unit C's gate, in order
1. G4 restated so that it can be met; `\d*[a-z]` added; 23 % for 11 % (EVID-1).
2. A class rule beside the cell rule, and instructions listed (EVID-2); the short one-start class named to the owner (EVID-3).
3. pop.py's test for one start repaired, `T` checked for answers, spans of groups compared (EVID-6, EVID-8).
4. The next-byte end states named as new text, with their own witnesses and timing (EVID-7).
5. Re-time a worse cell once before asking for a cause (EVID-13).
6. Head and sections 3, 7, 9: figures of one run of one text (EVID-4, 5, 9 to 12).

## PROBED-AND-HELD

- The rule was written before the data: VERDICT_RULE.md committed 13:19:42 (a302f9c51), unchanged since; first population 13:21, first timing 13:22. STOP conditions and arms are as frozen. The population is all 492, none left out. Deviations: kind `T` (EVID-8); a floor of 8 texts for M, L, E that the rule does not state; the trial text changed after run 2. The "10 times" of unit C is new, set after the counts were seen (it passes them by 18 and 32 times).
- ana.py computes what the rule says (median over 5 placements of the lowest round, band, cap 200, even / odd): re-implemented, the same counts on three runs, 2,074 cells each.
- The size of the win is not in doubt: `s` better in 1,438 and 1,607 cells; without the 388 wrong `T` cells still 1,396 to 4; instructions a call fall to a median 0.69 of today's (deterministic).
- Large cells do not carry the sum: the cap binds on 106 cells of run 3; `T` gives 25,663 of the 49,218 summed, and without the wrong `T` cells the sum is still -42,763.
- Trial text at the freeze equals run 3's: 492 of 492 `Zs.c` byte for byte; pop.py's 32,262,512 made again equal.
- codesize.py's rewriting gives C that gcc accepts, 500 of 500; its count is within 1 % of sb.c's rule on 10 families near the limit.
- The one-start change covers `\G` as designed (read in the emitted text of `\Gab*c`).

## For another lens

- soundness: the next-byte end states (39 of 492 artifacts) are new text in unit C, unchecked by the trial.
- tables: `C` is smaller than `S` in 66 of the 74 patterns where they differ (EVID-10).

## End

CRITIC COMPLETE
