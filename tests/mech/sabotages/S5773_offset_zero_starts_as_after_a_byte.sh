# S5773 -- [ENG-ABS-CARET, r405 F6, lane caretua5] a seeded forward scan starts offset 0 in the state of a byte before it.
#
# WHAT IT BREAKS. `^` in a one-pass search is that one state: `^a|b` finds nothing on "a".
#
# WHERE IT IS SEEN. tests/startset/dfahat_checks.py [dfa-bot] (own_start), and the corpus answers.
SAB_ID="S5773-offset-zero-starts-as-after-a-byte"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="dfahatstruct"
SAB_DESC='the forward scan starts offset 0 in the state a byte before the start would seed'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5773."
SAB_REACH='"$PCREC" --features all -o - --pattern "^a|b" | grep "forward_state = search_from.*rx_forward_seed_state" >/dev/null && echo REACH-SEEDED'
SAB_REACH_EXPECT="REACH-SEEDED"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                     f->p, f->dir->c.name, byte, dfa_s0_cell(f));'
SAB_AFTER='                     f->p, f->dir->c.name, byte, strcmp(f->dir->c.name, "forward") ? dfa_s0_cell(f)
                         : f->repr->cell_of(pcrec_dfa_seed_of(f->cx, f->d, 0, upc_of_class(f->d, 0)), f->d));   /* SABOTAGE S5773 */'
