# S5471 — [ENG-TDFA] U4d-ii, review r373 F2: A COMPOUND LOSES ITS PARTS'
# DECISION ROWS (src/gen/emit_compound.c, `part_splice`).
#
# THE DEFECT IT STANDS FOR: a compound artifact whose text carries its parts'
# stamps and whose `--emit-facts` decisions section does not list them. The
# check parses the emitted C by its own rule, so it shares no source with the
# record.
#
# `facts` (tests/codegen/run_facts_checks.sh, [facts-decisions], its
# `compound` witness) is its only detector.
SAB_ID="S5471-facts-part-decisions-dropped"
SAB_FILE="src/gen/emit_compound.c"
SAB_SUITES="facts"
SAB_DESC="part_splice stops copying a part's decision rows, so a compound's decisions section loses every part stamp its text carries; no artifact byte moves"
SAB_DOC_FIGURE="facts:1fail expected ([facts-decisions] on the compound witness). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5471."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (const PcrecDecision *d = f->decs; d; d = d->next)
        pcrec_dec_note(c->cx, d->stamp, d->value);'
SAB_AFTER='    (void)0;   /* SABOTAGE S5471 */'
