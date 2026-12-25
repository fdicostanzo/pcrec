# pairprice: PAIR, a pair of bytes is priced as two searches (R-60, D221)

## Summary

**PAIR is built as the design says, and it changes no answer.** Branch `lane/pairprice`, cut from main 00e0ba799.

- **Movers, recounted on today's tree before building:** 13 byte-mode patterns, the design's list name for name. In utf8 with table (b) 13, where the design has 12: the extra one, `(?:é.|ü.){2,5}((?i:cat))`, is a corpus row KEEP added after the design's count. Without rates, 0. No stop number was reached.
- **The switch gives the old C back:** `--memfn=no-pair-price` against main moves 0 of 6,405 patterns, in 11 builds of options (byte and utf8, with and without rates, default and forced VM, SIMD).
- **Compiling got cheaper, not dearer.** The first build cost up to x1.127. The kit's member count and rate sum now read only the set's members, and the eleven everyday patterns run at x0.62 to x0.99 of main.
- **Answers:** 329 moved patterns against libpcre2, 1.6 million searches, 0 differences. No moved pattern grows faster than before on 836 texts.
- **The timing job is ready and not queued.** By instruction counts its verdict is GO, plus two named cells above x1.65 that go to the owner whatever the clock says (below).

**For main to decide or know**

1. The owner's rule on named cells will fire: `a[\18]b` on C source counts x2.45 and `(ab|cd)e` on text full of `e~` counts x106. The second is a crafted text of nothing but the new byte.
2. The full encoding sweep (`ENC_MAX_BLOCKS=0`, opt-in) is red on main 00e0ba799 with seven failures, one of them the comparison itself crashing. It has the same seven here. So the both-encodings comparison ran on its normal slice only.
3. [KIT-DENY-CLASS] fires: this is another deny row of the kit.

## What was built

**The rule.** `kit_find_cost` (`memfn/src/kit_pos.c`): summed rate times the number of members. Asked by the run's scan position, the position ranked after it, the byte that may lead the run, and the window's stop. pcrec's own estimate, `pcrec_find_pos_mass`, takes the same price as an argument. Densities keep the plain sum.

**The switch.** `pair-price` in `memfn/src/options.def`. pcrec asks the kit through the new `mf_opt_denied` once per compile attempt; reading the price before it was asked is an internal error, not a default. `MF_CLASS_V` is 13. No abi event.

**Not built (D77):** the cost of the search that will really run, for three bytes or more. Its trigger is a real pattern whose window stops on a class beside a single byte.

**Spec:** findings.md §4, tuning.md §2.27, §2.28, §2.40 and the new §2.60, match_api.md §6.3.7, registry.md §6 (floor 19).

**What moved in the reds table**

| suite | what was red | cure |
|---|---|---|
| run_prechecks | `(ab\|cd)e` scans `@2` | new value; added `e(?i:t)(\d+)y`, both with and without the switch |
| run_encoding_checks | the "run pick position" witnesses no longer differ by encoding | same patterns with `Q`/`q`, a pair rare enough to win at double price |
| the same, "5 pairs" | read and named: `\b` (twice), `\B`, `(?<=a)(b)\1x`, `(?i)(?<=ab)(b)\1x`. All are listed exceptions, printed only because the list did not match | two expired rows retired: `(?:ab\b\|ad\b)` and `ab\|abc\|ad` are now one text in both encodings |
| test-memfn-rows | a plant's anchor | moved |
| test-memfn-reach (not in the design) | KEEP's row `(?i:t)e +y`: only the lone test keeps `y` now, as the design foresaw | now a text row, both ways |
| test-memfn-g2 (not in the design) | the reference decision had the old rule; 7 site files moved; four floors 24 < 26 | the reference states the price itself and agrees on every site; files re-pinned (2 of 354 sites moved, and a kit that never prices writes the old seven); odd-numbered context sites deny the price, so no floor was lowered |

**Compile cost,** `instructions:u`, against main:

| pattern | byte | utf8 |
|---|---:|---:|
| `foo` | x0.742 | x0.807 |
| `foo\d*,` | x0.701 | x0.725 |
| `\d+` | x0.897 | x0.897 |
| `(\d+)-(\d+)` | x0.840 | x0.840 |
| `[\w.]+@[\w.]+\.com` | x0.817 | x0.799 |
| `user=[a-z]+;host=[a-z]+` | x0.652 | x0.649 |
| `(?:GET\|POST) /[^ ]* HTTP` | x0.795 | x0.794 |
| `hello world foo bar` | x0.621 | x0.686 |
| `(a)\1b` | x0.990 | x0.991 |
| `<[^>]+>` | x0.889 | x0.851 |
| `(?m)^a` | x0.980 | x0.975 |

