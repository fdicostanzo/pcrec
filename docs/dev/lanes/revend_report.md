# revend: K224, a counted run that ends dead

## Summary

K224 is fixed. A counted run (a bounded scan edge) whose fall-through is dead now leaves the walk where it used to store the dead value, which the next step read outside its tables. Seven kinds of writer set the walk's state; this one was wrong, and a second one had no guard and now has one. A rule on the emitted text holds every writer, checked on every corpus artifact. The generated sweep compared 23,687 patterns with libpcre2 under ASan and UBSan: 330 hold such an edge, 223 were filled, 0 wrong answers, 0 reports. Not an abi event.

## What was built

The fix (`emit_scan_edge`, src/gen/emit_dfa.c): the block records the run's accept as before, then writes `break;` when the fall-through is dead. That is the loop's own exit for a step that lands dead, at the same position. Nothing after any walk's loop reads the state.

Writers of a walk's state variable in src/gen (`grep -n statev src/gen/emit_dfa.c`; no other file emits one):

| writer | why the dead value cannot index |
|---|---|
| entry initializers (`seed_init_line`, `seed_emit_constant`, the one-seed and tagged entries) | can be dead; K176's entry test, or an internal error where the walk names no statement |
| table step, scalar tail | `is_stop`/`is_dead` follows |
| table step, by-class (wide accept) tail, two sites | same test follows; the wide accept is read with the state from before the step |
| phase switch's twin (`emit_resolve_switch`) | `is_dead` follows (S5152 removes it) |
| view copies | taken only under `view_live`; copies of a live state |
| offset reseed (three call sites) and the skip's moved reseed | no test; a seed table with a dead cell is an internal error (`seed_write_live`). The moved reseed had no guard before |
| bounded scan edge | was wrong (K224); now leaves |

The int form (dead = -1) and the wide-accept form go through the same writers; the sweep and the identity list ran both. The backtracking island tests `>= 0` on every write; the attempt engine's dead state is a label, not a value.

utf8: no artifact was found that holds such an edge, 0 of 8,205 generated and 0 of 5,897 corpus compiles. The utf8 cases are in the tests all the same.

The guard (part 3): the emitter has no one place all writers pass, so the rule is read off the artifact. `tests/codegen/scan_set_check.py`, run over the corpus by `run_scan_edge_census.sh`: a write inside a walk's loop is a live constant, or meets a dead test before the state is read again, or comes from a seed table with no dead cell. 10,444 writes checked, floor 5,200.

Which walks were really hit, on the compiler before the fix:

- reverse, rev-end, forward, match-at-a-position: the sweep caught each stepping from the dead value (8,000 patterns: 46 at a position, 22 reverse, 4 forward).
- landmark walk: `\w+@a{1,3}[^a]` crashes; its verify run is the only place in the search that holds the edge.
- find-all retry: `(?:a{1,3}[^a])*` on `aaaab`, seen stepping from the dead value with the forward walk repaired.

Since 72dc378c3 (2026-08-31, [OPT-5] step 1) for the first three kinds; rev-end since a2d3f8619, retry since 38a439e25, landmark since 6a86bb830. Read from history; nothing older was built.

Tests: `tests/assertions/dead_edge.rxt` (generated, libpcre2 answers): a block per walk, then the 72 patterns the sweep found wrong on the unfixed compiler. `tests/anchored/run_anchored_dead_entry.sh`: two witnesses for `rx_match`, which no .rxt cell calls, among them R-1's `a{0,3}[^a]`. `tests/fuzz/edge_sweep.py`: the sweep, opt-in. `tests/lib/p2gen.py` now counts find-all over empty matches. Sabotage S5151, S5152.

Why it was missed: `tests/fuzz/fuzz.py` draws the shape rarely and its subjects almost never fill the run; 3,000 patterns on the broken compiler found nothing. One template in its `extended` set finds it within 600. It is not in the base set because a new row there shifts the seeded stream: it replaced 166 of the 300 patterns the capture gate pins.

Identity: 6,434 corpus patterns (patterns holding a NUL byte are left out) under five option sets, `--features all`; per-block options were not applied. Two patterns older than this lane move, `(?:\W{0,2}\b\w)+` and `[^a]{1,3}?(?:(?<!\w)|)\w` (tests/possessify/composition_d27.rxt), plus this lane's own; every changed line is a dead store turned into the exit. abi stays 117 (D207). Gate (B) of the recursion identity check is pinned to the lane's src commit.

## Checks run

