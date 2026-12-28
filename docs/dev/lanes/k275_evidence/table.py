import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/k275')
from co import *
forms=['(?=','(?!','(?<=','(?<!','(*pla:','(*positive_lookahead:','(*nla:','(*negative_lookahead:','(*plb:','(*positive_lookbehind:','(*nlb:','(*negative_lookbehind:','(?*','(*napla:','(*non_atomic_positive_lookahead:','(?<*','(*naplb:','(*non_atomic_positive_lookbehind:']
# passes: callouts seen on a successful one-attempt match
for f in forms:
    neg = '!' in f or 'nl' in f or 'negative_' in f
    body='(?C1)x' if neg else '(?C1)'
    row=[]
    for q in ['+','*','{3,}','{2,}','+?','++','*+','{1,}?','{2,4}','{5}']:
        r=run('^'+f+body+')'+q,'a',NOSTART|NOPOSS)
        row.append('%s=%s'%(q,r.split('calls=')[-1] if 'calls' in r else r))
    for w in ['(?:'+f+body+'))+','((?:'+f+body+')))+','(?>'+f+body+'))+','(?:'+f+body+')){3,}']:
        r=run('^'+w,'a',NOSTART|NOPOSS)
        row.append('%s=%s'%(w[-3:] if False else w.replace(f,'X').replace(body,''),r.split('calls=')[-1] if 'calls' in r else r))
    print(f,' '.join(row))
print('--- answer witness ^LA(b\\1*))Q\\1$ on bbbb')
for f,pre in [('(?=',''),('(*pla:',''),('(?*',''),('(?<=(?=',')'),('(?<*(?=',')')]:
    for q in ['+','{1,}','{1,2}','*','+?','++','{1,}?','*+']:
        p='^'+f+'(b\\1*))'+pre+q+'\\1$'
        print(p,run(p,'bbbb'))
for p in ['^(?:(?=(b\\1*)))+\\1$','^((?=(b\\2*)))+\\2$','^(?>(?=(b\\1*)))+\\1$','^(?=(b\\1*)){2,}\\1$','^(?=(b\\1*)){3}\\1$']:
    print(p,run(p,'bbbbbbbb'), run(p,'bbbb'))
