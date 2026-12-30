#!/usr/bin/env bash
# S5468 (K261 R-4, lane k261; docs/dev/lanes/k261_report.md) -- the tagged rev-end walk's re-scan no longer moves to the proved start
# The re-scan then begins at the caller's `search_from`: the answer is the same (the leftmost match is found again) but the
# start-byte skip sits in a scan that begins at no proved start, on an artifact still stamped "rev-end".
# Detector: tests/startset/dfahat_checks.py's [dfa-route], [dfa-proved] and the manifest's census rule, which read the
# relocate off the text; a rule that admitted the bare name `rev-end` would pass this plant.
# Reach: `((?<=\W)\n?\s+?$)` is a `rev-end` artifact with the skip on the clean tree under -fno-vm-free-search (U4d-iv: by default
# the DFA finishes its search, on the machine and tables of the pattern without its group, which has no skip).
SAB_ID='S5468-rescan-not-from-the-proved-start'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='dfahatstruct'
SAB_DESC='the tagged rev-end walk re-scans from search_from, not from the start it proved: the start-byte skip in a scan the route rule refuses'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5468.'
SAB_REACH='"$PCREC" --features all -fno-vm-free-search -p rx -o "$REACH_TMP/o.c" --pattern "((?<=\\W)\\n?\\s+?$)" && grep -q "^#define RX_DFA_SCAN \"rev-end\"" "$REACH_TMP/o.c" && grep -q "^#define RX_DFA_PREFILTER \"first-" "$REACH_TMP/o.c" && echo REACH-SKIP'
SAB_REACH_EXPECT='REACH-SKIP'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    fwd->accv = "forward_dist";
    pcrec_sb_puts(c, "    }\n"
               "    search_from = revend_start;\n");'
SAB_AFTER='    fwd->accv = "forward_dist";
    pcrec_sb_puts(c, "    }\n");   /* SABOTAGE S5468 */'
