#!/usr/bin/env bash
# S5137 (K216, review r308 F3) -- re-basing a definition writes the list its references share in place, once per reference.
SAB_ID='S5137-shared_list_rebased_in_place'
SAB_FILE='src/parse/rxt_compose.c'
SAB_SUITES='definitions'
SAB_DESC='re-basing a definition writes the list its references share in place, once per reference: the second reference to a name of several groups reads other groups: wrong answers, no message'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5137.'
SAB_REACH_POP='tests/definitions/composed.rxtin|^pattern .z.[(][?]&dupref[)]b|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        void **made = pcrec_keymap_at(&cx->arena, &lists,
                                      (uintptr_t)pr->node->u.bref.refs);
        if (*made) { pr->node->u.bref.refs = *made; continue; }
        int *fresh = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *fresh);
'
SAB_AFTER='        void *none = NULL, **made = &none;   /* SABOTAGE S5137 */
        (void)lists;
        int *fresh = (int *)(uintptr_t)pr->node->u.bref.refs;
'
