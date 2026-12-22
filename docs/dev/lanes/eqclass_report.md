# Lane eqclass: equal classes compare by pointer while alternatives are merged (K203)

STATE: done, runs owed

## Summary

K203 is fixed. The first merge call of its witness (32 branches of 120 `\p{L}` beside a cascade of 3,000) takes 0.06 to 0.08 s where the base takes 12 to 20 s. The emitted C of the corpus is byte for byte the base's in all four modes, and the merge spends exactly the same units of its limit in every call compared, so no pattern is newly given up.

**For main to rule: the memory stop number, read strictly.** The class records live in a scope's arena, whose first block is 64 KB. Counted as peak heap, 7 corpus patterns (9 with utf8 and the VM) go over x1.05, from 120 to 185 KB. All nine are refused by both compilers right after the merge (a lookbehind that is not bounded, a Unicode word boundary under the VM), so their heap is one arena block; no pattern that compiles goes over. The process is about 4 MB and only the touched pages of the block count in it. Peak RSS cannot judge it: two copies of the same base binary differ by up to 4 % there. Total corpus heap is x1.0000 (byte) and x0.9997 (utf8).

## What was built

- `src/opt/altnf.c`: a table of the call's distinct classes (`AnfCls`, `anf_cls_of`). The per-element hash array became an array of record pointers of the same size; equality of two elements is a pointer test in rule M's comparison, in the fold and in rule P. No table in the tree fitted: `IdTab` (src/ir/dfa.c) is static there, holds int tuples and charges the DFA's budget.
- I put a record beside each element, not one node per class: nodes of one set differ in their branch count, which the VM's size estimate reads, so sharing nodes could have moved bytes. It also removes the question whether a later pass writes a node in place. What it relies on is that a published interval list is never written (the rule at `pcrec_cpset_publish`); a grep for writes to a class's list outside cpset.c finds none.
- First version kept the records in the attempt's arena: +4 % peak memory on the witness, because the UTF-8 lowering calls the merge once per class. The scope's arena brought it under the base (806 against 826 MB).

**Bound.** With T the intervals of the list's classes and U those of the unions folds make: 2(T + U) interval reads, plus lookups past more than 8 records, which are charged. T is counted in intervals, not pattern bytes (`\p{L}` is hundreds of intervals in 5 bytes). The confirming comparison steps over at most 2 log2(m) positions per charged read, m the number of branches.

