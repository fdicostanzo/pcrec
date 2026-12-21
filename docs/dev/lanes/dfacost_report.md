# dfacost: where a table DFA slows down, and which options help

Lane dfacost (opus), 2026-12-21, branch `lane/dfacost` from ed6138260. A study: nothing under `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed. Code and outputs: `studies/dfa_cost/`.

Three grades of number appear below and are never mixed:
- **exact**: counted from a state trace (touched lines, table bytes, emitted bytes);
- **predicted**: exact misses from a cache simulation, times published latencies;
- **ROUGH**: cycles or nanoseconds taken while two other lanes compiled. Not evidence.

No wall-time verdict exists yet; it comes from the timing job.

## Summary

1. **Cells do not predict the slowdown; the bytes a walk touches do, better but not perfectly.** Several megabytes of extra table can cost nothing: a password search of 1,678,070 cells runs ordinary text at the same predicted cost as one of 120 cells, because that text touches 30 KB of its 8 MB table. A JSON filter of 63,381 cells already costs 1.64 times its baseline, because ordinary lines touch 162 KB.
2. **The knee is the first-level cache.** In the synthetic series the cost is flat to 32 KB touched, then jumps 1.70 times at the next doubling (predicted). It then climbs slowly to 1 MB, and climbs again past the second-level cache. No ordinary machine tried got past that second step.
3. **The largest slowdown on ordinary text is one pcrec makes itself.** Above 65,535 cells the emitted loop changes form and multiplies on every byte. That is 1.67 times (predicted) or 1.58 times (ROUGH median of 93 pairs, same machine both ways), on every subject, whatever the cache does.
4. **Cold short lines are the bigger cost for a predicate.** One 100-byte line on a table not yet in cache reads 31 lines of memory at one JSON row and 114 at five. ROUGH: 2 microseconds and 7, against 0.15 warm.
5. **The emitted-size cap binds first, long before 2,000,000 cells.** At default settings a DFA stops fitting at about 190,000 cells, all its machines together.
6. **Best options:** 32-bit offsets with the accept test folded into the state number, for machines over 65,535 cells (pays on 16 to 19 of 36 points, never loses); and numbering states in first-visit order, which in ROUGH timings cut the cold short line to 0.51 to 0.87 of its time on JSON and 0.35 to 0.56 on password searches of two rules or more (typical text), and did nothing for word lists.
7. **For the `&` limit:** speed gives no good reason for a low cell limit. Lean: leave `&` on the general limits. The numbers are in "What it means for the limit".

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

## Method

**Machines** (`machines.py`, 43, plus the 8 single JSON rows; `results/machines.tsv`):

| family | what | source of the table |
|---|---|---|
| words | 12 to 3,000 random words, searched | read out of pcrec's emitted C |
| nth | `[ab]*a[ab]{n}`, n = 5 to 13 | read out of pcrec's emitted C |
| json | 1 to 8 of the record's JSONL rows, all of which must hold | product of the rows' emitted tables |
| pwW, pwS | password rules on 8 to N characters, whole and searched | product |
| logW, logS | up to N characters containing `error`, not `debug` | product |

**Two departures from the brief, both forced:**
- The JSON rows and most password checks cannot be emitted as stacked lookaheads. The lookaround route needs every repeat in the body bounded, and the JSON rows have `*`. Bounded password forms compile only up to 12 characters and 3 rules. So those tables are products built here from pcrec's own row tables or from small hand-written ones, checked as described under Controls.
- `a.{n}` itself never walks a table when searched (pcrec finds an `a` with room after it), so `[ab]*a[ab]{n}` stands in for it.

**Subjects**, 1 MB each, seeded. *Hot* keeps to few states (digits, one repeated line). *Typical* is generated text of the family's kind. *Adversarial* aims at many states (word prefixes, random `a`/`b`, mixed characters). For JSON the adversarial lines turned out no harder than the typical ones, so read JSON's typical column.

**Loop**: the emitted per-byte loop, one instance per class count. I compared the compiled code for the 16-bit form: the dependent chain is the same instructions as in the emitted matcher. The emitted start-state skip and the reverse pass are left out.

**Prediction**: 6 cycles a byte for the premultiplied form, 10 for the indexed one, plus simulated misses. Against ROUGH cycles the ratio is 1.03 at the median over 129 ordinary points (10th to 90th percentile 0.97 to 1.19). Above 4 MB touched the ROUGH figures run 2 to 4 times higher; that range waits for the timing job.

**The box**: Ryzen 7 7700X, per core 32 KB first-level data and 1 MB second-level cache, 32 MB shared third-level, 4 KB pages.

## Part 1 results

### Footprint alone (synthetic, same loop, table = touched bytes)

| touched | 16 KB | 32 KB | 64 KB | 128 KB | 256 KB | 512 KB | 1 MB | 2 MB | 8 MB |
|---|---|---|---|---|---|---|---|---|---|
| predicted cycles per byte | 6.0 | 6.4 | 10.9 | 13.4 | 14.7 | 18.5 | 22.2 | 39.5 | 54.9 |
| ROUGH | 6.4 | 7.5 | 11.4 | 14.2 | 15.3 | 19.7 | 26.2 | 44.6 | 132 |

By the rule there is a knee between 32 and 64 KB (predicted). The ROUGH column calls it a slope, because its previous doubling was already 1.17. The second rise, past 1 MB, is steep but follows an already rising line, so the rule does not call it a knee.

### Table size against touched bytes

| what varies | what is fixed | predicted | ROUGH |
|---|---|---|---|
| table 8 KB to 8 MB | 8 KB touched | 6.0 to 8.8 (1.47 times) | 6.3 to 9.2 |
| table 256 KB to 8 MB | 256 KB touched | 14.7 to 21.4 (1.45 times) | 15.3 to 23.1 |
| touched 8 KB to 8 MB | 8 MB table | 8.8 to 54.9 (6.2 times) | 9.2 to 132 |

So touched bytes are the main cause. Table size is not innocent: from about 500 KB of table it adds up to 1.5 times through address translation, because rows scattered over many 4 KB pages miss the translation cache. That is the worst case (rows placed at random).

On ordinary machines, 129 points, 13 of them predicted to stutter and none badly:

| predictor | best cut | wrong, predicted | wrong, ROUGH |
|---|---|---|---|
| cells | 307,895 predicted; none ROUGH | 13 | 10 |
| table bytes | none | 13 | 10 |
| touched bytes | about 250,000 | 6 | 6 |

Touched bytes are "clearly better" on the prediction and only "better" on ROUGH.

### Ordinary machines (predicted ratio to baseline)

| machine | cells | touched, typical | typical | adversarial |
|---|---|---|---|---|
| 3 JSON rows | 10,819 | 29 KB | 1.01 | 1.01 |
| 4 JSON rows | 26,690 | 70 KB | 1.31 | 1.14 |
| 5 JSON rows | 63,381 | 162 KB | 1.64 | 1.33 |
| 6 JSON rows | 133,829 | 204 KB | 1.44 | 1.23 |
| 8 JSON rows | 646,501 | 973 KB | 2.08 | 1.64 |
| password, 3 rules, 8 to 20 | 36,945 | 23 KB | 1.01 | 1.07 |
| password, 4 rules, 8 to 20 | 771,324 | 85 KB | 1.51 | 1.95 |
| password, 3 rules, 8 to 70 | 1,678,070 | 30 KB | 1.02 | 2.88 |
| 400 words | 45,144 | 131 KB | 1.10 | 1.32 |
| 3,000 words | 291,924 | 567 KB | 1.49 | 2.13 |
| `[ab]*a[ab]{12}` | 36,864 | 1 KB | 1.00 | 2.11 |

Baselines use the machine's own loop form, so from 6 JSON rows, 800 words or n = 13 up, the extra 1.6 times of the form change is NOT in these ratios.

### The other problems

- **Loop form**: summary point 3. The exact cause is the 16-bit cell: a premultiplied offset cannot exceed 65,535.
- **Cold short lines** (exact lines read, table plus accept array, one call of at most 100 bytes): 1 JSON row 19+12, 3 rows 45+37, 5 rows 60+54, 8 rows 74+48; password 1 rule 3+2, 3 rules 34+29, 4 rules 46+43. By lines read, a cold call grows about 4 times from one JSON row to five. One ROUGH launch gave 2.0 to 6.9 microseconds for the same step. The accept array is nearly half of it in the premultiplied form, since it is as sparse as the table.
- **Branches**: mispredictions stayed under 0.1 per byte in every direct table form. They grow with word-list size, but only to 0.04. Not a cause. (The per-column default form is the exception: gcc made its owner test a branch, up to 0.48 mispredicted per byte on word lists.)
- **Compile time**: follows the pattern, not the cells. 3,000 words took pcrec 12 s (292,000 cells), while `[ab]*a[ab]{13}` took 0.1 s (74,000 cells). gcc took under 0.7 s on every artifact tried. ROUGH.
- **Emitted size** (exact, default settings, `results/caps.out`): a premultiplied cell costs 9 to 11 bytes of source with its accept entry, an indexed one 4.6 to 5.5.

| word list | cells, all machines | what ships by default |
|---|---|---|
| 300 | 86,940 | all three machines, 922,693 bytes |
| 350, 400 | 70,200, 78,705 | the anchored machine is dropped |
| 500 to 1,000 | 97,848 to 177,714 | the premultiplied form is dropped too: the slower loop |
| 1,200 | about 209,000 | no DFA: 1,094,954 bytes against 1,000,000 |

So the size cap also causes the slower loop, below 65,535 cells per machine. The 2,000,000-cell cap cannot be reached without raising the size cap about tenfold. The 32,000-state cap comes first for small alphabets: four password rules need 128,554 states.

### A smaller second-level cache

With 256 KB instead of 1 MB, only machines touching more than about 450 KB change: 3,000 words 1.20 to 1.64 times worse, JSON 7 rows 1.18 to 1.34, JSON 8 rows 1.29 to 1.57 (predicted). The first knee does not move, since it belongs to the first-level cache.

## Part 2 options

"Points" are the 36 typical and adversarial points on machines of 20,000 cells or more; not every form fits every machine. Work sizes are my estimate from reading the table-form list in `src/gen/emit_dfa.c`, not a design.

| option | saves | costs per byte | pays / ties / loses, predicted (ROUGH) | work in src |
|---|---|---|---|---|
| 32-bit offsets, accept folded into the numbering | the multiply; the accept array; lifts the 32,000-state ceiling | none; table bytes double | 19 / 17 / 0 (16 / 20 / 0) | small to medium: the form list there already names a 32-bit entry as the next row, waiting for a measurement |
| 16-bit offsets, accept folded in | a third of table bytes, half the cold lines | none | 4 / 8 / 0 (3 / 9 / 0) | the same numbering change |
| 32-bit offsets alone | the multiply | none; table bytes double | 7 / 21 / 8 (7 / 23 / 6) | small; loses under 65,535 cells |
| 32-bit state numbers, still multiplied | only the 32,000 ceiling | wider cells | 0 / 7 / 29 (3 / 11 / 22) | dominated by the first row |
| first-visit order from a sample | cold lines and prefetching | none | 3 / 33 / 0 (14 / 21 / 1) | medium: needs a sample, so an option for the caller |
| most-visited-first order from a sample (this is also the hot/cold split) | cold lines | none | 3 / 33 / 0 (8 / 28 / 0) | as above |
| order from the structure, no sample | little: as-built order is already breadth-first | none | 3 / 33 / 0 (5 / 31 / 0) | small, not worth it alone |
| default per row plus exceptions | 4 to 8 times less table on JSON from 4 rows up | about 3 cycles | 16-bit: 0 / 5 / 11 (2 / 2 / 12) | medium to large |
| default per column plus exceptions | nothing on most machines | about 3 cycles | 1 / 6 / 29 (3 / 9 / 18): dominated | - |
| identical rows shared | 0 rows on every machine but two families; a third on `[ab]*a[ab]{n}` | none | dominated | - |
| 8-bit cells | half the cells, only under 256 cells (premultiplied) or 255 states | multiply if indexed | the machines that qualify already fit the first-level cache: dominated | - |

**32-bit cells above 32,000 states**, same machine at the same size: predicted cost of 32-bit offsets is 1.00 to 1.50 times the 16-bit offsets (worst just past the first-level cache) and 0.60 to 1.18 times the 16-bit indexed form. 32-bit state numbers cost 1.38 to 1.84 and 1.00 to 1.18. So where a wide table is needed at all, offsets usually cost less than what ships there today.

**Training sample.** All trained orders were tested on a different seed. On subjects of a different kind (the adversarial column) the gain shrinks but almost never turns into a loss.

**k machines in lockstep** (JSON rows, one 16-bit table each):

| rows | table bytes, lockstep / product | ROUGH cycles per byte, lockstep / product |
|---|---|---|
| 1 | 4,836 / 4,836 | 5.7 / 5.9 |
| 3 | about 13,000 / 32,457 | 7.0 / 6.3 |
| 5 | about 21,500 / 190,143 | 9.7 / 10.7 |
| 6 | about 25,000 / 271,275 | 12.3 / 15.3 |
| 8 | about 33,000 / 1,310,475 | 24.5 / 24.1 |

Instructions rise from 10 to 73 per byte, but the processor runs the independent chains side by side, so up to 6 rows lockstep costs about the same as the product. One ROUGH launch had cold short lines at less than half the product's time from 5 rows up. The limit: this answers "does the whole line satisfy every operand". It does not find where a match starts, so a searched `&` would need a separate way to pick candidates. Work: large (a new kind of matcher).

**Lazily built states**: counted only. Visited share on typical text: a password search of 1,678,070 cells touches 30 KB of 8 MB, so a lazy table would be tiny; 8 JSON rows touch 973 KB of 1.3 MB, so it would save little. It needs writable memory and a construction step inside the matcher, which generated code does not have today. Work: large.

## What it means for the limit

**Rule 4's verdict is split, and I would not lean on it yet.** Predicted: "useful", at 307,895 cells. ROUGH: "not useful". The predicted yes is weak: a cut there makes 13 mistakes, exactly as many as having no limit at all. The timing job settles which it is. My reading is that no single cell number is a good speed limit, because the subject matters more than the size.

| choice for `&` | refuses | what speed says |
|---|---|---|
| 16,384 cells (the lookaround budget) | JSON from 4 rows (26,690), password 3 rules (36,945) | no support: these cost 1.0 to 1.3 times baseline |
| 65,535 cells per machine | JSON from 6 rows, password 3 rules to 30 characters | the honest speed line today: above it every byte costs about 1.6 times |
| about 300,000 cells | JSON 7 rows (305,509), password 3 rules to 40 | predicted cut; no better than no limit |
| the general limits (32,000 states, 2,000,000 cells, emitted size) | in practice whatever emits over 1,000,000 bytes: about 190,000 cells in all | worst predicted 2.9 times, on adversarial text only |

**Lean: the general limits, as `&` has now.** `&` has no other engine, and a filter that runs at a half or a third of full speed is better than a refusal. Then:
- say in the refusal which limit was hit, since it will usually be emitted size, and name `--max-emit-bytes`;
- treat 65,535 cells as the point to warn about, not to refuse;
- build 32-bit offsets with folded accept as the first follow-up. It removes the 65,535 step and the 32,000-state ceiling together. It makes each cell longer in the source (my estimate: about 8 bytes against 5), so the size cap would then bind at fewer cells and needs a look in the same change.

**What waits on the timing job:** rule 4; whether anything stutters badly; the 1.6 times; the cost above 2 MB touched; every cold-line figure; first-visit order (prediction and ROUGH disagree: 3 points against 14); lockstep against product.

**Proposed plan rows** (not filed): 32-bit offsets with folded accept; first-visit numbering from a caller's sample; lockstep for whole-line `&`.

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

- Script: `/home/pcrec/projects/pcrec/worktrees/dfacost/studies/dfa_cost/job.sh`. Suggested name `350-dfacost-timing`. NOT queued by this lane; R-1 says the manager queues it.
- What it does: 9 launches of every point (order reversed on every second one), two arms per point as the A/A control, one core, warm and cold short calls. It then applies the frozen rule and writes `timing/verdict.txt` in the lane's scratch.
- Length: one launch took 105 s on the loaded box, so about 16 minutes; cap 30.
- It waits for 01:00, for main-unit4-retime to be neither pending nor running, and for `loadshame --present`.
- It covers part 1 and every option except the dominated ones on large machines, identical-row sharing and lazy states.
- It reads the lane's scratch (`/var/tmp/pcrec-pcrec/scratch/dfacost/`: `walk.timed`, `m/`, `trace_all.tsv`, `count.tsv`, `check.out`). Do not clean that before it has run.
- `scripts/boxqueue add` has no `--dry-run` option (the brief's command returns 64). I ran the job's own `--dry-run`, and also added it to a private scratch queue, where the declarations were accepted:

```
boxqueue: queued 350-dfacost-timing (cap 1800, patience none, expect rows=24354)
boxqueue: not-before 2026-12-22T01:00
boxqueue: cap 1800
boxqueue: patience none
boxqueue: est 960
boxqueue: idle-ok
boxqueue: expect rows=24354 log=/var/tmp/pcrec-pcrec/scratch/dfacost/timing/all.tsv lines=^TIME
```

To queue it: `scripts/boxqueue add --name 350-dfacost-timing worktrees/dfacost/studies/dfa_cost/job.sh`

## STATE AT HANDOFF

- STATE: done, except the wall-time run, which the manager queues (R-1).
- OWED: none
- Last ruling applied: R-1.
- To finish: read `timing/verdict.txt`. If its first line says VOID, the run is void by rule 6. Otherwise its "rule 3b and rule 4" lines replace the predicted verdicts above, and the ROUGH figures here should be dropped.
- No abi number, sabotage id or plan row was taken. No jobs of this lane are in the live queue.
