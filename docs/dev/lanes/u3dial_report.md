# u3dial report: the U3 bench verdict joined to the cells budget (facts only)

Lane u3dial (sonnet), base e49e31d23, branch lane/u3dial. Measurement lane, no build go, nothing under `src/`, `cli/`, `lib/` touched. No timing run was made; every time figure is the bench's (pcrec-bench outbox O-123, ledger `2026-12-09-b154-6a59f8296.md`, tables `partA_pinned_table.md` and `partA_quick_table.md`). Evidence, scripts and data: `docs/dev/lanes/u3dial_evidence/` (`join.py`, `join.tsv`, `budgets.tsv`, `population.tsv`, `gates.tsv`, `join_out.txt`, the `meas*.py` runners and their json).

## Summary

- **No budget separates slower from faster cleanly.** The lever-arm verdict has 15 SLOWER, 29 FASTER, 2 neutral (floor) cell-regimes of 46; the sixteenth SLOWER cell is the `-fno-rev-end` arm's `end-lb-c-z` large. (run + hand-tallied from the bench tables)
- **10 of the 16 SLOWER cells are not budget-addressable**: their `acells0` is 95-589, below the smallest listed budget (1,024): `reach-dense` x2, the 7 scratch syntax/utf8 cells, and `end-lb-c-z` large under `-fno-rev-end`. Only the 6 `grow-*` SLOWER cells (acells0 4,521-8,401) sit above any listed budget.
- Budgets [589, 4,520] (so 4,096, 2,048 and 1,024 identically on cells) decline 6 of the 15 lever-arm SLOWER cells and lose 4 FASTER cells (`layered-k4` x2 x0.097 / x0.629, `grow-lb-ab64` short x0.861, `grow-lb-a300` large x0.733); at 8,192 two SLOWER cells (`grow-lb-alnum36`) are declined and the 2 `layered-k4` FASTER cells are lost; 16,384 declines none of the 46. Over the 520 corpus+bench movers the budgets keep 518 (16,384), 517 (8,192), 515 (4,096), 514 (2,048), 511 (1,024).
- Sign reverses within one pattern (`grow-lb-a300`, `grow-lb-ab64`, `lka-*`, `lkb-neg`, `asr-lb-*`), and a decline is per artifact, so no budget can keep one regime's win and drop its loss.
- The step-3 size policy declines NONE of the 21 bench patterns at 16,384 (stamp `RX_ENGINE_SEL` = `selected` on all 21; run).
- GAP (stop rule): `patch_counter.py` does NOT apply at current main e49e31d23 (assertion at its `src/opt/dfamemo.c` `refused` line). It applies unmodified at the bench pin 6a59f8296, which is the tree the bench measured, so every acells0 below is from the counter build at 6a59f8296. The artifacts of 6a59f8296 and e49e31d23 are byte- and stamp-identical on all 21 patterns x 3 arms (run), so the gap changes no figure here.

## Join table

