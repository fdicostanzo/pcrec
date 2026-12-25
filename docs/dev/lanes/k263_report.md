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

## Repairs of r376 (lane k263fix, 2026-12-25; tests only)

- **F1.** `tests/compound/admitted.tsv` gains 24 rows (12 patterns x 2 arms): the reviewer's 22 and the two of the new pattern below. Made by
  `landing_census.py --write-manifest` over a tree holding only `never_item.rxt`, then merged; checked that none of the 12 patterns appears first in an
  earlier corpus file. Its G6 findings are expected there (reference = the same compiler). The whole-corpus check in both directions is
  `check_admitted.py` in the queued sections.
- **F2.** The `.rxt` header (from `never_item.gen.py`) now says what a row proves. Counted with the compiler before the fix, 76 rows: all 76
  refused under `--no-captures`, 51 at default options. `check_cut_parts.py` ALWAYS gains `(c\G)?+` and `(?>(c\G)?)`. S5473 has a second witness,
  `(?>(?:c^|\Gb)+)`, in ALWAYS and in the `.rxt`; a hand build with the S5473 edit refuses it, the clean build splits it. The matrix run is queued.
- **F3.** The docstring names `tests/assertions/never_item.gen.py`, and says the list is `encoding<TAB>pattern`, not hex.
- **Other pin files a new `.rxt` in tests/assertions moves and `scripts/regen_pins.py` does not know:** `tests/compound/admitted.tsv`, the only
  exact-by-ID one found (grep of the tests that enumerate the corpus; `tests/partlayout` and the lookaround checks were read as floors or fed
  their own list, not run). `tests/ci/cloud_mech_shards.tsv` was already regenerated by this branch.

Checks run here: never_item.rxt 984 passed 0 failed; verify_pcre2 410 cells agree, 0 disagree; `--engine=dfa` axis 0 undocumented refusals,
0 mismatches (its floors fail on one file); check_cut_parts `--every 53` 0 failures; the sabotage-anchor check clean; main merged (no src change
on main since the base, one index-file conflict, both lines kept), then make strict clean.

OWED, box queue, owner `k263`, chained: `k263-r376pins` (commits the pins to this branch itself), `k263-r376rows` (S5472, S5473),
`k263-r376sections` (not started between 19:00 and 02:45), `k263-r376san`, `k263-r376sweep` (byte and utf8; read the MOVER count: the old
compiler refuses never_item.rxt's patterns, so a non-zero exit is possible). The jobs' logs are in `worktrees/.boxqueue/done/`; sweep output in
`$PCREC_TMPDIR/scratch/k263fix/sweep_{byte,utf8}/`. The four jobs of the earlier chain were cancelled (they would have tested the old tree).
`make test` (cloud) is main's.
