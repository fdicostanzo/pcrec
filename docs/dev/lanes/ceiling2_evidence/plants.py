# plants.py [KEY..]: drop one term of the price at a time in the borrowed copy; which candidate breaks its promise?
import subprocess,re,sys,glob
S='/var/tmp/pcrec-pcrec/scratch/ceiling2'; T=S+'/borrow.29293e80'; F=T+'/src/gen/emit_vm.c'
import os
orig=open('/home/pcrec/projects/pcrec/worktrees/ceiling/src/gen/emit_vm.c').read()
P={'none':('',''),
'lazy':(' + lazy,',' + 0 * lazy,'),
'never':('null && pcrec_cwmax(a->l) == 0;','false;'),
'back':('if (own.back && (note > 0 || b->ht.per > 0)) {','own.back = false;\n    if (own.back) {'),
'atomicmark':('    c.ht.empty += 1;\n    hold_cut(&c.hf);','    hold_cut(&c.hf);'),
'nvaries':('    c.ht.empty += 2 + vm_lb_nvaries(a);','    c.ht.empty += 2;'),
'nbranch':('    c.hf.empty += 1 + a->u.look.nbranch;','    c.hf.empty += 1;'),
'callframe':('    c.hf.empty += a->u.call.link != CALL_SPLICE;',''),
'deliver':('2LL * a->u.call.nsave + 2LL * pcrec_call_deliver(a).n;\n    if (a','2LL * a->u.call.nsave;\n    if (a'),
'trips':('if (v->hold_whole) own.once += trips; else own.each += trips > 0;','(void)trips;'),
'island':('        c.frames = c.hf.empty = isl_frames;','        c.frames = isl_frames;'),
'kreset':('    c.trail = c.ht.empty = 1;','    c.trail = 1;'),
'revbase':('.once = base });','.once = 0 });'),
'mrlpeak':('v->mrl ? 0 : step, whole ? 0 : step);','0, whole ? 0 : step);'),
'mrlpeakt':('          v->mrl ? 0 : note, whole ? 0 : note);','          0, whole ? 0 : note);'),
'cyclelive':('byte = live > over ? live : over;','byte = over; (void)live;'),
'cycleover':('byte = live > over ? live : over;','byte = live; (void)over;')}
exec(open(S+'/fz/cands.py').read())
from subprocess import run
for k in (sys.argv[1:] or P):
    a,b=P[k]
    if a: assert orig.count(a)==1,(k,orig.count(a))
    open(F,'w').write(orig.replace(a,b) if a else orig)
    r=run(['nice','make','-C',T,'-j2','build/pcrec','build/pcrec-harness'],capture_output=True,text=True)
    if r.returncode: print(k,'BUILD',r.stderr[-300:]);continue
    bad=[];st=[]
    for p,o,al in (C if k=='none' else [c for c in C if not W.get(k) or c in W[k]]):
        o=['--backtrack-frames=%d'%o] if type(o) is int else o
        q=run([T+'/build/pcrec-harness','--features','all','--engine=vm','-p','rx','-o',S+'/fz/w1.c','-fno-req-byte','--step-budget=300000',*o,'--pattern',p],capture_output=True,text=True)
        if q.returncode: st.append('R');continue
        run(['gcc','-O1','-w','-include',S+'/fz/w1.h','-o',S+'/fz/w',S+'/fz/firstw.c',S+'/fz/w1.c'],check=True)
        try:x=run([S+'/fz/w',al],capture_output=True,text=True,timeout=5).stdout
        except subprocess.TimeoutExpired:st.append('T');continue
        m=re.search(r'stamp=(-?\d+) first give-up=(-?\d+)',x);s,g=int(m[1]),int(m[2]);st.append('%d/%d'%(s,g))
        if s>1 and 0<=g<=s:bad.append((p[:90],o,s,g))
    print(k,'BAD' if bad else 'none',*bad[:4],st,sep='\n    ',flush=True)
open(F,'w').write(orig)
