#!/usr/bin/env bash
# S646 ([DEC-FALLBACK] B3, lane decfbB3; re-aimed r163 lane u2c2fix2,
# 2026-12-04, when the force loop's fit row was deleted for a FAIL frame per
# forced ask) -- the per-ask frame is not armed: a forced ask's failure (an
# allocation, labels nomem) reaches the attempt's frame and the listing
# refuses a compile that succeeded, where the per-ask frame absorbs it as
# `decline:force-failed`. The class S-F0 named (dec_fallback.md §4.4: the
# forced ask's arrival must be received ahead of K60's nomem propagation).
# Detector (arm resource): run_resource_tests.sh §2b runs
# tests/core/alloc_check.c, whose W5 rows require every in-loop forced
# failure to answer rc 0 with exactly one force-failed row (code 22, "was
# REFUSED", under the plant).
SAB_ID='S646-t1-forcing-below-nomem'
SAB_FILE='src/facts/facts.c'
SAB_SUITES='resource'
SAB_DESC="the force loop asks without its per-ask FAIL frame: a nomem arrival inside --emit-facts' force loop propagates (the listing refuses) instead of becoming decline:force-failed"
SAB_DOC_FIGURE='tests/core/alloc_check.c W5 (make alloc): the in-loop trial reads "was REFUSED" under the plant. Re-run: bash tests/mech/run_sabotage_matrix.sh S646.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pf_force_one(cx, f);'
SAB_AFTER='        pf_ask(cx, f, false);   /* SABOTAGE S646: no per-ask frame */'
