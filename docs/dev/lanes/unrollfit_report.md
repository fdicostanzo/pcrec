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
