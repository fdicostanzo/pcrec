# r279 dfacost-study: critic review (single critic, also drafter). Subject lane/dfacost c1cfd4c73.

Verdict: the timing data and the frozen-rule arithmetic hold. The recommendation (no cell limit of its own for `&`) survives.
The report should not go to the owner as written: four statements he would decide on describe machines `&` will not build, or
leave out the slowdown pcrec adds itself. All fixes are text; no re-run is needed.

Repro scripts (this directory): mine.py (written from RULE.md before opening the report or analyze.py), more.py, srch.py.
`python3 -I more.py > more.out`. "Report form" below = analyze.py's `today()`.

## Findings

F1 CONFIRMED, MAJOR. The headline speed figures come from machines the recommended limits refuse, and the report does not say so.
  Seen: machines.tsv has 7 of 43 machines past the defaults. Four pass 32,000 states (771,324; 307,895; 1,052,845; 1,678,070 cells);
  three (291,924; 305,509; 646,501) are past the source cap (words3000 emits 2,497,258 bytes). analyze.py says "P32 where today
  refuses", a table form pcrec does not have; the report never says it. It is used for Summary 2 (2.66 worst; 1.97 worst typical),
  Summary 3 (1,678,070 cells "as fast as one of 120") and "A filter at 240 MB a second is better than a refusal":
  census.txt line 39 shows JSONL 8 as a searched `&` is itself REFUSED (search past 32,000 states).
  Repro: more.py "default-shippable" and "machines over". Expected: figures for what can ship. With forward tables up to 190,000 cells
  (w1000 ships 177,714 cells in 928,833 bytes, caps.out): 3 of 108 points stutter, worst 2.12.
  Proposed: FIX. Mark the 7 machines; give the shippable worst beside 2.66; replace the 240 MB/s sentence. This helps the
  recommendation: the default source cap already bounds how slow a table can get.

F2 CONFIRMED, MAJOR. "A cell count is not a usable speed limit" is true of the cache only; the wording drops pcrec's own step.
  The frozen baseline is "the same table form", so the loop change above 65,535 cells is divided out by construction. The verdict
  follows the rule. The plain reading ("cells do not tell you when it gets slow") is false for today's emitter.
  Repro: more.py "as-shipped baseline": each point against the smallest machine in the form IT ships in; the 39 machines pcrec can
  build by states, 117 points. A cut at 63,381 cells is wrong on 3 of 117 (2.6%); 7 of the 8 machines above it are 1.5 times or slower on
  typical text; worst 3.87 (words3000 adversarial), 3 points at 3 times or more. Within the default source cap the worst is 2.93.
  This is my after-the-data measure and overturns no frozen verdict.
  Proposed: FIX Summary 2 and 3: "among tables using the same loop, cells do not predict it; with today's loop, crossing 65,535 cells
  does". The advice "do not refuse at 65,535" can stand, because option 1 removes the step.

F3 CONFIRMED, MAJOR. The JSON rows timed are not the machine a searched `&` walks.
  json1..8 are whole-line products (the match-here machine). The census's search machine is about 2.3 times larger:
  5 filters 63,381 against 147,815 cells; 6 filters 133,829 against 304,103; 4 filters 26,690 against 64,838.
  Repro: srch.py rebuilds them with the study's own searched(): 3,995 states x 37 = 147,815, equal to census.txt line 32.
  So 5 filters is past 65,535 and gets the slower loop. The report quotes it at 63,381 cells, 1.83 ns (550 MB/s), in the fast loop.
  Touched bytes grow little (walk trace, same 16-bit indexed form: 102 KB against 111 KB), so the cache conclusion holds; absolute speed does not.
  The reverse pass over matched text is a further large table (74,814 cells at 5 filters) and is not in any ns figure. The report says
  it is left out, not what that does: matching lines cost more than the MB/s figures.
  Proposed: FIX. Label the JSON rows "whole-line machine"; give the search cells beside them; say the MB/s are forward pass only.

F4 CONFIRMED, MEDIUM. The census re-score changes the frozen rule's input after the data.
  span_row.md defines "over" with 135,000 mandatory cells, derived from the 1,000,000-byte default. "Another number can be applied" is
  written about the bytes-per-cell rate (135,000 to 167,000), not about raising the cap. JSON 5 (222,629) and 6 (463,129) are over at
  either rate. The arithmetic is right: with the cap raised, 6 over. The report says "arithmetic, not a ruling" but still names the
  go-with-a-condition row. By the frozen text the result stays 8 over, the STOP row, whose own words are "until [DFA-WIDE-STATES] reports".
  Proposed: FIX the sentence: "8 over, STOP until this study reports; it now has, so the next step is the owner's. A caller who raises the
  source cap gets 6 over; that is a new measure, chosen after the data." Also give the size to raise it to: at 5.4 bytes a cell
  (words3000), about 1.2 MB for 5 filters and 2.5 MB for 6.

F5 CONFIRMED, MEDIUM. Rule 4's "no" is close, and flips under the report's own first option.
  Today's form: best cut = no cut, 10 wrong of 129, so "half of those above stutter" is tested on zero machines. With 32-bit folded
  offsets above 65,535 cells: 19 stutter; a cut at 128,170 cells is wrong on 19 (14.7%), a TIE with no cut, and 4 of the 8 machines above
  it stutter on typical text, so that cut passes both conditions. RULE.md has no tie-break; analyze.py takes the smaller cut and would
  print "yes". The same tie gave the "yes" in the prediction (307,895, 13 of 13).
  Repro: more.py "WARM option-1 form", "wrong at each cut". The four are json6, json7, json8 and words3000 (four.py); three of them are past the source cap.
  Proposed: NOTE in the report: "rule 4 is no longer split" is too strong. The recommendation does not rest on it alone.

