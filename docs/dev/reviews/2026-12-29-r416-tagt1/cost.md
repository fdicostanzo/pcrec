# cost: findings, round tagt1 r416

## Read and run

- Read: mark_regs.c, mark_finish.c, both headers in full; design sections 0-6; listing_format.md. Reading next: dfa.c / minimize.c / nfa.c hunks.

## Findings

How measured, for every number here: `cost/m.py` runs `slot watchdog -s 120 -m 4g -- env LD_PRELOAD=cost/quiet.so perf stat -e instructions:u /usr/bin/time -f %M subject/build/pcrec-harness --features all --warn-emit-bytes=0 [--harness=finish-listing] -p rx -o o.c --pattern P`. `quiet.so` drops the listing's bulk lines, so the text is not in the counts. "finish" = with the lever minus without, divided by the attempts (finish builds) of that compile; "ordinary" = the same tool with `--engine=dfa --no-captures`. M = 10^6 user instructions. `K(k,r)` = `^(?:(.*)a(.*)b..(k letters)){r}`, written by `cost/f3.py` R(). The charges of a compile are not printed anywhere, so "charged" below is read from the code, not counted.

### COST-1 the slot scan in `find_live` runs per EDGE and is charged only for the live slots
CONFIRMED. severity: speed. effort: small (a list of the live slots a state). blast radius: `find_live` alone.
mark_regs.c:246 `for (int k = 0; k < t->nthread * g->nm; k++) {` inside `for (int i = 0; i < g->ne; i++)` (:237); the charge is `charge(g, t->n);` (:240), t->n = LIVE slots + 3. `lay_states` charged threads x marks once a STATE (:127, :130). So the work is edges x threads x marks, up to `ncell` times what was charged. A group inside a counted repeat is written again before the end, so nearly all its slots are dead: `K(8,128)` has 1,025 states, 11,197 live slots over all steps.
Observed: `K(8,128)` (50 bytes): line 246 is 68 % of `pcrec_mark_regs`, which is 42 % of the whole run; `K(38,6)` (198 bytes): 63 % of the 58 %; `K(38,8)`: 78 % of the 64 % (`cost/prof.sh`, perf annotate -l).
Changed ONE thing with COST-2 (a private copy, `cost/patched/mark_regs.c`, linked over the built library): the listing is byte identical on all 7 patterns compared (`cost/ab.sh`).

| pattern | whole run, as delivered | with the two scans gone |
|---|---|---|
| K(38,6), 198 bytes | 5,784 M | 2,666 M |
| K(20,16), 109 bytes, 7 attempts | 18,647 M | 9,224 M |
| K(30,12), 159 bytes, 7 attempts | 46,713 M | 19,084 M |
| K(8,128), 50 bytes, 7 attempts | 18,155 M | 14,394 M |
| dotletters-48 `(.*)a(.*)b..`, 240 bytes | 5,031 M | 2,822 M |
| arms-48 `(?:(a+)\|(b+)..)*x`, 245 bytes | 3,717 M | 3,541 M |
| comma-64 | 205 M | 198 M |

### COST-7 the construction's closure steps are counted and never charged: a 198-byte pattern costs 217,000 M a finish
CONFIRMED. severity: speed (compile), highest of this file by size. effort: medium. blast radius: the finish's decline; the ordinary construction has the same hole.
Pattern (198 bytes, `cost/w/worst200`): `^(?:(?:(\d+?.{32})*|([a-m]*\w{0,8}v*)+(?m:$)+?)?|\S{8}|W*|W*|((\d(\w*){0,68}[QU]?)*)+?|\d*)E?((([^,]{25})?(((?:.*?.*\w*)*){31}((?:.*?.*\w*)*){31}(?:.*?.*\w*)*){0,8}([^L]+)?([^L]+)?)+?(?:[sQ]{20}))*?`
Observed: default options, no lever 1,583 M, 47 MB; with the lever 1,522,903 M in 7 attempts (217,000 M each), 547 MB, each `declined its machine is over a limit`. The time is in `make_state_marks` (38 %), `memo_add` (31 %), `lctx_intern` (23 %): closure steps. `clo_walk` adds them to `sc->walked`, `origins_build`'s caller stores `d->work = build_work(&sc)` (src/ir/dfa.c), and nothing compares it with a limit; only what a closure INTERNS is charged. So "every VISIT is charged to the subset budget" is true of the slot analysis and not of the finish's construction.
For the ordinary build this is the known hole K271, closed for one-pass searches under the default engine alone (`PCREC_MAX_ONE_PASS_WORK`). `--engine=dfa --no-captures` on this pattern: 996,570 M and then a refusal. So under T2 the search refuses first and the finish adds nothing HERE; I looked for a pattern whose ordinary build is cheap (compiles, under 3,000 M) and whose construction with marks is not, 2 climbs of about 400 patterns, and found none: the dearest finish there is 5,775 M (built, ordinary 2,744 M). Under T3 the default engine drops the DFA early and cheaply (1,583 M), the finish is optional and has no such limit, so it would pay in full. Suggested: give the finish's rows a limit on `Dfa.work`, tested as the build goes.

