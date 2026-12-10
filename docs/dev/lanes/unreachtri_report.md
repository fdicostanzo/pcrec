# unreachtri report (2026-12-10)

## Summary

STATE: delivered (cloud mechrows run dispatched; see the handback). The brief's
DELIVER file docs/dev/lanes/unreachtri_deliver.txt did not exist at start.

## Diagnosis

Both rows are class (a): the witness text a SAB_REACH_POP pins drifted; the site
and the detector are intact (no defect (c)).

- S512-c17-row-below-floor (shard 32): U3 3d-A (lane u3ba) listed PRIMESYNC, so
  tests/memfn/run_site_manifest.sh:38 reads `C17_ROW_FLOOR=16`; the POP pinned
  `=15`. Re-pinned to 16 (SETREST plant leaves 15, below 16: same defect, same
  detector). Local run: DETECTED, pop counts 1/1, memfnmanifest 1fail/14pass.
- S3934-phase-compare-dropped (shard 73): s44tri c741df733 wall-bounded every
  checker binary, so the line is now `exec "$TIMEOUT_BIN" 900 "$BINX" collide`;
  the POP was `^ +exec "\$BINX" collide$`. Re-pointed to
  `^ +exec "\$TIMEOUT_BIN" [0-9]+ "\$BINX" collide$`. Local run: DETECTED,
  pop 1, core 1fail/26pass.

## Fix

Both POPs re-pointed (above), RED on plant / reach held locally.
Class: a REACH_POP regex pinning a literal source line / literal constant that a
later change legitimately edited. Siblings: 332 SAB_REACH_POP lines in
tests/mech/sabotages; same two sub-shapes (a counted constant like C17_ROW_FLOOR,
an anchored command line in run_core_tests.sh). Other POPs into run_core_tests.sh
(S3894..S4250) pin case text or script names, not the wrapped exec line; the
s44tri change did not move them (cloud run showed only these two red).
No rows retired; shard table not regenerated.

## STATE AT HANDOFF

Branch lane/unreachtri, fix tip 5b19f333f (report committed after). Cloud mechrows
S512,S3934 dispatched on 5b19f333f (branch cloud/main/mechrows/5b19f333f...rows.S512_S3934,
owner main); OWED: its CLOUD-DONE verdict. Rulings file empty (none applied).
