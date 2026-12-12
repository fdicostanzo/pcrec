# rd27fix report (lane for branch restartd27)

STATE: complete; validation OWED = the queued make test (key 200-main-restartd27-test3).

Fixes (branch restartd27):
- Pins commit dcc577214: regenerated d3 census/floor, rxtsource, startset s2/s3. job.log.pins: lost=0, problems=0; C3_CRASHED_HEADBEARING=24 (confirmed).
- Commit c1f9678c7:
  - [K37] tests/lookaround/d27_restart/run_lever.sh:16 was a HARN= assignment, not a compile; now `export PCREC=...` (the assignment shape the check exempts, as run_product_emit.sh does). The compile path stays bounded by $TIMEOUT_BIN. No allowlist row added.
  - [TT-9] run_lever.sh added to tests/lib/san_scripts.txt (it runs tests/harness/run.sh with GENCFLAGS, same reason as run_product_emit.sh). No san_excluded touch; no allowlist touched, so no third-patch case.
  - arch vocabulary: tools/sweep.py seed is now sha256(pattern)[:8] instead of zlib.crc32. Corpus expectations unchanged; only the RAND sampling differs.
- Checks: sweep RAND=20 default and product: CHECKS 18186 FAILS 0 each. run_lever.sh: PASS 305 cases. make test-memfn-arch: 32 passed, 0 failed. The codegen section (K37/TT-9) is not re-run standalone; it rides the queued job.

Queued: 200-main-restartd27-test3 (copy of the test2 job, header updated).
