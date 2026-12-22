# attemptledger: K196, memory spent before a size refusal (design, no build)

## Summary

**Both witnesses still hold on today's compiler, and the proposed "count and discard" shape does not fix them.**
With the text and the statement records both discarded past the bound, six nested `{41}` still take 1,387 MB, because walking an over-limit program allocates for every node.
The recommendation is the other answer, **stop always**: one run, in which every VM attempt stops at the existing bound and the ladder reads "at least N" for it.

Stopping alone is not enough either. A 52-byte pattern takes 772 MB, and a 2,740-byte one passes 4 GB, before the program writer starts: the pass that counts slots walks every copy of a repeated body.
So the change has two halves: **stop always**, and **count a repeated body once and multiply**.

With both, in a scratch prototype, the two witnesses drop from 2,975 and 597 MB to 39 and 15 MB, and both COMPILE.
That widening needs a ruling (Open points, `accept-rescued`).

GOALS, in priority order: (1) a caller compiling an unknown pattern: a VM attempt's peak follows the limits, measured under 200 MB wherever the attempt was over a limit; (2) no caller loses a pattern: zero newly refused; (3) maintainers: one run and one bound where there are two of each.
Non-goals: the passes before emission (K197, K198, K165) and the DFA attempt.

## Today, measured

Binary: branch point 8179f33e4, `make`. Command: `pcrec -p rx --features all FLAGS -o o.c --pattern P` under `nice scripts/watchdog -s 120 -m 4g`, with `/usr/bin/time` for whole-process figures.
Per-attempt figures come from the same source plus a trace line that resets the kernel's high-water mark at each attempt.

### (1) Every attempt, and what decides the next (`src/core/compile.c`)

`compile_driver` calls `compile_attempts(early=true)`. If any attempt was stopped early and the compile then succeeded or reached the end, it returns `COMPILE_AGAIN` and everything is repeated with `early=false`.

| attempt | runs when | what decides the next one |
|---|---|---|
| default K (`ST_DEFAULT`) | always | `size_term_applies` (VM, counter loops, no `--unroll`): the ladder; else fits: ship; else `fit_walk` |
| default K, stopped by `pcrec_size_floor` | first run only | ladder with invented sizes (`SIZE_MAX/100`) and capacities (1), or `fit_walk` |
| ladder K = 6, 4, 3, 2, 1 (`ST_LADDER`) | the size term applies | always the next K; a refusal is caught by row `size-term-trial` |
| final K (`ST_FINAL`) | after the ladder, `size_term_choose` | fits: ship (sizes must equal the trial's); else `fit_walk` |
| retry rows of `fit_rungs[]` | labels SIZE or OVERFLOW from `fit_labels` | first row that applies and is not denied: `decline-product`, `sel1-collapse`, `sel1-drop`, `drop-compound`, `drop-end-mark`, `unroll-rescue`, `prefilter-collapse`, `drop-landmark-walk`, `drop-anchored`, `drop-premul`, `decline-dfa-size`, `drop-handoff`, `drop-prefilter`, `drop-islands`; else `refuse` |
| VM node cap (`vm_charge`) | any VM attempt | label OTHER: no size row and no ladder takes it, so the compile ends |
| the complete run (`early=false`) | after `COMPILE_AGAIN` | all of the above again, never floor-stopped |

### (2) Peak memory and CPU

Flags `--engine=vm` unless noted. "Worst attempt" is run/attempt. "Both halves" is the prototype. CPU is the sum over attempts.

| pattern | bytes | today: result, peak MB, CPU s | worst attempt today | stop only, MB | both halves: result, peak MB, CPU s |
|---|---|---|---|---|---|
| W1 `((((((a\|b){41}){41}){41}){41}){41}){41}` | 39 | refused, 2,975, 3.15 | run 2, default | 39 | compiles K=1, 39, 0.12 |
| W2 ring of 20 calls | 242 | refused, 597, 0.72 | run 2, default | 33 | compiles K=1, 15, 0.05 |
| five nested `{41}` | 33 | compiles K=1, 381, 0.67 | run 2, default | 39 | the same artifact, 39, 0.15 |
| ring of 10 calls, 3 levels | 196 | compiles K=1, 1,065, 1.10 (that attempt) | run 2, default | 22 | compiles K=1, 14, 0.04 |
| `EARLY_NO` of `run_size_term.sh` | 66 | refused, 1,032, 0.86 | run 2, default | - | compiles, 18, 0.08 |
| nested class loop (H) | 52 | compiles, 1,605, 6.21 | run 2; run 1 already 821 | 772 | compiles, 127, 0.55 |
| 10 words, 5 levels of `{17}` | 113 | refused, 1,660, 6.62 | **run 1, K=6** | 1,613 | compiles K=1, 64, 0.21 |
| 60 words, 4 levels of `{17}` | 403 | refused, 1,366, 4.46 | run 2, default | 1,173 | compiles K=1, 66, 0.23 |
| `(?:a\|bc)d` x 300, 3 levels of `{17}` | 2,730 | refused, 1,261, 3.27 | run 2, default | 1,206 | refused, 26, 0.33 |
| the same, 4 levels | 2,740 | **killed at 4 GB** | - | killed | compiles K=1, 26, 0.17 |
| twelve nested `{41}` | 75 | **killed at 120 s** | - | - | compiles, 28, 0.05 |
| 6,000 words, default engine | 54,004 | refused, 184, not summed | first DFA attempt | - | refused, 165, 6.32 |

W1 with `--unroll=1` takes 5.3 MB, not the "about 11 MB" K196 says.
Where W1's 2,870 MB of arena goes: statement records about 1,560 (`vm_build`; only the last record's kind is ever read), the kit's `define_sel` array 592, site records 165, statement fragments 213 or more. The program text itself is 128 MB, outside the arena.
Shape H and the word shapes spend theirs in `vm_isl_build` and `vm_isl_words`, called by `vm_count_slots` once per copy.

