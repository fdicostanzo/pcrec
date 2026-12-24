# lane lbfix: r326's fixes (2026-12-23)

## Summary

- F1: the 11 non-latent bare cells of vlb2_refuse.rxt now pin pcrec's offset (88 of 95; the 7 latent stay bare). The
  three where libpcre2 refuses elsewhere carry a comment. vlb2_gen.py: `pin = off is not None and not latent`; a rerun
  on a scratch copy gives the same pattern, `perr` and "both refuse" lines. plan_completed.md says 88 of 95.
- F2: lb_count_check.py: a `u26` row must also equal libpcre2's figure for the pattern with `(?(DEFINE)` written `(?=|`.
  `u26_class` is kept beside it (both must hold). Red shown: a wrapper raising `rx_VALID_LB` by 1 on
  `(?<=a(?(DEFINE)(?<=bcd)))x` gives rc 1, "pcrec 4, libpcre2 1", u26=4116 bad=1.
- F3: the `perr` schema row is AT_MOST_ONE; run.sh and verify_rxt.py refuse a second `perr` as `schema-constraint`.
  Fixture tests/rxtsource/fixtures/perr_twice.rxtin, one `check_refusal_all3` call. run.sh's arm pin moves
  (469911613... -> 44d99f42...): the refusal sits in the bare `perr` arm, inside the pinned region.
- F4: rxt_format.md §1.5¶6 says the offset is compared as written, no leading zeros, and at most one `perr` per block.
- F6: the stale sentence in docs/testing.md corrected.

## Checks run

Logs in /var/tmp/pcrec-pcrec/scratch/lbfix/, under the box lock, nice, at most 2 busy processes.

| check | result |
|---|---|
| strict, test-reject, test-registry, test-lookaround | rc 0 |
| test-cloud-population, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size | rc 0 |
| test-codegen | rc 0 (PROCS=2) |
| test-rxtsource | rc 0 |
| lb_count_check.py | total=47180 agree=43063 refused=0 u26=4117 bad=0 |
| lb_cycle_check.py | total=10128 accept=3542 refuse=6586 bad=0 |
| m6read_check_sab_anchors.py | rc 0, all anchors resolve |
| summary_lint.py --drift | rc 0; 4 summaries drifted on [CHECKERS], D214, D221, not from this change |

The first test-codegen run hit its 900 s limit at PROCS=1 (rc 124, no FAIL line) and was rerun at PROCS=2. The first
test-rxtsource run had one failure, the arm pin above, and was rerun after the re-pin.

## State at handoff

STATE: done; main reads the diff (r326: no second review). Rulings file: lbfix_rulings.md has no entry.
OWED: cloud `test` and `mechrows` (name lbfix; S5267, S413, S1985, S1986, S1987, S3687), dispatched at the last commit.
`make test` as a whole was not run on the box.
