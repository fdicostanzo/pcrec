# Lane keepbyte: KEEP (R-58), a needed byte's early test stays unless something implies it

## Summary

**Built, both halves, with its cures, tests, plants, spec and switch. NOT YET VALIDATED: no suite has run on it.** The queue was held by other lanes; every run is queued on a frozen commit (keys in STATE AT HANDOFF). A fresh lane reads them, cures what is red and delivers.

The recount on main gives exactly the design's numbers. Nothing measured so far comes near a stop number.

## Recount on main

Main 5e979a56d against the same tree with the design's `keep_row.diff`, 6,262 corpus patterns, 0 newly refused, 0 exit codes changed:

| mode | movers | design |
|---|---:|---:|
| byte | 29 (28 lone tests, 1 in front of the run) | 29 |
| utf8, no rates | 51 (21, 30) | 51 |
| utf8, table (b) | 25 (24, 1) | 25 |
| forced VM: byte; utf8 (b) | 0; 0 | 0 |
| forced VM with a prefilter: byte; utf8 (b) | 23; 22 | 23; 22 |
| `-fno-req-handoff` | 23 | not given |

No difference to explain. These are the movers of the PROTOTYPE's build; that the built row gives the same C is job cmpK, owed.

## What was built

- **Kit** (`memfn/src/finder.c`): PRES row `PL` between P0 and P2, its deny `lone-byte` in `options.def`. One statement of the bytes a run proves (`held`), read by the row and by the coverage rule that was there. `mf_class.pres_lone`, last field, `MF_CLASS_V` 12; the text at `mf_link` corrected.
- **pcrec** (`src/gen/emit_dfa.c`): PRESENCE row `lone-test` after `dominated`; it reads that field alone. FIRST's `handoff` declines on it. `REQ_WHY` stays `"emitted"`: no new stamp value, no abi event.
- **Switch** `--memfn=no-lone-byte` at every site the design lists.
- **Spec:** tuning.md §2.29, §2.40, §2.41, new §2.59 and its lines in the two summary tables; match_api.md §6.3.7; registry.md §6 (floor 18); findings.md §4 (not in the design's list: its table said rates alone decide the lead); CHANGELOG.
- **Test** `tests/litscan/lone_byte.py`, run by test-memfn-reach: 9 cost rows by counted loads, 12 rows on the emitted text.
- **K199's entry** says what changes. It stays open: its own text is linear now; with one `d` at the end of the text it is quadratic again, and only the rarest needed byte is tested.

**Different from the design, for the reviewer:**

1. `(?<=key=)[a-z ]*,` cannot show the plant "the row never applies" by loads: a DFA scan reads each byte once, as the `memchr` does (4,096 against 4,095 loads). It is checked on the emitted text; K199's pattern and `(?m)^ab*c` carry the loads.
2. `(?i:t)e +y` and `(?<=id=)[a-z ]*,` do not move today: an older row tests their byte until PAIR and SPAN land. They are in the test as controls that must read the same with and without the switch.
3. run_encoding_checks compares a pair without its lone tests only where the switch turns the one-sided `emitted` into `dominated`, so a handoff lost for another reason stays a finding.

## Movers

See the recount. Under the switch: owed (cmpK, over 8 settings, each also with `no-fd-pres-g1`).

## Checks run

| check | result |
|---|---|
| build | no warning |
| `lone_byte.py` on the row | 21 rows, 0 failed; on main, before the row, 18 of its rows fail |
| K199's text, loads at 2, 4, 8 KiB | 2,044 / 4,095 / 8,190; with the switch 1.5 / 6.0 / 23.9 million |
| the byte outside the tested stretch (r280 F2), utf8 | 2,028 / 4,082 / 8,190; with the switch 1.8 / 7.4 / 29.7 million |
| price, `foo\d*,`: a match every 7 bytes; one `,` at the end | x1.35; x2.00 loads |
| counted instructions, 213 timing cells | the design's named ratios again; worst named `q=[^&]*&` on English x1.642 |
| kit trace by hand, 10 PRES fixtures and the new site `pre-two` | each decided by the row its name says |
| 9 plants S4857-S4865 | each reaches its site on the clean tree; **none has been run planted** |
| shard tables (mech 1,860 ids, axes 134 jobs), sabotage anchors, reach-arm lint, staged checks | green |

**Not checked:** answers, growth, the full price table, every suite, strict, mech. The order in the brief (suites before any cure) is kept by the frozen commits: c29e6778f is the row without cures.

**Timing:** `keepbyte_evidence/keep_timing.py`, ready and not queued. Files are held to the design's hashes, the counted ratios are fixed in `counted.tsv`, the verdict is the design's table; on the counts it gives row 7, GO. One cell is near its limit: `q=[^&]*&` on English is counted at x1.642 and the table sends anything above x1.65 to the owner, so a noisy reading can do that.

## STATE AT HANDOFF

Rulings file: empty, none applied. Branch lane/keepbyte, main 2ef35f799 or later merged. subsetwide and altboundfix had not landed: merge again, then regenerate the shard tables (`bash tests/ci/cloud_reweight.sh mech`, the same with `axes`).

**OWED, queue owner `keepbyte`:**

| key ending | on | what to read |
|---|---|---|
| `b202612221009123623997.cmpK` | c29e6778f's build | built row against `keep_row.diff`, and the switch against main; must end `DONE bad 0`. Log: scratch `logs/cmpK.log` |
| `b202612221005462745309.k5P` | the prototype | price, growth, answers. Log: `logs/k5P.log`. Run `k5k.py K` too if cmpK is not 0 |
| `b202612221009273701152.finder`, `b202612221009273702196.regcand` | c29e6778f, no cures | the red list; expected reds are the design's |
| `b20261222101757983385.measure` | b67f31dc5 | counts for the floors, below |
| `...758984037.armfloors`, `...758984717.finrows`, `...758985373.cregcand`, `...758986047.prech`, `...758986709.reach`, `...758987437.g2`, `...759988159.mech`, `...759988917.strict` | b67f31dc5, with cures | verdicts |
| cloud run, kinds test and axes, asked of main | c29e6778f | red list of step 3 |

b67f31dc5 has the same compiler as the tip; later commits are docs, evidence and a merge of main's docs.

**Then, in this order:**

1. Two floors are PROVISIONAL at 1: `pres-set-lead` c-default, byte and utf8, in `scripts/emit_sweep.py` and `tests/axes/memfn_arm.py`. Pin them from `measure`, and check the other presence switches' floors there.
2. S288, S317, S458, S1097: S288 has a switched detector row and reach line already; the rest from `mech`.
3. Rerun everything on the final commit, cloud test and axes included (ask main). `row_floors.tsv` has PLACEHOLDER for PL in both columns, as the file's rule asks until a census; `run_g2.sh` `FLOOR_ROWS` (36, a lower bound) is not raised.
4. Copy the results into `keepbyte_evidence/results.txt`, then `scripts/lanecheck` and the delivery message.