### (3) What is read from an over-limit attempt

| reader | figure | effect of a stopped attempt |
|---|---|---|
| `size_term_choose` | nodes, code, total, frame capacity, subject ceiling of the default K | sizes become lower bounds; capacities are known before emission (`vm_plan_capacities`), so they are published before the stop instead of invented |
| `ST_FINAL` identity check | sizes of the chosen K | none: a chosen K was complete |
| `refuse_code_size` | code or total | already says "at least N" |
| `VM_PREFILTER_WHY`, `VM_PREFILTER_LANG_WHY` | `size cap retry, hybrid N > CAP` | N becomes a lower bound: **artifact text moves** |
| `fit_handoff_applies`, `fit_islands_applies` | `req_handoff_vm`, `vm_islands` | set before or at the stop; islands keep today's special arm |
| `ENGINE_WHY` on a declined DFA | the DFA's figures | none: DFA attempts are never floor-stopped |

## Design

### (4) The change

1. **One run.** `compile_driver` calls `compile_attempts` once, always with the bound armed.
2. **Capacities before emission.** `vm_plan` publishes `vm_frame_capacity` and `vm_subject_ceiling` right after `vm_plan_capacities`; an attempt with counter loops takes its save-list stop after that point.
3. **The node cap is a size refusal.** `vm_charge` sets the size label, so the ladder and the size rows see it. Without this, raising `--max-emit-code-bytes` could refuse a pattern the default accepts, because the node cap would then answer first. A quote of that cap carries its own unit, nodes.
4. **Count a repeated body once.** The two replicating loops in `vm_count_slots_rep` (`emit_vm.c`) become one walk whose increments to the nine slot counters, `npush` and the two island sums are multiplied by the copy count. The maxima (`maxcopies`, `nrevcaps`) need no multiplying. Counts saturate, and a saturated count must refuse. This is also what removes the time: the walk was exponential in nesting depth.
5. **Count save lists past the bound** instead of building them (`vm_build_region_saves`), and refuse when the slot instances alone pass it.
6. **One ledger call per statement** (`vm_build`) compares the running floor with both caps.
7. **Keep the last statement record**, not all of them.

