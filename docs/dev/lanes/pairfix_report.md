# pairfix: the fixes of review r313 on PAIR

## Summary

**The one bad finding is gone: ` *(?i:g)e +(?i:e)c(?:(\w+)\1)?` is linear again.** On spaces then `ecx` it makes 12,308, 24,598 and 49,176 loads at 4, 8 and 16 KiB. Before the fix it made 8.4, 33.6 and 134.3 million. The price of a pair no longer chooses WHICH run of bytes is stated; it still chooses the position inside the run, the lead and the window's stop.

- **Every finding the rulings give to this lane is done** (F1, F2's text, F4 to F12, F14, F16 to F20). Main c59d0da86 is merged.
- **The switch gives main's code back.** `--memfn=no-pair-price` moves 0 of 6,440 patterns in each of 16 arms, and 0 of 5,879 `--emit-facts` listings.
- **No answer differs from libpcre2.** Every mover of 12 arms, at every start offset: 1,740,603 cells, and every pattern matched in at least one subject.
- **Movers now:** byte 15, byte forced VM 13, utf8 0 and 0. Three of each are PAIR's own test patterns. `(dog|cat|bird|fish)` is the only pattern that stopped moving.
- **test-memfn-simdfloor is green, with lower floors.** Nine corpus patterns lose their vector function on purpose; F1 brought none back.
- **The timing job is ready and not queued.** Its frozen verdict table is untouched.

## What was built

**F1.** `rn_pos_row` in `src/facts/req.c` prices a position at 1, so the run choice reads the summed rate as `tuning.md` §2.28¶4 says. The design's sentence is struck with its reason. New rows in `tests/litscan/pair_price.py`: `(?i:z)ee.*qq(?i:e)` states `zee` with the switch and without, and the witness's loads at three sizes. On the compiler before the fix both go red.

**F5.** The kit hands out the price through `mf_pair_price(opts)`, 2 or 1. The number stands once, in `memfn/src/kit_pos.c`. `mf_opt_denied` is gone.

**F14.** The window's candidate list holds each position's cost, so the stop's rule prices nothing itself. The trace field `mass=` of those records is `cost=`.

**The other findings**

| finding | what was done |
|---|---|
| F2 | `tuning.md` §2.60¶4 names the switch for callers that build with `-fmemfn-simd`; the comment in `vrun.c` |
| F4 | the two utf8 cells are held to an exact 0 in `scripts/emit_sweep.py`; byte floors 15 and 13 |
| F6 | `[jqz]vve\d*X`: three members cost three times, REQ_BYTE 118 |
| F7 | row S5202 also runs the finder check, which compares the order and not only a refusal |
| F8 | said in `run_encoding_checks.sh` and `d3_floor.tsv` |
| F9, F11 | §2.60 and its table row: the stamps the window's stop can move; the figures, with what they hold for |
| F10 | "cheaper to search for" at every place that said "rarer" |
| F12 | `findings.md` §4: a row for the window's stop, and one for the run choice |
| F16 | one line in the kit's journal |
| F20 | two sentences in the design's timing protocol |

**The timing script (F17 to F19).** Each run writes its own file with the commit, the compiler's hash, the load, both readings of a cell read twice, the noise result and the verdict. A file that holds a verdict refuses later runs. `counted.tsv` carries a hash of each cell's two C texts, and other code voids the run. Printed and never judged: load and null cells at the end, timed over counted, and whether a row-4 stop was counted within 1% of 1.

**The counts again** (270 cells; no ratio moved by more than 0.2%):

| cells | n | mean | faster | slower | worst |
|---|---|---|---|---|---|
| byte movers on three files | 36 | x0.674 | 26 | 7 | x2.45 |
| caseless searches, table (b) | 225 | x0.761 | 149 | 62 | x4.05 |

Faster and slower mean by more than 2%.

| named cell | counted |
|---|---|
| `(ab\|cd)e`: English, C source, random printable | x0.96, x0.92, x0.34 |
| `(ab\|cd)e`: `e~`, `c~` | x105.7, x0.003 |
| `a[\18]b`, C source | x2.45 |
| `(?i)ab(?-i:c)`: English, C source | x1.51, x1.36 |
| `(?:x(?<=ax)\|y)cd`, English | x1.10 |

**The vector floor.** Each cell below had a vector function with the switch and has none now: the search is a `memchr` for one byte. It is the same 18 cells at `x86-64` and at `x86-64-v3`, 16 of them from main's corpus.

| pattern | default engine | forced VM |
|---|---|---|
| `(?:cat\|bat)(?<=[cb]at\|a{1,3}t)s` | lost | lost |
| `(?:x(?<=ax)\|y)cd` | lost | lost |
| `(a(?i)b)c` | lost | lost |
| `(a(b\|c)(d\|e))` | lost | lost |
| `(ab\|ac){2,4}` | lost | lost |
| `(ab\|ac){2,4}?` | lost | lost |
| `a{2,4}(?:bb\|c)` | lost | lost |
| `(?<=foo)(?i)bar` | same | lost |
| `[0-9]*aa[bc]` | same | lost |
| `(?i)ab(?-i:c)` (PAIR's own) | lost | lost |

Three kinds of site lost their last corpus witness. Each has a named one with a rare pair now, and the check also reads its stamps:

| kind | witness |
|---|---|
| DFA, a run in front of an offset set | `e{2,4}(?:zz\|x)` |
| VM with a DFA in front, the same | `(ex\|ez){2,4}` |
| VM, a run that starts before the match | `(?<=foo)(?i)qar` |

| floor | before | now, as measured |
|---|---|---|
| `x86-64` movers | 74 | 66 |
| `x86-64-v3` movers | 105 | 98 |
| (b) cells | 179 | 164 |
| C9 cells | 1,253 | 1,148 |

**One more red, not in the review:** test-memfn-manifest. It compiles every n-th corpus pattern, and PAIR's three new patterns moved the sample off its only landmark walk. `\w+@\w+` is a fixed witness now, as two other kinds already have.

## Checks run

All on this branch, all green at the end.

- **Compiler:** `make strict`; test-memfn-manifest (red once, see above; its check re-run green), -link, -stamps, -deleg, -arch, -forms, -targets, -guarded, -d27region, -d27frame, -rank, -finder, -reach, -g2, -g2n, -rows, -arms, -simdfloor.
- **Suites:** test-cand-oracle, -registry, -codegen, -prefilter-collapse, -rxtsource, -doc-lint, -spec-history, -plan-lint, -cloud-population.
- **Scripts:** run_prechecks, run_encoding_checks, run_dfa_stamps, run_offset_skip, run_landmark_walk, run_startset_checks, run_expansion_diff; the decider census.
- **Identity** against main c59d0da86, `--memfn=no-pair-price`: byte and utf8, default and forced VM, with and without rates, three SIMD arms, no captures, the prefilter under the VM: 0 patterns move in 16 arms. `--emit-facts=byte,utf8`: 0 of 5,879.
- **Answers** against libpcre2 at every start offset, in main's compiler, this one, and this one with the switch: 149 pattern and arm pairs, 0 differences.
- **Timing script:** drill, count, dry run from another directory (no hash moved), and the run itself with made-up readings, to exercise the record. Nothing was timed.

**Sabotage rows,** each run once from a commit, every one DETECTED, none by `codegen`:

| row | plant | arm |
|---|---|---|
| S5236 (new) | the run choice is priced | memfnreach |
| S5237 (new) | three members priced as two | memfnreach |
| S5202 | the next-ranked position unpriced | memfnreach, memfnfinder |
| S5204, S5206, S5207 (new anchors) | the window's stop; the estimate's switch; the kit's switch | memfnreach |
| S5201, S5203, S5205 (unchanged) | the scan position; the lead; the estimate | memfnreach |
| S4889 (new text) | a position ranked again on every ask | resource |

## STATE AT HANDOFF

- Branch `lane/pairfix`, main c59d0da86 merged. Main has moved since; the count files (`cloud_mech_shards.tsv`, `d3_census.tsv`, `d3_floor.tsv`, `run_rxtsource_tests.sh`, `manifest_s2_vm_forced.tsv`) will need `scripts/regen_pins.py` and the shard planner again at landing.
- `pairfix_rulings.md` was empty at every read: no entry applied.
- The cloud runs (test, axes, recidentity, growth, asan, mechrows) are dispatched at the final sha as the last act. Their verdicts are not read here.
- **Not done:** the timing run (main starts it, in a cleared window). By the counts its verdict reads "8 GO; OWNER 2 named cells above x1.65": those are F3's two cells, `(ab|cd)e` on `e~` and `a[\18]b` on C source. A new commit that changes the C of a timed cell needs `--count` first.
- **Not done:** the C9 and (b) figures are measured on this box for amd64 only; the arm64 floors are not touched.
- Drift that is not all mine: `docs/summary/search_kit.md` is marked stale by `look_locate.md` (PAIR) and by main's `requests.md`; `captures_tdfa`, `checkers_lookaround` and `pred_mapping` by main's own changes. No summary was edited.
- Ids left free: S5238 to S5240.
