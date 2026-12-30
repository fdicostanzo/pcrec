Lane r64u2pfix evidence (r415's fixes to R-64 U2'), Mac, 2026-12-29.

edge_scan.py / edge_scan.out -- main's F14 stop check: at DEFAULT options, every census population row (606),
every pcrec-bench pattern (412, the review's read-only github clone 0f301924, the x86 census's count) and every
distinct corpus pattern at byte and utf8 (7322 each), compiled by the lane's start build (src = de44e34dc) as NEW
(default) and OLD (--memfn=no-walk-vector), same basename in two dirs. 0 rows differ in refusal state or in any
value stamp (engine, engine_sel, engine_why, vm_prefilter and every other). Wall about 2 min, --jobs 8.
  python3 -I edge_scan.py --pcrec build/pcrec --tree . --out DIR --bench <pcrec-bench>/bench --jobs 8
