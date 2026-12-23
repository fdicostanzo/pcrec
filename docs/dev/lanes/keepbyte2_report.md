# Lane keepbyte2: KEEP (R-58) carried to code review and timing

## Summary

**KEEP is ready for the code review and the timing run.** Every red of the two cloud test runs is explained and cured on this branch. No stop number was reached: no mover outside the recount's lists, no byte moved with `--memfn=no-lone-byte`, no pattern newly refused. No floor is lower than on main.

Still running or queued: the cloud test on the final code, the cloud axes run on the commit before this lane, three jobs of this lane and four of lane keepbyte. See STATE AT HANDOFF.

No emitted C changed in this lane. The one kit edit touches the trace build's counters only.

## Reds and cures

**test-memfn-g2, presence family (`memfn/tests/run_g2_pres.sh`).** 69 of the 354 generated sites moved, the same 69 in each of the seven files. Each now tests one needed byte first: 26 tested it already, later, in the list of remaining bytes; 43 did not test it. In no case does the run's compared part already prove the byte. The cause is the new row alone: the same kit with the row's fact never set writes the seven old files byte for byte. Hashes re-pinned, cause beside them.

**test-memfn-g2, context family (`memfn/tests/run_g2_pctx.sh`).** The kit's SIMD run search serves a site only if the run is its one test. The new row adds a byte test in front of the run, so five sites (129, 166, 221, 301, 437) lost that search and four counts read 24 against a floor of 26. Now every run site with an odd id denies the new row. Four of the five sites are back: 28, no floor moved. Two floors are new: `g.run_nolone` counts the denying sites, `g.run_led` goes red if the new row dies (37 with it, 24 without, floor 33).

**What else in G2 reaches the older rows less** (all above their floors):

| count | main | now | floor |
|---|---:|---:|---:|
| presence: run part called, route P3 | 6,832 | 5,016 | 4,010 |
| presence: run part called, route P9 | 3,324 | 2,401 | 1,820 |
| presence: calls into the 16-byte search, layouts U / L / A | 186 / 85 / 180 | 173 / 82 / 165 | 163 / 75 / 158 |
| presence: the same, 32-byte | 113 / 80 / 522 | 105 / 78 / 470 | 100 / 72 / 455 |
| presence: sites with a SIMD run search | 23 | 21 | |
| context: runs with a SIMD search (`j.c_rung`) | 29 | 28 | 26 |

The first two fall because the byte test answers before the run is searched. The 16-byte and 32-byte rows are the first ones that a further row in front of the run would push under.

**For the reviewer:** a caller who turns SIMD on loses the SIMD run search wherever the new row leads a run. No corpus mover has one on main (0 of 29, 0 of 51 with `-fmemfn-simd=x86-64-v3`), so this shows only on generated sites.

**test-memfn-rows** (new in the second cloud run). Two causes:

- A real miscount in the kit. To fill `pres_lone`, the new row asks P2 whether it would have dropped the byte. That question was counted as a decision of P2, with no record behind it (152 against 114). It is now asked quietly, as P2 decides nothing there.
- Three witness signatures in `rows.tsv` named links that these patterns do not have: PL's gave the wrong member index, and P3 and P9 no longer decide the picked byte of `a.{1,5}z`, only its other one. They now name the links in the trace.

**test-gentimeout** (new in the second cloud run). `lone_byte.py` made temporary directories without setting pcrec's temp root. It now does, as its neighbours do.

**The first cloud run's other reds** (shards 3, 7, 10, 12, 13, 15): each suite was run here on this branch, all green; see Checks run.

**The two provisional floors** (`pres-set-lead`, default engine) are back at main's values, 6 and 3, not 1. The corpus gives 9 in byte mode and gave 2 under utf8. The pattern `(?:é.|ü.){2,5}((?i:cat))` is now a corpus row in `presence_deny.rxt`, expectations from libpcre2, which makes them 10 and 3. The corpus pins moved with it; nothing was lost.

**S288, S317, S458, S1097** still catch their fault. Each was planted by hand on a copy of this branch:

