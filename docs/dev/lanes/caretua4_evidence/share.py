"""share.py: the night's find-all cells of moved patterns at 4 KiB, today's time against the share of the text that lies inside matches (libpcre2)."""
import sys,ctypes,ctypes.util,statistics as st,hashlib,collections
W='/home/pcrec/projects/pcrec/worktrees/caretua4/docs/dev/lanes/';sys.path[:0]=[W+'carettime_evidence',W+'reread_evidence']
import pop,ana
L=ctypes.CDLL(ctypes.util.find_library('pcre2-8'));V=ctypes.c_void_p;Z=ctypes.c_size_t;U=ctypes.c_uint32
L.pcre2_compile_8.restype=V;L.pcre2_compile_8.argtypes=[ctypes.c_char_p,Z,U,V,V,V];L.pcre2_match_data_create_from_pattern_8.restype=V;L.pcre2_match_data_create_from_pattern_8.argtypes=[V,V]
L.pcre2_match_8.argtypes=[V,ctypes.c_char_p,Z,Z,U,V,V];L.pcre2_get_ovector_pointer_8.restype=ctypes.POINTER(Z);L.pcre2_get_ovector_pointer_8.argtypes=[V]
def share(p,enc,b):
    pb=p.encode('latin1');e=ctypes.c_int();o=Z();c=L.pcre2_compile_8(pb,len(pb),0x80000 if enc=='utf8' else 0,ctypes.byref(e),ctypes.byref(o),None)
    if not c:return None
    m=L.pcre2_match_data_create_from_pattern_8(c,None);ov=L.pcre2_get_ovector_pointer_8(m);at=0;n=0;k=0
    while at<=len(b) and L.pcre2_match_8(c,b,len(b),at,0,m,None)>0:
        n+=ov[1]-ov[0];k+=1;at=ov[1] if ov[1]>at else at+1
    return n/len(b),k
cells=ana.cells();D,_,_=ana.load('/var/tmp/pcrec-pcrec/scratch/carettime/time.tsv')
T={}
for key,d in D.items():
    c=cells.get(key)
    if not c or c.call!='A' or c.size!=4096 or not {'today','twin','new'}<=set(d):continue
    T[c.enc,c.pat,c.text]=st.median(d['new'][q]/((d['today'][q]+d['twin'][q])/2) for q in d['new'] if q in d['today'] and q in d['twin'])
out=[];miss=0
for r in pop.rows():
    if r['grp']=='still':continue
    for name,size,b,calls,named in r['texts']:
        if size!=4096 or 'A' not in calls:continue
        k=[x for x in ((r['enc'],r['pat'].replace('\\','\\\\').replace('\n','\\n'),'%s.%d'%(name,size)),) if x in T]
        if not k:miss+=1;continue
        s=share(r['pat'],r['enc'],b)
        if s:out.append((s[0],T[k[0]],r['grp'],r['enc'],name,s[1],r['pat']))
print(len(out),'cells',miss,'without a time')
for g in (None,'listed'):
    print(g or 'all');B=[0,1e-9,.02,.05,.1,.15,.2,.25,.3,.4,.5,.7,1.01]
    for a,b in zip(B,B[1:]):
        v=sorted(x[1] for x in out if a<=x[0]<b and (not g or x[2]==g))
        if v:print('share %.2f-%.2f  n %4d  median %.2f  p10 %.2f p90 %.2f  slower %d%%'%(a,b,len(v),st.median(v),v[len(v)//10],v[len(v)*9//10],100*sum(y>1 for y in v)/len(v)))
