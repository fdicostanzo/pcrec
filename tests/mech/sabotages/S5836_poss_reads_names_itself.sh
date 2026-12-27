#!/usr/bin/env bash
# S5836 (K266, review r404 F1, lane k266c) -- possessify marks the groups that are read in a walk of its own
SAB_ID='S5836-poss_reads_names_itself'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_DESC='possessify marks the groups that are read in a walk of its own, which reads a name'\''s member list at every reference: same answers, quadratic, and no step counted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5836.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^read -r bp1 bw1 bs1|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='static const bool *read_build(Ctx *cx, const Ast *root)
{
    const int n = (int)cx->ncap + 1;
    bool *read = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *read);
    pcrec_bref_mark(&cx->arena, root, read, n);'
SAB_AFTER='static void read_own(void *ud, const Ast *a)   /* SABOTAGE S5836 */
{
    bool *read = ud;
    if (a->k == A_BREF)
        for (int i = 0; i < a->u.bref.nrefs; i++) read[a->u.bref.refs[i]] = true;
}
static const bool *read_build(Ctx *cx, const Ast *root)
{
    const int n = (int)cx->ncap + 1;
    bool *read = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *read);
    pcrec_ast_visit(root, read_own, read);'
