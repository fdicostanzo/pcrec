# Lane subsetwide: the compile cost of DFA subset construction (K193, [SUBSET-WIDE], K200)

STATE: superseded by subsetwide2_report.md (review r289). The work charge described here (its K200 section, the weight 32,
`fan` in the table, S4829) was removed, and the four jobs owed below were cancelled or re-queued there.

## Summary

- The time was repeated work, not the size of the answer: at 4,000 alternatives the closures walked about 85 NFA states
  for each element stored. Each distinct pre-set is now closed once per build, and the `$` view only where the machine
  has a `$`. 0 moved artifacts so far; one sweep is still queued.
- The element budgets now bound the work: a machine is charged at least one element per 32 units of work. The two limits
  keep their values (48 M, 30 M). The worst shape found ran 77 s inside the limit and is refused after 1.1 s.
- The first version had a real miscompile (Movers). It is fixed and has its own corpus rows and sabotage.

`instructions:u` and CPU of one compile, dev box, base 3a55181cf; default engine unless said:

| witness | before | after |
|---|---:|---:|
| K193, n = 1,000 | 12.8 G, 0.69 s | 2.4 G, 0.14 s |
| K193, n = 2,000 | 50.6 G, 3.0 s | 7.2 G, 0.46 s |
| K193, n = 4,000 (refused by size, as before) | 223 G, 13 to 18 s | 35.9 G, 2.2 s |
| K200, n = 4,000, `--engine=dfa` | 178 G, 11 s | 21.7 G, 1.3 s |
| 512 random words | 10.8 G, 0.74 s | 5.3 G, 0.25 s |
| 1,024 random words | 30.1 G, 2.0 s | 11.0 G, 0.54 s |
| `a{1,2}` x 4,000 | 18.7 G, 1.1 s | 13.7 G, 0.85 s |
| `fan` 4,000, `--engine=dfa` (refused; the reason changes) | 987 G, 77 s | 16.4 G, 1.1 s |

## Where the time goes

Counted before any change, with counters in a scratch build (all machines of the compile; M = million). Line numbers are
the base's src/ir/dfa.c.

| witness | n | stored | closure steps | stepped threads | states |
|---|---:|---:|---:|---:|---:|
| K193 | 1,000 / 2,000 / 4,000 | 2.5 / 10.1 / 60.0 | 214 / 895 / 3,903 | 58 / 242 / 1,011 | 4,912 / 10,032 / 10,116 |
| K200 (dfa) | 1,000 / 2,000 / 4,000 | 2.5 / 9.9 / 39.2 | 207 / 810 / 3,226 | 56 / 217 / 862 | 4,912 / 9,864 / 17,922 |
| words | 256 / 512 / 1,024 | 0.28 / 1.05 / 3.64 | 29 / 109 / 380 | 8 / 28 / 98 | 3,805 / 7,323 / 17,629 |
| `a{1,2}` | 1,000 / 2,000 / 4,000 | 3.5 / 14.0 / 60.0 | 17.5 / 70 / 270 | 7 / 28 / 120 | 6,003 / 12,003 / 19,203 |

- The loop is `clo_walk` (2497), called from `make_state_t` (3141) once per state, per byte class, per position view, from
  the build loop (`for (int c = 0; c < d->ncls; c++)` in `build_dfa_body`, 3690). Its bound is states x classes x views x
  pattern width. On K200 at 4,000: 370,000 transitions, two closures each, about 4,400 steps per closure.
- Those 370,000 transitions carry 19,924 distinct pre-sets, about one per state. The other 95% were closed again.
- Second is `step_plain` (3388), states x classes x threads: 42% of what is left on K200. Not changed.
- `a{1,2}` repeated is the size of the answer: 2.5 closure steps per stored element after the fix, 5 before, and no
  pre-set recurs. Only the budget bounds it.
- `a?+` repeated alone builds no DFA: it is refused by size, in linear time (0.17 s at 4,000). Inside groups the time was
  the hybrid's prefilter machine, the same closures: `(?:..){2}z` at 2,000 went from 37.1 G (counting build) to 17.2 G.
- What is left is still quadratic, because the stored answer is (n states of up to n positions).

Not mine, one line each:
- [REFUSE-EARLY]: K193 at 4,000 spends its 2.2 s and is then refused by emitted size; the work is smaller, the order the same.
- [DFA-ATTEMPT-PLATEAU]: `a{0,8000}b` before the VM takes over: 8.9 G to 5.4 G; what is left is stored lists.
- K166: not touched; the work charge counts steps, not the bytes of a per-state store.
- src/opt/altnf.c: not in any of these profiles.
- [FACTS-POSMASS]: `pcrec_req_cube`, `pcrec_find_pos_mass` and `__popcountdi2` are now 63% of the 1,024-word compile.

## K193