F6 CONFIRMED, MINOR. "1.58 times more, whatever the cache does" is not so. The 93 pairs run 1.15 to 1.97 and shrink as misses grow:
  nth12 adversarial 1.15, nth11 1.22, json5 typical 1.32. All pairs are measured below 65,536 cells. On machines of 20,000 cells or more,
  typical and adversarial: median 1.53 of 12. Proposed: FIX the wording ("about 1.5 times, less when the cache already misses").

F7 CONFIRMED, MINOR. "The general limits are 32,000 states, 2,000,000 cells, 1,000,000 bytes" is incomplete. span_row.md's table and limits.def also
  have subset elements (30,000,000 automatic, 48,000,000), 500,000 bytes of emitted code, NFA states, and 10,000 states with `^` outside
  the span. The 2,000,000 counts cells while building; for the FINAL tables the source cap stops much earlier, at about 135,000 to 190,000 cells.
  Proposed: FIX: say the source cap IS the effective limit on final cells today. That is the clearest sentence for this decision.

F8 CONFIRMED, MINOR. The cold score's 94 usable points: only 14 of the 129 are noisy themselves; 21 more fall because their family's
  BASELINE is noisy, which removes every word list on typical and adversarial text. Proposed: one sentence in the report.

F9 SUSPECTED, MINOR. The cold figures are a floor for a first call: shortcall() flushes data lines only, right after an identical call, so pages
  are mapped and code, branch history and address translation are warm. Not measured. Proposed: say "tables flushed", not "first call".

## Arguments against the recommendation the report does not give
- Size per pattern: near the default cap, about 1 MB of C and 0.44 to 0.52 MB of object text (w1200 437,512; w1000 518,577); words3000 961,036.
  Many such filters in one program share the caches the study's single walk had to itself.
- gcc is not the problem: 2.9 to 5.9 billion instructions and under 70 MB for w1000 to w3000. pcrec peaked at 161 MB on w3000.
- A raise-only cap means nobody can ask for LESS without a new option; a caller who prefers refusal to a slow filter has no lever.
None of these supports a particular cell number, so the recommendation stands.

## PROBED AND HELD
- RULE.md: one commit, 2ae8e22c4, 17:10:05 on 12-21; timing began 01:00 on 12-22; no diff to c1cfd4c73. analyze.py: one commit, f9c0e1db4, 17:56, before the run.
- Raw rows: time_all.tsv.gz equals the 9 scratch launches (24,354 rows, sorted checksum).
- Own analysis against the report: 1,353 points, 9 launches, 0 void per byte, 104 void cold; 10 of 129 stutter, 0 badly, worst 2.66;
  touched bytes 6 wrong against 10 and 10; cold 52 of 94, 40 badly, cut 1,656 with 22 wrong; all 24 synthetic doublings; rule 2 slope
  (1.104) and knee (1.439); rule 3a 1.46 and 6.9; loop change 1.58 over 93 pairs. All agree.
- Rule 6 and the 104 cold points: rule 1 applies its factors to cold calls and rule 6 voids "every point", so dropping them is a fair reading,
  and the report discloses it. With them: 72 of 129 stutter, 53 badly, best cut 4,172, 30 wrong (23.3%, still over 20%). No verdict moves.
- Instrument: gcc -O2 code of walk.c against emitted matchers, 2 forms. 16-bit premultiplied (w_P16_27, 200 words) and indexed (w_I16_3,
  `[ab]*a[ab]{13}`): same dependent chain (load byte, load class, add or lea+add, load cell, test dead, load accept, cmov).
  The emitted loop adds a start-state test per byte and a skip: it helps text that rarely starts a match and does not move the cache result.
- Tables above 16,384 cells: `\p{L}+` -e utf8 emits 56,620 cells, `[ab]*a[ab]{13}` 73,728 in the indexed `short` form, both by default. limits.def: 32,000 and 2,000,000, neither raisable.
- "Under each limit" table: all 7 rows recounted from census.txt and census_lift.txt, 0 differ.
- Option 1 without the unbuildable machines: 13 of 16 pay, 0 lose, median 0.83. Rank unchanged.

## NOT CHECKED
- Option figures other than option 1's; lockstep; the controls in check.py (not re-run); the lift run (its output was read, not repeated).
- Asm of the 32-bit, 8-bit, packed and lockstep loops (pcrec emits none of them).
- Whether subset elements refuse any census program counted as fitting; the census model does not count them.
- A real `&` matcher: none exists. No timing of my own.

## Dispositions (manager, 2026-12-22)

ALL ACCEPTED as text fixes to the report, in one short lane (dfacost3); no re-run, RULE.md and analyze.py stay as they are.
- F1, F3: every figure the owner decides on is given for machines that ship today, and for the searched form; refused machines are marked.
- F2: the sentence becomes "a cell count does not predict the cache cost; against small tables as shipped it does roughly, because of our own loop change at 65,536 cells", with the measure named as made after the data.
- F4: the census stays 8 of 13 over by its frozen text. Raising the source cap is an option for the owner, not a verdict.
- F5 to F7: as proposed.
- CORRECTIONS found by lane dfacost3 and accepted: F1 nine timed machines are refused by default, not seven, so "3 of 108" reads 3 of 102 (worst still 2.12); the 518,577-byte object is a raised-cap build (default 372,893); "1.2 MB and 2.5 MB" is the low end (1.6 and 3.4 MB at the highest rate).
