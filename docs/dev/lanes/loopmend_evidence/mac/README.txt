Mac leg of the loop-mend (R-62) timing, run by the kit session on 2026-12-27 at main's word ("loop-mend passed here, go").
Box: MacBookPro18,2 (M1 Max), hw.ncpu 10, macOS Darwin 27.2.0; compilers chosen by run.sh: gcc-16.2.0 and clang-21.0.0.
Bundle: docs/dev/lanes/loopmend_evidence/loopmend_bundle.tar.xz, sha256 a0ac77d3a58b0ea429c28f1479d8db094c0698f7ac4988061c48ff753dc2b4d8 (verified), unedited; run.sh read before running.
Command: ROUNDS=35 caffeinate -s bash run.sh OUTDIR (default REPS/MIN_NS/CPU; no taskset on macOS), in a NEW OUTDIR, 02:51-03:56 -0500.
Conditions: no kit lane, build or test running (lane r64u1 paused by its PAUSE file; process table checked empty of make/cc1/sweeps at 02:51). The owner's own session (Zed) stays on, per main; load ~2.2-3.3 throughout (uptime_ncpu.txt, run_tail.txt).
result.tsv.xz: xz -9 of OUTDIR/result.tsv (38,249,368 bytes, 349,440 lines); result.tsv.sha256 is the sha256 of the UNCOMPRESSED file (`xz -dc result.tsv.xz | shasum -a 256`).
No reading of the figures was made by the kit (main reads them by the frozen rule).
