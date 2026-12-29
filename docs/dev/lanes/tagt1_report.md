# tagt1: moving groups on the DFA, step T1 (dark): all seven numbered steps are done

On request (`pcrec-harness --harness=finish-listing`) the compiler builds the finish of a pattern's moving groups and writes
it as text. No artifact holds one; no emitted byte moved. The text was walked against libpcre2 10.46: 216,437,382 matches and
31,526,840 retries after an empty match over 36,009 patterns, 0 wrong groups, 0 walks that miss E.

## What was built, by the brief's numbers
| step | commit | what |
|---|---|---|
| 1 | f41877037 | one accessor for a step's operations, `pcrec_dfa_step_op` (RF-4) |
| 2 | d0f8355fd | `N_MARK`, the finish's NFA, two build-site rows, no shared prefix across a marked branch, a called copy has no marks; `src/opt/mark_finish.c` |
| 3 | c5528723b | origins beside each step (`PcrecOrigins`), the step memo keeps them, the retry's starts, slots by view |
| 4 | 42dff5a90 | the listing with origins, the replay; the checkpoint (below) |
| 5, 6 | 09489307c | `src/opt/mark_regs.c`: slot analysis, registers, ordered copies; the list in the minimizer's label, the readings in its first partition; loops; the early end in D247's wider form. ONE commit: a listing with registers needs both |
| 7 | ea3f90a06, 29d084f57, da05ea5a3, d7c6b497e, be503597a, 5dacd21d1 | `tests/captures/run_finish.sh` in `make test` (6 s at 8 jobs), mech arm `finish`, S5850 to S5872, san manifest, cloud tables, the design's [T1] notes |

## Byte identity
`tests/codegen/emit_sweep.py` against the da08f85ef binary after steps 1, 2, 3, 4, 5 with 6, and at the last src commit: 9,528 command-line patterns, 531
composition files, 7 dumps, 11 streams, 0 movers, 0 on one side only, every time.

## The checkpoint, and ruling R-1
First replay: the named patterns, the 28, the 70 and the 693 were right; 8 of the 375 were wrong, all of
`captures/empty_iteration.rxt`. `(?:()|a)+?b` on `ab` gave group 1 = 0..0, libpcre2 leaves it unset. Cause: pcrec's lowering
writes `X{n,}` as n copies of X and then `X*`, so an empty last required pass did not end the loop. The design's model has one body
there. Mended in the finish's NFA alone (`frag_star`'s `once`); the rule is now in section 1 of the design.
Every place the lowering copies a body, groups against libpcre2 after the mend:

| copy | agrees |
|---|---|
| `X{n,}`, the last required pass | only as the loop's first pass (mended) |
| `X{n,}`, the first n - 1 passes; `X{n}` | yes, as copies |
| `X{n,m}`, the optional passes | yes, as nested copies |
| `X++`, `X{n,m}+` | those a rewrite frees of their atomic group take the arms above; the rest are declined (2,016 of the family) |
| a called group's copy | yes, without marks |

Family `empties`: 16 bodies that can match empty x 18 quantifiers x 27 surroundings, nested one deep among them: 7,776 patterns, 36.8 M matches, 7.8 M
retries, 0 wrong. The old form is S5867, caught by `(?:()|a)+?b` and three more names.

## Answers (`tagt1_evidence/populations.txt`; every group, three walks: origins, registers, registers with loops and the early end)
| population | patterns, without a finish | matches, retries | wrong |
|---|---|---|---|
| named; declined | 39, 0; 22, 22 | 539,028, 75,594 | 0 |
| the 28; pieces; comma fields | 28, 0; 2, 0; 4, 0 | 282,206; 11,347; 6 | 0 |
| the 70; the 375 | 70, 17; 375, 10 | 7,643,041, 464,616 | 0 |
| the 693; empties | 693, 0; 7,776, 2,016 | 42,326,281, 7,806,786 | 0 |
| random: small grammar; assertions; UTF-8 | 15,000, 4,557; 10,000, 2,192; 2,000, 290 | 165,635,473, 23,179,844 | 0 |

