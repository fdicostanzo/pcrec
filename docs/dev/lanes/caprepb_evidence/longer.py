import sys,difflib;S=sys.argv[2];sys.path.insert(0,sys.argv[1]);import sweep as W
for k,w,fn in ((('',b'a?'),'D','rx_next_n'),(('u',b'(*UCP)\\b\\w*'),'D','rx_next_n'),(('u',b'x.y'),'D','rx_next_n'),(('u','(?<=[éà])[éà](?=[éà])'.encode()),'D','rx_next_n'),(('',b'((?<=abc)z)'),'L','rx_prefilter')):
    a,e={x:(y,z) for x,y,z in W.FORMS}[w]
    f,g=(W.N(W.funcs(W.cc(W.run(S+d+e,k,a)))[fn]).split('\n') for d in ('/base/','/new/'))
    d=[l for l in difflib.unified_diff(f,g,lineterm='',n=0) if l[:1] in '+-' and l[:3] not in('+++','---')]
    print('=====',k,fn,len(f),len(g));print('\n'.join(d[:60]))