Provenance: ratios and verdicts are the bench's (O-123 ledger sections 2.2, 2.3; scratch rows give the range of the two role-swapped passes; "match" is the whole-subject form `(?:P)\z`). `acells0` is RUN, attempt 0's mandatory cells from the counter build at 6a59f8296 (`patch_counter.py` + `rev10.py`'s `parse_trace`, argv `-p rx -fcomments --features all [-e utf8] --harness=product`); where rev10's tsv (counter at 4a887001c) has the row it agrees exactly (15 patterns: 75, 81, 25, 23, 6,318, 4,521, 7,434, 8,401, 9,174 via the composed k=4 row, 288, 130, 243, 414, 101, 180); the other rows (end-lb-c-z, end-nlb-c-z, end-nlb-nl-c-dollar, end-alt-z-lb, reach-dense, floor, and the four syntax match forms) were not in the tsv and are measured here only. `lb` is the site-A lower bound (rev10 formula). "Bytes L/D" are run, comment-excluded `.c` bytes, lever (`build/pcrec-harness --harness=product`) vs default (`build/pcrec`), same flags minus `-fcomments` (the `-fcomments` figures are in `join.tsv`); for match rows the bytes shown are the unwrapped pattern's (the wrapped `-fcomments` figures are in `join.tsv`). The bench ledger quotes different absolute bytes (grow-nlb-x300: 28,418 -> 129,954 against run 24,072 -> 124,936); the offset is unexplained (not chased), so use the ratio within this table only. "Declined at 16,384" is the lever artifact's `RX_ENGINE_SEL` stamp: "no" means `selected`.

| set | pattern | regime | tier | lever/twin | verdict | acells0 | lb | bytes L/D | declined at 16,384 |
|---|---|---|---|---|---|---|---|---|---|
| lookflip | end-lb-c-z | short / large | pinned | x0.028 / x0.000 | FASTER / FASTER | 95 | 3 | 23131/23391 | no |
| lookflip | end-nlb-c-z | short / large | pinned | x0.005 / x0.000 | FASTER / FASTER | 103 | 3 | 23093/22579 | no |
| lookflip | end-nlb-nl-c-dollar | short / large | pinned | x0.005 / x0.000 | FASTER / FASTER | 103 | 3 | 23447/22729 | no |
| lookflip | end-ab-lb-dollar | short / large | pinned | x0.000 / x0.000 | FASTER / FASTER | 75 | 3 | 17176/24023 | no |
| lookflip | end-ab-nlb-dollar | short / large | pinned | x0.002 / x0.000 | FASTER / FASTER | 81 | 3 | 17702/24057 | no |
| lookflip | end-alt-z-lb | short / large | pinned | x0.593 / x0.596 | FASTER / FASTER | 107 | 3 | 16639/23572 | no |
| lookflip | end-empty-alt-dash | short / large | pinned | x0.261 / x0.288 | FASTER / FASTER | 25 | 1 | 18332/22253 | no |
| lookflip | end-empty-alt-w | short / large | pinned | x0.518 / x0.462 | FASTER / FASTER | 23 | 1 | 13925/22997 | no |
| lookflip | reach-dense | short / large | pinned | x1.661 / x1.791 | SLOWER / SLOWER | 589 | 65 | 19844/23008 | no |
| lookflip | grow-nlb-x300 | short / large | pinned | x5.216 / x22.627 | SLOWER / SLOWER | 6,318 | 301 | 124936/24072 | no |
| lookflip | grow-lb-a300 | short / large | pinned | x2.035 / x0.733 | SLOWER / FASTER | 4,521 | 301 | 69623/24036 | no |
| lookflip | grow-lb-alnum36 | short / large | pinned | x1.011 / x4.537 | SLOWER (margin 1.9 ns, intervals overlap) / SLOWER | 8,401 | 37 | 44847/22137 | no |
| lookflip | grow-lb-ab64 | short / large | pinned | x0.861 / x1.897 | FASTER / SLOWER | 7,434 | 66 | 139588/25175 | no |
| lookflip | layered-k4 | short / large | pinned | x0.097 / x0.629 | FASTER / FASTER | 9,174 | 16 | 69875/41661 | no |
| lookflip | floor `#` | short / large | pinned | x1.001 / x1.000 | NOT SLOWER (control) | 8 | 0 | 10616/10616 | no |
| syntax | lka-neg | short / large / match | scratch | x0.674-0.691 / x0.896-0.923 / x1.064-1.067 | FASTER / FASTER / SLOWER | 288 / 288 / 216 | 6 | 18387/22489 | no |
| syntax | lka-pos | short / large / match | scratch | x0.946-0.949 / x1.145-1.180 / x1.231-1.362 | FASTER / SLOWER / SLOWER | 243 / 243 / 198 | 6 | 18190/23082 | no |
| syntax | lka-nonatomic | short / large / match | scratch | x0.677-0.678 / x0.533-0.539 / x1.527-1.565 | FASTER / FASTER / SLOWER | 130 / 130 / 140 | 5 | 11739/22022 | no |
| syntax | lkb-neg | short / large / match | scratch | x0.733-0.734 / x1.421-1.425 / x0.736-0.759 | FASTER / SLOWER / FASTER | 414 / 414 / 432 | 6 | 18634/23888 | no |
| utf8 | asr-lb-varwidth | short / large | scratch | x0.537-0.539 / x21.820-21.890 | FASTER / SLOWER | 101 | 2 | 21027/28835 | no |
| utf8 | asr-lb-neg | short / large | scratch | x0.594-0.600 / x1.416-1.438 | FASTER / SLOWER | 180 | 4 | 20626/30084 | no |

(Short = search_short, large = throughput.) The `-fno-rev-end` arm (8 end-* patterns x 2 regimes, bench `lever + -fno-rev-end` vs twin): FASTER 15, SLOWER 1 (`end-lb-c-z` large x1.850); its acells0 is the same as the lever arm's for all 8 patterns (95, 103, 103, 75, 81, 107, 25, 23; run, counter with `-fno-rev-end`), and its ratios are in `join.tsv`. One row per cell-regime (46 lever-arm rows + the 16 `-fno-rev-end` readings) is in `join.tsv`.

## Budget candidates

Rule (hand-worked from rev10's verdict function, applied by `join.py`): a pattern's artifact is declined to today's VM iff `lb` > B, or `acells0` > B, or attempt 0 did not end `done`. The budget is raise-only on the real binary (`--max-lookaround-dfa-cells=8` is refused: "RAISE-ONLY"), so budgets below 16,384 are scored from acells0, not run on a binary. A decline replaces the whole pattern's artifact, so every regime of the pattern becomes the twin (ratio 1).

Per-cell tally (46 lever-arm cell-regimes; `budgets.tsv`):

| budget | SLOWER declined | SLOWER kept | FASTER lost | FASTER kept | which |
|---|---|---|---|---|---|
| 16,384 | 0 | 15 | 0 | 29 | none |
| 9,174 | 0 | 15 | 0 | 29 | none |
| 9,173 / 8,401 | 0 | 15 | 2 | 27 | layered-k4 x2 lost |
| 8,400 / 8,192 / 7,434 | 2 | 13 | 2 | 27 | alnum36 (SLOWER x2) declined; layered-k4 x2 lost |
| 7,433 | 3 | 12 | 3 | 26 | + ab64 large declined, ab64 short lost |
| 4,521 | 5 | 10 | 3 | 26 | + nlb-x300 x2 declined |
| 4,520 / 4,096 / 2,048 / 1,024 / 589 | 6 | 9 | 4 | 25 | + a300 short declined, a300 large lost |
| 588 / 512 | 8 | 7 | 4 | 25 | + reach-dense x2 declined |
| 256 | 9 | 6 | 8 | 21 | per-cell lists in `budgets.tsv` (the wrapped match forms have their own, smaller acells0) |
| 128 | 14 | 1 | 12 | 17 | |
| 100 | 15 | 0 | 19 | 10 | declines every lever-arm SLOWER cell, and 19 FASTER (incl. 3 of 8 rev-end movers) |

Per-listed-budget reading: 16,384 declines none of the bench cells; 8,192 declines `grow-lb-alnum36` (2 SLOWER: x1.011, x4.537) and loses `layered-k4` (x0.097, x0.629); 4,096 / 2,048 / 1,024 decline the same 6 SLOWER cells (`grow-nlb-x300` x5.216, x22.627; `grow-lb-a300` short x2.035; `grow-lb-alnum36` x1.011, x4.537; `grow-lb-ab64` large x1.897) and lose the same 4 FASTER cells; they differ only on the corpus (below). The 9 SLOWER cells kept at 4,096 are `reach-dense` x2 and the 7 scratch cells (per-regime acells0 101-432).

Corpus population (rev10's 580 rows, counter at 4a887001c; 520 corpus+bench movers = lever DFA / default VM; `population.tsv`; run): movers' acells0 min 5, median 95, p90 231, p99 2,718, max 253,248. Movers kept:

| budget | kept of 520 | declined A / B / C | newly declined vs 16,384 | median sigma of newly declined |
|---|---|---|---|---|
| 16,384 | 518 | 0 / 2 / 0 | 0 | - |
| 8,192 | 517 | 0 / 3 / 0 | 1 | +0.506 |
| 4,096 | 515 | 0 / 5 / 0 | 3 | +0.655 |
| 2,048 | 514 | 0 / 6 / 0 | 4 | +0.581 |
| 1,024 | 511 | 0 / 9 / 0 | 7 | +0.060 |
| 589 | 502 | 0 / 18 / 0 | 16 | -0.223 |
| 256 | 476 | 3 / 41 / 0 | 42 | -0.277 |
| 128 | 393 | 3 / 124 / 0 | 125 | -0.354 |
| 100 | 283 | 3 / 234 / 0 | 235 | -0.414 |

(sigma = 1 - bytes(declined VM)/bytes(lever), spec tuning 5.2¶2; positive = declining saves bytes.) Including witnesses and the composed family the movers are 565; kept 545 / 543 / 538 / 533 / 523 at 16,384 / 8,192 / 4,096 / 2,048 / 1,024. The newly declined corpus movers are NOT timed by the bench (only the 21 patterns above were); their speed effect is unmeasured.

Does any budget separate? No. SLOWER and FASTER cells interleave on acells0: SLOWER at 101, 140, 180, 198, 243, 589, 4,521, 6,318, 7,434, 8,401; FASTER-only patterns at 23-107 (rev-end movers) and at 9,174 (`layered-k4`); the only budget above every SLOWER pattern that still keeps all FASTER is none, because the largest SLOWER (8,401) is below the largest FASTER-only (9,174) and a budget in [8,401, 9,173] declines nothing SLOWER. Best by cell count on this data (a reading of the table, not a pick): the plateau [589, 4,520] declines 6 SLOWER and loses 4 FASTER; the lowest corpus loss within it is 4,096 (3 newly declined movers, versus 7 at 1,024); the cell accounting for the largest SLOWER magnitudes (x22.6, x5.2, x4.5) is covered by any B <= 6,317. Declining reach-dense needs B <= 588 and declining every lever-arm SLOWER cell needs B <= 100, which also loses 19 FASTER cells (3 of the 8 rev-end patterns have acells0 above 100) and 235 corpus movers (table above).

## Not budget-addressable

Cells whose acells0 is below 1,024 (the smallest listed budget); each one-liner is from the emitted stamps only (`RX_ENGINE`/`RX_DFA_SCAN`/`RX_DFA_START`/`RX_DFA_MATCH`, run, same at 6a59f8296 and e49e31d23; twin = default `build/pcrec`).

1. `reach-dense` short x1.661 / large x1.791 (589): lever `dfa`, scan `unanchored`, start `end-minus-width`; twin `vm`, scan `unanchored`, start `end-minus-width`. Same scan and start; lever .c 19,844 B vs twin 23,008 B.
2. syntax `lka-neg` match x1.064-1.067 (216): lever (wrapped form) `dfa` scan `cover` start `attempt-start`; twin `vm` scan `rev-end` start `reverse-pass`.
3. syntax `lka-pos` large x1.145-1.180 (243): lever `dfa` `unanchored`/`end-minus-width`; twin `vm` `unanchored`/`end-minus-width`; same scan stamps. 
4. syntax `lka-pos` match x1.231-1.362 (198): lever `dfa` scan `empty`, match `nomatch`; twin `vm` scan `rev-end`.
5. syntax `lka-nonatomic` match x1.527-1.565 (140): lever `dfa` scan `rev-end` start `reverse-pass`; twin `vm` scan `rev-end` start `reverse-pass` (same scan stamp).
6. syntax `lkb-neg` large x1.421-1.425 (414): lever `dfa` `unanchored`/`end-minus-width`; twin `vm`, same scan and start.
7. utf8 `asr-lb-varwidth` large x21.8 (101): lever `dfa` `unanchored`/`end-minus-width`; twin `vm`, same scan and start; lever .c 21,027 B vs twin 28,835 B (the smaller lever artifact is the 21.8x SLOWER one).
8. utf8 `asr-lb-neg` large x1.416-1.438 (180): lever `dfa` `unanchored`/`end-minus-width`; twin `vm`, same scan and start.
9. `end-lb-c-z` large under `-fno-rev-end` x1.850 (95): that arm's artifact is `dfa` scan `unanchored` start `reverse-pass` (.c 43,559 B with comments); the twin is `vm` with `RX_ENGINE_SEL` `declined-nullable-default` and no DFA scan stamps; the lever's own artifact is `dfa` scan `rev-end` (FASTER x0.000).
The 10 cells: item 1 is two cells (short, large), items 2-8 are seven, item 9 is one.

In all but items 2, 4, 5 the lever and twin carry the same `RX_DFA_SCAN`/`RX_DFA_START` stamps, so the stamps alone do not show the difference; nothing further is claimed.

## Tune gates

Sources: `docs/spec/tuning.md` 5.2 and 5.4 (the table is pinned; the deny has "Dial: no cell", 2.57¶4; D206 addendum 2 defers the proposal) and the gate definitions and proposed parameters in `docs/design/opt_dial_design.md` section 3.1/3.2 (y = 5%, x1 = 1.10, x2 = 2.00; these are the design's proposed values). 5.2¶4 admits a penalty at its worst measured population. All figures below are run or hand-computed from the bench's medians; m = time(denied)/time(default) = twin/lever.

The deny `-fno-long-lookaround-dfa` as a size-end cell (denied = VM twin for all movers):

- Gate 1 (answer-changing): 2.57¶2 states it answer-identical. (spec read)
- Gate 2 (refusal set): under `--engine=dfa` a lookaround the lever hosts compiles; a pattern the budget declines refuses: `(?<=\p{L})x -e utf8 --engine=dfa --harness=product` prints "requires the VM engine, which --engine=dfa excludes", while its lever artifact without `--engine` is `vm` / `declined-lookaround-dfa` (RX_ENGINE_WHY "lookaround DFA: 16435 cells > budget 16384"). A dial cell that lowered the budget would move which patterns refuse under `--engine=dfa`; `(?<=ab{64})b*` under `--engine=dfa` compiles (`forced`) at 16,384. (run)
- Gate 3 (measured two-axis rate on a stated population): time is measured on 21 patterns (15 pinned, 6 scratch); the 520 corpus movers have size but no time. sigma (deny) = 1 - D/L: median -0.581 over the 520 movers (denying costs bytes; the lever artifact is a median 0.6325 of the default's), -0.218 over the 21 bench patterns; share of movers with sigma > 0.05: 3.1%. (run, rev9/rev10 tsv and `join.py`)
- Gate 4 (sign stable across workloads): no; the deny's m is below 1 (denying faster) in 15 of 44 bench cell-regimes and above in the rest, and within one pattern it reverses by regime (`grow-lb-a300`, `grow-lb-ab64`, `lka-pos`, `lkb-neg`, `lka-nonatomic`, `lka-neg`, `asr-lb-neg`, `asr-lb-varwidth`).
- Gate 5/6 (range; worst population): m ranges 0.044 (`grow-nlb-x300` large) to 229,400 (`end-nlb-c-z` large); m > 1.10 in 28 of 44 cells and m > 2.00 in 14 of 44. At x1 = 1.10 and x2 = 2.00 the worst population exceeds both.

A budget B at a rung (`gates.tsv`; "newly declined" = declined at B but not at 16,384; m over the newly declined bench cells; hand-read from `join.py` output):

| B | newly declined bench patterns | worst m | best m | cells m>1.10 / m>2.00 | corpus movers newly declined (sigma median) | sign reverses within |
|---|---|---|---|---|---|---|
| 9,173-8,401 | layered-k4 | 10.32 | 1.59 | 2 / 1 | 0 | none |
| 8,192 | alnum36, layered-k4 | 10.32 | 0.220 | 2 / 1 | 1 (+0.506) | none |
| 4,096 | a300, ab64, alnum36, nlb-x300, layered-k4 | 10.32 | 0.044 | 4 / 1 | 3 (+0.655) | a300, ab64 |
| 2,048 | same 5 | 10.32 | 0.044 | 4 / 1 | 4 (+0.581) | a300, ab64 |
| 1,024 | same 5 | 10.32 | 0.044 | 4 / 1 | 7 (+0.060) | a300, ab64 |
| 512 | + reach-dense | 10.32 | 0.044 | 4 / 1 | 17 (-0.241) | a300, ab64 |

Facts: every budget candidate below 16,384 newly declines `layered-k4` (m = 10.32 short, 1.59 large, so the decline is slower in that population) and so exceeds x2 = 2.00 at its worst population; no candidate has m <= 1.10 at its worst population. The sigma gate (y = 5%) on the newly declined corpus movers' median is met at 8,192, 4,096, 2,048 and 1,024 (+0.506 / +0.655 / +0.581 / +0.060) and not at 512 or below. Gate 3 holds on time only for the bench patterns; the corpus movers newly declined at each B (1 / 3 / 4 / 7 at 8,192 / 4,096 / 2,048 / 1,024) have no time measurement. The two gates read per cell are therefore not met together by any candidate on this data; no recommendation is made.

## STATE AT HANDOFF

- Branch lane/u3dial, report and evidence committed; rulings file `u3dial_rulings.md` was empty/absent of R-n at launch and re-read before this report: no R-n applied.
- RUN: counter build at 6a59f8296 (`patch_counter.py` applied, `make` rc 0), plain builds at 6a59f8296 and worktree e49e31d23, 21 patterns x (counter trace + 7 compile arms), the 4 syntax match forms, the 8 end-* under `-fno-rev-end`, the no-comments bytes, one `--engine=dfa` refusal check. All compile-side, under `scripts/boxlock run`, `nice`, watchdog; no timing run.
- HAND-WORKED: the budget tallies (from acells0 by rev10's verdict rule, since the budget is raise-only on the binary), the gate readings, the cell-class assignments (the bench's verdicts, not recomputed).
- GAP: counter patch fails at e49e31d23 (dfamemo.c `refused` line); not repaired. Ledger absolute bytes differ from this lane's `.c` bytes by an unexplained offset. Match-form rows' bytes columns show the unwrapped pattern's bytes. The corpus population's acells0 is rev10's (counter at 4a887001c), the bench cells' is the pin's; they agree on all 15 shared patterns.
- Owed: none.
