# Lane k276: a lazy loop on the backward walk was stamped short (K276)

2026-12-28, opus, branch lane/k276 from 5e755b58f (lane/stack3).

## Cause and fix
hunt2's reading holds. A counted loop on the backward walk (`vm_revdet_rep`, `src/gen/emit_vm.c`) first scans as far as
it can, running the body up to `max` times. A lazy loop then goes back to its minimum, with the scan's trail entries still
live (the cut drops frames, never the trail), and runs the body again for each iteration past the minimum: up to
`max - min` more runs. `vm_cost_rep`'s backward arm priced `max` runs. A body that writes a slot of its own (the cut mark of
an exact count; captures are not written there) is therefore short by `(max - min) * writes` entries.
The arm now prices `max + (max - min)` runs for a lazy loop that can move. Greedy, cut and exact loops run the body once an
iteration and are unchanged. No answer or byte of the program moves but the stamp; no abi bump (D207); the promise of
`match_api.md` section 4 is unchanged.

The shortfall is the whole second set of runs, not one entry: `(?:(?:(a)|b){1}){1,4}?[a-c]d` needs 12 and was stamped 10.
It looked like one because the stamp carries a spare entry and trail compaction frees repeated writes.

## Not a regression
K276's text says v0.1.0-beta and v0.2.0-beta answer the first witness right. Built from both tags here
(`borrowtree --build`), both stamp 15 and print `frames` on `bbabbaccd`. The bug is in both releases. No bisect was needed.

## The class: every arm of the cost model against its emitter
Read beside the emitter, then measured: `need_check.py` counts the deepest use of both stacks with compaction out of the
way. The price is the stamp less its spare entry. "equal" = a text used the last priced entry.
`k276_evidence/arms.py`, `arms_measured.tsv` (one pattern an arm, used/stamped).

| arm | priced trail | trail pushed | trail | frames |
|---|---|---|---|---|
| cursor (greedy, lazy, cut) | low-water mark unless cut, 2 a capture | the same | equal | equal |
| backward walk, greedy / cut / exact | 3 + 2 a capture + `max` bodies | the same | equal | above |
| **backward walk, lazy** | **3 + 2 a capture + `max` bodies** | **`max + (max - min)` bodies** | **BELOW, now equal** | above |
| counter (greedy, lazy, cut, nullable) | bodies, the counter's writes, the empty-iteration guard | the same | equal | above; equal when cut or nullable |
| replicated copies, `--unroll=1` | `max` bodies, counter a trip | at most that | above in the sample | above |
| loop in a loop | the product | at most that | above in the sample | above |
| one-frame possessive | mark + `max` bodies | the same | equal | equal |
| alternation / literal island | the largest branch / none | the same | equal | above / equal |
| atomic group, `\K`, group a reference reads | 1 / 1 / 3 writes | the same | equal | above, equal for `\K` |
| lookahead, lookbehind | 2, and 1 a varying branch | the same or less by polarity | equal, or above for the negative and non-atomic forms | above |
| call, spliced and linked | callee + 2 a saved slot | the same | equal | equal |
| utf8 class | its byte alternation | the same | equal | above |

The "above" cells are the documented safe direction (one price for every polarity; an alternation's frames). One arm was
below, so one sabotage row (S5847); S5848 is not used.

**`subject_ceiling`'s own price (`vm_hold_rep`) had the lazy second run already** (K236), so stamped ceilings were right.

Slots, marks and counters have no run-time limit: they are fixed arrays sized by `vm_count_slots`. 2,444 artifacts built with
`-fsanitize=bounds` ran clean.

**Where -3 stays right:** a capacity the caller chose (`--backtrack-frames`, caller buffers); a need over the automatic
sizes' clamp (2048 frames, 3072 trail entries) or with no bound, past the stamped `subject_ceiling`; and a ceiling of 1
(endless recursion such as `(?R)`), which promises nothing.

## The check
`tests/vm/need_check.py` + `need_driver.c`, run by `run_subject_ceiling.sh` (`make test-vm`, mech arm `ceiling`).
`ceiling_check.py` always compiles at a small capacity it chose, so no check met an automatic size. The new one draws
patterns (30 % shaped for the backward walk), compiles at the default capacity, counts both stacks, and also compares the
untouched entry with a run on large buffers.
- Before the fix: red on both witnesses, and on patterns it drew itself (6 of 5,888 at seed 1, 1 at the committed seed).
- After: 54,733 generated patterns (seeds 2 to 5; 39,137 sized to the exact need), 0 below the price, 0 false give-ups.
- 4,000 lazy backward-walk loops (`relatives.py`): 228 stamped short before, 0 after.

## Tests
`tests/rungselect/k276_lazy_trail.rxt` (spec beside it, libpcre2 10.46): 15 patterns, both witnesses and 13 relatives. Ten
gave up on their first text. Old build 166 pass / 49 fail; new 215 / 0. Row S5847.

## What moves
`k276_evidence/movers.py`: all 310 committed corpus patterns with a lazy bounded count, 4 settings each (default, utf8,
`--engine=vm`, and with `--unroll=1`), 1,240 compiles: **no capacity or ceiling moves**, which is why no test saw the bug.
Only patterns of the shape above grow, by `(max - min) * writes` trail entries of 16 bytes.
Pins: `regen_pins.py --note k276` (lost 0), the mech shard table, and `run_recursion_identity.sh`'s FILEPIN and ABASEPIN to
`f96583ede`, the last src commit (K275 is below it, so its movers are in the pin too); the landing re-pins them to its merge.

## STATE AT HANDOFF
Local, on the committed tree (logs in `/var/tmp/pcrec-pcrec/scratch/k276/`): strict, test-rungselect, test-vm, test-rxtsource,
test-startset, test-resource, test-possessify, test-claudemd-size, test-core, test-codegen all rc 0; plan-lint, spec-history,
doc-lint green; compound admitted population green; `--engine=dfa` axis on the new file, 0 undocumented refusals; cloud
population and reach-arm lint green. S5847 DETECTED (corpus 49 fail / 166 pass, ceiling 1 fail / 1 pass).
The identity pins moved after that and are checked only by the cloud `recidentity` run.
OWED, in the cloud, owner k276, name `k276a`: kinds test, recidentity, asan, axes, and mechrows (S5847 and 29 of the 30 rows
of the `ceiling` arm, whose script now makes two checks; S5430 is left out, the limit is 30 ids).
known_issues.md is main's: K276's line on the two releases needs the correction above.
No rulings file was named or present. Summary drift reported by `summary_lint.py --drift` is in files this lane did not touch.
