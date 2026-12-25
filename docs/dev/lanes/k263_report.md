# Lane k263 — an item that can never match kept its cut in a compound's part (K263)

## Summary
- **Cause, traced by runs.** The free discharge (`pcrec_discharge_atomic`) drops a cut only over an `A_REP`. The whole pattern `(?:c\G)?+` loses its cut there. The part `q` is derived BEFORE that pass: the derivation kills `\G` and prunes the repeat under the cut to EMPTY (`?`, `*`) or to the never node (`+`), so the discharge no longer recognises the cut and `q` asks for the VM.
- **Wider than filed.** Not only optional items: `(?:c^|\Gb)++` was refused too. Of 3,136 generated patterns 491 were refused, in each encoding; now none.
- **Class:** a rewrite that prunes leaves a construct whose need its pattern had already lost. **Sites: one.** Of the two parts any compound row has, only `q` is compiled from another tree (`grep -n 'pcrec_derive_' src/core/compound.c`).
- **Fix** (src/opt/derive.c, 3 lines): an atomic group over the never node or EMPTY is that body, since it has no second way to match. The condition reads the node, not who made it. K235's check is unchanged.

## Decisions
- **The brief's form, "both builds judged on the same tree", was built literally and NOT taken.** Deriving `q` after the whole pattern's discharge fixes the same patterns but moves the artifact of `^a|(?:b|c)*+$`, which main compiles: the merge pass then walks a body the cut walled off. The brief stops at a mover. The fix taken cannot move one: a part that still held such a cut was always refused.
- What it rests on, argued and then swept, not proved: the derivation turns an `A_REP` into an `A_REP`, never or EMPTY only, and pruning only narrows what the discharge reads, so a cut the pattern lost over a surviving repeat is lost in `q` too.
- `(?>)` written by a user still selects the VM; dropping it in the discharge would move artifacts. Not done.
- 75 corpus rows, one per refused (context, cut) shape, in tests/assertions/ because that directory's verifier re-asks libpcre2. It skips the 35 utf8 rows (its rule); check_cut_parts.py covers utf8.

## Checks run
| check | result |
|---|---|
| check_cut_parts.py, whole population (byte and utf8; default, dfa, vm, no-captures; every start, every group) | 6,272 cases, 20,968 artifacts, 21,869,624 cells, 0 failures |
| never_item.rxt, tests/harness/run.sh | 974 passed, 0 failed; the compiler before the fix: 500 failed |
| never_item.rxt, verify_pcre2.py | 400 cells agree, 350 (utf8) skipped |
| never_item.rxt, `--engine=dfa` axis | 0 undocumented refusals, 0 mismatches (the axis' own floors fail on one file, as expected) |
| own compare of 6,556 corpus patterns, byte and utf8, default engine, before/after | 0 movers; 100 compiles go from the internal error to an artifact |
| make strict; m6read_check_sab_anchors.py; summary_lint --drift | clean; clean; 3 drifts, none from this lane |

One sabotage run by hand was stopped at 16:08: it broke the 16:01 box ruling (it had started before I read it). It gave no verdict and left `/var/tmp/pcrec-pcrec/pcrec-mech-sabotage.PcsWBO`.

## State at handoff
Last ruling applied: BOX 16:01. abi: no change. OWED, all in the box queue, owner `k263`, in this order:
1. `k263-pins`: regen_pins.py; it COMMITS the pins to this branch itself when none is lost (a loss commits nothing).
2. `k263-rows`: S5472, S5473. DETECTED is NOT yet shown by the matrix.
3. `k263-sections`: test-compound, test-core, test-registry, test-rxtsource, startset, assertions, doc lints.
4. `k263-san`: asan and ubsan on never_item.rxt.
5. `k263-sweep`: emit_sweep.py against the compiler before the fix, byte and utf8. Read its MOVER count, not its exit code: never_item.rxt's patterns are asymmetric by design (the old compiler refuses them).

Then `make test` (cloud, main) and the code round. The branch must not change while these run.
