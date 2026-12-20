#!/usr/bin/env bash
# S890 (D164 B3, lane b3build; docs/design/endmark.md §R.7.2 P10; docs/dev/lanes/b3build_report.md) -- the tagged form's forward (and anchored) machine built WITHOUT the end mark's lowering: a mixed artifact (S1)
# Detector: tests/endmark/b3_rows.rxt under --harness=no-anchored-dfa (endmark arm): `(?:\s+|x\s*?)$` on "x\n" relocates over the view-based forward machine and the tagged reverse one, which disagree about the end, and (as written) loses (0,1). TODAY the plant is LOUD instead (r147 S890-HEADER, also at BASE): `internal error: mark_prio found no tie` on every tagged compile, so detection is by that compile failure.
# Reach: `(?:\s+|x\s*?)$` under --harness=no-anchored-dfa takes form tagged, mark_prio state-dependent (--emit-facts' end_mark: the form is internal bookkeeping with no
# stamp, D164 add. 2 Q4, and a DFA artifact has no --emit-ir listing).
SAB_ID='S890-forward-unlowered'
SAB_FILE='src/core/compile.c'
SAB_SUITES='endmark'
SAB_DESC='the tagged form'\''s forward (and anchored) machine built WITHOUT the end mark'\''s lowering: a mixed artifact (S1)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S890.'
SAB_REACH='"$TREE/build/pcrec-harness" --emit-facts --features all --harness=no-anchored-dfa --pattern "(?:\\s+|x\\s*?)$" | grep -F "form=tagged,prio=state-dependent" >/dev/null && echo REACH-FORM'
SAB_REACH_EXPECT='REACH-FORM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_build_nfa(cx, root, &job->xnfa, false, false, &lo, true);'
SAB_AFTER='    pcrec_build_nfa(cx, root, &job->xnfa, false, false, &pcrec_nfa_lower_erase, true);   /* SABOTAGE S890 */'