**What else walks intervals uncharged** (grep in K203's entry):

| site | cure |
|---|---|
| `anf_cls_of` | none needed, twice per interval |
| `anf_cls_union` in a fold, and hashing its result | K160 |
| `anf_pd_join`, `anf_pd_same` in a head over an alternation | K160; their operands have no records |

`anf_cls_disjoint` and `anf_node_same` are charged. Rule P still pays the interval count of the classes it compares although that is now a pointer test: lowering that charge would change which lists are finished, so I left it. It is a possible later change, on given-up lists only.

src/core/cpset.c is not touched. lane/cpset2 also edits tests/resource (Section 1f; mine is 1g), the resource CLAUDE.md, the cloud mech table and the corpus pins. I did not try the merge; regenerate the table and the pins after it.

## Checks run

Seconds in the first merge call, base / now, `-e utf8 --engine=vm`, box busy:

| `\p{L}` a branch, cascade | base | now |
|---|---|---|
| 60, 3,000 | 2.5 | 0.04 |
| 120, 3,000 | 11.9 | 0.06 |
| 240, 3,000 | 29.1 | 0.10 |
| 60, 1,500 | 3.4 | 0.02 |
| 120, 3,000 (another run) | 20.5 | 0.08 |
| 240, 6,000 | 82.0 | 0.42 |
| second witness, 300 branches of 750 letters, 1,500 | 5.2 | 1.6 |
| second witness, 300 of 1,500, 3,000 (ends at the limit) | 9.9 | 4.0 |

The whole compile of the first witness is still long (842 against 954 G instructions, then refused by a size limit): the rest is not the merge.

Identity, base 034e2d718 against this source:

| population | modes | patterns | C moved | newly refused | instructions |
|---|---|---|---|---|---|
| corpus | byte, default | 6,269 | 0 | 0 | x1.00001 |
| corpus | byte, VM | 6,269 | 0 | 0 | x1.00005 |
| corpus | utf8, default | 6,269 | 0 | 0 | x1.00015 |
| corpus | utf8, VM | 6,269 | 0 | 0 | x1.00034 |
| generated, byte classes | byte, default and VM | 5,400 | 0 | 0 | x1.0001, x1.0003 |
| generated, large classes | utf8, VM | 300 and 200 | 0 | 0 | x1.0011, x1.0008 |
| generated, large classes | utf8, default | 200 | 0 | 0 | x1.0006 |

The worst single pattern is x1.009, at 1 M instructions. The full 5,400 with large classes are OWED. The comparison's control: with S4936 planted, 152 of 200 patterns move.

- Trees, both sources in one process (r287's driver, extended with large, equal and nearly equal classes): 60,000 patterns, 321,726 calls; 23,040 patterns rich in large classes, 102,314 calls, 28 of which reach the real limit; 4,000 patterns with 55,500 byte-level calls. 0 different trees, 0 inputs written, 0 calls with other units spent. 35.3 million comparisons with libpcre2, 0 wrong. The driver under address and undefined-behaviour sanitizers: silent.
- Section 1g 18 of 18; run_altcls_tests.sh 20 of 20; altnf_rules.rxt green, with two new blocks from libpcre2; `make strict`; limits_check.sh 45 of 45 (one new allowlist name, `ANF_LOOKUP_FREE`); scratch_builder_check, anchors, reach arms, cloud population green.
- run_axes.sh with `--engine=dfa` on altnf_rules.rxt: no undocumented refusal; it exits 1 on the floors, as it does for any subset of files.
- Plants, by hand on the file each names, red: S4934 (16.1 M steps over 43,299 intervals, 2 each without it), S4935 (3 cases), S4936 (3 stamps), S4937 (12 cases), and the re-anchored S1880, S1889, S4813, S4814, S4815, S4849, S4854, S4900, also S4853. S4900's edit is new: leaving the records out would only crash the compiler, so it copies each record instead, which loses the fold as before.
- The count in `cube` is hand-placed: it sees comparisons through `anf_cls_eq` with a call and through the table, not one written another way.

## STATE AT HANDOFF

OWED: eqclass-pins eqclass-suites eqclass-gen-utf8-vm eqclass-gen-utf8-auto0 eqclass-gen-utf8-auto1 eqclass-mech-new eqclass-mech-cost eqclass-mech-price

- `eqclass-pins` runs `scripts/regen_pins.py` in this worktree (two new `.rxt` blocks). It writes the pins and does not commit: read its report and commit its diff. `eqclass-suites` waits for it.
- None of the jobs starts between 18:00 and 01:00.
- No emitted scaffolding moves, so no abi event. Nothing a caller sees changes, so no spec change.
- `summary_lint --drift` names two summaries (checkers_lookaround, search_kit), neither through a file this lane changed.

Rulings file: empty at the last read. Scratch: /var/tmp/pcrec-pcrec/scratch/eqclass/ (`run/cmp.py` the comparison, `id/` the driver, `k203.py` the witnesses, `jobs/` the queue jobs).

## Landing note (main, 2026-12-22)

The cloud test was RED on shard 11: the allocation injector counts W6 at 1139 absorbed of 1226 (was 1136 of 1220). The merge scope adds 6 heap calls, 3 of them inside a part compile, whose failure falls back by design. Re-pinned with the reason; the injector is rc 0. The memory figure (9 patterns both compilers refuse, over x1.05) is ACCEPTED.
