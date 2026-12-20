#!/usr/bin/env bash
# S4664 ([MEMFN] R-55 unit LC-1a, review r256 F1, lane lc1afix, 2026-12-20) --
# pctx-presence-check-after-reader: THE PRESENCE REFUSAL AFTER ITS FIRST READER.
#
# WHAT IT BREAKS. r255 F10 / r256 F1: the composer refuses a malformed presence
# statement (a run context deeper than MF_MAX_BACK, a run whose OWN length L =
# `len` + `start` is below 2) BEFORE any reader asks, on every entry point.
# mf_define, mf_ask and mf_emit prepare a pre-check's parts in window_route,
# and the derived run part's preparation reads the run's own view
# (run_part_terms -> fd_pres_run -> kit_pres_picks -> kit_pres_run_span), so
# window_route runs kit_presence_check first. The plant drops that call, the
# order r256 found (site_check's call, after the reader, still runs): the
# refuse-safe view (kit_pres_run_span's NO VIEW where w > len) keeps it from
# faulting, and the site is refused by ANOTHER rule.
#
# WHERE IT IS SEEN. G2's presence family (memfn/tests/run_g2_pres.sh), the
# generator's LC-1a ctx table, its DERIVED rows (g2_pres_gen.c
# ctx_refuse_derived): a run part `fn_ref` with no term beside a run of start
# -5 len 2, and of start -20 len 4, must be refused by mf_define and mf_emit
# naming the run's OWN length / MF_MAX_BACK; under the plant they name the
# derived part's untested link (FAIL g2p ... a derived-part refusal not refused
# by its rule on every entry), and the CTX_TABLE equality's `refused` falls.
SAB_ID="S4664-pctx-presence-check-after-reader"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="g2pres"
SAB_DESC="window_route no longer runs kit_presence_check before the parts' preparation, so a derived run part's malformed run is read (its own view) before site_check refuses it"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc1afix 2026-12-20 (docs/dev/lanes/lc1afix_report.md \"Detection\"). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4664."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        ((*why = kit_presence_check(site)) || wf_parts_prepare(art, site, def, quiet, s, why)))'
SAB_AFTER='        ((0 && (*why = kit_presence_check(site))) || wf_parts_prepare(art, site, def, quiet, s, why)))   /* SABOTAGE S4664 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pres.sh" --reach'
SAB_REACH_EXPECT="REACH-G2P-CTX-DERIVED"
