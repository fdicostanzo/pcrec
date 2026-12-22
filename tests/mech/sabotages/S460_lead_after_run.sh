#!/usr/bin/env bash
# S460 ([K82], lane k82fix) -- THE LEAD IS EMITTED AFTER THE RUN SEARCH.
#
# The point of the row is ORDER: a window lacking the rare byte must cost one
# memchr and never the run search. This plant emits the one-byte check after
# the run call, so userpass's run search (a pass on every call, K82 cause A)
# runs first again and '=' only rejects after it. Answer-invisible. Detector:
# run_prechecks.sh §5.11, whose lead is the first `!memchr(...)` ABOVE the
# first `rx_reqrun(` call (reads "-").
# RE-AIMED 2026-10-06 ([MEMFN] R4c REPLACE, lane r4ccore): the ORDER is now the predicates' order in the pre-check site's description (req_site_define), pcrec-side; the plant puts the lead after the run, as before.
SAB_ID="S460-lead-after-run"
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES="prechecks"
SAB_DESC="the set-leads row's one-byte check is emitted after the run search instead of before it, so the run search's cost is paid on every call the rare byte would have rejected"
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/k82fix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S460."
# [K192] the witness is the VM route: a DFA re-entry keeps the lead as its own gate.
SAB_REACH='"$PCREC" --features all -p rx --engine=vm -o "$REACH_TMP/o.c" --pattern "(?:user|USER)[ \\t]*=" && grep -q "^#define RX_REQ_RUN \"55534552@0/dfdfdfdf\"" "$REACH_TMP/o.c" && grep -q "!memchr(subject + search_from, 61," "$REACH_TMP/o.c" && echo REACH-SET-LEADS'
SAB_REACH_EXPECT="REACH-SET-LEADS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (gate >= 0) {
        if (handoff && !nrun) s->ret_pred = (uint8_t)np;   /* the byte IS the landmark */
        p[np].need = gate_need;
        pcrec_memfn_term_byte(&p[np].term[0], 0, gate, gate_need);
        p[np++].nterm = 1;
    }
    if (nrun) {     /* the derived run part: its name only (no window, no term, no need) */
        if (handoff) s->ret_pred = (uint8_t)np;
        p[np++].fn_ref = 1;
    }'
SAB_AFTER='    if (nrun) {   /* SABOTAGE S460: lead after */
        if (handoff) s->ret_pred = (uint8_t)np;
        p[np++].fn_ref = 1;
    }
    if (gate >= 0) {
        if (handoff && !nrun) s->ret_pred = (uint8_t)np;   /* the byte IS the landmark */
        p[np].need = gate_need;
        pcrec_memfn_term_byte(&p[np].term[0], 0, gate, gate_need);
        p[np++].nterm = 1;
    }'
# RE-AIMED 2026-10-11 (lane rlhbuild, [REQ-HANDOFF-L1]): the gate block gained
# the byte landmark's `ret_pred` line (inert where a run ships, `nrun > 0`);
# both texts carry it unchanged. Intent unchanged: the lead after the run.
# RE-AIMED 2026-10-22 (D172 S2 commit 6, lane wsc6): a FUNC part states its
# name and window facts only (`p[np++].fn_ref`, R1: pcrec's ofs_pred_of
# retired); the order of the parts in the description is unchanged, and the
# plant still puts the lead after the run. Intent unchanged.
# RE-AIMED 2026-10-27 (lane reqvm1, [REQRUN-VM]): the kept FUNC part is
# `keep` (the whole run's part on the VM attempt loop's `handoff-attempts`
# rows, else 0); both texts carry it. Intent unchanged: the lead after the run.
# RE-AIMED 2026-11-11 (lane k382, R-38 K38-2): the run is ONE derived part (`nrun` a bool, `fn_ref` 1, no
# `keep`); both texts carry it. Intent unchanged: the lead after the run.
