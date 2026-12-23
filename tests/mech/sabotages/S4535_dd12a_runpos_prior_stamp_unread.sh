#!/usr/bin/env bash
# S4535 (lane u3k191b, 2026-12-14; ruling R-1) -- DD12a(i)'s run-pick-position admission (prior_runpos, the
# fourth prior_form shape) stops reading the RX_FINDINGS byte-rate stamps, so it admits a same-shape
# divergence (only REQ_RUN's @ moves, ofsskip body on the byte side) whether or not a byte-only prior is declared.
# Detector: the admission's negative control cell (the admitted pair with the utf8 FINDINGS stamp set to the
# byte side's) in tests/codegen/run_encoding_checks.sh DD12a(i): PRIORRUNPOS_NEG_ADMITTED must be 0.
SAB_ID="S4535-dd12a-runpos-prior-stamp-unread"
SAB_FILE="tests/codegen/run_encoding_checks.sh"
SAB_SUITES="encoding"
SAB_DESC='DD12a(i)'\''s run-pick-position admission ignores the byte-rate stamps, so an undeclared REQ_RUN @ divergence would be admitted'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/u3k191b_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4535."
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''(?:Qat|qat)s'\'' | grep -qP '\''^byte\tRX_REQ_RUN\t"[0-9a-f]+@0/'\'' && "$PCREC" --features all -e utf8 --emit-facts --pattern '\''(?:Qat|qat)s'\'' | grep -qP '\''^utf8\tRX_REQ_RUN\t"[0-9a-f]+@3/'\'' && echo REACH-RUNPOS'
SAB_REACH_EXPECT="REACH-RUNPOS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE="    if not fb or not fu or not fb.group(1).startswith('byte-rate=default:') or fu.group(1) != 'byte-rate=none':"
SAB_AFTER="    if not fb or not fu:  # SABOTAGE S4535"
