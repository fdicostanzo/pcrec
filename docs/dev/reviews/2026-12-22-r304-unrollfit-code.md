# r304 — unrollfit (K207), code round, one critic

**Subject** `lane/unrollfit` at d5f117845. **Base** d63b70493 (e76235b16 plus K214). One critic (opus), alone; no agents.
Trees: the review worktree, a `git archive` export of the base, of the subject (plants) and of the trial merge with main (tree ed5af46cd).
Box shared with other work, so all costs are instruction counts.

## Findings

### UNROLL-1 — an allocation failure in the probe attempt is reported as "pattern too large" (contract; FIX-NOW)
`compile_driver`, the FAIL landing: `if (st_phase == ST_PROBE)` answers before anything reads `cx.failed_nomem`, so the
`FIT_PROPAGATE` row (K60: "a genuine allocation failure propagates immediately, ahead of every rung") never sees it. The
caller gets the size refusal WITHOUT `try --unroll=1`, which that same compile would have named. No wrong artifact ships.
Repro: `--engine=vm --unroll=8`, seven nested `(..){7}` over `ab|c`, failing the N-th allocation (preloaded malloc), every N:

| tree | allocations | "out of memory" | "too large", no advice | other |
|---|---|---|---|---|
| base | 22 | 20 | 0 | 2 (before the compile) |
| subject | 78 | 20 | 55 (N = 24..78) | 3 |
| subject, probe branch guarded by `!cx.failed_nomem` | 78 | 75 | 0 | 3 |

`--size-cap=refuse` gives the same 55. The default route (ladder, 541 allocations) is right: 531 "out of memory", none absorbed.
Class: a new landing placed ahead of the K60 row. The same early answer would hide an internal error inside the probe (read, not run).
Fix tried: the one-condition guard above; the no-failure text is unchanged. It needs an alloc_check witness that reaches the probe.

### UNROLL-2 — the restore of the late ladder's starting state is not held by the new cells (check; FIX-NOW, one cell)
Plants in scratch copies, run against `run_size_term.sh` up to and including 3d (79 checks), not the reference-compiler sections 5 to 11:

| plant | 3d | what it does to a compile |
|---|---|---|
| `defo.flags` / `xdeny` not restored | 79 pass | `(?:(30 random 8-letter words)){3}` nested four deep, then `\d+needle`: "internal error ... state leaked across attempts" instead of an artifact |
| `size_drop_rung` not restored | 79 pass | same pattern: stamps change (`RX_REQ_HANDOFF`); `(ab\|c)` in five nested `{3,}` then `q`: the same internal error |
| `vm_nodes_fit` not asked in `size_raise_note` | 79 pass | six nested `{7}`, `--engine=vm --unroll=8`: the text also says to raise the byte limits, and raised they lead to the node limit |
| `fit_record` arrays not restored | 1 fail | caught |
| capacity (`st_fc`/`st_sc`) not restored | 1 fail | caught, by the declined-DFA cell |

The subject itself is right on all of these. In `small_counts.rxt` the first two plants move the stamps of two patterns, but no
pattern there is refused, and its cells hold answers, not stamps.
Proposed: add the word-nest pattern to 3d (ships at K=1, `RX_REQ_HANDOFF` "none") and the six-nest advice cell. Add a row for the first plant.

### UNROLL-3 — three more plants pass (check; NOTED)
- `vm_unroll_would_help` always true: passes; it can only cost attempts (read; not measured).
- `size_raise_note` ignoring declared capacity: no pattern found where the text goes wrong.
- `fit_islands_applies` without the replication-product line: no artifact or text moved on the 14 patterns tried; by reading, it costs attempts only.

### UNROLL-4 — the rescue ships K=1 where K=2 fits and runs faster (speed; NOTED)
`(((((ab|c){7}){7}){7}){7}){7}`, `--engine=vm`, 20 searches of 16,807 `c`: K=1 (shipped) 52.0 M instructions, `--unroll=2` 43.0 M
(17 % fewer); K=3 is refused. K=2 is 398 KB of code, K=1 about 30 KB. This is `size_term_choose`'s rule for a stopped default (fewest nodes,
no bar), which K196 set and `tuning.md` 2.16 states. The subject applies it to more patterns and does not change it.

### UNROLL-5 — a refusal costs up to about 9 times the base (cost; NOTED)
It is bounded and does not grow with n beyond the attempt itself; peak memory is unchanged. See the cost table. The largest seen is
19.1 G instructions, 2.2 s. The base's 0.00 G on the open nest was the early product refusal; it is now 0.3 to 0.6 G, 0.08 s.

### UNROLL-6 — the merge with main (NOTED)
`git merge-tree` against main: `compile.c`, `emit_vm.c`, `internal.h`, `limits.h` and the specs merge without conflict; the result builds, and
seven nested `{7}` compile to the same byte count as on the subject. Conflicts are in generated or counted files only: `cloud_mech_shards.tsv`,
`d3_census.tsv`, `d3_floor.tsv`, `run_rxtsource_tests.sh`, `manifest_s2_vm_forced.tsv`; regenerate them, do not pick a side. No other
"pattern too large" text in the merged `src/core` and `src/gen` bypasses `refuse_size`, except the pattern's-own-text refusal, which no factor helps.

## Cost (`--engine=vm`, G instructions, base -> subject; peak RSS MB)

