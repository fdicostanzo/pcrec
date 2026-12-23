# unrollfit: a size refusal is final only when no unroll factor fits (K207), and the cut an exact count forgot (K214)

Lane unrollfit (opus), 2026-12-22, branch lane/unrollfit, cut from lane/ledgerfix e76235b16.

## Summary

- **K214, found here, a wrong answer in shipped code.** `(?>(a|ab){9})c` matched "ab" x 9 + "c"; libpcre2 finds nothing. Fixed first and alone (R-3): d63b70493, which main has cherry-picked.
- **K207.** A pattern refused for its size at the default unroll factor is now tried at the smaller ones. `ab|c` in five nested `{7}`, and in seven, compile at K=1.
- Of 3,000 generated nests, 581 that were refused now compile. No pattern that compiled before moved a byte, there or over the corpus.
- All 761 newly compiled patterns of three generated sets were run against libpcre2: 0 wrong answers.
- A size refusal now names an option only where the compile saw that it helps.

**One question for main (the capacity floor).** Of the same 3,000 nests, 322 are still refused though a smaller factor fits, because the artifact at that factor declares less capacity than the default would (limits.md §8a¶5). They now say `try --unroll=K`. The floor protects a pattern that compiles today from losing capacity; a refused pattern has none to lose. Lifting it for refusals alone would compile them. I kept the rule, since the spec states it for a cap rescue in so many words.

## What was fixed

**The mechanism, as K207 states it, and two gaps it does not.** `size_term_applies` needs a live counter loop at K=8, so counts of 2 to 7 never reached the ladder. The replication-product refusal carried no size label, and was raised before the capacities were published. Also: a default attempt that was COMPLETE and over a limit had no ladder either, and sizes left by a DFA declined for size were read as the VM's.

**The late ladder** (`src/core/compile.c`). Every VM refusal a smaller factor could avoid is recorded in one place (`Ctx.size_ref`, `refuse_size`). The count pass answers whether K=1 would write fewer copies of any repeat (`vm_unroll_would_help`); if none, no factor helps. The first pass over the retry table is what it was. Only when it reaches `refuse` does the driver go back to the first refused VM attempt and run the ladder from there. So a pattern a drop row fits keeps its factor and its bytes.

**The refusal sites.**

| refusal | before | now |
|---|---|---|
| code bytes, stopped or complete | ladder only with a counter loop | ladder |
| source bytes, stopped or complete | same | ladder |
| VM nodes | same | ladder |
| replication product | plain refusal | ladder |
| save slots of inlined calls (raised limits only) | plain refusal | K=1 only: the factors between need over 4 GB to list the slots |
| copies of one repeat (over 64) | plain refusal | text only: reached only at an explicit `--unroll`, which stays the caller's |

**Decisions where the spec was silent** (limits.md §8.1¶5, §8.4¶1c, ¶1d, ¶3, ¶4; tuning.md §2.16¶1; cli.md §1.15¶5).
- `--size-cap=refuse` denies the late ladder. It is the row `unroll-rescue`, which is degrading. A pattern with a counter loop keeps the size term's choice under the switch, as before.
- With `--unroll=N`, `-fno-size-term` or `--size-cap=refuse`, one more attempt at K=1 runs after the refusal, only to learn whether the text may name `--unroll=1`. It never ships.
- A DFA's size refusal no longer says `try --unroll=1`: a DFA has no unroll factor.

**Attempts.** One compile can make at most 79 (`COMPILE_MAX_ATTEMPTS`, held to the table by `fit_tables_selfcheck`; it was 45). The most seen was 39, over 250 generated nests and 36 wide alternations under four option sets.

**K214.** `vm_counter_rep`'s exact-count exit recorded the cut mark and never cut. K29 fixed the same omission for `X{m,}`. Details are in the commit message.

**K207 entry, FIXED text for main** (this branch has no such entry):
> FIXED (lane unrollfit): after every other rung has failed, a VM size refusal that a smaller unroll factor can change is answered by the unroll ladder, whatever the counts; the replication product and the save-slot count are size refusals too. limits.md §8.4¶1d. Cells: `run_size_term.sh` 3d, `tests/size/small_counts.rxt`, `run_compile_stack.sh` (n6). Rows S5013 to S5018. Left: a factor that declares less capacity than the default is still not chosen (§8a¶5), and the refusal names it.

**Growth edges (R-2).** I expect none to move. `+` and `{0,1}` have as many copies at K=1 as at K=8, so every row of `plus_edges.tsv` stays. `cnt_nest` ({2,3} nests) at 10, 11 and 60 levels answers the same before and after. Note that 11 levels COMPILES on the base too, where `cnt_nest_past` expects `NFA exceeds`; that is not from this lane.

