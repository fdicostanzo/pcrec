# CONTRACT: critic round k195-code

## Findings

Every finding is NEW in SUBJECT (BASE behaves as the spec says) unless marked. Helpers in `R/CONTRACT/`: `cnt.py` (patches counters into the emitted `rx_search_bounded`), `m.c`, `buf2.c`.

### CONTRACT-1 CONFIRMED, doc (contract sentence false), effort S: the uncharged attempts are NOT "at most a small multiple of the subject's length"
- docs/spec/limits.md 3.1¶3 (new): the attempts "run on an allowance of their own, at most a small multiple of the subject's length, and charge neither budget". True of ONE attempt; the total over a call is quadratic, because each prefilter call opens a new allowance of up to n steps and n work units.
- Run: `a(?>(?:b|a)*?c)c|b(?>a|a[ab]*)c`, `--features all --step-budget=100000 --work-budget=100000 -fno-tiered-entry`, subject `(ab)^(n/2) c`, counters patched into the emitted C (steps+work):

  | n | named attempts | charged | uncharged | rc |
  |---|---|---|---|---|
  | 1000 | 482 | 964 | 311,039 | 0 |
  | 2000 | 982 | 1,964 | 1,288,373 | 0 |
  | 8000 | 3,982 | 7,964 | 21,152,373 | 0 |

  At 40,000 (default budgets): 39,964 charged, 532,427,039 uncharged = 13,300 subject lengths. The expensive starts (`a`) are ones the prefilter skips, so BASE never attempts them.
- Sentences this makes false or incomplete:
  - match_api.md 4¶4: "The `_in` entries ... are bounded by one budget; a caller needing a hard bound on one call's work uses `_in`". One call now does VM work (steps and work units) that no budget sees. BASE's uncharged part was only DFA reading.
  - match_api.md 4¶4 "may spend up to twice", 10.9¶11, 10.9¶14 and limits.md 3.2¶4 ("wasted fast attempt is bounded by the STEP and WORK budgets"): same omission.
  - tuning.md 2.35¶3 "The step and work budgets are shared across a call's attempts and only attempts charge them": some attempts do not.
- Expected: say per attempt, and that the total is bounded by what the prefilter calls read, not by a multiple of n; add the exception to 4¶4.
- For COST: same pattern at default budgets, `kit.py cost`: n=20,001 base 2,802 M, subject 5,926 M; n=80,001 44.8 G / 94.9 G; n=160,001 179 G / 380 G instructions. x2.12, still quadratic. The architecture.md gate says "NO EXISTING REGEX GETS SLOWER".

### CONTRACT-2 CONFIRMED, design + doc, effort S-M: the part-layout table counts one caller of the prefilter where there are now two, and refuses the caller's request for it
- The emitted `rx_search_bounded` calls `rx_prefilter`, but it is not in the entry table (src/gen/entries.c), whose edges "`callers(part)` counts the distinct FUNCTIONS holding a call site to it" (src/gen/part_layout.c:382) reads.
- Run on SUBJECT: `pcrec --features all --part-layout=prefilter:shared -p rx --pattern '(?>a|ab)c'` gives `RX_PART_LAYOUT "prefilter=shared/held"`; `--emit-facts` prints `prefilter  prefilter  1  R3  yes  P3 single-caller`. `prefilter:inline` is `inline/held` too. The artifact has two calling functions (`rx_search_run`, `rx_search_bounded`), so by tuning.md 2.51¶5 P3 (`callers(part)` = 1) must not fire and the request should be honoured.
- False sentence: tuning.md 2.51¶5c "the VM hybrid's prefilter has 2 callers at `--vm-entry-shape` rung `inline` and 1 at `forward`, `shared` and `plain`"; also facts_listing.md 4.4¶2 `callers`.
- Fix: declare the bounded search as an owned function of the entry table with an edge to `prefilter` (when bounded), or rule it outside and say so in 2.51¶5c. tests/compound/entry_ranks.tsv then needs its edge.

