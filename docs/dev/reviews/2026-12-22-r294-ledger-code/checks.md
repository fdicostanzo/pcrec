# Critic checks, round ledger-code (r294)

## Findings

### (a) Rows: witness run, plant against subject

Scripts: `R/checks/s3c.sh` (section 3c), `s10b.sh`, `fb.sh` (four `seq-*` cells), `mem.sh` (MEMORY arm from `early_case` on), copied from the subject's scripts; logs `R/checks/<ROW>.<3c|10b|fb|mem>.log`. Subject: 3c 11/0, 10b 2/0, fb 4/0, mem 13/0.

| row | witness run | plant | detected by | header names the right cell |
|---|---|---|---|---|
| S191 | 3c | 5 fail (K=3, 4, 3, 4, 2 shipped) | YES, stop_k cells | header names §3's NEST8 cell, not run here |
| S192 | 3c only | 11/0 | NOT RUN where the header points (§5, lowered-cap build); 3c cannot see it | not checked |
| S4777 | 3c, mem | 3c 3 fail, mem 8 fail | YES | yes, "a chain of 1000 calls" |
| S4780 | 3c | 7 fail | YES | yes |
| S4782 | 3c | 7 fail, the same seven as S4780 | YES | yes |
| S4783 | 2 linked-call patterns | internal error "restore line is under 640 bytes" | YES | yes (a spliced call does not trip it, as "linked" says) |
| S4784 | `^(a(?2)?c)(b(?1)?d)$` against libpcre2 | 2 wrong capture sets of 30 | YES | corpus and script not run |
| S4785 | the header's own pattern | 3 wrong of 47 | YES | yes |
| S4786 | 3c, mem | 3c 3 fail, mem 5 fail | YES | yes, "160000 starred elements" |
| S4787 | 3c, 10b | 1 fail each, the handoff row | YES | yes, both |
| S4788 | 10b, fb | islands row; seq-trialref and seq-earlyref | YES (3c: 11/0, as expected) | yes |
| S4789 | 3c | 7 notes for 1 | YES | yes |
| S4790 | floor-check build, `-fcomments` | premise broken on 2 of 14 long corpus patterns, 0 of 36 short ones | YES | yes |
| S4907 | 3c | 1 fail | YES | yes, exactly the named cell |
| S4908 | 8 hand patterns | internal error on 4 (guard, cut mark, low-water) | YES by the count check; `tests/vm` itself not run | no cell named, see CHECKS-5 |
| S4909 | 3c | 2 fail (K=1 for K=2; CAPREF ships) | YES | yes |
| S4910 | mem | 1 fail, chain of 3000 | YES | yes |
| S4911 | 3c | 5 fail | YES | cell yes, consequence no, see CHECKS-4 |
| S4912 | mem | 1 fail, save-slot count | YES | yes |
| S4913 | mem | 1 fail, twelve nested {41} at --unroll=8 | YES | yes |

