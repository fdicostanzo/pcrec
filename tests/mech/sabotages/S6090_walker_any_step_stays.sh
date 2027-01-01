# one_writer_design.md section 3, condition 1: a byte stays where its step leads back to the state.
# Witness `^a+(?:$\n)?` on "a".
SAB_ID="S6090-walker-any-step-stays"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker loops also over a byte that leads to an accepting state it stays in, as if it led back'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6090"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^a+(?:$\\\\n)?\' | grep -F $\'    while (at < end && \' >/dev/null && echo REACH-LOOP'
SAB_REACH_EXPECT="REACH-LOOP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'return w->loops && pcrec_dfa_stays(w->d, s, c) && !due;'
SAB_AFTER=$'return w->loops && (pcrec_dfa_stays(w->d, s, c) || (w->d->st[s].tr[c] >= 0 && walk_end(w, w->d->st[s].tr[c], UPC_PLAIN, 0) && pcrec_dfa_stays(w->d, w->d->st[s].tr[c], c))) && !due;   /* SABOTAGE S6090 */'
SAB_FILE2="src/gen/emit_dfa.c"
SAB_COUNT2=1
SAB_BEFORE2=$'               "        (void)subject; (void)end;\\n");'
SAB_AFTER2=$'               "        (void)subject; (void)end; (void)at;\\n");   /* SABOTAGE: so that it builds */'
