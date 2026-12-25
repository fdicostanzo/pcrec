"""point 4, the front: the form behind today's start rows, and the two rows that are walks of their own. counts and answers. usage: behind.py OUTDIR"""
import sys,os,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cs,one,cases
O=sys.argv[1];os.makedirs(O,exist_ok=True);one.O=O;T=one.T;U=('utf8','code',1)
L=[('e',r'[à-ö]+@',[U]),('b',r'\p{L}+@',[U,U+('lm',)]),('f',r'\p{L}{2,30}@',[U,U+('lm',)]),('z',r'\p{L}+\z',[U,U+('end',)]),('w',r'\p{Lu}\p{L}+ \p{L}+\?',[U,U+('lm',)]),
   *[(k,p,[U,U+('seek',)]) for k,p in(('s',r'foo\p{L}+'),('t',r'(?<!\p{L})foo(?:[\p{L}\d_]é){2,4}'),('u',r'(?<!\p{L})an\p{L}+'),('v',r'[\p{L}\d_]*foo\p{Han}{2,30}'),('x',r'ж\p{Ll}+[.?!]'),('y',r'(?<!\p{L})é[^@]{0,8}'))],
   ('A',r'[a-z]+@',[U,('utf8','row',1),('utf8','row',0)]),('B',r'[a-z]+ [a-z]+',[U,('utf8','row',1),('utf8','row',0)]),('C',r'(?:[a-z]+[ ,.]*){3,8}\?',[U,('utf8','row',1),('utf8','row',0)])]
for k,p,f in L:
    x,i=one.build(k,p,f,today='only');cases.texts(O+'/t',5,pat=p);bad=0
    for w in('legal','broken'):
        r=subprocess.run([x,'answers',O+'/t.'+w,p,'-'],capture_output=True,text=True).stdout.splitlines()
        bad+=sum(int(l.split()[-1]) for l in r if 'from today' in l)
    r=subprocess.run([x,'count',*[T+'/'+t for t in('english','russian','thai','mixed','onerun','nolett')]],capture_output=True,text=True).stdout.splitlines()
    D={}
    for l in r:q=l.split('\t');D.setdefault(q[0],[]).append(q)
    print(k,p,'answers unlike today:',bad,'| source bytes',{n:os.path.getsize(f'{O}/{k}/{n}.c') for n in ['today']+[z[:-2] for z in(q[1] for q in D['english'])][1:]} if False else os.path.getsize(f'{O}/{k}/today.c'),'->',i['src'])
    for t,v in D.items():print('   %-8s %6s matches  '%(t,v[0][2])+'  '.join('%s %.2f%s'%(q[1].replace('_search','').removesuffix('_s'),float(q[4]),'' if q[2:4]==v[0][2:4] else ' DIFFERENT') for q in v),flush=True)
