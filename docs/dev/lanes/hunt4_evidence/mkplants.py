#!/usr/bin/env python3
"""mkplants.py TREE : this lane's planted mistakes, written into a borrowed copy of the source; each is live only when hunt_plant has its number."""
import sys
T = sys.argv[1]
def ed(f, *prs):
    p = f'{T}/{f}'; s = open(p).read()
    for a, b in prs:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(p, 'w').write(s)
ed('src/core/arena.c', ('#include "core/internal.h"', '#include "core/internal.h"\nint hunt_plant;'))
s = open(f'{T}/src/core/internal.h').read(); i = s.index('static inline'); s = s[:i] + 'extern int hunt_plant;\n' + s[i:]; open(f'{T}/src/core/internal.h', 'w').write(s)
D, B = 'src/gen/emit_dfa.c', 'src/ir/dfa.c'
# 1 K277 undone; 2 its bound one too wide
ed(D, ('    return acc_rec_of(f) != ACC_REC_MIN || next <= v + 1;', '    if (hunt_plant == 1) return true;\n    return acc_rec_of(f) != ACC_REC_MIN || next <= v + 1 + (hunt_plant == 2);'),
# 3 the backward walk keeps the last start, not the least
      ('return f->accv ? ACC_REC_KEEP : f->dir->reverse ? ACC_REC_MIN : ACC_REC_PLAIN;', 'return f->accv ? ACC_REC_KEEP : f->dir->reverse && hunt_plant != 3 ? ACC_REC_MIN : ACC_REC_PLAIN;'),
# 4 at position 0 what is still pending is not resolved
      ('    if (f->edge_is_acc) return;', '    if (f->edge_is_acc || hunt_plant == 4) return;'),
# 5 the walk stops at the search start, though a lookbehind is still being read
      ('    pcrec_sb_printf(c, "%sif (%s == 0) {\\n", ind, f->bound);\n    emit_edge_record', '    pcrec_sb_printf(c, hunt_plant == 5 ? "%sif (%s + 1) {\\n" : "%sif (%s == 0) {\\n", ind, f->bound);\n    emit_edge_record'),
# 6 a forward constant record forgets the distance
      ('    if (r == ACC_REC_KEEP) pcrec_sb_printf(c, "%s%s = %du;\\n", ind, f->accv, v);', '    if (r == ACC_REC_KEEP && hunt_plant != 6) pcrec_sb_printf(c, "%s%s = %du;\\n", ind, f->accv, v);'),
# 7 the one-seed walk from the end forgets the empty match at the end
      ('    bool zero_at_n = sn >= 0 &&', '    bool zero_at_n = hunt_plant != 7 && sn >= 0 &&'),
# 18 a stop inside a counted run records the state's start one place off
      ('        acc_record_const(c, f, dfa_fragf(f->cx, "%s        ", ind), f->dir->posv, accval,\n                         "   // the run stopped inside the edge");',
       '        acc_record_const(c, f, dfa_fragf(f->cx, "%s        ", ind), f->dir->posv, accval + (hunt_plant == 18 && accval > 1),\n                         "   // the run stopped inside the edge");'))
# 8 a run's states need not share their twin; 9 nor their distance; 10 a twin may head a run
ed('src/opt/scanedge.c', ('        && d->st[t].twin == d->st[s].twin;', '        && (hunt_plant == 8 || d->st[t].twin == d->st[s].twin);'),
   ('    return pcrec_dview_accept_cmp(a, b) == 0;', '    return hunt_plant == 9 ? a->accept == b->accept : pcrec_dview_accept_cmp(a, b) == 0;'),
   ('if (w >= 0 && w < d->n) { indeg[w]++; viewtgt[w] = true; }', 'if (w >= 0 && w < d->n) { indeg[w]++; viewtgt[w] = hunt_plant != 10; }'))
# 11 the minimizer does not compare distances; 12 nor twins
ed('src/opt/minimize.c', ('    int c = pcrec_dview_accept_cmp(x->v, y->v);', '    int c = hunt_plant == 11 ? x->v->accept - y->v->accept : pcrec_dview_accept_cmp(x->v, y->v);'),
   ('while (hi < k && pcrec_dview_accept_cmp(key[hi].v, key[lo].v) == 0)', 'while (hi < k && (hunt_plant == 11 ? key[hi].v->accept == key[lo].v->accept : pcrec_dview_accept_cmp(key[hi].v, key[lo].v) == 0))'),
   ('        if (s->twin > 0) { tail[nt]', '        if (s->twin > 0 && hunt_plant != 12) { tail[nt]'))
# 13 the start with the first, not the least, distance; 14 the edge value taken from the first that survives; 15 a checker is dropped one byte too early
ed(B, ('if (cp->adist < 0 || d < cp->adist) cp->adist = d;', 'if (cp->adist < 0 || (d < cp->adist && hunt_plant != 13)) cp->adist = d;'),
   ('        if (best < 0 || dist < best) best = dist;', '        if (best < 0 || (dist < best && hunt_plant != 14)) best = dist;'),
   ('for (int depth = 0; nl > 0 && depth < w; depth++) {', 'for (int depth = 0; nl > 0 && depth < w - (hunt_plant == 15); depth++) {'),
# 16 the walk before the search start reads one byte too few; 17 the census of distances misses a distance of one
   ('    pt->before = pcrec_nfa_side_reach(nfa, CHK_CONSUMED);', '    pt->before = pcrec_nfa_side_reach(nfa, CHK_CONSUMED);\n    if (hunt_plant == 16 && pt->before > 1) pt->before--;'),
   ('    return d->st[v].up[u].accept && d->st[v].up[u].adist != 0;', '    return d->st[v].up[u].accept && d->st[v].up[u].adist > (hunt_plant == 17);'))
