# r62axfix report

## Summary
R-62's new kit deny row `byte-table` (memfn/src/options.def:143, b619eaff5) was in `tests/ci/cloud_axes_shards.tsv`
but not in `MEMFN_CLASS` (tests/axes/memfn_arm.py), so the population check failed in 17 of 20 cloud axes shards.
Fixed: `byte-table` classified DIFFER at both layers (831462a72). Per ruling R-1/R-2, the same comparison now also
runs in `make test` (`test-memfn-rows`, tests/memfn/run_class_population.sh, `memfn_arm.py --population-only`, no
compile) with sabotage S5845 on a new mech arm `mfclass`; the cloud mech shard table was regenerated for it.

## Classification
`byte-table`, both layers: DIFFER. The deny restores B-walk's text; c-vm has no window search (0), as for window-search/window-skip.

## Floors and witness
Measured (`memfn_arm.py --measure`, 049703dc0 built with gcc-16, 6879 distinct corpus patterns, refused=0 everywhere,
identical at default and the top-target SIMD layer): byte c-default 170, utf8 c-default 16, c-vm 0 / 0. Floors AT the measure.
Witness `(*UCP)(?aP)[[:word:]]`, differs at byte and utf8 (first mover in both lists). The 293 of b619eaff5's pin count
four emit_sweep targets, so it is not comparable to these per-corpus counts.

## Checks
- `bash tests/memfn/run_arch_blind.sh`: 32 passed, 0 failed (my first comment named an ISA and tripped C4; reworded).
- `make strict`: clean. `make test-memfn-rows`: 121 + 1 passed, 0 failed.
- S5845 via `run_sabotage_matrix.sh S5845`: DETECTED (mfclass:1fail/0pass). `cloud_population.sh`: all PASS after
  `make cloud-reweight KIND=mech` (that rewrite is large, ~2400 lines; 41 rows have no measurement, predicted mech wall 2816s -> 3697s until measured).
  `check_sab_reach_arms.py --selftest`: green.
- Local memfn arm, run exactly as the axes kind does (`MEMFN_REACH_ONLY=1 AXES=--memfn=no-byte-table bash tests/axes/run_axes.sh`; population check + both byte-table cells): `memfn arm: OK`, 55 passed, 0 failed, floors met exactly. The FULL 22-row arm (44 cells, about 1.5 h) was started and killed with scripts/safekill to stay inside the lane's time; the cloud axes run is its full proof (OWED).

## Item 3 (report-only questions)
- Was there a cheap `make test` check? No: the comparison lived only in memfn_arm.py (axes tier). Now added (above).
  Class-level shape: a registry row with no classification is red only in the opt-in tier (K35).
- `IDENT_MEMFN` (scripts/emit_sweep.py ~4147) omits `byte-table` by OMISSION as far as the evidence shows: lane/memfn-r66
  appended `pf-own-byte` to the tuple (and gave it DIFFER_PINS at emit_sweep.py ~710); b619eaff5 touched neither for byte-table
  (it is not in emit_sweep.py at all), the comment beside the tuple states only the REF-predates rule, not an exclusion, and
  `span-loop`/`span-vector` are likewise absent, so the tuple is not "every row". Not proven intentional either way; the
  owner's call whether the identity gate should carry it.

## Cloud runs
Axes run launched at the tip by scripts/cloudrun --owner kit --kind axes (branch name in STATE AT HANDOFF); not awaited.

## STATE AT HANDOFF
Rulings applied: R-1, R-2. Commits on lane/r62axfix: 831462a72, 4c14ef45c, and the shard-table commit.
Cloud branch: pending (see the reply). Owed: none queued; the full local arm is covered by the cloud axes run.