| row | suite | planted |
|---|---|---|
| S458 | test-prechecks | 5 failed |
| S1097 (the same edit) | test-cand-oracle | 8 failed |
| S288 | test-prechecks | 1 failed, its own row |
| S317 | test-prechecks | 24 failed |

**Not changed:** the PLACEHOLDER of PL in `row_floors.tsv` needs the full census, which that file reserves for main. `FLOOR_ROWS` (36) is a lower bound and still true.

## Movers

Main 5e979a56d against this branch, 6,262 corpus patterns. Main has had only documents since, so merging it moved no code.

| mode | moved | recount | newly refused | with the switch, differ from main |
|---|---:|---:|---:|---:|
| default | 29 | 29, the same | 0 | 0 |
| `-e utf8` | 51 | 51, the same | 0 | 0 |
| `--engine=vm` | 0 | 0 | 0 | 0 |
| `--engine=dfa` | 27 | none given; all are in the 29 | 0 | 0 |
| `--engine=vm -fprefilter` | 23 | 23, the same | 0 | 0 |

Lane keepbyte's job cmpK ended `DONE bad 0`: the built row and the design's prototype give the same C in eight settings.

## Checks run

On this branch, by hand unless the table says otherwise:

| check | result |
|---|---|
| `run_g2_pres.sh` | 9,093,225 passed, 0 failed |
| `run_g2_pctx.sh` | 1,075,747 passed, 0 failed; 774 floors held |
| test-memfn-rows | 280 and 119 passed, 0 failed |
| test-memfn-finder | 28,981 passed, 0 failed |
| test-prechecks | 404 passed, 0 failed |
| test-encoding-checks | 14 passed, 0 failed |
| test-memfn-reach | 22 passed, 0 failed |
| test-cand-oracle, test-cloud-population, test-gentimeout | green |
| `presence_deny.rxt`, default and each switch; `--engine=dfa` | 0 failures; no undocumented refusal |
| strict, sabotage anchors, reach-arm lint, CLAUDE.md sizes | green |
| shard tables regenerated (mech, axes) | no change |
| queue jobs cregcand, prech, reach (b67f31dc5) | green |
| queue job finrows (b67f31dc5) | red, the three signatures and the miscount above; cured here |

**Not checked here:** the rest of test-memfn-g2, the growth and price table (k5P), the nine new plants S4857-S4865 (their reach lines hold; none has been run planted), the full `make test` on the final code. All are owed below.

`summary_lint.py --drift` names two summaries (checkers_lookaround, search_kit). This lane changed none of the files it cites for them.

## STATE AT HANDOFF

Rulings file: NOTE-1 applied, the last entry. Branch lane/keepbyte2, main a10e87d3b merged. Code final at 6743d1bb3; the commits after it are this report and evidence.

owed: keepbyte2-b202612221145213211194.g2 keepbyte2-b202612221145213211772.mechg2 keepbyte2-b202612221145223212370.floors

| run | on | what to read |
|---|---|---|
| `...211194.g2` | 6743d1bb3 | test-memfn-g2, whole section, green |
| `...211772.mechg2` | 6743d1bb3 | 14 rows, all DETECTED: the G2 rows that read the edited files, and S288, S317, S458, S1097 |
| `...212370.floors` | 6743d1bb3 | `pres-set-lead` default 10 byte and 3 utf8; `lone-byte` default 29 and 51; both 0 under the VM apart from pres-set-lead's own 11 and 3 or more |
| cloud test `keepbyte2b`, owner main | 6743d1bb3 | the whole `make test` |
| cloud axes 51094667321 | decceeeb1 | still running, 2 of 21 jobs done at 11:46. The emitted C is the same as here; its two set-lead floors were 1 |
| keepbyte's `k5P`, `measure`, `armfloors`, `mech` | the prototype; b67f31dc5 | price, growth and answers; the other presence switches' floors; the arm floors; S4857-S4865 and the older presence rows |

If `measure` shows another presence switch under its floor, restore it with a witness, as here.

Next, both main's: the code review and `keepbyte_evidence/keep_timing.py`.