`step_target` (src/ir/dfa.c) asks a memo for the pre-set before closing it. It uses the file's one interned-tuple table
(`IdTab`). The key is every input of `make_state` that differs between transitions: phase, consumed atom, checker tuple,
threads, payloads. State numbers do not move: a repeated call would have interned nothing. The memo holds at most a
sixteenth of the charged elements, so a counted repeat, whose pre-sets are as long as its states, costs up to 16% more
memory (`a{0,9700}`: 218 to 252 MB). The `$` view is copied from the interior view on a machine with no `N_EOL`, the guard
`has_end` already had.

Class (D203): the same closure recomputed per transition. Siblings: `make_state(` is called at 7 sites in the base; 2 are
transitions (the class loop and `island_cells`) and both go through the memo; the other 5 build start states, a few each.

## K200

Class: a budget on what is stored, read as a budget on work. `work_charge` tops the build's charge up to its work / 32, on
the same count, after every transition; so the machine memo and the driver, which save and restore that count, need no
change. Siblings: `subset_charge(` had 6 call sites, none on a checker-free build's steps or closures; the checker product already
charged its steps (r162), and the carried row STEP-CHARGE-ALL in checkers.md is this one's general form.

The weight, measured at the 48 M cap with `--engine=dfa`:

| units per element | CPU to the refusal, `fan` 2,000 / 4,000 / 6,000 | K200's repro at 4,000 |
|---:|---|---|
| 16 | 0.52 / 0.69 / 0.92 s | refused |
| 32 | 1.03 / 1.13 / 1.40 s | compiles |
| 64 | 1.84 (state cap) / 2.06 / 2.35 s | compiles |

32 is in the tree, as the limits row `PCREC_SUBSET_WORK_PER_ELEM`. Over 26,588 compiles (6,272 corpus and 375 pcrec-bench
patterns, byte and utf8, default and `--engine=dfa`) the work sets some part of the charge in 2,323; the largest such total is
8.8 M, and the largest total of all is 24.8 M, which the work does not touch, against 30 M. So no
pattern of either set crosses a limit because of the weight. (Two patterns that are not valid UTF-8 could not be passed to the
census, in 4 modes each: its `nice` refuses the argument. The sweeps cover them.)

## Movers

- First sweep (375 bench patterns plus 135 generated wide ones), on the first version: 13 movers, all lookbehinds. A real
  miscompile: a step's checker tuple is pending and every pending tuple has the same id, so the memo's key could not tell two
  of them apart. `product_check` showed it as 64 red lines. The key now holds the tuple; `product_check` is back at 896/106 and
  872/106, and the 4 movers I re-ran by hand are byte-identical to the base.
- No older `.rxt` row could see a key without the context atom: a small machine keeps no pre-set. tests/assertions/step_memo.rxt
  adds 8 wide patterns (97 cases, libpcre2 expectations); the first version fails 2 of them.
- Final build against 3a55181cf, 0 movers in each: the corpus at default, `--engine=vm`, stderr, compositions and dumps (one
  declared new line, the limits row); the corpus at `-e utf8`, default and VM; the 375 bench patterns plus 135 generated wide ones
  at default, VM, stderr, `--engine=dfa` and `-e utf8`. The corpus at `--engine=dfa` is OWED (below).
- Diagnostics can move by design: a pattern refused by the state cap after a long run may now be refused by the element budget
  first (`fan` 2,000 and 4,000).
- Corpus pins re-derived for the new file: 0 lost (rxtsource counts, one start-set manifest, D3-FLOOR: 1 census member gained
  under c-vm in each encoding).

## Checks run

- The suites job's first run had 3 reds, all missing upkeep of this change and fixed: an unbounded `--list-limits` call in
  Section 1f (test-codegen), the limits row counts 83 to 84 and 45 to 46 (test-registry), the eight new rows in no cloud mech
  shard (test-cloud-population; table regenerated). Core, rxtsource, startset, resource and the doc lints were green. Registry
  and cloud population are green after the fix; the whole job is queued again (OWED below).
- `make strict` clean; every sabotage anchor resolves; cloud population and reach-arm lints green; the new rows validate (8).
- tests/resource Section 1f on its own: 5 of 5. Counts, with a ceiling and a floor.
- product_check and its collide pass at their pins; tests/assertions and tests/lookaround: 32,728 cases, 0 failed.
- Sabotages drilled by hand on scratch builds: S4827, S4828, S4829 (Section 1f), S4830, S4831, S4832, S4834 (step_memo.rxt),
  S4833 (product_check) all detected. The mech run is owed.

## STATE AT HANDOFF

Rulings file: empty of rulings at every read. For main to rule: the weight of 32 (table above).
OWED: four jobs, each waits for the one before it:
`subsetwide-b202612221002072009140.redthree` (codegen, registry, cloud-population, the three that were red),
`subsetwide-b202612221002072009140.rest` (strict, core, rxtsource, startset, resource, doc lints),
`subsetwide-b202612221002072009140.mech` (S4827 to S4834, and S44 and S3785, the two older rows anchored in the
changed lines), `subsetwide-b202612221002072009140.sweep-dfa`.
Expected in the last sweep: "REACH FLOOR VIOLATION: 4818 < floor 4920"; that floor belongs to the default engine. Read its movers
and that both sides reach the same count.
