# S5399 (K258) -- the counter rung's cut tail runs the loop as written.
SAB_ID='S5399-cut_lazy_tail_left_lazy'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/atomic_groups/lazy_open_tail.rxt'
SAB_DESC='vm_counter_rep hands vm_star the written preference where it cuts at the exit: a proved-possessive lazy loop leaves at once and the cut drops the rest; (?>a){8,}?c answers 22..31 for 0..31'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5399.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    a->u.rep.greedy || a->u.rep.possessive);
            vm_lbl(v, cutl,'
SAB_AFTER='                    a->u.rep.greedy);   /* SABOTAGE S5399 */
            vm_lbl(v, cutl,'
