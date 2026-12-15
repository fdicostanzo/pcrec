# u3floor report: four emit_sweep --arms DIFFER floors stale on the lookaround default flip

## Floors
Corpus 6227 distinct patterns, `--arms start` cells, c-default. Premise reproduced (357 for -fno-hyb-reseed byte).

| cell | pin was | pre-flip (a5d3b4417^) | now | re-pinned to |
|---|---|---|---|---|
| byte -fno-hyb-reseed | 403 | 770 | 357 | 357 |
| utf8 -fno-hyb-reseed | 420 | 782 | 355 | 355 |
| byte --memfn=no-fd-pres-g1 | 944 | 1134 | 859 | 859 |
| utf8 --memfn=no-fd-pres-g1 | 873 | 1035 | 762 | 762 |

The old pins were lower bounds, not the pre-flip measure (the 403/420 pins sat well under 770/782).

## Movers
Per pattern, pre-flip build vs current build (scratch movers.py): a mover differs under the arm pre-flip and not now.

| cell | movers | gainers | deny -fno-long-lookaround-dfa restores | movers not lookaround |
|---|---|---|---|---|
| byte hyb-reseed | 413 | 0 | 413/413 | 0 |
| utf8 hyb-reseed | 427 | 0 | 427/427 | 0 |
| byte fd-pres-g1 | 278 | 3 | 278/278 | 0 |
| utf8 fd-pres-g1 | 275 | 2 | 275/275 | 0 |

Note: the sweep-level deny twin (base and arm both under the deny) reads 770/782/1134/1035, equal to the pre-flip counts for all four cells, so the deny restores the whole pre-flip population.
Non-lookaround test is a regex over the pattern text (lookaround / `\K` spellings); zero hits. fd-pres-g1 movers match u3fdp_report.md (278/275).

## Verdict
(a) EXPECTED in all four cells: lookaround patterns moved VM (hybrid prefilter, where hyb-reseed and fd-pres-g1 act) to DFA; deny restores every mover; no non-lookaround mover. Re-pinned. The fd-pres-g1 gainers (3 byte, 2 utf8) are patterns that gained reach, not losses.

## Fixes
scripts/emit_sweep.py DIFFER_PINS: four cells re-pinned to the measure with dated comments naming the flip and the deny-restores count. Manifest patterns unchanged (see Checks run).

## Who runs it
Nothing runs `emit_sweep.py --arms start` over the corpus automatically: no Makefile target, tests/ci/cloud_kinds.tsv kind, workflow or battery script calls it (grep). The only automatic caller is the mech `emitsweep` arm (scripts/tests/emit_sweep.py.test), which tests the arm plumbing over its manifest population and never applies the corpus floors. So the floors are checked only when a lane runs the sweep by hand; that is why the landing's cloud suite stayed green. FINDING for the manager: a corpus floor nothing runs.

## Checks run
- build make -j8 on the lane; premise 357.
- `emit_sweep.py --arms start --streams c-default,c-vm` after the re-pin (one binary, 46 arms): DONE rc=0, 0 FLOOR lines.
- deny twin sweeps (4 cells) and per-pattern movers script, scratch only.

## Owed runs
none

## STATE AT HANDOFF
Re-pin committed on lane/u3floor. Last R-n applied: none (rulings file empty).
OWED: none
