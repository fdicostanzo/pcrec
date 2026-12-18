# fliprefx report: r246 FIX-NOW and DOC items on flipref

## Fixes
All text/test-side; no emitted byte moved.
1. CLOUDPOP-1: `make cloud-reweight KIND=mech`; tests/ci/cloud_mech_shards.tsv committed; S4610 now in a shard.
2. GENFORM-1: `dfa_edge_stays` comment (src/gen/emit_dfa.c) narrowed to the emitter's one spelling, names scanedge.c's three (`nx == s`, `t == p`, `t == s`). Ride-along added to architecture.md register row 52 (event column): route them through an inline beside `pcrec_scan_has` at the next scanedge self-loop / kit RM-1 (D211) unit.
3. GENFORM-2: kind-read header in src/gen/memfn_sites.h now says "pcrec's one read", names the kit's own recognizer and cites memfn.h's pspans layout statement. Enum unchanged.
4. GENFORM-3/EQUIV-1: INVARIANT comment in `req_set_rest_members`; the `(int)i != run` conjunct kept (S459 anchor untouched).
5. CHECKS-1: S4610 header reworded (plant shows direction (i); stay_set-only wrongness caught by the harness arm, V1: 15 cases).
6. CHECKS-4: both [CHECKERS] U3 provenance annotations restored in tests/memfn/d3_floor.tsv (numbers unchanged).

## Checks run
- `make`: ok. `make strict`: rc 0.
- scripts/m6read_check_sab_anchors.py: rc 0.
- `bash tests/ci/cloud_population.sh`: rc 0 (was 1 at base, naming S4610).
- `make test-codegen`: green (run_group 23/23, opt-werror 4/0).

## STATE AT HANDOFF
STATE: delivered with owed runs. Last ruling applied: none (rulings file empty).
OWED queue jobs (batch on worktrees/fliprefx tip, chained): 300-fliprefx-b2026121813124274314.build, 301-fliprefx-b2026121813124274314.test, 302-fliprefx-b2026121813124274314.mech (S4610 S459 S01 S78 S614 S72 S1101 S1102 S3048 S3412 S460)
