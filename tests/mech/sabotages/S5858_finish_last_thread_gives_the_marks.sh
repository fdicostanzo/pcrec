# S5858 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A thread that reaches a state another thread has passed gives its own marks to everything found so far (design plant `origin`).
# Meant for `(a)?(.)*.` (tests/captures/finish_pops.py).
SAB_ID="S5858-finish-last-thread-gives-the-marks"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='a thread that reaches a state another thread has passed gives its own marks to everything found so far (design plant `origin`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5858"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(a)?(.)*." 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (cl->seen0[s] == cl->gen) break;'
SAB_AFTER=$'                if (cl->seen0[s] == cl->gen) {   /* SABOTAGE S5858 */\n                    for (int x = 0; mk && x < cl->nout; x++) {\n                        mk->vb->from[x] = mk->place;\n                        mk->vb->chain[x] = pid;\n                    }\n                    break;\n                }'
