# CRITIC r305: bool7cfix (code)

## Subject

branch lane/bool7cfix, tip 5dccc6c193081d7098c9b3848116232aa64954e9, BASE 802655ec4

## Findings

### B7F-1 CONFIRMED | speed | effort small (one constant, a pin) | src/ir/dfa.c PAY_EDITS_MAX and its comment
The memo's cap brings the cliff back for a pattern of 1.1 KB, so the constant's stated reason does not hold beyond the one size measured.
Family `(?:` + K different `(?!xyz)` + `[a-z]?){40}`, `--features all --engine=dfa`, `perf stat -e instructions:u` (G):

| K | bytes | BASE | SUBJECT | SUBJECT with the cap at 1,048,576 | peak MB BASE / SUBJECT / uncapped |
|---|---|---|---|---|---|
| 80 | 574 | 20.5 | 1.26 | 1.26 | 14 / 16 / 16 |
| 160 | 1,134 | 97.7 | 13.6 | 3.47 | 73 / 75 / 79 |
| 320 | 2,254 | 328 | 59.4 | 6.83 | 528 / 530 / 540 |
| 640 | 4,494 | 366 | 62.8 | 5.14 | 536 / 539 / 549 |

Expected (comment above PAY_EDITS_MAX): the largest program whose edits repeat needs 33,521, so 32,768 is enough. Observed: K 160 to 320 makes 2.3 M to 7.1 M
edits after the memo is full. The memory the cap saves here is 4 to 10 MB of 75 to 540. The step memo beside it already has the better rule (`step_memo_room`: a share of
what the machine stores, with a free floor); the edit memo should use the same rule instead of a second kind of cap.
The default route pays it too: K = 160 under `--engine=auto` is 99.3 / 15.2 / 5.04 G. Under `--engine=dfa` these K end in the same refusal in all three builds.
span_row.md "Cost of the payload edits" says a program with more useful edits "pays the walk for the rest"; it does not say that such a program is 1.1 KB long.
PROPOSED: FIX-NOW (bound it by a share of `d->stored` with the free floor, untested here, or say why not; add K 160 as an `edits` pin).

### B7F-2 CONFIRMED | maintenance (a check gap whose miss is answer-level) | effort small | tests/bool_ops/span_check.c `edits`, `named`; src/ir/dfa.c pay_edit
No check of the lane, and no .rxt pattern, compares an ANSWER of a remembered STEP, AGE or END. These are remembered only from 8 pending members (PAY_EDIT_MIN); over all
.rxt patterns (25,096 compiles) the widest payload has 3, so the corpus has 0 hits of those kinds. Only the `edits` pins reach them, and they compare two counts.
Plants in scratch copies, one line each (the key of `pay_edit`):
- the byte loses its low bit (`op <= PE_AGE ? arg & ~1 : arg`): `pins` 12, `named` 19, the slice's 14 PASS lines and product_check's 896 all green. Yet
  `(?:(?!aab)(?!aac)(?!abb)(?!abc)(?!bbb)(?!bcc)(?!cab)(?!cbb)(?!ccc)(?!acb)[abc])+` on `acc` answers (0,1), expected (0,3) (BASE and Python `re`); 129 of 363 subjects up to 5 long are wrong.
- the byte loses its high bit (`arg & 0x7f`): the same checks all green; the same pattern with `c` written `\xE1` emits a different program from BASE.
- AGE takes STEP's key: seen, by the count pins only.
S5049 drops the KIND from the key; no row drops the ARGUMENT of a step.
PROPOSED: FIX-NOW (corpus cells: the pattern above on `acc`, its `\xE1` twin and an ageing one, `(?:[ab](?!aab)(?!abab)(?!bbab)(?!babb)(?!bbbb)(?!aaaa)(?!baab)(?!bba)(?!abba)(?!aabb))+`,
answers from libpcre2; one sabotage row that drops the byte).

### B7F-3 CONFIRMED | doc | effort small | docs/design/checkers/span_row.md "Cost of the payload edits"; src/ir/dfa.c, the comment above PAY_EDIT_MIN
"What is left is the r^2 of the plain closure" holds for ONE node with many filters. With K nodes the lookups are K * r^2:
`(?:` + `(?!aab)` 40 times + `a?){r}` costs SUBJECT 1.34 / 5.99 / 25.3 G at r = 100 / 200 / 400 (BASE 26.0 / 126 / 551); at r = 400 the three machines make 141 M lookups.
The `edits` pins count members walked by edits MADE, so they cannot see this. known_issues.md's K193 entry states it correctly for lookarounds (its 42.3 G figure reproduces: 42.30).
PROPOSED: DOC (say K * r^2 and point at K193). The cost itself is K193's, not this lane's.

