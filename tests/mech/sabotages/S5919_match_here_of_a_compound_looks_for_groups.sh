# S5919 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- Match-here of a compound, which reports no group, asks for a search that finds them.
# Meant for `(?:^|,)(\w*)$` (tests/captures/finish_pops.py).
SAB_ID="S5919-match-here-of-a-compound-looks-for-groups"
SAB_FILE="src/gen/emit_compound.c"
SAB_SUITES="moving"
SAB_DESC=$'match-here of a compound, which reports no group, asks for a search that finds them'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5919"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:^|,)(\\\\w*)$\' | grep -E "int r = rx__\\\\w+__span[(]ctx->" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'sh->facts[0].moving && !caps ? "_span" : "search"'
SAB_AFTER=$'false ? "_span" : "search"   /* SABOTAGE S5919 */\n                                   '
