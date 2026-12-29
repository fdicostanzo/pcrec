# S5793 ([ENG-TDFA], D241, lane caprepb, 2026-12-27) -- THE STEP OF A VM ARTIFACT WHOSE SEARCH IS THE DFA'S READS THE END SIGNED.
# S5792's site from the other caller: the VM emitter does not say who wrote the span.
SAB_ID="S5793-split-step-reads-the-end-signed"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="spanstore"
SAB_DESC='the VM emitter no longer tells the iterator that the DFA writer wrote the span of a VM-free search, so its step reads the end signed'
SAB_DOC_FIGURE="docs/dev/lanes/caprepb_report.md, Checks run. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5793"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(dog|cat|bird|fish)" | grep -F "*(unsigned __PTRDIFF_TYPE__ *)&c[0][1]" >/dev/null && echo REACH-UNSIGNED-END'
SAB_REACH_EXPECT="REACH-UNSIGNED-END"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.dfa_spans = pcrec_fit_split(&cx->job->fit),'
SAB_AFTER='.dfa_spans = false,   /* SABOTAGE S5793 */'
