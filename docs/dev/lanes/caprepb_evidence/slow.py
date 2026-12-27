"""caprepb: the patterns answers.py ran out of time on (one of three programs over its budget), asked again on short subjects.
slow.py BASE_DIR NEW_DIR SWEEP.pkl ANSWERS.txt WORKDIR"""
import itertools,re,sys
argv=sys.argv;import pickle,os
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)));import sweep as W
C,F=W.C,W.F;B,A,PKL,ANS,WORK=argv[1:];os.makedirs(WORK,exist_ok=True)
t=C.T(W.R+'/build/pcrec',W.R+'/build/pcrec-harness',WORK,None);n=0
want={l.split(') ')[0] for l in open(ANS) if l.startswith('BASE')}
for i,r in enumerate(r for r in pickle.load(open(PKL,'rb')) if any(w.startswith('BASE %s %s'%(r['w'],str(r['k'])[:-1])) for w in want)):
    o,p=(r['k'][0] or '-'),r['k'][1]
    al=[c.encode() for c in dict.fromkeys(re.sub(r'\\.|\(\?.|[^\w@#%é]','',p.decode('utf8')))][:3]+[b'\n',b'@'];al=list(dict.fromkeys(al))[:4]
    s=[b''.join(x) for k in range(5) for x in itertools.product(al,repeat=k)]
    new,old=(t.drive('%s%d'%(m,i),t.art(d+'/pcrec',o,p,[]),o,s) for m,d in (('n',A),('b',B)))
    try:v=F.compare(new if isinstance(new,str) else (new,False,None),F.libpcre2(t,o,p,s),s);v='%d matches, libpcre2: %s'%(v.matches,(v.why or 'equal')[:120])
    except Exception as e:v='libpcre2: '+type(e).__name__
    n+=1;print('EQUAL' if new==old and not isinstance(new,str) else 'DIFFER',r['k'][0],r['k'][1][:60],len(s),v)
print('asked',n,'of',len(want))
