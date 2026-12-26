# S5612 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.2) -- the tie's own scan begins where the search began and not at the match's start.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5612-tie-scan-starts-at-the-search-start"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="vmfree"
SAB_DESC='the tie'"'"'s own scan begins where the search began and not at the match'"'"'s start'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5612."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(x)(?:(?:a|ab|b)*(?:\\n|\\n\\n)?)\$" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_puts(c, "        size_t scan_position = revend_start;\n"
               "        size_t last_accept'
SAB_AFTER='    pcrec_sb_puts(c, "        size_t scan_position = search_from;\n"   /* SABOTAGE S5612 */
               "        size_t last_accept'