### CONTRACT-3 CONFIRMED, answer/doc, effort S: `rx_search_in` with buffers smaller than the default stops honouring the caller's capacity
- emit_vm.c `vm_emit_search_bounded` (`own`) and the `fits` test: on a single-tier artifact whose default pair fits the fast tier, caller buffers at or below the default are replaced by the function's own `storage` at DEFAULT capacity.
- Run: `(?>x|xy)z[^!]*!|q(?:a|ab)(?:c|bcd|k)(?:f|fg|fgh)(?:h|hh)?+(?:i|ii)w`, `rx_search_in` with nframes=2, ntrail=2 (buf2.c). Subject `xyz`*400 + `!qabcdfghiiw!`: BASE -3, SUBJECT 1. The same subject with `xyz`*5: -3 in both. nframes=3 the same.
- So the answer moves only from give-up to match (allowed by 2.35¶3), but the ceiling a caller set now depends on how much the prefilter re-read. match_api.md 10.2¶3 (the counts are CAPACITIES) and 4¶3 (the code "covers a caller-supplied buffer") say otherwise, and 2.35¶2a does not mention it.
- Fix: hand over the caller's counts with the function's own arrays (`nframes = run->resume_cap`), which keeps the reason in the source comment (dead stores) and the ceiling.

### CONTRACT-4 CONFIRMED, doc, effort S: stack need grew and no sentence says so
- `gcc -O2 -fstack-usage`, SUBJECT vs BASE:

  | pattern | new `rx_search_bounded` | `rx_search_run` | `rx_search_in` |
  |---|---|---|---|
  | `(?>a\|ab)*c` (tiered) | 320 | 176 -> 224 | 128 -> 128 |
  | `(?>x\|xy)(a\|b){8 groups}z` (own storage) | 784 | 208 -> 256 | 592 -> 592 |

  The own storage is bounded by `VM_FAST_TIER_BYTES` = 3,072 bytes.
- match_api.md 10.7¶3: a caller with static buffers "keeps its stack small, and pays nothing". It now pays a second set of default arrays (up to 3 KB) below an entry frame that already holds one. match_api.md 5.3¶7 and limits.md 5¶2-¶4 add up the entry frame and the deep function only; the measured specimen `^(a(?1)?b)$` has no prefilter, so its numbers stand, but the rule omits the extra frame. One sentence in each settles it.

### CONTRACT-5 CONFIRMED, maintenance, effort XS: `make test` is red in SUBJECT and in the merge: eight sabotage rows are in no cloud shard
- In `R/merged`: `bash tests/ci/cloud_mech_check.sh tests/ci/cloud_mech_shards.tsv` prints `DROPPED (in no shard): S4805` through `S4812`. SUBJECT: 1,847 rows on disk, 1,839 in the table; merged 1,853 / 1,845; BASE 1,839 / 1,839.
- `tests/ci/cloud_population.sh` (a TEST_SECTIONS member) runs this check. The lane updated the axes shard table but not this one. main regenerated the table meanwhile, so regenerate AFTER the merge: `make cloud-reweight KIND=mech`.

### CONTRACT-6 CONFIRMED, doc (emitted text), effort XS: the emitted comment states the wrong threshold
- emit_vm.c `vm_emit_search_bounded` emits (seen with `-fcomments`) "The rest of a search whose prefilter calls have read the subject once over". The test emitted beside it is `reread / 16 > subject_length`: sixteen times over, and what is summed is only the part past each answer.
- The function's own header has a second false sentence: "So the calls together read no more than the subject and what the attempts cost" and "any constant bounds the search". An attempt stopped by frame storage leaves `owed` unpaid and asks again; tuning.md 2.35¶2a itself names that case as still quadratic.

