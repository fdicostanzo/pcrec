#!/usr/bin/env python3
"""mkplants.py TREE : writes this lane's planted mistakes into a borrowed copy of the source; each is live only when hunt_plant has its number."""
import sys
T = sys.argv[1]
def ed(f, *prs):
    p = f'{T}/{f}'; s = open(p).read()
    for a, b in prs:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(p, 'w').write(s)
def first(f, marker, a, b):   # the first occurrence of a after marker
    p = f'{T}/{f}'; s = open(p).read(); i = s.index(marker); j = s.index(a, i); s = s[:j] + b + s[j + len(a):]; open(p, 'w').write(s)
ed('src/core/arena.c', ('#include "core/internal.h"', '#include "core/internal.h"\nint hunt_plant;'))
s = open(f'{T}/src/core/internal.h').read(); i = s.index('static inline'); s = s[:i] + 'extern int hunt_plant;\n' + s[i:]; open(f'{T}/src/core/internal.h', 'w').write(s)
D = 'src/gen/emit_dfa.c'
# 1 K182: the machine is re-seeded at the landing also when the skip did not move
first(D, 'static void pf_emit_ofs_land(', '"%sif (cand != scan_position) {\\n", ind', 'hunt_plant == 1 ? "%sif (1) {\\n" : "%sif (cand != scan_position) {\\n", ind')
# 2 the handoff goes back one byte too few (K >= 0); 3 one byte too far on (K < 0)
ed(D, ('    bool in_place = strcmp(target, hit) == 0;\n', '    bool in_place = strcmp(target, hit) == 0;\n    if (hunt_plant == 2 && k > 0) k--;\n    if (hunt_plant == 3 && k < 0) k--;\n'))
# 4 the start search may look again for a run inside a lookbehind on a machine that does not read the lookbehind
ed(D, ('return !pcrec_bound_negative(k) || pcrec_dfa_primed(d);', 'return hunt_plant == 4 || !pcrec_bound_negative(k) || pcrec_dfa_primed(d);'),
      ('if (pcrec_bound_negative(kb) && !pcrec_dfa_primed(f->d))', 'if (hunt_plant != 4 && pcrec_bound_negative(kb) && !pcrec_dfa_primed(f->d))'))
# 5 a byte that only one way of the pattern can have at an offset is left out of that offset's set
ed('src/facts/kset.c', ('        for (int i = 0; i < w.ncur; i++) {\n            const uint8_t *cls = w.nfa->st[w.cur[i]].cls;\n            for (int b = 0; b < 256; b++) if (cls_has(cls, (unsigned)b)) set[b] = 1;',
                         '        for (int i = hunt_plant == 5 && w.ncur > 1; i < w.ncur; i++) {\n            const uint8_t *cls = w.nfa->st[w.cur[i]].cls;\n            for (int b = 0; b < 256; b++) if (cls_has(cls, (unsigned)b)) set[b] = 1;'))
# 6 start set: a loop of minimum 0 is taken to run; 7 an alternation with an empty branch is taken to consume
ed('src/facts/startset.c', ('if (a->u.rep.rmin < 1) b.nullable = true;', 'if (a->u.rep.rmin < 1 && hunt_plant != 6) b.nullable = true;'),
   ('u.nullable = u.nullable || b.nullable;', 'u.nullable = hunt_plant != 7 && (u.nullable || b.nullable);'))
# 8 the end window forgets the final newline
ed('src/facts/endwin.c', ('return w + (pin == PCREC_EPIN_Z ? 0 : EW_EOL_SLACK);', 'return w + (pin == PCREC_EPIN_Z ? 0 : hunt_plant == 8 ? 0 : EW_EOL_SLACK);'))
# 9 the minimum width is one too high
ed(D, ('return s->route == CAND_ROUTE_VM ? s->vm->root_minw : pcrec_fact_width(s->cx)->bmin;', 'return (s->route == CAND_ROUTE_VM ? s->vm->root_minw : pcrec_fact_width(s->cx)->bmin) + (hunt_plant == 9);'))
# 10 pinned start without its test of the seeds; 11 fixed width where the width is only a minimum
ed(D, ('    if (pcrec_dfa_needs_seed(fd)) {\n        for (int u = 0; u < fd->natoms; u++) {\n            int su = fd->s1u[u];\n            if (su < 0) return false;                       /* the LIVENESS half */',
       '    if (pcrec_dfa_needs_seed(fd) && hunt_plant != 10) {\n        for (int u = 0; u < fd->natoms; u++) {\n            int su = fd->s1u[u];\n            if (su < 0) return false;                       /* the LIVENESS half */'),
      ('return w->bmin >= 0 && w->bmin == w->bmax;', 'return w->bmin >= 0 && (w->bmin == w->bmax || (hunt_plant == 11 && w->bmax == w->bmin + 1));'))
