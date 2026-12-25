#!/usr/bin/env python3
"""plants.py LANE PLANT NAME.. : drops one term of the price in the copy PLANT of the
built tree LANE, builds it, and runs the check's fixed cells against it (rc 1: a cell saw
it). `all`: every term below. The edits are against src/gen/emit_vm.c."""
import os, subprocess, sys
T = [('cut_peak_step', '(opt > 0 || late ? step : 0),', '0,'),
     ('cut_peak_all', '(all ? m * b->hf.empty : 0)', '0'),
     ('shut_more', 'v->rgn_nw[mem[j]] + close : 0;', 'v->rgn_nw[mem[j]] + close + 2 : 0;'),
     ('shut_twice', 'v->rgn_nw[mem[j]] + close : 0;', '2 * v->rgn_nw[mem[j]] + close : 0;'),
     ('cycle_first', '            byte  = pcrec_sat_add(byte, h.first, VM_COST_MOST);\n', ''),
     ('cycle_loop', 'if (h.per > price[r].loop)  price[r].loop  = h.per;', ';'),
     ('cycle_stand', 'stand = pcrec_sat_add(stand, all, VM_COST_MOST);', 'stand = 0;'),
     ('cycle_stand_chain', 'stand = pcrec_sat_add(stand, all, VM_COST_MOST);', 'stand = all;'),
     ('cycle_chain', '                byte += all;', '                byte = all;'),
     ('cycle_lead', 'const long long live = (all - shut + lead - 1) / lead;', 'const long long live = (all - shut) / lead;'),
     ('cycle_own', 'const long long over = (all + own - 1) / own;', 'const long long over = all / own;'),
     ('add_first', '    if (empty && r.first > acc->first) acc->first = r.first;', '    (void)empty;'),
     ('look_recurs', '.empty = c->recurs ? VM_COST_MOST : all', '.empty = all'),
     ('call_open', '    if (a->u.call.link != CALL_SPLICE) cost_open(c);', '    ;')]
lane, plant = sys.argv[1:3]
src = open(lane + '/src/gen/emit_vm.c').read()
for n, b, a in T:
    if sys.argv[3] != 'all' and n not in sys.argv[3:]: continue
    if src.count(b) != 1: print(n, 'ANCHOR COUNT', src.count(b)); continue
    open(plant + '/src/gen/emit_vm.c', 'w').write(src.replace(b, a))
    m = subprocess.run(['make', '-s', '-C', plant, 'build/pcrec', 'build/pcrec-harness'], capture_output=True, text=True)
    if m.returncode: print(n, 'DOES NOT BUILD', m.stderr[-300:]); continue
    if os.environ.get('NORUN'): print(n, 'built'); continue
    q = subprocess.run(['bash', lane + '/tests/vm/run_subject_ceiling.sh'], capture_output=True, text=True,
                       env=dict(os.environ, PCREC=plant + '/build/pcrec', CEIL_N=os.environ.get('CEIL_N', '1')))
    bad = [l for l in q.stdout.split('\n') if l.startswith(('GIVES', 'STAMP', 'ANSWER', 'FAILED', 'FIXED'))]
    print(n, 'rc=%d' % q.returncode, len(bad), '|'.join(x.replace('(?:|x)', '.')[:170] for x in bad[:2]), flush=True)
