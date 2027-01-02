# The search of a part that finds groups is a wrapper, and that one can be copied although the body behind it holds a table.
# Seen by the fixture `list-find-body` of tests/partlayout (review r457 F7).
SAB_ID="S6156-walker-find-body-told-uncopyable"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="partlayout"
SAB_DESC=$'a control that lays out the wrapper of a find body with a list of words is held, and silently not followed'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6156"
SAB_REACH=$'"$PCREC" --engine=dfa --features all --part-residual=shared --emit-facts --pattern \'^.*(error|warning|fatal|panic|timeout|refused|denied|failed)|x+$\' | grep -F \'P8 residual-shared\' >/dev/null && echo REACH-P8'
SAB_REACH_EXPECT="REACH-P8"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (walk_write(&w, bound->u.bound.one, &defs, &walk) && !pcrec_entry_is_body(cx, ent))'
SAB_AFTER=$'    if (walk_write(&w, bound->u.bound.one, &defs, &walk))   /* SABOTAGE S6156 */'