### COST-2 `reg_of` walks a state's registers for every copied set: registers squared per edge, charged once
CONFIRMED. severity: speed. effort: small (`find_registers` already builds the map it needs, `at[]`, :504-509). blast radius: `find_lists`, `reading`.
mark_regs.c:531 `while (g->nd[t->node[i]].slot != rep) i++;`, called at :625 for each set of each edge that comes from a register, and at :653 for each mark of each reading (per state x class). `find_lists` charges `t->nnode + 1` an edge (:610); the cost is up to nnode^2 / 2. `reading` charges `nm` (:645) for up to nm x nnode.
Observed: `(.*)a(.*)b..` with 24 / 48 different letters: 276 / 1,128 registers, finish 201 M / 4,860 M, 24 times for a doubling; `reg_of` alone is 41 % of the whole run at 48. On K(38,6) 12 %.
The same shape, uncharged: :729 (`loop_of`: classes squared a state) is 51 % of `pcrec_mark_regs` on four `(\p{L}+)` in utf8 (96 classes, 1,196 states), though only 4 % of that compile; asking `tr[c] == s` before the inner loop ends it. By reading only, not seen among the dear lines of the 8 profiles taken: :805 (`shift`: list length squared a list), :567 (`order_ops`: all operations once a cycle), :175 (`find_edges`: earlier edges of the state a cell).

### COST-3 "about twice" holds for comma fields only; with nested loops the worklist looks at each slot 12 to 16 times
CONFIRMED. severity: doc (the charge is right, so it is bounded). effort: trivial for the sentence; the order of the worklist is a design matter. file: mark_regs.c:21-22, mark_regs.h:28-29, design section 1 "Cost".
`looked`/`slots` on the `registers` line, n nested loops `(a(b(c..)*)*)*!`:

| n | bytes | slots | looked | ratio | finish |
|---|---|---|---|---|---|
| 8 | 33 | 3,163 | 14,698 | 4.6 | 2.6 M |
| 16 | 65 | 32,097 | 228,164 | 7.1 | 28 M |
| 32 | 129 | 399,741 | 3,419,449 | 8.6 | 356 M |
| 48 | 193 | 1,854,553 | 22,709,185 | 12.2 | 2,097 M |

A search over about 350 patterns of at most 200 bytes found 16.3 (195 bytes, `cost/c_ratio.log`, last line). The ratio grows with the nesting, so "FIFO makes it linear" is a fact about sequences of fields. The suite's gate cannot see it: tests/captures/finish_check.py:84 asks only where `name.count('(.*)') >= 8`. Comma fields do hold: 2.00 at 16, 32, 64 and 128.

### COST-4 the finish is the larger part of the compile, and grows a power faster than it
CONFIRMED. severity: design (T2 inherits it). effort: COST-1 and -2 halve it; the rest is the slot count. Every line below BUILDS unless it says declined.

| pattern | n | ordinary | finish | finish per doubling |
|---|---|---|---|---|
| comma fields | 16 / 32 / 64 / 128 | 6 / 8 / 13 / 25 M | 4 / 23 / 157 / 1,177 M | 5.9, 7.0, 7.5 |
| `(.*)a(.*)b..` | 12 / 24 / 48 | 71 / 110 / 168 M | 13 / 201 / 4,860 M | 15, 24 |
| `(?:(a+)\|(b+)..)*x` | 12 / 24 / 48 | 30 / 33 / 46 M | 19 / 250 / 3,651 M | 13, 15 |
| `(a)?(b)?..` | 16 / 32 / 64 | 10 / 20 / 49 M | 15 / 151 / 1,904 M | 10, 13 |
| K(8,r) | 32 / 64 / 128 | 45 / 129 / 430 M | 165 / 630 / 2,469 M | 3.8, 3.9 |
| 8 class arms, 255 classes, `{1,n}` | 30 / 100 / 300 | 11 / 21 / 48 M | 498 / 1,722 / 5,332 M | linear in n |
| context atoms (n kinds of assertion) | 6 / 8 / 10 | 9 / 42 / 75 M | 20 / 248 / 577 M | - |
| `^(?:(\w+)[,;]?){1,n}$` | 32 / 64 | 25 / 93 M | 33 / 182 M | 5.6 |
| `^(.*)a.{n}(b*)c`, 768 / 1,536 / 6,144 states | 8 / 9 / 11 | 51 / 99 / - M | 35 / 72 / 308 M | 2.1 |
| 1 / 2 / 4 groups `(\p{L}+)` more, utf8, 2 / 4 / 8 | | 2,804 M / refused / refused | 130 / 300 / 749 M | 2.3, 2.5 |

