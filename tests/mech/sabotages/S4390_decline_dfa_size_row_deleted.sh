#!/usr/bin/env bash
# S4390 (K177, lane k177fix, 2026-12-06) -- THE `decline-dfa-size` ROW DELETED. The size-cap
# ladder's row that declines an auto DFA artifact still over an emitted-size cap to the VM
# never applies, which makes the row transparent to `fit_walk` exactly as if it were gone
# from `fit_rungs[]` (the attempt bound and the self-check are untouched; planted in the
# predicate rather than as `.applies = NULL`, which would leave the predicate unused). The plain witness `[ab]*a[ab]{13}c?d?e?f?`
# then refuses after drop-premul, as it did before K177.
# Detector (arm fallbacktable): tests/codegen/run_fallback_table.sh (a)'s seq-decl
# (refused, expected to compile), att-scdecl and (e)'s note-decl.
# The REACH proves the witness takes the row on the unplanted tree: its artifact's
# ENGINE_WHY is the row's own carried text.
SAB_ID='S4390-decline-dfa-size-row-deleted'
SAB_FILE='src/core/compile.c'
SAB_SUITES='fallbacktable'
SAB_DESC='the size-cap ladder'\''s decline-dfa-size row deleted (never applies), so an auto DFA artifact over the emitted-size cap after its own rungs refuses instead of shipping on the VM'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k177fix_report.md, Plants); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4390.'
SAB_REACH='"$PCREC" -p rx -o - --pattern "[ab]*a[ab]{13}c?d?e?f?" 2>/dev/null | grep -c "ENGINE_WHY \"dfa over the emitted-size cap"'
SAB_REACH_EXPECT='1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           s->cx->job && s->cx->job->fit.chosen == ENGM_DFA;'
SAB_AFTER='           s->cx->job && s->cx->job->fit.chosen == ENGM_DFA && false;   /* SABOTAGE S4390 */'
