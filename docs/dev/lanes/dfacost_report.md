# dfacost: where a table DFA slows down, and which options help

Lanes dfacost (2026-12-21), dfacost2 (2026-12-22, the timing verdict) and dfacost3 (2026-12-22, text corrected after review r279), all opus, branch `lane/dfacost`. A study: nothing under `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed. Code and outputs: `studies/dfa_cost/`.

Grades of number:
- **timed**: the quiet-box run of 2026-12-22, 01:00 to 01:15; every number without a grade is timed;
- **exact**: counted (touched lines, cells, emitted bytes);
- **predicted**: exact misses from a cache simulation, times published latencies.

The earlier ROUGH timings (other lanes compiling) are all replaced; none supports a conclusion any more.

Words used for the machines:
- **within limits**: pcrec's default limits let it through. Nine of the 43 timed machines are not, and are marked **refused**; they are in the study to show the trend;
- **searched**: finds a match anywhere, as `A & B` will normally be used. The JSON rows and two password/log families are **whole-line** machines, which are smaller;
- every nanosecond figure is the forward pass only. The reverse pass that finds where a match starts is in none of them.

## Summary

1. **Among tables that use the same loop, slowness comes from how much of the table one walk touches, not from its size.** Up to 16 KB touched there is no cost; at 32 KB, the first-level cache, 1.1 times; at 64 KB 1.8; at 256 KB 2.4; at 1 MB 4.3; at 8 MB 10.
2. **pcrec adds a step of its own above 65,535 cells**: the emitted loop changes form and costs about 1.5 times more, less when the cache already misses (1.15 to 1.97 over 93 pairs). So with today's loop, crossing 65,535 cells does predict a slowdown.
3. **What a filter within today's limits can cost.** Against a small filter of its kind, as pcrec ships both: searched, at worst 2.0 times on typical text (800 words, 2.2 ns a byte, about 450 MB a second) and 2.9 on text built to hurt it (`[ab]*a[ab]{13}`, 3.3 ns, about 310 MB a second). With the loop change divided out, as the frozen rule does, the worst is 2.12.
4. **The larger figures are from refused machines**: 2.66 (1,678,070 cells), 1.97 on typical text (eight JSON filters, 646,501 cells), and 3.87 as shipped (3,000 words).
5. **The frozen rule finds no useful speed limit in cells**, because it compares equal loops. It is a close "no" (see "How firm is rule 4").
6. **A table not yet in cache costs far more than any of this.** One JSON line of at most 100 bytes takes 2.3 microseconds with a one-filter table flushed and 5.7 with a five-filter one (whole-line machines), against 0.13 warm. A true first call would cost more.
7. **Recommended limit for `A & B`: none of its own; the general limits, as now.** In practice the 1,000,000-byte source cap is the limit on final cells: about 135,000 to 190,000. It already bounds how slow a table can get. The general limits refuse 3 of the 20 three-filter census programs and 8 of the 13 larger ones; every lower cell limit refuses at least as many.
8. **What refuses the large programs is not table speed.** Two (JSON with 5 and 6 filters) hit the source cap, which a caller can raise. Six, and the 3 smaller ones, hit 32,000 states while the search machine is being built; 8 of those 9 are past 150,000, so wider cells alone would not rescue them.
9. **Options that pay, in order:** 32-bit offsets with the accept test folded in, above 65,535 cells only, which removes the step in 2; then numbering states in first-visit order from a sample. Lockstep is the large third choice for whole-line filters.

## Question and frozen rule

The owner's question (D213): "can we study at which point a dfa starts to stutter due to cache problems or other problems? also, i'd like to look at the various options we talked about for optimizing away some of these issues."

The rule is `studies/dfa_cost/RULE.md`, committed as 2ae8e22c4 before any timing data existed and not changed since. In short:

| term | meaning |
|---|---|
| baseline | same loop form, same subject kind, smallest machine of the family |
| stutter | cost per byte at least 1.5 times baseline; "badly" at 3 times |
| knee | one doubling of footprint costs 1.4 times or more, after two doublings of at most 1.1 times |
| better predictor | the size whose best single cut puts fewer points on the wrong side; "clearly" needs half the errors and 3 fewer |
| useful speed limit | best cut on cells wrong on at most 20% of points, and at least half the machines above it stutter on typical text |
| an option pays / loses | at most 0.9 / at least 1.1 times today's form |

## Timing verdict

**The run is valid** (rule 6): 9 launches, 1,353 points, 0 void per byte; the two arms of a point differ by 0.06% at the median and 1.9% at most. Outputs: `results/analysis_timed.txt` (the frozen script), `results/timed_extra.txt`, raw rows in `results/time_all.tsv.gz`.

**One gap in the analysis script, filled here.** It tested the two arms on cost per byte only. The cold calls are noisier: 104 of 1,353 differ by more than 5%. That is 7.7%, under the 10% that would void the run, but by rule 6 those points are void, so I dropped them from every cold score below. It moves no verdict. Only 14 of today's 129 points are noisy themselves; 21 more are lost because their family's baseline is noisy, which removes every word list on typical and adversarial text. So the cold score says nothing about word lists.

| rule | verdict | numbers |
|---|---|---|
| 1, per byte | 10 of 129 points stutter, none badly | worst 2.66, on a refused machine; within limits 3 of 102, worst 2.12; predicted 13 |
| 1, cold call | 52 of the 94 usable points stutter, 40 badly | from 1,152 cells up |
| 2, knee or slope | a **knee** in one synthetic series, a **slope** in the other | below |
| 3a, table bytes with touched bytes fixed | not cleared: 1.46 times over 1,024 times more table | needed under 1.15 to clear them |
| 3a, touched bytes with the table fixed at 8 MB | a cause: 6.9 times | needed 1.5 |
| 3b, better predictor | touched bytes, 6 wrong; cells and table bytes, 10 wrong each | "better", not "clearly better" |
| 4, useful speed limit in cells, equal loops | **no**, but close (next section) | the best cut is no cut at all; on cold calls the best cut (1,656 cells) is wrong on 22 of 94, also over 20% |
| 5, options | see "Part 2" | |

### How firm is rule 4

- **It compares equal loops.** The frozen baseline is "same loop form", and above 32,000 states the script times a 32-bit form pcrec does not have. So the step at 65,536 cells is divided out by construction.
- **Against a small table as shipped, cells do predict the slowdown, because of our own loop change.** Of the 117 points on machines of at most 32,000 states, a cut at 63,381 cells is wrong on 3; 7 of the 8 machines above it are 1.5 times or slower on typical text. This measure was made AFTER the data (review r279) and overturns no frozen verdict. `results/r279_more.out`.
- **The "no" is close.** Today's best cut is no cut (10 of 129 wrong), so "half of those above stutter" is tested on no machine. With option 1 built (32-bit offsets above 65,535 cells), 19 points stutter, and a cut at 128,170 cells is wrong on 19 (14.7%), a tie with no cut. Four of the 8 machines above that cut stutter on typical text (JSON 6, 7, 8 and 3,000 words; the last three are past the source cap). RULE.md has no tie-break; the script takes the smaller cut and would print "yes". The predicted "yes" was the same tie.
- The recommendation does not rest on rule 4 alone: it rests on what each limit refuses.

### Prediction against time, each doubling

Synthetic machines, touched bytes = table bytes. Cycles are time at 5.37 GHz. "Step" is the cost over the row above.

| touched | predicted cycles | timed cycles | timed ns per byte | predicted step | timed step |
|---|---|---|---|---|---|
| 4 KB | 6.0 | 6.2 | 1.15 | - | - |
| 8 KB | 6.0 | 6.2 | 1.15 | 1.00 | 1.00 |
| 16 KB | 6.0 | 6.2 | 1.16 | 1.00 | 1.01 |
| 32 KB | 6.4 | 6.9 | 1.28 | 1.07 | 1.10 |
| 64 KB | 10.9 | 11.2 | 2.09 | 1.70 | 1.63 |
| 128 KB | 13.4 | 13.6 | 2.53 | 1.23 | 1.21 |
| 256 KB | 14.7 | 14.8 | 2.76 | 1.10 | 1.09 |
| 512 KB | 18.5 | 19.3 | 3.60 | 1.26 | 1.30 |
| 1 MB | 22.2 | 26.5 | 4.93 | 1.20 | 1.37 |
| 2 MB | 39.5 | 41.4 | 7.71 | 1.78 | 1.56 |
| 4 MB | 49.2 | 51.0 | 9.49 | 1.25 | 1.23 |
| 8 MB | 54.9 | 62.2 | 11.57 | 1.12 | 1.22 |

- **They disagree at 1 MB and 8 MB**: time is 19% and 13% above the prediction. Elsewhere within 7%. The simulation fills the second-level cache perfectly; the real one starts to spill before 1 MB.
- **Knee or slope.** This series is a slope by the letter of the rule: its step to 32 KB is 1.104, and a knee needs 1.10 or less before the jump. The other series, with a separate accept array (5 KB to 10 MB), is a knee between 20 and 41 KB: steps 1.00, 1.01, then 1.44. The prediction said knee for this one. Either way the jump is at the first-level cache.

### Where the prediction was wrong

| subject | predicted | timed |
|---|---|---|
| 1,200 words adversarial; 8 JSON rows adversarial; password 4 rules typical | stutter (1.56, 1.64, 1.51) | do not (1.42, 1.44, 1.27) |
| cells as a speed limit | useful, cut at 307,895 | not useful |
| first-visit order, per byte | pays on 3 of 36 | pays on 9 of 36, mostly JSON |
| fewer lines read makes a cold line faster | folding accept in halves the lines | no gain: 0.94 to 1.02 (16-bit, 20,000 cells up) |
| one default per column, word lists | 1.5 times slower on small lists | 0.62 to 0.85 on typical text up to 50 words |

I did not test the reasons for the last three. The likely ones: the hardware fetches neighbouring lines ahead, which the simulation does not model; accept lines load beside the walk, not in its chain; and that form tests with a branch, which lets the processor guess ahead.

### The Summary of 2026-12-21, line by line

| conclusion | now |
|---|---|
| 1. Cells do not predict the slowdown, touched bytes do better | **confirmed for equal loops**, weaker: "better", not "clearly better". Against small tables as shipped, cells do predict it, through the loop change |
| 2. The knee is the first-level cache | **confirmed** as to place; one of two series is a slope by a margin of 0.004 |
| 3. The largest slowdown on ordinary text is the loop change above 65,535 cells | **confirmed within limits**, at about 1.5 times (1.15 to 1.97). Only a refused machine, eight JSON rows, loses more to the cache (1.97) |
| 4. Cold short lines are the bigger cost | **confirmed**; 2 and 7 microseconds become 2.3 and 5.7 |
| 4b. The accept array is nearly half the cold cost | **withdrawn**: half the lines, none of the time |
| 5. The source-size cap binds first | **confirmed** for word lists and JSON; **changed** for filters with a length rule, where 32,000 built states bind first |
| 6a. 32-bit offsets with folded accept never lose | **changed**: true per byte (18 pay, 18 tie, 0 lose); on cold lines 10 of 35 lose, 7 of them under 65,535 cells |
| 6b. First-visit order | **confirmed and stronger** per byte; on word lists it can lose, cold, up to 1.17 |
| 7. Leave `&` on the general limits | **confirmed**; rule 4 supports it only narrowly ("How firm is rule 4") |

## Method

**Machines** (`machines.py`, 43, plus the 8 single JSON rows; `results/machines.tsv`):

| family | what | source of the table |
|---|---|---|
| words | 12 to 3,000 random words, searched | read out of pcrec's emitted C |
| nth | `[ab]*a[ab]{n}`, n = 5 to 13 | read out of pcrec's emitted C |
| json | 1 to 8 of the record's JSONL rows, all of which must hold; **whole-line machines**, not the searched ones | product of the rows' emitted tables |
| pwW, pwS | password rules on 8 to N characters, whole and searched | product |
| logW, logS | up to N characters containing `error`, not `debug` | product |

**Two departures from the brief, both forced:**
- The JSON rows and most password checks cannot be emitted as stacked lookaheads. The lookaround route needs every repeat in the body bounded, and the JSON rows have `*`. Bounded password forms compile only up to 12 characters and 3 rules. So those tables are products built here from pcrec's own row tables or from small hand-written ones, checked as described under Controls.
- `a.{n}` itself never walks a table when searched (pcrec finds an `a` with room after it), so `[ab]*a[ab]{n}` stands in for it.

**Subjects**, 1 MB each, seeded. *Hot* keeps to few states (digits, one repeated line). *Typical* is generated text of the family's kind. *Adversarial* aims at many states (word prefixes, random `a`/`b`, mixed characters). For JSON the adversarial lines turned out no harder than the typical ones, so read JSON's typical column.

**Loop**: the emitted per-byte loop, one instance per class count. I compared the compiled code for the 16-bit form: the dependent chain is the same instructions as in the emitted matcher. The emitted start-state skip and the reverse pass are left out. The reverse pass reads the matched text a second time through another large table (74,814 cells for 5 JSON filters), so lines that match cost more than any figure here.

**Prediction**: 6 cycles a byte for the premultiplied form, 10 for the indexed one, plus simulated misses. Against the timed run (converted at the 5.37 GHz its smallest synthetic machine implies) the ratio is 1.00 at the median over 129 ordinary points, 10th to 90th percentile 0.94 to 1.10.

**The box**: Ryzen 7 7700X, per core 32 KB first-level data and 1 MB second-level cache, 32 MB shared third-level, 4 KB pages.

## Part 1 results

### Ordinary machines

"Same loop" is the frozen rule's ratio. "As shipped" compares with the family's smallest machine in the form each one ships in; it is the after-the-data measure. **Refused** machines cannot be built by default. All of them, with ns: `results/r279_ships.txt`.

| machine | cells | touched, typical | same loop: typical / adversarial | as shipped: typical / adversarial | ns per byte: typical / adversarial | flushed line, typical |
|---|---|---|---|---|---|---|
| password, 3 rules, 8 to 20, searched | 36,945 | 23 KB | 0.90 / 1.04 | 0.90 / 1.04 | 1.26 / 1.29 | 3.4 us |
| password, 3 rules, 8 to 30, searched | 128,170 | | 0.93 / 1.13 | 1.36 / 1.72 | 1.90 / 2.14 | 3.3 us |
| 400 words, searched | 45,144 | 131 KB | 1.16 / 1.38 | 1.16 / 1.38 | 1.28 / 1.52 | 3.9 us |
| 800 words, searched | 88,182 | | 1.04 / 1.25 | 2.01 / 2.41 | 2.21 / 2.65 | 5.3 us |
| `[ab]*a[ab]{12}`, searched | 36,864 | 1 KB | 1.00 / 2.12 | 1.00 / 2.12 | 1.11 / 2.36 | 0.3 us |
| `[ab]*a[ab]{13}`, searched | 73,728 | | 1.00 / 1.85 | 1.57 / 2.93 | 1.75 / 3.25 | 0.4 us |
| 1 JSON row, whole line | 1,612 | 4 KB | 1.00 / 1.00 | 1.00 / 1.00 | 1.10 / 1.11 | 2.3 us |
| 3 JSON rows, whole line | 10,819 | 29 KB | 1.05 / 1.03 | 1.05 / 1.03 | 1.15 / 1.15 | 4.1 us |
| 4 JSON rows, whole line | 26,690 | 70 KB | 1.35 / 1.18 | 1.35 / 1.18 | 1.48 / 1.32 | 5.0 us |
| 5 JSON rows, whole line | 63,381 | 162 KB | 1.67 / 1.36 | 1.67 / 1.36 | 1.83 / 1.51 | 5.7 us |
| 6 JSON rows, whole line | 133,829 | 204 KB | 1.30 / 1.10 | 2.49 / 2.11 | 2.73 / 2.35 | 6.4 us |
| **refused**: 8 JSON rows, whole line | 646,501 | 973 KB | 1.97 / 1.44 | 3.79 / 2.76 | 4.16 / 3.07 | 7.5 us |
| **refused**: password, 4 rules, 8 to 20 | 771,324 | 85 KB | 1.27 / 1.64 | no such form | 1.78 / 2.04 | 5.0 us |
| **refused**: password, 3 rules, 8 to 70 | 1,678,070 | 30 KB | 0.92 / 2.66 | no such form | 1.29 / 3.31 | 3.4 us |
| **refused**: 1,200 words | 126,144 | | 1.14 / 1.42 | 2.19 / 2.73 | 2.42 / 3.01 | 4.4 us |
| **refused**: 3,000 words | 291,924 | 567 KB | 1.43 / 2.01 | 2.76 / 3.87 | 3.04 / 4.26 | 2.8 us |

- **The nine refused machines**: past 32,000 states, the four with 307,895, 771,324, 1,052,845 and 1,678,070 cells (timed in a 32-bit form pcrec does not have); past the source cap, 7 and 8 JSON rows, 1,200 words (1,095,142 bytes) and 3,000 words (2,497,258 bytes); and the searched log filter of up to 80 characters, whose table is only 9,315 cells but whose construction passes 32,000 states (`results/r279_model.txt`).
- **The JSON rows are not what a searched `&` walks.** The searched machine is about 2.3 times larger, and from 5 rows it is past 65,535 cells and gets the slower loop:

| JSON filters | whole-line cells (timed) | searched cells (not timed) | touched, typical, same 16-bit form | searched `&` within limits? |
|---|---|---|---|---|
| 4 | 26,690 | 64,838 | 45 against 49 KB | yes |
| 5 | 63,381 | 147,815 | 102 against 111 KB | no, source cap |
| 6 | 133,829 | 304,103 | 204 against 219 KB | no, source cap |

  Touched bytes grow little, so the cache conclusion carries over; the plain speeds do not.
- The password baseline is itself slow on typical text (1.39 ns against the usual 1.11), which is why larger password machines show less than 1.00.
- 3,000 words has a short flushed line because the call stops early (38 bytes walked).
- **"Flushed" is a floor for a first call**: only the table's data lines were flushed, right after an identical call, so code, branch history and address translation were warm. How much a real first call adds was not measured.

### The other problems

- **Loop form**: a 16-bit cell cannot hold a premultiplied offset above 65,535, so larger tables multiply on every byte. Measured as 16-bit indexed against 16-bit premultiplied on the same machines, all below 65,536 cells: median 1.58 over 93 pairs. It shrinks as misses grow (1.15 and 1.22 on the two largest `[ab]*a[ab]{n}` adversarial points, 1.32 on five JSON rows); on machines of 20,000 cells or more, typical and adversarial, the median is 1.53 of 12.
- **Table bytes that are not touched** still cost up to 1.5 times, through address translation, when the rows used are scattered at random over 8 MB.
- **Branches**: not a cause in the forms pcrec ships (exact counts, under 0.1 mispredicted per byte).
- **Compile time** follows the pattern, not the cells: 3,000 words took pcrec 12 to 16 s (292,000 cells), `[ab]*a[ab]{13}` 0.1 s (74,000 cells). Measured on a loaded box; no conclusion rests on it.
- **Emitted size** (exact, `results/caps.out`): a premultiplied cell costs 9 to 11 bytes of source with its accept entry, an indexed one 4.6 to 5.5. Word lists lose the optional third machine at 350 words, the fast loop form at 500, and the DFA itself by 1,100 (1,009,923 bytes against 1,000,000).
- **A smaller second-level cache** (256 KB, predicted only): machines touching more than about 450 KB get 1.18 to 1.64 times worse. The first jump does not move.

## Part 2 options

The 36 typical and adversarial points on machines of 20,000 cells or more. "Pays" is 0.9 times today's form or less, "loses" 1.1 or more. Cold scores leave out void points. The 36 include refused and whole-line machines. Within limits, the row "only above 65,535 cells" has 8 points above the line: all 8 pay, median 0.78, range 0.66 to 0.86.

| option | per byte: pays / ties / loses (range) | cold line: pays / ties / loses (range) |
|---|---|---|
| 32-bit offsets, accept folded in | 18 / 18 / 0 (0.66 to 1.08) | 3 / 22 / 10 (0.59 to 1.37) |
| the same, only above 65,535 cells | 18 / 6 / 0 (0.66 to 1.01) | 3 / 18 / 3 (0.59 to 1.16) |
| the same plus most-visited-first order, all 36 | 20 / 16 / 0 (0.66 to 1.08) | 10 / 16 / 8 (0.48 to 1.37) |
| 32-bit offsets alone | 7 / 22 / 7 (0.63 to 1.25) | 1 / 22 / 12 |
| 32-bit state numbers, still multiplied | 2 / 12 / 22 (0.86 to 1.64) | 0 / 23 / 12 |
| 16-bit offsets, accept folded in | 3 / 9 / 0 (0.77 to 1.04) | 0 / 11 / 0 |
| first-visit order from a sample | 9 / 27 / 0 (0.64 to 1.02) | 17 / 11 / 2 (0.42 to 1.17) |
| most-visited-first order (the hot/cold split) | 3 / 33 / 0 (0.66 to 1.00) | 18 / 14 / 0 (0.48 to 1.03) |
| order from the structure, no sample | 0 / 18 / 0 | 0 / 16 / 0 |
| default per row plus exceptions, 16-bit (JSON) | 1 / 3 / 4 (0.86 to 1.45) | 5 / 2 / 0 (0.76 to 0.93) |
| default per column plus exceptions (word lists) | 0 / 0 / 10 (1.27 to 2.67) | 9 / 1 / 0 (0.39 to 0.93) |

**k machines in lockstep** (JSON rows, one small table each), cost over the single product table:

| rows | table bytes, lockstep / product | typical, per byte | adversarial, per byte | cold line, typical |
|---|---|---|---|---|
| 1 | 4,836 / 4,836 | 0.95 | 0.97 | 1.05 |
| 4 | about 17,000 / 80,070 | 0.91 | 1.01 | 0.61 |
| 5 | about 21,500 / 190,143 | 0.92 | 1.12 | 0.50 |
| 6 | about 25,000 / 271,275 | 0.83 | 1.03 | 0.41 |
| 8 | about 33,000 / 1,310,475 | 0.97 | 1.40 | 0.34 |

It answers "does the whole line satisfy every filter". It does not find where a match starts, so a searched `&` would need another way to pick candidates.

**Not timed**, so no timed claim: identical-row sharing, premultiplied 8-bit cells beyond one small machine, lazily built states, the per-column form outside word lists, the per-row form on word lists, `[ab]*a[ab]{n}` and password searches, state orders "shuffled" and "structure" outside nine machines, and **32-bit folded offsets combined with first-visit order** (only with most-visited-first).

## What it means for the limit

### Does the tree support tables above 16,384 cells today?

**Yes, so the 16k fallback does not apply.** **For the final tables the 1,000,000-byte source cap is the effective limit today: about 135,000 to 190,000 cells over all machines of a pattern**, by the source bytes a cell costs. The other limits act earlier: 32,000 states and 2,000,000 cells per machine, counted while it is built; 30,000,000 subset elements on the automatic route (48,000,000 otherwise); 131,072 NFA states; 500,000 bytes of emitted code; and 10,000 states when a `^` stands outside the `&`. By default pcrec ships `\p{L}+` under `-e utf8` with a 56,620-cell table, and `[ab]*a[ab]{13}` with 73,728 cells. The only 16,384 limit is the lookaround budget (D206), which has an older artifact to fall back to; `&` has none.

### At what size does a table start to slow down, and by how much?

It depends on how much of the table the text visits, not on its size:

- `[0-9]+&~7.*`-sized filters have a few hundred cells and never slow down.
- A table visited **in full** starts at about 11,000 cells, since a cell with its accept entry is 3 bytes and the cache holds 32 KB. Whole-line JSON filters behave this way: 1.05 times at 10,819 cells, 1.35 at 26,690, 1.67 at 63,381.
- A table visited **in part** may never slow down. "8 to 20 characters, with a digit, a lower and an upper" has 36,945 cells, and ordinary text uses 23 KB of them: no slowdown (0.90 typical, 1.04 adversarial). The same with 8 to 70 characters, which today's limits refuse, shows the trend: 1,678,070 cells, 30 KB of 8 MB used, no slowdown on ordinary text, 2.66 times on text built to hit many states.
- At 65,536 cells every table gets the slower loop, about 1.5 times, less when the cache already misses. That is pcrec's own doing and can be removed.

### Is a cell count a usable limit?

**Not a lasting one.** A cell count does not predict the cache cost. Against small tables as shipped it does roughly, because of our own loop change at 65,536 cells; option 1 removes that. A limit in cells also counts the wrong thing. "A line with a date, `ERROR` and `payment`, without `test` or `healthz`" passes through 143,526 cells while being built and ends as 2,660, which fit the fastest cache. A 16,384 limit counted as the lookaround budget counts would refuse it.

### The census of span_row.md under each limit

Its 20 three-filter programs and 13 larger ones (`results/census_limits.txt`; exact counts from that design's model):

| limit for `&` | three filters fit | four to six fit | also refuses, compared with today |
|---|---|---|---|
| 16,384 cells, counted as built (the lookaround way) | 16 of 20 | 1 of 13 | the password-like `[!-~]+` with 12 to 64 characters; three log filters whose final tables are under 9,000 cells; JSON with 4 filters |
| 16,384 cells in the final tables | 16 | 4 | that password one; JSON 4 |
| 65,535 final cells per machine | 17 | 5 | nothing in this list (JSON 4's search machine passes at 64,838); outside it, the 8 to 30 character password filter (128,170) |
| **the general limits (today, recommended)**: about 135,000 final cells by the census's estimate | **17** | **5** | - |
| about 300,000 final cells, source cap raised to match | 17 | 6 | admits JSON 5 (222,629 cells) |
| the general limits, source cap raised by the caller | 17 | 7 | admits JSON 6 too (463,129 cells) |
| the same, and 32,000 states counted on the FINAL machine | 18 | 7 | admits the domain-name filter below |

**The nine programs refused for states.** I counted them again with the ceiling at 150,000 built states (`results/census_lift.txt`). One needs 45,140 and shrinks to 950: `[a-z0-9.-]+`, ending `.com`, `.org` or `.net`, without `..`, 4 to 63 characters. It would run at full speed; only its construction is refused. The other eight are still growing at 150,000, so their true sizes are unknown. All nine cap or fix the length, and all are refused for the leftmost-search machine alone; their other machines need at most 9,887 states. That makes span_row.md's open question, whether the search can run without that machine, worth more to them than any table option.

### Recommendation

**Give `&` no cell limit of its own; keep the general limits.** They already bound the cost: the slowest searched machine they let through ran at about 310 MB a second on text built to hurt it and about 450 on typical text, forward pass only, and `&` has no other engine to fall back to. With it:

1. Name the limit that was hit. When it is source size, name `--max-emit-bytes`: that is what brings in JSON 5 and 6. At 5.4 bytes a cell (3,000 words) they need about 1.2 MB and 2.5 MB; at 7.4, the highest rate span_row.md saw, 1.6 MB and 3.4 MB.
2. Do not refuse at 65,535 cells. If a note is wanted, that is the honest place for it until option 1 below is built, which removes the step.

**Arguments against it:**
- **Size.** A filter near the default cap is about 1 MB of C. The default build of a 1,000-word list, 929,017 bytes of C, compiles to 373 KB of object text. Many such filters in one program share the caches that this study's single walk had to itself.
- **No way to ask for less.** The size limits can only be raised. A caller who prefers a refusal to a slow filter has no lever without a new option.
- The C compiler is not an argument either way: 2.5 to 5.9 billion instructions and at most 70 MB for lists of 1,000 to 3,000 words; pcrec itself peaked at 161 MB on 3,000.

None of these supports a particular cell number.

For the manager: by the census's frozen text the result stays **8 of 13 over, STOP until this study reports**. It now has, so the next step is the owner's. A caller who raises the source cap gets 6 over; that is a new measure, chosen after the data, and an option for the owner, not a verdict.

### Options that pay, ranked

| rank | option | gain | cost | size of the change (estimate) |
|---|---|---|---|---|
| 1 | 32-bit offsets with the accept test folded into the numbering, above 65,535 cells only | median 0.84 times today, best 0.66, never worse than 1.01 (within limits: 8 of 8 points pay, median 0.78); removes the loop step; the cell could then number more than 32,000 states | table bytes double; about 8 bytes of source per cell against 5, so the source cap bites sooner and must be looked at in the same change; 3 of 24 cold lines 1.1 times or more slower | small to medium: one more row in the table-form list, plus the accept renumbering |
| 2 | first-visit state order from a caller's sample | whole-line JSON from 4 rows (7 and 8 refused today): 0.64 to 0.88 on typical text; cold lines 0.56 to 0.94 on JSON, 0.32 to 0.52 on whole passwords and log filters | needs a sample; nothing for word lists, whose cold line can lose up to 1.17 | medium: a permutation, plus a caller option |
| 3 | lockstep, for whole-line `&` | cold lines 0.34 to 0.61 from 4 rows; per byte about even (0.83 to 0.97 typical, up to 1.40 adversarial); 8 whole-line JSON rows (refused today) need 11,030 cells instead of 646,501, so the source cap stops mattering | does not search; slower on repetitive text (1.18 to 1.56 from 5 rows) | large: a new kind of matcher |
| - | count the 32,000 states on the final machine, not while building | 1 census program of 9 | compile time and memory | small to medium; not worth it alone |

Not worth building now: 16-bit offsets with folded accept (3 of 12 pay, no cold gain), 32-bit state numbers (22 of 36 lose), 32-bit offsets without folding (as many lose as pay), order from structure (all tie), default per row (loses below 6 JSON rows). Default per column cuts a word list's cold line to 0.39 to 0.93 but costs 1.27 to 2.67 per byte on large lists; it is a note, not a proposal.

**Proposed plan rows** (not filed): the first three, in that order.

## Controls

All in `check.py`, output `results/check.out`, last line `RESULT: PASS`, run with the same binary the timing job uses.

| check | result |
|---|---|
| words and nth against the emitted matcher's own finds | 18 machines, 0 differ |
| JSON products against all k emitted row matchers, line by line | 19,236 lines at each k, 0 differ |
| password and log machines against the definition, by brute force on a sample | 17 machines, 0 differ |
| every form and order: every cell and accept bit decoded, plus the walk's answers | all machines, 3 subjects each, 0 bad |
| planted wrong cell | caught on all 6 machines tried |
| planted wrong operand or rule | caught, 4 of 4 |

- The first version of the planted-cell check compared answers only and missed the plant on three machines (searches forget an early wrong step). The cell-by-cell comparison was added for that reason.
- The first synthetic machine had a bug that sent half its steps to one state. It was found from its miss rate and fixed before any figure here was taken.
- No emitted `&` matcher exists to check the products against.

## Timing job

- `studies/dfa_cost/job.sh`, queued by the manager as `350-dfacost-timing`, ran 2026-12-22 01:00 to 01:15: 9 launches, 24,354 rows, one core, order reversed on every second launch, two arms per point.
- Its scratch (`/var/tmp/pcrec-pcrec/scratch/dfacost/`) can be rebuilt from the scripts. The census recount and helper files are in `/var/tmp/pcrec-pcrec/scratch/dfacost2/`. The r279 scripts need its `trace_all.tsv`, which `sweep.sh trace` writes again.
- The first census recount, at 500,000 states and three processes, was stopped by its 12 GB memory limit; the 150,000 run is the one reported.

## Dispositions of r279

Review: `docs/dev/reviews/2026-12-22-r279-dfacost-study.md` (on main). All nine findings were accepted as text fixes. RULE.md, analyze.py and the timing data are unchanged. The critic's scripts are copied as `studies/dfa_cost/r279_mine.py`, `r279_more.py` and `r279_srch.py`; re-run, they print what the review quotes.

| finding | done |
|---|---|
| F1 | refused machines marked in the table and named; within-limits figures lead the Summary; the 240 MB a second sentence replaced |
| F2 | Summary 1, 2 and 5, "How firm is rule 4", "Is a cell count a usable limit?": equal loops against as shipped, the second named as made after the data |
| F3 | JSON rows labelled whole-line everywhere, searched cells beside them, "forward pass only" stated at the top |
| F4 | 8 of 13 over, STOP, stands; the raised cap is an option for the owner; sizes to raise it to given |
| F5 | "How firm is rule 4"; "no longer split" withdrawn |
| F6 | "about 1.5 times, less when the cache already misses" |
| F7 | all general limits listed; the source cap named as the effective one |
| F8 | the 14 and 21 lost points stated |
| F9 | "flushed", not "cold first line"; named a floor for a first call |
| arguments against | added under "Recommendation" |

**What did not reproduce as the review states it** (reported, not settled here; no worst case and no conclusion moves):
1. **Nine timed machines are refused by default, not seven.** 1,200 words is over the source cap (1,095,142 bytes; `results/caps.out` said so already). The searched log filter of up to 80 characters passes 32,000 built states in span_row.md's model; this study built it from already minimized parts, which hides that. The review's "3 of 108 points, worst 2.12" becomes 3 of 102, worst 2.12; as shipped the worst stays 2.93.
2. **The object size quoted for 1,000 words (518,577 bytes) is from a build with the source cap raised.** The default build is 372,893. The 437,512 for 1,200 words is also a raised-cap build.
3. **"About 1.2 MB and 2.5 MB" is the low end.** It uses 5.4 bytes a cell; at the 7.4 span_row.md saw it is 1.6 MB and 3.4 MB.

## STATE AT HANDOFF

- STATE: done.
- OWED: none
- Rulings: `dfacost2_rulings.md` and `dfacost3_rulings.md` were empty at launch and at the last read; dfacost's R-1 is carried out.
- `RULE.md` and `analyze.py` are unchanged since before the run.
- No abi number, sabotage id or plan row was taken. No job of this lane is queued.
