#!/usr/bin/env python3
"""mkplants.py TREE : writes this lane's planted mistakes into a borrowed copy of the source; each is live only when hunt_plant has its number."""
import sys, re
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
V = 'src/gen/emit_vm.c'
CP = 'static void vm_counter_phase(Vm *v, int entry, const Ast *a, int count,\n                             int next, int ctr, bool optional, long long bw,\n                             int lastg)\n{'
# 1 the optional phase does not reset the shared counter
first(V, CP, 'vm_set(v, ctr, "0", "counter rung: iteration counter (trailed)");', 'if (!(hunt_plant == 1 && optional)) vm_set(v, ctr, "0", "counter rung: iteration counter (trailed)");')
# 2 the trip guard leaves one trip early when the count is a multiple of K
first(V, CP, '"slot_values[%d] + %d > %d", ctr, K, count)', 'hunt_plant == 2 ? "slot_values[%d] + %d >= %d" : "slot_values[%d] + %d > %d", ctr, K, count)')
# 3 the run-time follow-minimum counts the copy in hand as still owed
first(V, CP, 'bw, count - (i + 1), ctr));', 'bw, count - (i + 1) + (hunt_plant == 3), ctr));')
# 4 the lazy counter loop prefers the body (greedy arm for both)
first(V, CP, '} else if (a->u.rep.greedy) {', '} else if (a->u.rep.greedy || hunt_plant == 4) {')
# 5 K128: the last mandatory iteration is not the loop's first
ed(V, ('if (a->u.rep.rmax >= 0 || a->u.rep.rmin < 1 || !pcrec_nullable(a->l))\n        return -1;', 'if (hunt_plant == 5 || a->u.rep.rmax >= 0 || a->u.rep.rmin < 1 || !pcrec_nullable(a->l))\n        return -1;'))
# 6 the follow-minimum crosses an atomic group's end
first(V, 'static PCREC_OWN_FRAME void vm_atomic(', 'v->fmin = 0;', 'if (hunt_plant != 6) v->fmin = 0;')
# 7 the span cursor publishes groups when the loop ran no pass
ed(V, ('pcrec_vm_b_guard(v->sb, VG_BRACED, vm_condf(v, "(ptrdiff_t)%s_span_cursor >= "\n                                              "slot_values[%d] + %d", v->p, low, stride));', 'pcrec_vm_b_guard(v->sb, VG_BRACED, vm_condf(v, "(ptrdiff_t)%s_span_cursor >= "\n                                              "slot_values[%d] + %d", v->p, low, hunt_plant == 7 ? 0 : stride));'))
# 8 K258: a lazy loop that is cut at its exit is not run to the top
ed(V, ('vm_star(v, cur, a, cutl, lastg,\n                    a->u.rep.greedy || a->u.rep.possessive);', 'vm_star(v, cur, a, cutl, lastg,\n                    a->u.rep.greedy || (a->u.rep.possessive && hunt_plant != 8));'))
# 9 K29/K214: a cut counter loop with no optional phase, or an open tail, does not cut
first(V, 'static void vm_counter_rep(Vm *v, int entry, const Ast *a, int next,\n                           bool under_atomic)\n{', 'if (cuts) {\n            int cutl', 'if (cuts && hunt_plant != 9) {\n            int cutl')
first(V, 'static void vm_counter_rep(Vm *v, int entry, const Ast *a, int next,\n                           bool under_atomic)\n{', '        if (cuts)\n            vm_cut(', '        if (cuts && hunt_plant != 9)\n            vm_cut(')
# 10 the backward walk's first pass of a group is not kept (an earlier pass overwrites it)
first(V, 'static void vm_rev_emit(', 'pcrec_vm_b_guard(v->sb, VG_INLINE_BRACED, vm_condf(v, "!%s[%d]", R->gs, j));', 'pcrec_vm_b_guard(v->sb, VG_INLINE_BRACED, vm_condf(v, hunt_plant == 10 ? "1 || !%s[%d]" : "!%s[%d]", R->gs, j));')
first(V, 'static void vm_rev_emit(', 'pcrec_vm_b_guard(v->sb, VG_INLINE, vm_condf(v, "!%s[%d]", R->gs, j));', 'pcrec_vm_b_guard(v->sb, VG_INLINE, vm_condf(v, hunt_plant == 10 ? "1 || !%s[%d]" : "!%s[%d]", R->gs, j));')
# 11 the backward rung without its uniqueness tests; 12 without the forward one only
R = 'src/opt/revdet.c'
ed(R, ('if (pcrec_uniq_iteration(R->scratch, a->l, &why)) {', 'if (hunt_plant == 11 || hunt_plant == 12 || pcrec_uniq_iteration(R->scratch, a->l, &why)) {'),
      ('if (pcrec_uniq_iteration(R->scratch, rev, &why)\n                    && rd_alt_disjoint(R->cx, rev)) {', 'if (hunt_plant == 11 || (pcrec_uniq_iteration(R->scratch, rev, &why)\n                    && rd_alt_disjoint(R->cx, rev))) {'))
