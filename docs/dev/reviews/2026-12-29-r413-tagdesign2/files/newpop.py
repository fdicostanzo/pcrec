"""critic fix: shapes aimed at what rev 2 added. newpop.py KIND SEED N   (KIND: eqview, retry, looptail, starts, mix)"""
import os,sys,random,itertools
E='/var/tmp/pcrec-pcrec/scratch/crit-tagdesign2/tree/docs/dev/lanes/tagdesign_evidence'
sys.path.insert(0,E);sys.dont_write_bytecode=True
import pops,lab
HEAD=['','(a)?','(|a)','(a|)','(a)??','(a*?)','(?:$()|)','(?:\\b()|)','(\\b)?','(?:(?m:$)()|)','(?:|(a)(b))','(?:(\\s*)$|)','(?:\\B()|(a)|)','(?:(?=a)()|)','(?:(?!\\n)()|)']
LOOP=['(.)*','(a)*','(?:(a)|.)*','(\\w)*','(?:(\\w)|\\W)*','(?:(.)\\n?)*','(?:(a)|(b)|\\n)*','(?s:(.))*','(?:(\\w)|(\\W))*?','(?:(a)\\b|.)*','(?:(a)$|(.)|\\n)*','(?s:(a)|(?:.))+','((a)|\\n)+','(?:(.)(.)?)*','(?s:(?:(a)|b|(.)))*','(\\w+)\\W*','(?:(\\w+)\\W?)*']
TAIL=['','(\\n)?','$\\n?','(?:$(\\n)|(.))?','(?:$()|)','(\\s*$)?','(\\b)?','(?:(?m:$)(\\n)?|)','(\\n?)\\z','(?:\\Z(\\n)|\\z())?','(a)?$','(?:(\\n)$|\\n)?','.','(?:(?!\\n)()|)','(\\n)?(\\n)?','(?:$(\\n)(.)?|(\\n))?']
S1=['(?<=a)','(?<=b)','(?<=\\n)','(?<=\\w)','(?<!a)','(?<!\\w)','(?<![ab])','\\b','\\B','(?m:^)','^','\\A','(?<= )','(?<=[a ])','(?<!\\n)']
def starts(r):
    k=r.randrange(1,4);b=r.choice(['(%s)','(%s)?','(%s)*','(%s|)'])
    return '(?:'+'|'.join([r.choice(S1)+r.choice([b,'(%s)'])%r.choice(['a','b','.','a+','\\w*','']) for _ in range(k)]+[r.choice(['(a)','(b)','()','(.)','(\\w*)','(a*)'])])+')'
def gen(kind,seed,n,ns=1200):
    r=random.Random('%s%d'%(kind,seed));al='ab \n';ex=[''.join(x).encode() for L in range(6) for x in itertools.product(al,repeat=L)]
    for i in range(n):
        h,l,t,s=r.choice(HEAD),r.choice(LOOP),r.choice(TAIL),starts(r)
        if kind=='eqview':p=r.choice([h+t,'(a+)'+t,'(\\w+)'+t,l+t])
        elif kind=='retry':p=r.choice([h+r.choice(HEAD)+t,h+t,'(?:'+h+'|'+r.choice(HEAD)+')'+t,h+l])
        elif kind=='looptail':p=r.choice([h,''])+l+t+r.choice(['',r.choice(TAIL)])
        elif kind=='starts':p=s+r.choice(['',l,t])
        else:p=r.choice([s,h])+l+r.choice([t,r.choice(LOOP)+t])
        if '(' not in p.replace('(?',''):p='('+p+')'
        f=''.join(c for c in 'ism' if r.random()<.15)
        sub=[(''.join(r.choice(al) for _ in range(r.randrange(6,24)))+('\n' if k%3==0 else '')).encode() for k in range(ns)]
        yield '%s%d.%d'%(kind,seed,i),f,p.encode(),False,ex+sub
if __name__=='__main__':
    pops.get=lambda k,seed=1,n=1500:gen(k,seed,n)
    lab.REACH.update({k:'loop,copy,view,retry' for k in('eqview','retry','looptail','starts','mix')});lab.REACH['eqview']='view';lab.REACH['starts']='copy,view,retry'
    lab.main()