Without a finish: nearly all have no moving group. Of the 375: `\G` 5, a state limit 3, a lookaround of more than one character 2. libpcre2
gave up on about 19,000 matches (limit 300,000); nothing was compared there.

## Counts of the 28 (`tagt1_evidence/counts28.txt`)
States a walk enters, merged states and registers equal the model's on 27. nested-ab, kv-loop and loops-3 differed by the copies of `X+` above.
The ISO date enters 39 states, the model 40 (38 merged in both): the trie shares a prefix of `\d\d-\d\d`, `\d\d\d`, `\d\d`, which hold no group.
64 comma fields: 742,681 slots looked at, 2.0 a slot, all charged; 64 states, 63 registers.

## What of the design did not hold as written (noted there as [T1])
- The empty-pass rule needed the change above.
- `(|a)` has no moving group, so it cannot catch `retry`; `(a)??` and four more do. `(.)?.*` cannot catch `origin` (pcrec cuts a list at its accept); `(a)?(.)*.` does.
- Last in, first out costs 3 looks a slot in pcrec's edge order, not the square. S5868 is caught by a bound of 2.5.
- `before` and `loopend` are mistakes of the walk; T1's walk is the test's own, so they are owed by T2, in the emitted code.

## Tests and plants
All 23 rows were caught by the named, declined and comma patterns alone, in a loop of mine over their plants (`tagt1_evidence/plants.txt`); the matrix itself runs them in the cloud. The
early end has two: S5865 (a write still possible; `(a)??`) and S5866 (two ends that read differently; `(?:abc|(a))`). Reach counters are red at zero, a cycle of copies among them.
A walk that crashes is red at once; before 29d084f57 it hung the check until its time limit.

## For the reviewer
- Compile cost of every ordinary pattern: 0.01 to 1.4 % more instructions (`(?:\p{L}?)+` in UTF-8, 602.9 M to 611.3 M), from the closure's new tests for marks.
- `src/opt/mark_regs.c` is new and 800 lines; `tests/captures/finish_replay.c` reads only the listing, so the judge shares no code with it.
- No pcrec bug was found.

## Checks run here
Green at 5dacd21d1: `make strict`, test-core, test-registry, test-codegen (23 of 23 scripts). test-anchored-match (8 of 8 scripts, `run_finish.sh` among them) at be503597a and
test-rxtsource before it; 5dacd21d1 after them changes only how a scope is handed down. All populations of the table ran
at 5dacd21d1 (and at 29d084f57, the same numbers). On the way the suites caught: four population pins, the start readers' census, the raw-record list, rule L4 on scopes, three numbered enumerators.

## Cloud runs
All at ea194ac93, the last commit but this line's own; no verdict was waited for. `git ls-remote origin 'refs/heads/cloud/main/*/tagt1*'`:
```
ea194ac936f0488af2d452f04496cd1747d9270c refs/heads/cloud/main/test/tagt1
ea194ac936f0488af2d452f04496cd1747d9270c refs/heads/cloud/main/recidentity/tagt1
ea194ac936f0488af2d452f04496cd1747d9270c refs/heads/cloud/main/asan/tagt1
ea194ac936f0488af2d452f04496cd1747d9270c refs/heads/cloud/main/ubsan/tagt1
ea194ac936f0488af2d452f04496cd1747d9270c refs/heads/cloud/main/mechrows/tagt1.rows.S5850_S5851_ .. _S5872   (all 23 ids in the name)
```

## STATE AT HANDOFF
STATE: done, all seven steps. Branch lane/tagt1. Last ruling applied: R-1 (all five conditions). OWED: none.
Next: T2 (the finish as code under `--engine=dfa`); it reads `PcrecMarkRegs` and the merged machine, and owes the plants `before` and `loopend`.