| family | n | 2n | 4n |
|---|---|---|---|
| `ab\|c` in nested `{2,}`, depth 11/12/14 | 0.00 -> 0.56; 8 -> 18 | 0.00 -> 0.29; 8 -> 17 | 0.00 -> 0.28; 8 -> 17 |
| six-deep `{2,}` nests in a row, 6/12/24 | 0.47 -> 3.67; 20 -> 20 | 0.50 -> 4.35; 20 -> 21 | 0.55 -> 4.13; 20 -> 20 |
| 50/100/200 words in three `{2,3}` | 1.20 -> 1.20, both ship | 2.25 -> 6.65, now ships; 69 -> 70 | 2.51 -> 19.05, refused; 110 -> 110 |
| 30/60/120 words in four `{3}` | 1.72 -> 4.75, now ships | 1.80 -> 4.47, now ships | 2.00 -> 5.61, now ships; 109 -> 109 |

## Probed and held
- **Answers.** Random nests of depth 3 to 7 (counts 2 to 7, some 8 to 10; `{n}`, `{m,n}`, `{m,}`; greedy, lazy, possessive; atomic, capture, nullable,
  lookahead, backreference, conditional bodies; a trailing `(?1)`), auto and `--engine=vm`. 63 patterns the base refuses and the subject ships
  (K=1 47, K=2 12, K=3 4): 1,852 subjects against libpcre2, spans and all captures, 0 differences. Not compared: 38 give-ups, 35 libpcre2 match-limit stops,
  and what followed in 8 runs cut at 60 s.
- **Identity.** All 6,271 corpus patterns, `--features all`, auto: 6,261 identical in exit code, bytes and stderr; 5 now ship (the `small_counts.rxt`
  patterns); 5 differ in refusal text only. Random nests: 166 that both ship, 0 moved.
- **Remedies.** 198 named remedies run on random refusals, all compile; no refusal lost a remedy that works. The 5 corpus refusals whose text moved
  (rows of backreferences, no repeat) lose `--unroll=1` and keep the raise, which compiles for each.
- **Options.** Five nested `{7}`: `--unroll=8`, `--size-cap=refuse` and `-fno-size-term` still refuse and name `--unroll=1`, which compiles. `--unroll=1` and `=2` give the base's bytes.
- **Text length.** The refusals seen, raised limits included, are whole (none cut at 256 bytes).
- Shortest pool witness: `(((((ab|c){7}){7}){7}){7}){7}`.

- **Sabotage rows.** Each plant's text occurs once, builds, and fails for its stated reason. Against sections 1 to 3d: S5013 13 fails,
  S5014 3, S5015 2, S5016 1 (kept factor), S5017 1 (a VM part dropped too), S5018 1 (names `--unroll=1`); the unplanted build passes all 79.
  Against the whole `run_compile_stack.sh` (102 checks pass unplanted): S4964 1 fail (the ring of twelve calls).
- **More of my plants, caught.** `size_ladder_first` always 0: the save-slot cell of `run_compile_stack.sh` (out of memory under its cap). Node count and
  stamp length not restored: 3d (K=3 `cap-rescue` for K=1).
- **The attempt bound.** The formula gives 79, as limits.md 8.4 says; no run was made to reach it.

## Not reached
- Sections 4 to 11 of `run_size_term.sh` (its reference compilers) were not run, on the subject or the plants. UNROLL-2's survivors are therefore survivors of
  sections 1 to 3d only; they were not run against `run_compile_stack.sh`, the alloc check or the rest of the suite.
- An internal stop (not an allocation failure) forced inside the late ladder.
- UTF-8, and calls inside the nest: three short fuzz runs, one cut by its time limit before its counts. No difference printed, but the two counted runs
  hold 2 newly shipped patterns and no completed comparison with libpcre2, so this is close to untested.
- limits.md section 8 was checked where the probes touch it, not sentence by sentence.
- The trial merge was built and given one pattern; no suite ran on it.

## By id
UNROLL-1 FIX-NOW; UNROLL-2 FIX-NOW; UNROLL-3 NOTED; UNROLL-4 NOTED; UNROLL-5 NOTED; UNROLL-6 NOTED.

## Rulings (main, 2026-12-22)

The fixes go on lane/landstack3, in one lane with r302's and r303's.

- UNROLL-1: FIX-NOW, at the class: every landing ahead of the K60 row asks for an allocation failure (and an internal error) first, in one place, not a guard on the probe alone. An alloc_check witness that reaches the probe.
- UNROLL-2: FIX-NOW: the word nest and the six-nest advice cell in 3d, and a row for the first plant.
- UNROLL-3 (NOTED): the fix lane runs `run_compile_stack.sh` against the first plant and says what it saw.
- UNROLL-4: NOTED. K=2 is 17% fewer instructions for 13 times the code; the smallest program that fits stays the rule of a rescue (K196). `--unroll=2` is there for a caller who wants it.
- UNROLL-5: NOTED, 2.2 s at the worst; bounded.
- Not reached, given to the fix lane: UTF-8 bodies and calls inside the nest, at least 300 newly shipping patterns against libpcre2, and limits.md section 8.4 sentence by sentence.
- The two red cloud runs of the branch (SEL-1's pin, five refusal mismatches of the identity gate) are its own five new corpus patterns; the pins move at the landing.
