# bool7a: unit U7a of the exact-span row (`A & B`), the answer-identical refactors

Lane bool7a (opus), 2026-12-22, branch lane/bool7a, cut from lane/subsetwide at 63f2633c1. Build go D222; design
`docs/design/checkers/span_row.md`, "Answer-identical refactors".

## Summary

The five refactors are built. No artifact byte, exit code or message moved over the corpus in 12 arms, and compile cost is unchanged.
A new check holds the whole refusal text of every row of dfa.c's `decline_kinds[]`; one changed word turns it red.
The queued suites are owed. Nothing of U7b or later is built.

## What was built

| item | change | readers found by grep |
|---|---|---|
| 1 identity | `PcrecChk` holds `owner`, `operand` and `body` in place of `look`. `chk_find`, `chk_slot` and `chk_map_add` (nfa.c) key on (owner, operand). The old `nfa_chk` is now `chk_entry` (the list entry) and `nfa_chk` (the node). A lookaround is operand 0 of its `A_LOOK` | `checker_build`, `look_lb_pass` (dfamemo.c); `reach_agree` (product_check.c); a comment in dfa.c; sabotage edit texts of S3897, S3995, S3996 |
| 2 role | `NState.role`: `CHK_CROSS` (zero), `CHK_START`, `CHK_TEST`. Only `CHK_CROSS` is written; the entry scan in `build_dfa_body` refuses the other two | whole-struct copies carry it (`pcrec_nfa_mark_distances`, the memo's state copy); `nstate_same` skips it for the reason it skips `chk`; the `N_CHK` cases of `clo_walk`, `eps_edge`, `near_table` and kset.c do not need it |
| 3 side by name | `prod_open` sets `upcoming` where the side is `CHK_UPCOMING`; `reach_agree` folds over a list of named sides | `prod_open`, `reach_agree`. The other side tests ask for one side by name already: `prime_walk_body`, `near_table`, the `has_end` test, `checker_build`, `pcrec_nfa_side_reach`; `clo_walk` switches with no default |
| 4 accessors | `pcrec_checker_bearing` (any checker) is new. `pcrec_look_product_bearing` keeps its name and means the budgeted lookaround product; it calls the first | the four readers all ask the budget question, so none changed: `look_cells_charge`, the lower bound in `pcrec_build_min_dfa`, `fit_decline_product_applies`, the trace invariant in compile.c |
| 5 advice | `decline_kinds[]` has a column `advice[route]`, routes VM and ISLAND; `dfa_way_out` is deleted. NULL marks the three rows whose text names its own options (auto budget, NFA states, lookaround cells) | `refuse_list`, `refuse_states`, `refuse_k7`; every `refuse` function takes the advice in place of the `island` bit |

**The new check**, `tests/core/decline_refusal_check.c`, run by `run_core_tests.sh`: 11 whole texts over the 9 rows, one per route where the
text depends on it. The runner compares the case names with the rows in dfa.c, so a row without a case is red. The file ran green, unchanged,
against a build of 63f2633c1, with output equal to this branch's. Limits are raise-only, so the two element-budget rows start the running count at
the limit from a compose hook. No pattern reaches the lookaround-cells refusal (`decline-product` takes the arrival first); its case makes
the arrival from the hook. That row's other wording, without "lower bound", has no witness.

**Sabotage rows.** New: S4924 (one word of the VM advice), S4925 (a lookaround's node given the START role), S4926 (the advice read
without the route). S4927 to S4929 are unused. Re-anchored: S3789, S3861, S3897, S4414; edit text only: S3995, S3996. The rest of the design's list
still resolves where it was. Cloud mech shard table regenerated.

## Checks run

Base side: a build of `git archive 63f2633c1`. Exit code, stdout and stderr compared, from direct runs.

| encoding | engine | patterns | moved, default | moved, `-fno-long-lookaround-dfa` |
|---|---|---:|---:|---:|
| byte | auto, dfa, vm | 6,272 each | 0, 0, 0 | 0, 0, 0 |
| utf8 | auto, dfa, vm | 6,272 each | 0, 0, 0 | 0, 0, 0 |

Between 2,928 and 5,765 of the 6,272 compile, depending on the arm; the rest are refused, with the same text. No timeouts.

Compile cost, `instructions:u`, new over base:

| arm | total | worst pattern | best pattern |
|---|---:|---:|---:|
| default | x1.00000 | x1.012 | x0.989 |
| `--engine=dfa` | x1.00000 | x1.011 | x0.989 |
| `--engine=vm` | x1.00001 | x1.011 | x0.992 |
| `-e utf8` | x1.00000 | x1.012 | x0.989 |

The spread is the same both ways and sits on patterns of about 0.45 M instructions, so I read it as run-to-run noise. One pattern that is not
valid UTF-8 gave no reading; it is in the identity runs. The cost runs did not cover `-fno-long-lookaround-dfa`.

- `run_core_tests.sh`: exit 0; product_check 896 green and 106 notes, collide 872 and 106, all at their pins.
- `make strict`; `start_readers_check.py`; anchor check (1,864 rows resolve); reach-arm lint; field validation of the 9 new or edited rows.
- `summary_lint --drift`: 0 red, 2 summaries drifted, neither from this change.
- These ran under `nice` with 3 processes, outside the box lock.

Plants, by hand in a scratch copy, core suite:

| row | red |
|---|---|
| S4924 | decline_refusal_check alone: the 4 texts on the VM route |
| S4925 | product_check, both passes |
| S4926 | decline_refusal_check alone: the 4 texts on the island route |
| S3897, S3995, S3996 | product_check, both passes |
| S4414 | product_check |
| S3789 | product_check: the index-range invariant fires as the row says, then one case loops until the suite's 900 s bound (the hang noted in `run_core_tests.sh`); I stopped the run there |

S3861 was not planted by hand; its suite is `anchoredmatch`, and it is in the queued mech job.

## STATE AT HANDOFF

Branch lane/bool7a, main not merged. Rulings file: empty at each read.

OWED, three independent queue jobs, each on its own snapshot of 4ade18669 (code and tests as delivered; only docs/dev/lanes/ changed after it):

- `bool7a-b2026122212441656511.suites`: strict, core (with product_check), codegen, registry, cloud population, reject, lookaround.
- `bool7a-b2026122212441656885.mech`: S4924 to S4926, S3789, S3861, S3897, S3995, S3996, S4414, S746, S3790, S3796, S3893, S3896, S4006,
  S4436, S4437, S4480.
- `bool7a-b2026122212441657240.test`: the whole `make test`.

**For U7b, U7c and U7d:**

1. **The design is silent on what a START or TEST node indexes.** It says one node handles its owner's whole filter list, but `NState.chk` names one
   entry. If U7c makes all entries of an owner in one loop they are contiguous, so `chk` can be the first and the count can come from the owner.
2. **Accessors.** The formula I left room for: any checker = DFA chosen and (`product.first` or `Ctx.span`); budgeted = any checker and no
   `Ctx.span`. Today only the second accessor reads the first.
3. **Lookaround-only code that a span entry would meet:** the `pcrec_look_is_product(cx, c->owner)` assertion in `checker_build`, and
   `pcrec_look_reach_chars` in `reach_agree`, both an internal error on another kind of owner.
4. **The role guard** in `build_dfa_body` goes when `clo_walk` reads roles; S4925 goes with it.
5. **U7d's advice column.** A third route gives the span its own cells, chosen in `decline_arrival`. Three things do not fit a constant cell: the states message has different words
   before the advice as well, the attempt machine's advice differs from the table machines', and the NFA cap calls the exit with no machine.

## Review fixes (main, 2026-12-22, r296)

F1 and F5: two island cases added (13 texts), and the offset must be 0. F2: the budgeted accessor states its own condition and "any checker" is built on it. F8, F9: words. The two sorts run under LC_ALL=C (K35). The machine code of `build/pcrec` is identical to bb4b4b479; the check is green on 63f2633c1; both broken island cells turn it red; test-core and `make strict` rc 0.
