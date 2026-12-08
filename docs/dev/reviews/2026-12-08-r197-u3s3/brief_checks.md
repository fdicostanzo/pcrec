# CRITIC checks (opus): u3s3 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-u3s3/checks.md (pre-created; APPEND only). Scratch: .../crit-u3s3/checks/.
Deliver: .../crit-u3s3/checks.deliver (lanecheck NAME = checks). You OWN the round's plants (no other lens uses them).

THE ONE QUESTION: per new, changed, re-anchored or retired check, what input makes it fail, does its witness reach
its site, and is any population left with no binding (learnings §3, docs/dev/learnings.md)?

(a) THE PLANTS. For every row S4425..S4442 and the re-anchored S627, S631, S645, S3896, S4006: the plant tree is
`plants/<ROW>/tree` (built; `build/pcrec`, `build/pcrec-harness`). Run the row's own suite (SAB_SUITES: `declinepins` =
`tests/lookaround/run_decline_pins.py` with env `PCREC=<tree>/build/pcrec PCREC_HARNESS=<tree>/build/pcrec-harness
PROCS=4 TMPDIR=<your tmp>`, run from the plant tree; `fallbacktable` = tests/codegen/run_fallback_table.sh; `core` =
tests/core/run_core_tests.sh: read how each runner picks its binary before running it) against the plant AND the clean
SUBJECT; record red/green and the failing check names. Does each row's red come from the witness its header names, or
from an unrelated check (a plant killed only by a loud side effect binds nothing)? Classify each SAME / SILENT-MOVE /
LOUD. Run each row's SAB_REACH/SAB_REACH_POP on both trees and flag a REACH that holds on both where that makes it
unable to tell them apart. Run `python3 -I scripts/m6read_check_sab_anchors.py` against the review tree (the subject
moves and re-indents compile.c/select_engine.c/dfa.c text): any stale anchor of ANY row is a finding. Check the mech
arm `declinepins` wiring in tests/mech/run_sabotage_matrix.sh (how it scores; can it pass on an ERR/empty log?).
(b) WHAT IS UNBOUND. The design's Plants list (checkers.md "The decline", "Plants" bullet; Step 3's list) vs the rows
built: any listed mutation with no row, any row whose witness differs from the design's. The RETIRED check: step 1's
PRODUCT-NODE-RECORD trace assert and `tests/lookaround/run_product_record.sh` are deleted ("site A now reads the
record"): which population did it bind, and is each member bound elsewhere now? The DECLINE-UNIONS restore
(compile.c, `find_union_pre`/`meas_union_pre`): which check fails if the restore is deleted? (build nothing: reason from
the facts stream witness, or say which test would need to exist). The emit_sweep normalizer (scripts/emit_sweep.py
DECLINE_NORM, its self-test in scripts/tests/emit_sweep.py.test, S4435): plant a DELETED row and an INVENTED row by
reasoning over the self-test text; does the self-test redden both ways? New test sections: the TT-9 san manifest
(`tests/lib/san_excluded.txt` lost a line: why, and is the new runner sanitizer-covered?), cloud mech shards
(tests/ci/cloud_mech_shards.tsv regenerated: is every new row in exactly one shard?), Makefile `.PHONY`/test lists.
Budget: <= 60 runner invocations (each declinepins run is ~4 s at PROCS=4); core/fallbacktable runs: time one first
and stay under 30 minutes of runner wall time in total.
