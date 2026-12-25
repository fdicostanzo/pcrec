"""floor2_patch.py TREE -- the backward pass's floor at the entry's jump, for a SCRATCH copy that already has feature_patch.py and r332_fixes.patch.
Environment: FLOOR=1 the composite's backward pass, FLOOR=2 the character walk's too, FLOOR=late the refuted floor + 1 (a control that must go red);
CARET_F1=1 a scan proves the needed byte only where every start state is the one that scans (review r336 F1), CARET_F1=moved the same for moved patterns only."""
import sys
T = sys.argv[1]; F = T + "/src/gen/emit_dfa.c"; s = open(F).read()
def sub(a, b):
    global s; assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
sub('    pcrec_sb_puts(c, "    if (last_accept_position == (size_t)-1) return 0;\\n"\n               "    {\\n"\n               "        size_t match_end_position',
    '    if (getenv("FLOOR") && cand_finish_of(cx, CAND_ASK_BODY) != CAND_ROUTE_VM && req_use(cx) == REQ_USE_HANDOFF)\n'
    '        pcrec_sb_puts(c, getenv("FLOOR")[0] == \'l\' ? "    search_from = handoff_position + 1;\\n" : "    search_from = handoff_position;\\n");\n'
    '    pcrec_sb_puts(c, "    if (last_accept_position == (size_t)-1) return 0;\\n"\n               "    {\\n"\n               "        size_t match_end_position')
sub('    const char *ra = isl_atom(cx, &tr, r), *floor = isl_back_floor(cx);\n',
    '    const char *ra = isl_atom(cx, &tr, r), *floor = isl_back_floor(cx);\n'
    '    if (getenv("FLOOR") && getenv("FLOOR")[0] == \'2\' && req_use(cx) == REQ_USE_HANDOFF) pcrec_sb_puts(c, "    search_from = handoff_position;\\n");\n')
sub('    dfa_cand_scan(cx, CAND_SLOT_PRESENCE, cs);\n    /* The scan counts though',
    '    dfa_cand_scan(cx, CAND_SLOT_PRESENCE, cs);\n'
    '    if (getenv("CARET_F1") && cand_route_of(cx) == CAND_ROUTE_DFA && (cx->caret_moved || getenv("CARET_F1")[0] == \'1\') &&\n'
    '        pcrec_artifact_has_dfa_scan(cx) && pcrec_dfa_needs_seed(&cx->job->dfa)) { memset(cs, 0, sizeof *cs); cs->byte = -1; }\n'
    '    /* The scan counts though')
if "#include <stdlib.h>" not in s: s = s.replace('#include <string.h>', '#include <string.h>\n#include <stdlib.h>', 1)
open(F, "w").write(s)
# main's selection text moved since feature_patch.py (its replace is silent): the row `attempt-look` and the two readers that name the node
F = T + "/src/opt/select_engine.c"; s = open(F).read()
sub("    if (!bot_outside_looks(a) || !pcrec_look_product_first_lb(cx))", "    if (!caret_attempt(cx, a) || !pcrec_look_product_first_lb(cx))")
sub("    const bool attempt = bot_outside_looks(root);", "    const bool attempt = caret_attempt(cx, root);")
sub("earliest_dfa_excluding(cx, root, bot_outside_looks(root), &n);", "earliest_dfa_excluding(cx, root, caret_attempt(cx, root), &n);")
open(F, "w").write(s)
# since K235 a compound part that is REFUSED fails the whole compile: the split's admission asks beforehand whether its start part, one attempt, can host the look-behind
F = T + "/src/core/compound.c"; s = open(F).read()
sub("    if (cx->job->fit.chosen != ENGM_DFA || !caret_floor(w->root) ||", "    if (!caret_env(\"CARET_HOSTLB\", '0') && pcrec_look_product_first_lb(cx)) return false;\n    if (cx->job->fit.chosen != ENGM_DFA || !caret_floor(w->root) ||")
open(F, "w").write(s)
# CARET_F1 for the landmark walk: a moved pattern asks for its needed byte ahead of the walk, once a call, as its attempt scan does today
F = T + "/src/gen/emit_dfa.c"; s = open(F).read()
sub('    pcrec_sb_puts(c, "    size_t landmark_position = search_from;\\n"\n               "    size_t lmwalk_reach', '    const bool front_ = getenv("CARET_F1") && precheck && (cx->caret_moved || getenv("CARET_F1")[0] == \'1\');\n    if (front_) { emit_presence_only(cx, c, "    "); precheck = false; }\n    pcrec_sb_puts(c, "    size_t landmark_position = search_from;\\n"\n               "    size_t lmwalk_reach')
open(F, "w").write(s)
