# S5936 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- An artifact over a size limit by its groups' walk is not told --no-captures.
# Meant for `((a)|ab){0,20}c` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5936-size-refusal-silent-about-the-groups"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC=$'an artifact over a size limit by its groups\' walk is not told --no-captures'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5936"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'^(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)\\\\W(.+)$\' 2>&1 | grep -E \'bytes of emitted code\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    return walk && n >= walk && n - walk <= cap;\n'
SAB_AFTER=$'    return false && walk && n - walk <= cap;   /* SABOTAGE S5936 */\n'
