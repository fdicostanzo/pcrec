# S5260 (lane stampabi, 2026-12-23) -- K233: A PART IS STAMPED FOR AN ANCHORED MACHINE IT DOES NOT HOLD.
#
# A compound part has no `_match` entry, so its anchored machine is written
# nowhere; the member fold keeps it. Where the two encodings differ the stamp
# no longer agrees with the tables, the part is refused and the pattern loses
# its compound form: the RX__Q / RX__F witnesses of table_stamp_check.py.
SAB_ID="S5260-part-keeps-absent-anchored"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="dfastamps"
SAB_DESC="the member fold keeps the anchored machine of an artifact with no _match entry"
SAB_DOC_FIGURE="PREDICTED: dfastamps [table] red on the two compound-part witnesses (RX__Q, RX__F)."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!(m & CAND_ML) && !dfa_match_entries_emitted(cx) && !pcrec_fit_split(&cx->job->fit))
        m &= ~(unsigned)CAND_MA;'
SAB_AFTER='    /* SABOTAGE S5260: kept */'