A = 'src/opt/altnf.c'
# 13 suffix factoring joins loops whose counts differ; 14 whose greed differs
ed(A, ('if (a->u.rep.rmin != b->u.rep.rmin || a->u.rep.rmax != b->u.rep.rmax ||\n                a->u.rep.greedy != b->u.rep.greedy ||',
       'if ((hunt_plant != 13 && (a->u.rep.rmin != b->u.rep.rmin || a->u.rep.rmax != b->u.rep.rmax)) ||\n                (hunt_plant != 14 && a->u.rep.greedy != b->u.rep.greedy) ||'))
# 15 a branch may pass any branch (the adjacency test always says yes); 16 only a branch that writes a group
ed(A, ('if (m->merge) return m->w == j->w;                      /* row 2 / 3 */', 'if (hunt_plant == 15) return true;\n    if (m->merge) return m->w == j->w;'),
      ('           !m->hd.writes;                                   /* row 2 / 3 */', '           (!m->hd.writes || hunt_plant == 16);'))
# 17 the collapsed prefilter keeps an upper limit of one pass
ed('src/ir/nfa.c', ('        rmax = -1;\n        b->nfa->erased', '        rmax = hunt_plant == 17 ? 1 : -1;\n        b->nfa->erased'),
# 18 the DFA's optional copies are one short
   ('for (int i = rmin; i < rmax; i++) {', 'for (int i = rmin + (hunt_plant == 18 && rmax > 8); i < rmax; i++) {'))
# 19 minimum length: a minimum count of zero counts as one
ed('src/opt/mrl.c', ('return pcrec_sat_add(acc, pcrec_sat_mul(a->u.rep.rmin, pcrec_minw(a->l), MRL_MINW_MAX), MRL_MINW_MAX);', 'return pcrec_sat_add(acc, pcrec_sat_mul(hunt_plant == 19 && !a->u.rep.rmin && a->u.rep.rmax > 1 ? 1 : a->u.rep.rmin, pcrec_minw(a->l), MRL_MINW_MAX), MRL_MINW_MAX);'))
# 20 a group in a loop that may make no pass is still given a fixed place; 21 the first pass's place, not the last
ed('src/facts/groups.c', ('if (!*path && a->u.rep.rmin == 0) *path = PF_GR_UNSET_PATH;', 'if (!*path && a->u.rep.rmin == 0 && hunt_plant != 20) *path = PF_GR_UNSET_PATH;'),
   ('go_mul(a->u.rep.rmin - 1, bw)', 'go_mul(hunt_plant == 21 ? 0 : a->u.rep.rmin - 1, bw)'))
# 22 end anchor of a loop body taken when the loop may make no pass; 23 the start anchor
ed('src/facts/endwin.c', ('if (a->u.rep.rmin >= 1) { a = a->l; continue; }', 'if (a->u.rep.rmin >= 1 || hunt_plant == 22) { a = a->l; continue; }'))
ed('src/facts/startanch.c', ('if (a->u.rep.rmin >= 1) { a = a->l; continue; }', 'if (a->u.rep.rmin >= 1 || hunt_plant == 23) { a = a->l; continue; }'))
# 24 K275 undone
ed('src/parse/parse.c', ('a->look_item && rmax < 0 ?', 'a->look_item && rmax < 0 && hunt_plant != 24 ?'))
# 25 a group's caseless reference is not folded in the follow; 26 the left-side test for lazy loops (group 1's 8 and 13)
P = 'src/opt/possessify.c'
ed(P, ('if (f->a->u.bref.caseless) bref_fold(', 'if (f->a->u.bref.caseless && hunt_plant != 25) bref_fold('),
      ('if (P->fq.arm_a && base_ok && !lazy && a->u.rep.rmin >= 1 &&', 'if (P->fq.arm_a && base_ok && (!lazy || hunt_plant == 26) && a->u.rep.rmin >= 1 &&'))
# 27 a call's return does not put back the caller's loop counters
ed(V, ('+ (a->mark - b->mark) + 3 * (a->rev - b->rev) + (a->ctr - b->ctr)', '+ (a->mark - b->mark) + 3 * (a->rev - b->rev) + (hunt_plant == 27 ? 0 : a->ctr - b->ctr)'),
      ('vm_w_range(v, &w, vm_slot_ctr(v, before[j].ctr),', 'if (hunt_plant != 27) vm_w_range(v, &w, vm_slot_ctr(v, before[j].ctr),'))
# --- added later
# 28 the DFA's counted run is one pass too long; 29 the run's accept is lost where its bound is reached
D = 'src/gen/emit_dfa.c'
ed(D, ('int span = st->scan_span, nx = st->scan_next;', 'int span = st->scan_span + (hunt_plant == 28 && st->scan_span > 1), nx = st->scan_next;'),
      ('    if (acc && !facc)\n        acc_record_const(c, f, dfa_fragf(f->cx, "%s        ", ind), f->dir->scan_back,', '    if (acc && !facc && hunt_plant != 29)\n        acc_record_const(c, f, dfa_fragf(f->cx, "%s        ", ind), f->dir->scan_back,'))
# 30 the backward rung's trail is priced one pass of the body short (find K276's class, for a greedy loop too)
first(V, 'Capture writes inside the body are SUPPRESSED on this rung', '(long long)a->u.rep.rmax * periter;', '(long long)(a->u.rep.rmax - (hunt_plant == 30)) * periter;')
