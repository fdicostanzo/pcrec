# verify (coordinator, inline; every CONFIRMED finding is a quote claim or a one-call repro)
- IDENTITY-3 HOLDS: `kit/pc.sh subject counts` rc 1, "11 passed, 2 failed" (never-match proof 0 of 0; one-state-cap 0 of 0).
- MEMORY-2 HOLDS: facts.c pf_force_one landing writes have|=bit + why ABSENT/FORCE_FAILED with no pf_store_empty; the two sibling absent paths (:156, :169) call pf_store_empty.
- MEMORY-3 HOLDS: memory/landloop re-run: "landing 1: the original refusal", landings 2-6 internal error, "LOOP: the landing re-entered itself 6 times"; frame.c:277-281 sets cx->frame = f after the rows.
- IDENTITY-1 HOLDS (by reading): emit_sweep.py:1599-1609 `gone` keyed by first field only; `new` got KEY@SECOND-FIELD (:1613-1621).
- IDENTITY-2 HOLDS (by reading): start_readers_check.py:89-94 stores per-function counts, never compared; table keyed (file, function).
- IDENTITY-4 HOLDS (by reading): dfa.c:1445-1450 chk_reads++ inside slot_live.
- IDENTITY-5 HOLDS for S3904 (product_check.c:1606 is the only `reads: x` hit, a printf); the other 7 taken from the critic's inspection.
- MERGE-1 HOLDS: dfamemo.c:100-110 "MANDATORY (an overflow is the artifact's overflow)".
- MERGE-2 / MEMORY-1 HOLD: frame.c:73-74 "The one DECLINE frame is `pcrec_build_dfa`'s ... so the claim is about that body".
- MERGE-3 HOLDS: S3857 line 1 names FIT_FORCE_NEXT.
VERIFY COMPLETE