### CONTRACT-7 CONFIRMED, doc, effort S: sentences about the `clamped` row are now false
- "the retry re-seeds after every failed attempt": match_api.md 6.3.5¶7 (`"clamped"`), tuning.md 2.35¶1 row 2, and the `--list-axes` description (emit_dfa.c RETRY rows). Past the threshold it attempts the following starts without asking.
- Row 2's reason, "a step block would add attempts that retry skips, so an answer could become a give-up", now reads as contradicted by the bound, which adds exactly such attempts and avoids the give-up by the allowance. One clause fixes it.
- match_api.md 6.3.5¶8: an `adaptive*` artifact "runs a subset of the attempts the non-adaptive retry runs". A start whose paid attempt was stopped is attempted again after the prefilter names it, so a start can be attempted twice.
- tuning.md 2.35¶2a "adds up what each call after the first read": on a `rev-end` prefilter the report is the constant `subject_length` (`(?>a|ab)c$`, `(?>x|xy)[^,]*z$`: `capture_spans[1][0] = (ptrdiff_t)subject_length`), an upper bound, not what was read. Effect on cost: COST.

### CONTRACT-8 design, effort S (text) / M (unlock): the change is another member of register row 22's family and the register does not say so
- architecture.md row 22: "One declared rule for the asking CADENCE, 'at this hit, ask the site, or run the next attempts unasked?'", four members listed. `owed` answers that same question for the hybrid retry, beside `adaptive-dense`'s step block on the same loop. The lane edited row 21 only (that sentence is right: the bound is a sum, not a kept hit).
- Two cadence rules now act on one retry: the calibrated gap / block / cap, then the measured debt.
- Proposed text: add `vm_emit_search_bounded` + `VM_REREAD_LENGTHS` to row 22's members. UNLOCK: a cadence that pays measured debt from the first re-ask could replace the crossover, first block and cap constants of `vm_reseed_cal`. TRIGGER: the next change to `vm_reseed_cal`, or a K105 fix, whichever is first. No build now.

### CONTRACT-9 maintenance, effort S: `Job.prefilter_read` is written by one pass and overwritten during another's emission
- `vm_plan_reseed` writes `"subject_length"`; `emit_unanchored` overwrites it with `"scan_position"` while writing text, and `emit_search_success` reads it. A reader between the two sees a different value, and the right value depends on which LOCATE emitter runs. It is C text naming another function's local.
- By "Act through the row", the LOCATE row (or the `PcrecSuccess` its emitter already builds) would state its own read end, and `Job` would carry one bool. The comment in internal.h documents the present form correctly, so this is a preference, not a defect.
- `VmPlan.small` says nothing at its use; `default_fits_fast` or similar would.

## PROBED-AND-HELD
- Callouts: a callout pattern never has a prefilter (4 patterns, stamp `VM_PREFILTER "none"`; `-fprefilter` is refused by name), so no callout runs at a new start and 11.6¶3 / 11.8 stand. The callout line in `vm_giveup_returns` is unreachable from the bounded search.
- abi: no step due. D207 excludes program text; no entry, stamp, stamp value or `rx_info` member moved. The re-pins at abi 117 follow D76 as amended there.
- D195: a test-only lever and no public bit is what it asks. x21 is on the three rows registry.md names (`--list-axes` run) and on no other.
- Reentrancy (5.3): all state is in locals or the caller's buffers.
- `-fno-step-budget` keeps the unbounded retry, as 2.35¶2a says (run on `(?>a|ab)*c`: 0 lines name `search_bounded` or `reread`).
- `window[1][0]` has no caller with a one-pair array: the entry seed and both retry forms switch to `window[2][2]` with the same `bounded` flag that enables the store.
- MERGE: 9 hybrid patterns, SUBJECT and merged emit identical C (8 of them bounded). main's run-choice diff (src/gen, src/core) touches no line this change reads; judged by reading beyond those 9. x21 / S48xx ids do not collide. Every `SAB_BEFORE` on the touched source files has the same match count in merged as in SUBJECT (5 rows match twice in both). The only merge item found is CONTRACT-5.
- Reach: `rx_search_bounded` was ENTERED in the counted runs of CONTRACT-1 (longest subject 40,001 bytes) and in CONTRACT-3 (the answer differs only through it). CONTRACT-2, 4, 6 and 7 are static.
- Not checked: subst_api.md, vars.md and module specs beyond a grep; clang stack figures.

## End
CRITIC COMPLETE