The slots of comma fields are n states x n threads x 2n marks, so CUBIC by construction (6,979 / 49,283 / 370,947 / 2,880,003); arms and separate letters add the classes, so the fourth power. The ordinary compile of the same patterns is near linear. Share of a T2 compile at the sizes people write: 12 letters 16 %, 12 arms 39 %, 16 commas 40 %, 64 commas 93 %. 1,177 M for 128 fields is a fraction of a second; no wrong answer, no hang.

### COST-5 the attempt ladder builds the finish again on every rung
CONFIRMED, not reached by T2; for T3. severity: speed. effort: small. mark_finish.c:270-283, called from compile.c (after `pcrec_facts_seal_e5`) once an ATTEMPT.
By default a pattern whose VM text is too large goes through 7 or 8 attempts, and the finish is built, or declined at the full budget, in each: K(20,16) 7 x 2,556 M, (built each time), K(8,256) 7 x 5,258 M (declined each time). The budget starts again in each attempt. Step 3 lets the default use the finish; without a memory of the first outcome (the search machine has one, dfamemo.c, "outside the memo" for the finish) it pays up to 7 times. Trigger: T3.

### COST-6 peak memory at the cap is 2.6 times what the same budget allows a search
CONFIRMED. severity: size (compiler's memory). effort: medium. `subset_charge` counts elements, and says of them "the memory really was spent". One charged element here can hold several: a live slot a step is a `feed` int, a possible 16-byte `Move`, an operation of 16 bytes; and the pools double and keep the old copy.
K(8,128): 288 MB built, where the whole ordinary compile takes 14 MB. K(8,256), 50 bytes: 576 MB, then declined (ordinary 43 MB); K(38,14): 522 MB, declined. A search that meets the same 48,000,000 limit (`^(?:.*a.*b.*a.*b.*a.*b.*a.*b){900}` with `--no-captures`) peaks at 222 MB. Nothing reached the watchdog's 4 GB.

## PROBED-AND-HELD

Cases: about 95 patterns of 20 families by hand (two or three compiles each) and the searches below; no text was matched, so there is no subject length.

- No pattern hung, was killed, or passed 4 GB. No pattern compiled without the lever and failed with it (rc compared on every one).
- "2.0 times" and "64 comma fields is T1's test": 741,888 looked for 370,947 slots at 64 (the model: 759,588); 128 builds too, 256 declines, early (92 M).
- Charged before it runs: chains x marks (:781), the thread layout (:130), each meet (:299), each share (:424, after the walk of one move, which is fine), the first colour pass (:449), tuples, `find_settled`'s rounds (:759), so its fixpoint cannot run away whatever its rounds.
- `pcrec_scope_free` is linear in the blocks above the freed one, but every caller here frees the newest first or doubles: no square.
- A decline in the slot analysis costs no more than a build (one in the construction can: COST-7): declined 1,436 to 5,489 M an attempt, the dearest built 6,507 M (K(30,12)).
- Big machines with few marks: 6,144 states 308 M, linear in states; `pcrec_minimize_dfa` itself at most 1 % in the 8 profiles (its partition helpers, shared with the ordinary machines, not separated).
- Comparison for scale: the ordinary compiler spends 16,250 M on the 900-fold repeat above before it refuses, so 6,500 M is not a new worst case for pcrec.

### Worst patterns found
| limit | pattern | instructions a finish | peak memory | end |
|---|---|---|---|---|
| 200 bytes, any | `cost/w/worst200` (COST-7) | 217,000 M | 547 MB | declined |
| 200 bytes, the ordinary DFA builds in under 3,000 M | K(30,12), 159 bytes | 6,507 M | 220 MB | built |
| 200 bytes, memory | K(8,256), 50 bytes | 5,258 M | 576 MB | declined |
| 2,000 bytes, any | 300 bytes, `cost/c_ins2k.log` last line | 100,349 M | 606 MB | declined |
| 2,000 bytes, the ordinary DFA builds | `cost/c_t2_2000.log` (2,822 M); by hand arms, letters, K up to 784 bytes | 5,489 M (320 bytes) | 130 MB | declined |

Searches: 5 hill climbs, 3,478 runs of the program plus about 700 by hand and for profiles (`cost/c_*.log`, `cost/f*.log`). The two unrestricted climbs were stopped by me at 162 and 216 runs, since each pattern took over a minute.

## Not reached

- Time: none measured, by the rule. gcc's cost of the finish's C (no C exists yet).
- The charge itself as a number: no trace prints `subset_elems` after a finish; a line in the listing would let a test hold the budget's claim.
- `order_ops`'s cycles and the `shift` square with long lists: read only (COST-2), no pattern built that makes them dear.
- `find_settled`'s number of rounds: charged, not counted.
- 10,000 states: the largest finish measured has 9,705 raw states (`cost/c_t2_200.log`, 8 marks, 5,669 M, 146 MB), and 6,144 with 4 marks. 4,096 as the `finish-search` limit was not aimed at.
- For the `checks` critic: finish_check.py:84 tests the 2.0 ratio only on names with eight `(.*)` (COST-3).

## End

CRITIC COMPLETE
