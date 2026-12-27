# caprepc: captures repair 1, the copying loop timed, then the critic's fixes

2026-12-27, lane caprepc (sonnet), branch `lane/caprepc` on `lane/caprepb`. Review r402. No change under `src/`, `cli/`, `lib/` or `memfn/`.

## Summary

- **Step 1: one pattern is over the 1.10 line.** `([a-z]+)` split, copying loop, new over old: 1.28 (minimum), 1.25 (median), cycles and ns, all six placements.
  The owner is being asked (slug `copy-loop-price`); nothing lands meanwhile (R-1).

| pattern (form) | copying loop, min | plain loop, min | copying loop, ends read one at a time |
|---|---|---|---|
| `([a-z]+)` (split) | **1.28** | 0.82 | 0.91 |
| `\b` | 1.09 | 0.77 | 0.78 |
| `((?<=foo)bar)` (split) | 1.06 | 0.89 | 0.89 |
| `(?m)$` | 1.04 | 0.86 | 0.90 |
| `(dog\|cat\|bird\|fish)` (split) | 1.04 | 0.92 | 0.91 |
| `(a(b(c)d)e)` (split) | 1.04 | 0.81 | 0.80 |
| `(?m)^`, `x*`, `[a-z]+`, `^\|$` | 1.00 to 1.01 | 0.98 to 1.00 | 1.00 to 1.01 |
| `b\|c` | 1.00 | 0.98 | 1.00 |

- **Absolute cycles a match, `([a-z]+)`:** copying loop 59.8 old, 76.5 new; `[a-z]+` without a group, never joined, 76.4. Plain loop 58.5 old, 48.1 new, against 48.4
  without a group. So the new store gives the captured pattern the figures the group-free one has today.
- **Cause, read from the emitted code:** the caller's assembly is the same on both sides; it loads start and end with one `movdqa`. The old search stored both in one
  16-byte store, the new one in two 8-byte stores, which that load cannot be fed from. Changing one thing (the caller reads the two ends one at a time, an empty asm
  between them) puts `([a-z]+)` at 0.91 (min), 0.81 (median).
- **How:** `caprepc_evidence/copytime.py`, results `copytime.txt`, what moved `copytime_cells.tsv`. Old is main's compiler at the merge base (62210c478), new this
  branch; one caller text; gcc 15.2 -O2; 1 MB random text of each pattern's own words, fixed seed; `^|$` asked line by line (on one text it matches three times);
  the splits with `--harness=vm-free-search`; six code placements 16 bytes apart; six rounds, runs shuffled; cycles by the program's own `perf_event_open`; one core
  (cpu 14) of a box other lanes were loading.
- **Control, old against old:** every minimum and median of the three callers is within 0.986 to 1.013, but for two medians of the one-at-a-time caller:
  `([a-z]+)` 1.035 and `[a-z]+` 1.360 (its minimum 1.003).
- **F1:** the shard table has 120 shards, setup 70 (predicted slowest shard 2742 s, wall 2812 s); the `mech` recipe in `cloud_kinds.tsv` says `--waves 4` and setup 70.
- **F3, F4:** a reload control that shows nothing is a SKIP; skips are counted (`checks skipped: N`).
- **`^|$`** is the sixteenth witness of the span check. Its control shows a join and, with a signed step, a reload.
- **Texts:** the design page's two sentences now give the copying loop and these figures and say the acceptance is OPEN; its two check rows say 16 witnesses and no
  `-Werror`; the copying loop is among the night's callers.

## Decisions

- The joins control that shows nothing under another gcc stays a FAIL; only the reload control became a SKIP, which is what r402 F3 asks for.
- No new sabotage row (S5796 to S5799 unused).
- `copytime`'s `raw.tsv` is not committed (over 40 KB); the command and the numbers are.
- The copying loop stores into a ring of 4096 records, not an array of one record per match, so that the text's memory traffic does not decide the number.
  gcc makes the same single 16-byte load (read in the assembly).
- `summary_lint.py --drift`: `docs/summary/testing.md` cites `cloud_kinds.tsv`, which this lane touched in the recipe column; no sentence of that summary states it.
  It had drifted before (lane caprepb's report). Not re-verified.

## Checks run

| check | result |
|---|---|
| `run_span_store.sh`, gcc 15.2 | 5 passed, 0 failed, 0 skipped |
| the same, `CC=clang` | 3 passed, 0 failed, 2 skipped |
| the same, a gcc made to report 13 | 5 passed; with `-fno-inline`: 4 passed, 1 skipped (the reload control), rc 0 |
| the same, a gcc whose assembly names another register, no clang | 2 passed, 3 skipped, rc 0 |
| S5790 to S5795 at 9fe7c7911 | 6 rows, all DETECTED (`mech run COMPLETE`, unexpected 0, undetected 0) |
| `make test-cloud-population`, `make cloud-check`, `cloud_mech_check.sh` | green (17 passed; 120 shards hold 2500 ids once) |
| `make strict` | clean |
| `make test-claudemd-size` | 29 passed, within limits |
| `check_sab_reach_arms.py --selftest` | green |

No whole `make test`, no cloud run (the brief: main dispatches at the landing merge).

## State at handoff

- Rulings applied: R-1 (the last).
- **Not to be landed until the owner answers `copy-loop-price`** (R-1).
- Owed by this lane: nothing. Cloud runs: main's, at the landing merge; lane caprepb's report names what was still out, and r402 asks for the gcc 13 lines of cloud test
  52146542938 shard 9 before landing.
- The borrowed base tree is returned.
