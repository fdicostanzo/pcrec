#!/usr/bin/env bash
# S3004 -- review 2026-11-08 r5 X-1 (lane u2rev), THE FIND-ANY KERNEL REPORTS ITS HEADERS.
#
# Plant: memfn/src/vany.c's `*includes` stays 0 at every target, so a caller writes no vector
# header ahead of the region.
# Detector (matrix column memfntargets): tests/memfn/targets_check.c's admission rows (includes equal to
# the admitted levels' bits) at both SIMD targets.
# Re-aimed at R-64 U1 step 1 (walk_vector.md §3.2 H6, §9.1; lane r64u1): vany's own include loop is deleted (r396 READY-U1-2); its report is kit_level_block's OR line.
# Re-aimed again by lane r64u1fix (review r391 CHECKS-2): on the shared OR line it planted the same defect as S3002 (byte-identical artifacts on every probe set); it now sits at vany's OWN call of kit_level_block (vany_level), handing the writer a scratch word, so only vany's report is lost: the per-member seam (§3.2 H6) keeps a row of its own. S3002 stays on the shared OR line. Measured in r391's coordinator mech run as plant S9903 (the same edit): memfntargets 1 fail, DETECTED.
SAB_ID="S3004-kernel-includes-not-reported"
SAB_FILE="memfn/src/vany.c"
SAB_SUITES="memfntargets"
SAB_DESC='the find-any kernel alone stops reporting its rendered levels headers in includes (its own call of the shared level-block writer)'
SAB_DOC_FIGURE='MEASURED by lane u2rev by hand (u2rev_report.md, Sabotage rows); exact re-run: bash tests/mech/run_sabotage_matrix.sh S3004.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2026-12-30 (lane r64u3, [MEMFN] R-64 U3): the site moved into the set-find kernel's level writer kit_kern_level (vany.c), whose ONE caller is vany_level: the plant drops vany's header bits only; same
# detector, same arm. CORRECTED by lane r64u3fix (review r424 CHECKS-1): the walk's levels do NOT pass here; they report their includes through their own kit_level_block call (window_find.c wv_define), planted by its own row (r424 CHECKS-2 arm (a)).
SAB_BEFORE='    return kit_level_block(o, includes, k->row->level, kit_kern_text, (void *)k);'
SAB_AFTER='    uint32_t sab = 0; return kit_level_block(o, &sab, k->row->level, kit_kern_text, (void *)k);   /* SABOTAGE S3004 */'