Same evidence: S4780 and S4782 fail the same seven cells, for different faults (the driver's test; the rung bit it reads). S191, S4911 and my CHK-1 fail the same five. S4907, S4909, S4910, S4912, S4913 each have a cell no other row in this set fails alone.

### CHECKS-1 CONFIRMED (maintenance): S701 is deleted, but its property moved and can still be planted
`src/gen/vm_stmt.c`, `vm_floor_add`: `less = z.prose + (b->simd_size.total - simd0->total)`. S701's subject (`abort_over` in `sb_grow`) is gone; "guarded SIMD bytes must not count toward the size stop" now lives in that term, and no row plants it. Plant CHK-8 drops the term. With both trees built `-DPCREC_SIMD_WITNESS`, NEST8 on the subject ships K=1 `size-model`; on CHK-8 it is refused ("at least 1620044 bytes of emitted code"). NEST8 is the `ladder` named witness of `tests/memfn/simd_guarded_check.py`, so the `simdguarded` suite should catch it (the suite itself was not run).
Fix: put S701 back with CHK-8's edit (`R/checks/r8`), suite `simdguarded`. Small. S4790 does not cover this: it zeroes the whole sum and is seen through comments. In 28 compiles with `-fmemfn-simd=x86-64-v3` no VM record held SIMD bytes, so in that pool only the witness build reaches the term.

### CHECKS-2 CONFIRMED (maintenance, memory): the count-only switch from the node floor has no cell
`src/gen/emit_vm.c`, `vm_plan`: `vm_build_region_saves(..., node_floor > PCREC_MAX_VM_NODES)`. Plant CHK-6 passes `false`: 3c 11/0, mem 13/0. S4910 plants the other route (the running sum past the stop). Witness, limits raised to 4000000000, `--engine=vm --unroll=8`, a ring of 12 calls whose bodies are `(?>a|bc)` under nested `{41}`:

| nesting | subject | CHK-6 |
|---|---|---|
| 6 | 4 MB, 0.0 s | 97 MB, 0.74 s |
| 7 | 4 MB, 0.0 s | 1,298 MB, 7.96 s |

Both refuse with "VM exceeds". Fix: the depth-7 ring beside the `n5 --unroll=8` cell under the 200 MB cap, plus a row (`R/checks/r6`, pattern in `R/checks/w2.py`). Small.

### CHECKS-3 CONFIRMED (maintenance, acceptance): `size_same_nodes_can_help` has no cell for either arm
`src/core/compile.c`. Neither plant is seen by 3c, mem or the four `seq-*` cells.
- CHK-2, `return !cx->size_stopped_nodes;` (the repeat test dropped): a pattern the subject accepts is refused. Witness: `(a|b)` under 8 nested `(..){17}`, then `(?:a|bc)d` x 600 and `needle`, `--engine=vm --max-emit-code-bytes=523598` (between the K=1 sizes with and without the handoff, 523,623 and 523,573). Subject ships K=1; CHK-2 says "VM exceeds 131072 emitted nodes". Nine nested `{8}` at 522881 does the same. Seven nested `{17}` does not reach it.
- CHK-3, `return true;`: no answer moved in 3 patterns; largest cost seen 0.84 to 0.93 s on one refusal, which is within noise. That arm is a cost guard with no measured benefit here.

Fix: a `handoff_row` cell with the 8-deep pattern (its "at least" pre-check needs the node wording too) and a row for CHK-2. Small.

### CHECKS-4 CONFIRMED (doc): S4911's header states the wrong consequence
Header: "No smaller factor beats it, so a pattern that fits is refused." Observed on all five failing cells: the pattern ships at a LARGER K through the cap rescue (K=3, 4, 3, 4, 2; `cap-rescue` where the WHY is printed). The refusal would need the rescue denied (`--size-cap=refuse`; not run). The 3c comment "read as sizes of zero it would never lose" is true.

### CHECKS-5 CONFIRMED (doc): S4908's header names no cell
"any VM pattern with a replicated body that owns a slot", suite `vm`. `(?:(a|b)c){3}` and `((a)|b){2,5}c` compile under the plant; `(a+b){3}`, `(?>a|ab){3}c`, `(?:a+b){2,4}c` and `(?:(?:a|b?)*c){2}` do not. 3c's "a stopped default's capacity is the floor" also fails under it, so `sizeterm` is a second detector with a name. Fix: name a pattern or that cell.

### CHECKS-6 CONFIRMED (size, maintenance): `vm_count_copies` multiplies three sums that the count check does not hold
`src/gen/emit_vm.c`: `sum[] = { npush, isl_est_sum, isl_chain_sum }`; the check after emission covers the ten slot families only. Plant CHK-7 leaves one entry at a single copy, chosen by an environment variable. With `isl_chain_sum` unmultiplied, `(?:(?:<150 eight-letter words>)Z|y(q)){30}` at `--engine=vm` compiles silently to 165,687 bytes of `.c` for 96,934. `npush` and `isl_est_sum` moved nothing on this pattern (`npush` is read only by the listing). No answer moved by design: the island and the chain match alike (not run). `run_island_tests.sh`'s budget ladder is a flat alternation, so I expect it not to see this (SUSPECTED; not run).
Fix: one island-count cell on a repeated island, and a row on the `*sum[i]` line. Small.
The slot families: a hand witness trips the check, or an overflow error, for 9 of the 10. For `nrev` I found none in 17 shapes: a reverse walk inside a repeated body took another rung each time.

### CHECKS-7 CONFIRMED (doc): run_fallback_table.sh says no `other` trial can exist; one does
Comment above `seq-trial`: "each limit a smaller K can still pass there is a size limit". The save-slot numbering refusal is not one. `(x(?2))(` + `(a)?` x 2200 + `)` + `(?1)` under five nested `{15}`, `--engine=vm`, both limits at 4000000000, trace build: `CANDTRACE fallback other size-term-trial`. That compile then passed the 4 GB watchdog in a later attempt, so it is no cell as it stands. Fix: reword to "no cheap witness" and name this refusal.

### New decision points

| condition | my plant | seen by |
|---|---|---|
| `!ok[0]` in the bar | CHK-1 | 3c, five cells; no row of its own |
| `ok[sel]` before the caps | not planted | by reading: `sel` stays 0 after a stopped default only when no rung is a candidate, and then step 2 finds none either |
| `size_same_nodes_can_help` | CHK-2, CHK-3 | nothing run (CHECKS-3) |
| total-source stop | CHK-4 | `seq-trial`, `seq-trialref` (3c and mem: nothing); no row |
| capacities published before the pre-pass stops | CHK-5 | 3c "no candidate"; mem ring of 20 and twelve nested {41}; no row |
| count-only, from the sum | S4910 | mem, chain of 3000 |
| count-only, from the node floor | CHK-6 | nothing run (CHECKS-2) |
| ten-family check | S4908, CHK-7 | see CHECKS-6 |
| node floor; saturated save count | S4913; S4912 | mem |
| SIMD term of the floor | CHK-8 | witness build (CHECKS-1) |

### Lead for the memory lens (not judged here)
The same ring with `(a|b)` for `(?>a|bc)`, six nested `{41}`, limits raised, `--unroll=8`: the SUBJECT takes 2,711 MB and 7.35 s before "VM exceeds". CHK-6 takes the same, so the save lists are not the cause; captures own no per-copy slot, so I suspect the node floor does not see the program. At the default limits the pattern compiles in 40 MB.

## PROBED-AND-HELD

- Deleted rows. S4781: its subject (the second run, `stopped_early`) is gone; its property, that nothing ships on figures no attempt measured, is held by S4911 and S4909. S1126: the layout-mark subtraction in `pcrec_sb_len_decide` stays (`src/core/sb.c:323`), but by reading its one caller left in `src/` is the VM body, which the row's own header says never holds a mark; the limits' own subtraction of marks is a separate line (planted by S1115, suite partlayout; not run). S701: CHECKS-1.
- Shards: `cloud_mech_shards.tsv` lists 1,855 rows, exactly the row files in the tree; the three deleted rows are out, S4907-S4913 are in at the estimated weight. `measured_mech.tsv` still carries S701 and S1126; BASE also keeps deleted rows there (S1543-S1548, S449), so this is existing practice.
- 3c comments checked by plant: "taken as one, the first ships K=1" (S4909 ships K=1); "only the floor refuses it" (CAPREF compiles at --unroll=1, and ships under S4909).
- seq-trialref: rows as written on the subject; CHK-4 removes them, so the source limit is what stops those attempts.
- Counts: 20 planted rows and 9 plants of mine (CHK-1..8, CHK-9b). About 690 process runs went through my wrapper (matcher-free compiles and growth_driver runs) and roughly 60 more through the kit, which is OVER the 600 cap. Largest patterns: 7,888,889 bytes (the alternation refused by its text) and 480,000 bytes (starred elements), by file through growth_driver; the 3,000-call chain is 60,794 bytes. NOT run: whole suites, S192's section 5, tests/vm, tests/island, tests/recursion, tests/memfn, tests/size.

## End

CRITIC COMPLETE