An arena-byte column is NOT proposed. After 1 to 7 nothing here needs it, and as a limit it would refuse patterns accepted today (`stair300`, K197's shape, compiles at 648 MB).

Deleted: the second run, `COMPILE_AGAIN`, `stopped_early`, the `early` parameter, the invented sizes and capacities, both `|| !st_ok[0]` clauses, `StrBuf.abort_over` with its test in `sb.c` and three arming lines, the statement-record array.

### (5) What can move

Expected from the code: (a) the quoted N in the two WHY stamps, only where an attempt passed three times the cap; (b) patterns the node cap refuses today although a smaller K fits become accepted; (c) refusal wording.

Measured, today against the prototype (box queue job `171-attemptledger-diff2`, 15 of 15 cells, green):

| population | compiles | artifact bytes moved | newly refused | newly accepted | peak MB, today / prototype |
|---|---|---|---|---|---|
| corpus, default flags | 6,264 | 0 | 0 | 0 | 2,142 / 221 |
| corpus, `--engine=vm` | 6,264 | 0 | 0 | 0 | 2,139 / 42 |
| corpus, `-e utf8` | 6,264 | 0 | 0 | 0 | 2,142 / 221 |
| corpus, `--engine=vm`, caps lowered to 30,000 and 60,000 | 6,264 | 0 | 0 | 0 | 2,140 / 26 |
| random, shipped caps, 2 cells | 600 | 0 | 0 | 1 (node cap) | 789 / 165 |
| random, lowered caps, 7 flag sets | 2,300 | 2, the quoted N only | 0 | 1 (see below) | 1,020 / 157 |
| random, node cap lowered to 3,000, 2 cells | 600 | 0 | 0 | 55 (node cap) | 152 / 152 |

- No unroll factor moved in any artifact both compilers produce. Refusal text changed on 18 random patterns, all with lowered caps.
- 2,142 MB is a corpus pattern that compiles today, `(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}`.
- 221 MB is `((a)|ab){4000}c`, the same in both. It is under every limit, and the memory is its DFA pre-scan's.
- The one acceptance not caused by the node cap was `(?:(?:(a|ab)|y){9}){17}(?=z)`. The ladder runs only above `PCREC_SIZE_TERM_THRESHOLD` (120,000 bytes of code), and a stopped attempt skips that test. It cannot happen at shipped caps, which only go up: a stop needs 1.5 MB. The build should still test the floor against the threshold.
- Some of the 55 are word lists that ship without islands or pre-scan, so the size rows after the ladder matter too, not only a smaller K.


A rescued artifact is today's own: for W1, W2, the 60-word shape and the 4-level sequence, the prototype's output equals today's `--unroll=1` output except for `UNROLL_K_WHY` (`size-model` against `option`; `diff`, 4 of 4).

### Standing questions

1. **Regime.** Relevant to memory only: peak RSS and arena bytes on this box, one glibc. No decision reads a time. The bound (three times the cap) is unchanged.
2. **Independent control.** Relevant. The build under `-DPCREC_SIZE_FLOOR_CHECK` completes every attempt; it stays, and must choose the same K and write the same bytes apart from the quoted N. For item 4 the control is emission itself, which assigns every slot one by one: assert each family's emitted count equals the pre-pass total.
3. **Regeneration.** Not relevant: no table or calibration. Item 3's stamp text is a `match_api.md` change; by D207 not an abi event unless a stamp's form changes. `limits.md` §8.1¶5 and §8.4¶4 need a spec hunk in the build.

## Checks and witnesses

### (6) Checks that fail on today's code

Add to the MEMORY arm of `tests/thread/run_compile_stack.sh`, ceiling 200 MB each, all at shipped limits with `--engine=vm`:

| check | today | prototype |
|---|---|---|
| W1 compiles, under the ceiling | refused, 2,975 MB | 39 MB |
| W2 compiles, under the ceiling | refused, 597 MB | 15 MB |
| H, under the ceiling | 1,605 MB | 127 MB |
| 4-level sequence compiles, under the ceiling | over 4 GB | 26 MB |
| twelve nested `{41}` compiles in 10 s | over 120 s | 0.05 s |
| the candidate trace has no `rerun` record on W1 | one | code deleted |
| W1 with `--max-emit-code-bytes=10000000` compiles | refused, 2,975 MB | compiles, K=1, 17 MB |

`EARLY_NO` in `tests/codegen/run_size_term.sh` asserts today's node-cap refusal and must be inverted. S4777, S4786, S701 and S1126 anchor in code this moves: re-anchor S4777 and S4786, retire the parts of S701 and S1126 that test `abort_over`.
New sabotage rows, by description: the node cap loses its size label; a repeated body's counts are not multiplied; the capacities are published after the stop; save lists are built past the bound.

Witness patterns, in full. `N(b,d,k)` wraps `b` d times as `(?:b|0){k}`:

- H: `(?:(?:(?:(?:[^x]y|y){20}|y){1,20}|y){20}){0,9}needle`
- sequence: `N("(?:a|bc)d" * 300, 4, 17)`
- W2: `(?:((?:(?:(?:(?:(?:a(?>b|cb)d|e){1,20}f){1,20}g){1,20}h){1,20}i)(?2)?)(a(?3)?)(a(?4)?)(a(?5)?)(a(?6)?)(a(?7)?)(a(?8)?)(a(?9)?)(a(?10)?)(a(?11)?)(a(?12)?)(a(?13)?)(a(?14)?)(a(?15)?)(a(?16)?)(a(?17)?)(a(?18)?)(a(?19)?)(a(?20)?)(a(?1)?)){0}x(?1)`

### (7) Siblings

14 sites refuse for size: 6 in `src/ir/dfa.c`, 4 in `src/gen/emit_vm.c`, 4 in `src/core/compile.c` (`grep -rnE 'too large|too complex|exceeds'`, then read by hand).

| place that builds before it refuses | count | covered here |
|---|---|---|
| VM emission in the complete run | 1 | yes, 1 |
| replicating count walks in `vm_count_slots_rep` | 2 loops | yes, 4 |
| save lists, `vm_build_region_saves` | 1 | yes, 5 |
| `vm_isl_build`, one trie per call, 3 callers | 3 | bounded by 4; the trie could also live in an arena scope |
| alternation passes: K197, K198 | 2 | no; `stair300` 648 MB and a 395-word shape 529 MB, both ACCEPTED today |
| possessify's call fixpoint, K165 | 1 | no; time only since r274 |
| DFA attempt before a decline | 6 sites | no; 6,000 words: 165 MB and most of 6 s |
| K166, many lookarounds | 1 | figures are stale: 1,000 and 2,000 `(?:ab(?<=ab))` now peak at 63 and 90 MB, not 860 MB and 3.3 GB |

Overlap with other lanes: `k195fix2` also edits `src/gen/emit_vm.c`. `subsetwide` (`dfa.c`) and `altboundfix` (`altnf.c`) do not meet this change.

## Open points

- `accept-rescued` (needs the manager's ruling): patterns refused today by the node cap would compile at a smaller K. Recommended: yes. `--unroll=1` already accepts them, with the same bytes.
- `quoted-bound`: may the two WHY stamps say `at least N`? Recommended: yes, with the spec hunk.
- `k166-close`: re-run K166's own repro and close it if the figures above hold. Not edited here.
- The prototype was not run through any repo suite, and no matcher it produced was executed; the evidence is byte equality with today's artifacts.
- Not proven: that no pattern outside these shapes passes 200 MB in a VM attempt. The passes before emission can (K197).

## STATE AT HANDOFF

- Last ruling applied: none; the rulings file is empty.
- Nothing in `src/`, `cli/` or `lib/` changed. K196 is corrected and stays OPEN for the build lane.
- `make test-doc-lint` and `make test-plan-lint` pass. No other suite was run: this branch changes documents only.
- Prototype and tools, until cleanup: `/var/tmp/pcrec-pcrec/scratch/attemptledger/`; `pr/` is the prototype, `tr/` is today with the trace, `diff.py` is the differential.
- Random generator (`gen` in `diff.py`): nested bounded repeats (counts 2 to 41, depth 2 to 6) over small literal, class, capture and atomic bodies; rings of 2 to 24 calls; lists of 20 to 700 words; and sequences of `(?:a|bc)d`; seeds 101 to 111.
OWED: none