### B7F-4 CONFIRMED | speed | effort none proposed | src/ir/dfa.c pay_edit
Where no edit repeats, the memo is a small loss: `(?:a(?=a{1,N}b))*` at N = 20 / 40 / 80 / 160 / 320 is x1.03 / x1.09 / x1.10 / x1.04 / x0.99 of BASE in instructions;
peak memory at 80 is 11 -> 13 MB, at 160 56 -> 63 MB. The comment's own no-repeat witness shows x1.02 at the chosen setting. The absolute cost is 0.01 to 0.02 G.
PROPOSED: REJECTED (accept), unless B7F-1's fix changes the bound: then re-measure this family with it.

## PROBED-AND-HELD

- **Identity.** BASE and SUBJECT, stdout, stderr and exit code compared whole, `--features all`, engines auto and dfa. No difference in 37,206 compiles:
  .rxt patterns in byte and utf8 25,096 (2,318 reach `pay_edit`, 928 have a hit); generated lookaround mixes 8,298 from 2,600 patterns (3,464 reach, 3,308 hit, up to 8 pending members);
  generated wide ones, 8 to 26 lookarounds in a repeat, 3,812 from 1,200 patterns (550 reach, 316 with a STEP, AGE or END hit, up to 51 pending). Shortest generated patterns are one lookaround and one letter.
  .rxt `-i` and other per-block options were not applied, and tests whose patterns a script generates were not run.
- **Every hit is right.** A third build made each edit again on every hit, compared the result and checked that no new payload was interned: 0 mismatches over the runs above
  (about 6.4 M hits) and over span_check `named` and `pins` (664,000 hits, TEST edits included, which no CLI pattern reaches).
- **`&` operands** cannot be compared as emitted C: every such program is still refused. Search builds of 16 span programs: 11 give the same states and the same budget charge in BASE and SUBJECT
  and 5 the same refusal (3 by the state limit, 2 by the work budget). The lane's slice passes, 14 lines, 0 wrong.
- **The key** (by reading): payload, kind and argument determine the result. The checker machines are fixed during a build, a node's first checker fixes its filter count, and the distance is in the payload.
  The table is opened per machine in `prod_open`; a retry, a declined build and a second machine open a new one. A plant that shares it between machines of one NFA is noticed (`named` or `pins` runs past 60 s).
- **Budgets.** The edit memo is uncharged. A hit skips only interning that already happened, so `subset_elems` is unchanged (equal in every span program read).
- **The step memo's move to `IdMap`** keeps the same lookup, size rule and insertion order.
- **pay_add** gives the same payload as BASE: the head now also takes the node's own pending members; the set, its order and the intermediate payload interned at the END view are the same.
- **Cost, other families.** K equal lookaheads at r = 50: linear in K (0.36 / 0.68 / 1.36 / 2.81 G at 40 / 80 / 160 / 320; BASE 6.3 / 22.8 / 86.6 / 337). 200 filters on one node: 0.016 / 0.033 / 0.093 G at r = 100 / 200 / 400.
  Loops nested 20 to 120 deep with an `&` each: 0.002 to 0.019 G. Filling the memo first with 160 states of a non-repeating lookahead does not evict the repeating part (x1.03).
- **Sabotage rows.** All 17 changed or new rows find their anchor the stated number of times. S5043 to S5050 planted by hand: each turns `named` or `pins` red. S5051 and the matrix runner's new no-oracle skip were read, not run.
- **limits_check** lists both constants as non-limits: true, no outcome reads them. No docs/spec text changed and none is needed; the brief names nfa.c, but only dfa.c, dfamemo.c, frame.c and internal.h changed under src/.
- **General form.** `IdMap` over the existing `IdTab` is the right shared form; its two users are all the memos of tuples in dfa.c (`Memo`, the closure's (state, context) table, keeps its own packed key). The one thing not shared is the size rule: B7F-1.


## Rulings (main, 2026-12-23)

One opus critic, no verifier: every finding is a measurement or a plant with its command. The tip reviewed is the one that lands, plus the fixes below.

| id | ruling | what is ordered |
|---|---|---|
| B7F-1 | FIX-NOW | the edit memo takes the step memo's rule (`step_memo_room`: a share of what the machine stores, with a free floor); one size rule for both, the constant goes. A pin at K 160. If the share is measured worse on the lane's own families, the lane stops and says so |
| B7F-2 | FIX-NOW | corpus cells for the pattern, its `\xE1` twin and the ageing one, answers from libpcre2; one row that drops a step's byte. The answer-level gap is the reason: the count pins cannot see a wrong value |
| B7F-3 | DOC | say K * r^2 and point at K193 |
| B7F-4 | REJECTED | accepted at x1.10 of 0.02 G; measured again after B7F-1 |

The gap named at delivery (no check sees `pay_add` going back to one insertion per member) goes to the same lane.