## Checks run

**Identity**, against e76235b16 plus the K214 fix, so that only K207's changes count. K214's own movers were measured apart: 0 over the byte corpus, and in utf8 1 (auto) and 5 (VM), all exact counts that possessify proves possessive.

| set | compared | same | now compile | text changed | bytes moved | newly refused |
|---|---|---|---|---|---|---|
| corpus, byte: auto / vm / dfa | 6,269 each | 6,259 / 6,259 / 6,267 | 5 / 5 / 0 | 5 / 5 / 2 | 0 | 0 |
| corpus, utf8: auto / vm / dfa | 6,269 each | 6,259 / 6,259 / 6,267 | 5 / 5 / 0 | 5 / 5 / 2 | 0 | 0 |
| 3,000 nests, default | 3,000 | 2,097 | 581 | 322 | 0 | 0 |
| 600 nests, `--engine=vm` | 600 | 419 | 106 | 75 | 0 | 0 |
| 400 nests, `-e utf8` | 400 | 283 | 74 | 43 | 0 | 0 |
| 400 nests each: `--size-cap=refuse` / `--unroll=4` / `-fno-size-term` | 400 each | 163 / 113 / 121 | 0 | 237 / 287 / 279 | 0 | 0 |

The 5 corpus patterns that now compile are this lane's own new blocks; no older corpus pattern was waiting for K207. The 5 with new text are backreference chains, which no longer say `try --unroll=1`: it does not help them. The 2 under `--engine=dfa` drop the same words.

**Advice, by running it.** Every factor (1,239) and every raised limit (725) named by a changed text of the nests was tried, and the 24 of the corpus cells: all compile. In 2 cases `--unroll=1` helps and is not named: the probe is one attempt at K=1, and there K=1 fits only once the row `prefilter-collapse` has fired as well.

**Answers against libpcre2**, spans and captures, 761 patterns: 5,197 equal matches, 8,031 equal no-matches, 0 wrong. 1,518 give-ups; libpcre2 reached its own limit on 482. libpcre2 refuses to compile most of these nests (its size limit), so for 606 of them it was asked the same nest written as calls, spans only; 2 had no reference at all. 44 patterns reached the 60 s run limit and were compared up to there.

The artifact is byte for byte the one an explicit `--unroll=K` builds, but for the stamp's reason, in 758 of the 761. The other 3 differ also in the figure `VM_PREFILTER_LANG_WHY` quotes.

**Cost.** 18 everyday patterns, instructions of a compile: mean x1.0001, worst x1.0004. Peak memory over the 3,000 nests 170 MB, unchanged; CPU over them 650 s before and 756 after. A pattern that compiled before takes the path it took.

**Suites**, exit codes from direct runs, all 0: test-core, tests/resource, run_size_term.sh, run_registry_tests.sh (limits_check), run_compile_stack.sh, run_fallback_table.sh, run_vm_tests.sh, run_counterk_tests.sh, growth gate_check.sh, `make strict`. Ledger checks clean: anchors, AFTER-text, cloud population. Pins: `regen_pins.py`, lost=0.

**Tests whose expectation changed.** `run_vm_tests.sh` K22: the depth-30 and depth-40 towers of `{0,2}` now ship at K=1, so the guard is asked at `--unroll=8`, and a new cell holds the shipping. `run_compile_stack.sh` n6: the same, for the save-slot count.

**Rows.** S5013 to S5018 and S5041 planted by hand, each red in the cells its header names. S4964 re-anchored. Through `run_sabotage_matrix.sh`, one at a time (R-5): all eight DETECTED. S5041 11 checks red of 44, S5013 13, S5014 3, S5015 2, S5016, S5017 and S5018 1 each, S4964 1.

## STATE AT HANDOFF

The code, the cells, the rows, the specs and the pins are committed; nothing of this lane runs or waits on the box. The cloud runs named `unrollfit` (test, recidentity, and the eight rows) are dispatched on the commit that holds this report; their verdicts are main's to read.

For the landing:
- d63b70493 (K214) is already on lane/landstack2 as fce179d2e, and the `counterk` matrix arm here is e11dddb2d's, word for word.
- `tests/ci/cloud_mech_shards.tsv` is generated: on a conflict, run `cloud_units_plan.py mech` again with the arguments of its row in `cloud_kinds.tsv`.
- The population pins were taken on this branch's base, so they need a new run after the merge.
- The K207 entry's FIXED text is above. K214's entry is main's.
- Open, for main or the owner: the capacity-floor question in the Summary.