**Timing.** `docs/dev/lanes/pairprice_evidence/pair_timing_job.sh`, a queue job. 708 cells asked, 273 whose C moves: 9 named, 225 of the 660 caseless searches, 39 byte movers on three files. Verdict table, protocol and null rule are the design's; the 1.65 rule is added as D221 addendum 1 words it. The raw table is written beside the script. Counted ratios, committed before any timing:

| cells | n | mean | faster | slower | worst |
|---|---:|---:|---:|---:|---:|
| byte movers | 39 | x0.695 | 26 | 6 | x2.45 |
| caseless searches, table (b) | 225 | x0.761 | 145 | 60 | x4.05 |

| named cell | counted |
|---|---:|
| `(ab\|cd)e`: English, C source, random printable | x0.96, x0.92, x0.34 |
| `(ab\|cd)e`: `e~`, `c~` | x105.7, x0.003 |
| `a[\18]b`, C source | x2.45 |
| `(?i)ab(?-i:c)`: English, C source | x1.51, x1.36 |
| `(?:x(?<=ax)\|y)cd`, English | x1.10 |

The drill gives the expected verdict on 35 constructed outcomes, and the `--run` path was exercised three times with constructed readings in place of the clock.

**Other lanes' files:** `scripts/emit_sweep.py` (the switch's arm and floors). Nothing else of armbase's or landstack6's.

## Checks run

Direct exit codes, all 0: make strict; test-memfn-rank, -finder, -stamps, -forms, -deleg, -rows, -reach, -arch, -link, -arms, -manifest, -g2; test-cand-oracle, -registry, -codegen, -prefilter-collapse, -fallback-table, -rxtsource, -doc-lint, -spec-history, -cloud-population; run_prechecks, run_encoding_checks, run_offset_skip, run_facts_checks, run_landmark_walk, run_startset_checks, run_dfa_stamps; m6read_check_sab_anchors.py; check_sab_reach_arms.py. `presence_deny.rxt` has three new patterns; run_axes on it shows 0 undocumented refusals (its floor messages are for a whole-corpus run).

`tests/litscan/pair_price.py` is the new check, run by test-memfn-reach: one row per place that prices a position, both ways of the switch, and counted loads. Main's compiler fails 16 of its rows.

| plant | caught by |
|---|---|
| S5201 the run's scan position unpriced | `(ab\|cd)e` reads `@0` |
| S5202 the next-ranked position unpriced | `et(?i:z)[^c]*j` is refused: a position ranked twice |
| S5203 the lead unpriced | `at (?i:z)[^c]*j` under `no-lone-byte`: no early test of `j` |
| S5204 the window's stop unpriced | `[0-9]e`: no search for `e` |
| S5205 pcrec's estimate unpriced | `e(?i:t)(\d+)y`: REQ_BYTE 121 |
| S5206 the estimate ignores the switch | the same with the switch: 101 |
| S5207 the kit ignores the switch | six rows of the check |

All seven run once from a commit, DETECTED by pair_price.py's own lines; none is unreached. The design allowed two to be.

Re-anchored or re-aimed and run again, all DETECTED: S458, S461, S1097, S294, S329, S1095, S3006, S3009, S3042, S3413, S4535, S4889. S3042 and S3413 have only the `codegen` arm (K225), so I ran their detector by hand on the planted compilers: 3 and 2 failures of its own, 0 on the clean one.

## STATE AT HANDOFF

- Everything is committed; nothing runs on the box.
- Not done: the timing run (main's window). `make test` was not run here; the cloud run does it.
- Floors of the switch's arm: 16 byte and 14 byte forced VM (the 13 and 11 movers, plus the three patterns added to `presence_deny.rxt`), 0 in utf8. Counted by single compiles; the cloud axes run is their first full measurement.
- `look_locate.md`'s status lines and `docs/summary/` are left to the landing.
- Cloud runs, dispatched as the last act at this commit: `cloud/main/KIND/pairprice` for test, axes, recidentity and growth, and `mechrows` over the seven new and twelve re-aimed rows. No verdict was read.
