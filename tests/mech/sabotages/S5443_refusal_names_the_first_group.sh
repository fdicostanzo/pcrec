# S5443 ([ENG-TDFA] U4c, lane capu4c; docs/design/dfa_engine/fixcap_design.md sections 4.4, 4.6) -- the `&` refusal for captures names the pattern's first group, a fixed one, instead of the first one the DFA cannot report.
# Detector: tests/captures/run_fixed_captures.sh (every group on every entry against libpcre2; the refusals' whole messages).
SAB_ID="S5443-refusal-names-the-first-group"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="fixedcaps"
SAB_DESC='the `&` refusal for captures names the pattern'"'"'s first group, a fixed one, instead of the first one the DFA cannot report'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5443."
SAB_REACH='"$PCREC" --features all,bool-ops -p rx -o "$REACH_TMP/o.c" --pattern "(a)b&(c|a)b" 2>&1 | grep -q "captures need the VM engine" && echo REACH-REFUSED'
SAB_REACH_EXPECT="REACH-REFUSED"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (a->k == A_CAP) return go->g[a->u.cap.no].value == PF_GV_TRACKED;'
SAB_AFTER='if (a->k == A_CAP) return true;   /* SABOTAGE S5443 */'
