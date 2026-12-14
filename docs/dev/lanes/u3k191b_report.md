# u3k191b report: DD12a(i) prior_form fourth shape (run-pick position), K50 [alttri2] row retired

STATE: built and probed; the full stage runs (test-encoding-checks, test-codegen, mech S4535) are OWED, queued as
`100-u3k191b-gates` (the box was held by `queue:100-main-u3fix-axes` for over an hour).

## Admission

`prior_runpos(tb, tu)` in tests/codegen/run_encoding_checks.sh (beside `prior_form`, block (iv)). It admits a
pair only when ALL of these hold, every one read from the artifacts' stamps (no pattern list):
- RX_FINDINGS: byte `byte-rate=default:...`, utf8 exactly `byte-rate=none` (findings.md section 2 para 7);
- every `RX_DFA_*`/`RX_VM_*` form stamp equal on both sides, and `RX_DFA_SCAN` is `cover`;
- RX_REQ_RUN carries `@` on both, with the same bytes and the same mask, and ONLY the `@` position differs;
- the byte side carries the kit's `_ofsskip__body(`.
It sits in the pair classifier after `prior_form` and before the data-only bar (`not moved and pat not in k50rows`).
COUNTED: `PRIORRUNPOS=n` (printed by the stage as "prior-keyed run-pick-position pairs"). FLOORED:
`PRIORRUNPOS_FLOOR=2`, guaranteed reachable by adding the two witnesses to the explicit witness list
(`(?:cat|bat)s` and `(?:cat|bat)(?<=[cb]at|a{1,3}t)s`), so the floor does not depend on the ENC_MAX_BLOCKS slice.
Probe (light, single process, the same function text extracted from the stage, on this build): both witnesses True;
`foo` and `a(b|c)+d` False. No other DD12a cell's classification code changed (a pair reaches the new arm only when
no form stamp moved and the stamps above hold).

## K50 row

Retired the `[alttri2]` row `(?:cat|bat)(?<=[cb]at|a{1,3}t)s` from tests/codegen/manifests/k50_gate_refinement.txt,
replaced by a dated RETIRED note naming this lane, R-1 and the new admission (same pattern the `[sar1mrg]` retirement
uses). The row's premise (a table-data-only pair) expired when the long-lookaround-DFA flip moved the pattern onto the
plain DFA route; it now differs in the run pick.

## Sabotage

S4535 (tests/mech/sabotages/S4535_dd12a_runpos_prior_stamp_unread.sh): replaces the admission's stamp-read line with
one that checks only that the stamps exist, so the admission ignores the byte-rate declaration. Detector: a NEGATIVE
CONTROL CELL added to the stage. After the loop it takes the first admitted pair, replaces the utf8 FINDINGS stamp with
the byte side's (the same-shape divergence with NO byte-only prior declared) and requires `prior_runpos` to refuse it
(`PRIORRUNPOS_NEG_ADMITTED` must be 0, `PRIORRUNPOS_NEG_RAN` must be 1; the stage goes red otherwise). The probe above shows
the control refuses on the real tree (neg: False for both witnesses). The matrix run is OWED (queued); VALIDATE_ONLY
passed (definition and reach field valid). `make cloud-reweight KIND=mech` was needed and run (tests/ci/cloud_mech_shards.tsv
committed); `bash tests/ci/cloud_population.sh` green after it, `check_sab_reach_arms.py --selftest` green.

## Checks run

- `git -C worktrees/u3k191 rev-parse --show-toplevel` first; `bash -n` on the stage script; premise test on the build:
  byte REQ_RUN `@0`, utf8 `@3`, stamps `byte-rate=default:1822fb973b95a4da` / `byte-rate=none`.
- The extracted-function probe above (4 patterns, with the negative cell).
- `VALIDATE_ONLY=1 bash tests/mech/run_sabotage_matrix.sh S4535`: fields OK.
- `make cloud-reweight KIND=mech`, `bash tests/ci/cloud_population.sh` (all kinds PASS), `python3 scripts/check_sab_reach_arms.py --selftest`: green.
- NOT run: the stage itself (test-encoding-checks), test-codegen, the S4535 matrix run (box busy): see Owed runs.

## Owed runs

Queue job `100-u3k191b-gates` (scripts/boxqueue status; log under worktrees/.boxqueue/): `make test-encoding-checks`
(must be green, with the new lines "prior-keyed run-pick-position pairs: N (floor 2)" and no "[K50] ... STALE" row),
`make test-codegen`, `bash tests/mech/run_sabotage_matrix.sh S4535` (must read DETECTED). If the stage is red on a pair
the probe did not model (for example another cover pair now reclassified, or a form stamp that also moved), the STOP RULE
applies: report, do not widen the admission.

## STATE AT HANDOFF

Last ruling applied: R-1 (A). Branch lane/u3k191: WIP commit (stage, manifest, S4535, shard table) plus this report and
its history line. The admission cannot be shown green on the stage until the owed job runs; everything the stage reads is
probed. No edits under src/, cli/, lib/, memfn/src/. No abi bump.
OWED: none to the manager's list, but NOTE the lane-queued job 100-u3k191b-gates (stage + codegen + S4535) is in flight and its verdict is unread; see Owed runs.
