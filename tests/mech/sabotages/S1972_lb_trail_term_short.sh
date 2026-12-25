# S1972 ([VLOOKBEHIND] stage 1, design §7 W12 (b)) -- THE TRAIL TERM, 2 + range alternatives.
SAB_ID="S1972-lb-trail-term-short"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="harness"
SAB_HARNESS_RXTFLAGS="-fno-long-lookaround-dfa"   # RE-AIMED 2026-12-14 (u3mech): the U3 flip hosts this witness on the DFA; the VM loop this plant reaches is the deny's program
SAB_HARNESS_TARGET="tests/lookaround/lookbehind_variable_witness.rxt"
SAB_DESC='the trail term charges no entry per varying branch (today'\''s constant 2)'
SAB_DOC_FIGURE='PREDICTED (vlookbehind.md §7, lane vlbbuild): W12 (b) red ((?<=a{1,2}|b{1,2})x on abx: PCREC_ERR_FRAMES); a single range branch one short is masked by the +1 (design §7).'
SAB_COUNT=1
SAB_BEFORE='    cost_charge(c, 1 + a->u.look.nbranch, 2 + vm_lb_nvaries(a));'
SAB_AFTER='    cost_charge(c, 1 + a->u.look.nbranch, 2 + vm_lb_nvaries(a));
    c->trail -= vm_lb_nvaries(a);   /* SABOTAGE S1972 */'
