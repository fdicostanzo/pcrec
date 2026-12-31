# Verification (the coordinator, inline)
| finding | verdict | what was run |
|---|---|---|
| K177, K179, K207 at `refuse` on the day before | HOLDS | kit `rows pre_k177 / pre_k179 / pre_k207`: labels size, other, size (five deep), other (seven deep) |
| ways.py cannot see K179 and the cause of K207 | HOLDS | `grep UNR ways.py`: one hit; `one()` on pre_k179_L0 gives NODEFAULT |
| a comparison without a table sees all of them | HOLDS, on witnesses given by hand | `verify/mended.py` (three other forms; a refused default is asked too): flags K177, K179, both halves of K207 on their pre_* compilers and K278 on L0; with trial.diff it flags none of them |
| the small sweep finds K278 | HOLDS | `worth/small.py ask_L1 130 1`: 641 compiles, 11 cells; `both_L1`: 0, and 4 cells of `--unroll=1`. `mended.py L1 -s 130 1`: the same cells, 8.6 s |
| check 2 is loud under form (b) | HOLDS | `simulate/w b_now` on `\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}`: LEFT PREFILTER three times, rc 0; `a_now`: silent |
| the final `refuse` is missed by the K = 1 probe | HOLDS | SIM-2's command on w_L1 (rc 1, only `before-late`) and a_L1 (rc 0) |
| false alarm, tables alone over the limit | HOLDS | SIM-4's command: LEFT UNROLL; `--unroll=1` still 841,056 bytes |
| healthy refusals show almost no part | HOLDS for the sample | `simulate/sum.py` on s_L0.txt, s_L1.txt; patch adds 222 lines, the converse and the prints included |
| D234 addendum 3, state_code_arch.md, pfdrop_report.md | HOLDS | quotes read in the files; `!dfa_disabled` is in 24fad37d2:compile.c:705 |
| end mark, states | HOLDS by reading | compile.c, `revend_build_one` |
PREM and WORTH disagreed on five-deep K207 (visible, or hidden by the `--unroll=1` excuse). It depends on the excuse. "The refusal names the option" hides it. "The run took `unroll-rescue`" does not: the old run's rows have none, and the 4 accepted cells of today all have it.
The sweep at lowered byte limits, re-run whole: 1,299 cells in the design's five groups, 29.6 minutes at one process.
Not verified: the figures with the small DFA budget (472, 338) are the design's own.
VERIFY COMPLETE