# 12 the one-character fact ignores an assertion after the character
ed('src/facts/kset.c', ('if (L->w.asrt) return PF_WHY_ASSERT_AFTER;', 'if (L->w.asrt && hunt_plant != 12) return PF_WHY_ASSERT_AFTER;'))
# 13 the landmark walk although the text before the landmark can hold it
ed('src/gen/lmwalk.c', ('        if (st->alpha[k] & st->set[k]) return false;\n', '        if (st->alpha[k] & st->set[k] && hunt_plant != 13) return false;\n'))
# 14 the start anchor of a loop that may make no pass; 15 an alternation is anchored when its last branch is; 16 the character before the start: a later branch's is left out where an earlier one has some near it
A = 'src/facts/startanch.c'
ed(A, ('if (a->u.rep.rmin >= 1) { a = a->l; continue; }', 'if (a->u.rep.rmin >= 1 || hunt_plant == 14) { a = a->l; continue; }'),
      ('    f->bits &= g->bits;\n', '    if (hunt_plant == 15) f->bits |= f->bits == ~0u ? 0 : g->bits; else f->bits &= g->bits;\n'),
      ('f->prev.w[i] |= g->prev.w[i];', 'f->prev.w[i] |= hunt_plant == 16 && f->prev.w[i] ? 0 : g->prev.w[i];'))
# 17 needed bytes: a loop that may make no pass gives its body's
ed('src/facts/req.c', ('    int m = a->u.rep.rmin, n = a->u.rep.rmax;\n    RbRep q', '    int m = hunt_plant == 17 && !a->u.rep.rmin && a->u.rep.rmax ? 1 : a->u.rep.rmin, n = a->u.rep.rmax;\n    RbRep q'))
# 18 _next goes on one byte after the end of a match; 19 after an empty match it tries again one byte further on
I = 'src/gen/emit_iter.c'
ed(I, ('            "}\\n\\n", p, end, p, end);', '            "}\\n\\n", p, end, p, hunt_plant == 18 ? "(c[0][1] + 1)" : end, hunt_plant == 19 ? " + 1" : "");'),
      ('            "}\\n\\n", end, p, end, p);', '            "}\\n\\n", end, p, hunt_plant == 18 ? "(c[0][1] + 1)" : end, p);'),
      ('"        *lop = (size_t)c[0][0];\\n"', '"        *lop = (size_t)c[0][0]%s;\\n"'))
# 20 the offset skip stops one position before the last that fits; 21 after a near miss it goes on two positions later
s = open(f'{T}/memfn/src/kit.h').read(); i = s.rindex('#endif'); open(f'{T}/memfn/src/kit.h', 'w').write(s[:i] + 'extern int hunt_plant;\n' + s[i:])
ed('memfn/src/ofsskip.c', ('        if (last > maxk) maxk = last;\n    }\n    return maxk;', '        if (last > maxk) maxk = last;\n    }\n    return maxk + (hunt_plant == 20);'))
first('memfn/src/ofsskip.c', 'static int memchr_body(', 'o->puts(o->u,   "        pos = cand + 1;\\n"', 'kit_out(o, "        pos = cand + %d;\\n", 1 + (hunt_plant == 21));\n    o->puts(o->u, ""')
# 22 the kit's window find does not look at the text's last byte
ed('memfn/src/window_find.c', ('rc->Q, p, rc->N, rc->S, p, byte, rc->N, d ? "(" : "", p, d ? ")" : "");', 'rc->Q, p, rc->N, rc->S, p, byte, rc->N, d ? "(" : "", p, hunt_plant == 22 ? d ? " + 1)" : " - 1" : d ? ")" : "");'))
# 23 a needed byte's latest place in the match is one too low
ed('src/facts/facts.c', (': pf->req_byte >= 0        ? pcrec_bound_of(pf->req_set.maxoff[pf->req_byte])', ': pf->req_byte >= 0        ? pcrec_bound_of(pf->req_set.maxoff[pf->req_byte] - (hunt_plant == 23 && pf->req_set.maxoff[pf->req_byte] > 0 && pf->req_set.maxoff[pf->req_byte] < PCREC_W_UNBOUNDED))'))
# 24 the walk from the end: a match that ends by consuming the final newline is taken to be impossible
ed(D, ('        if (d->st[st].tr[cls] >= 0) return true;\n', '        if (d->st[st].tr[cls] >= 0) return hunt_plant != 24;\n'))
