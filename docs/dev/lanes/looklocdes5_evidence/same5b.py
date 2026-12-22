"""F12: the five searches that look for the same byte with and without the table and are slower with it: which stretch is compared, and how many finds get past each compare step"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
k=pickle.load(open(D+'q5_K.pkl','rb')); O=dict((p,f) for n in('MAIN','PHRASE') for p,f,_ in pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes3/pair2_%s.pkl'%n,'rb')))
def cond(t):
    i=t.index('rx_reqrun__body'); j=t.index('return cand;',i); s=t[i:j]; return s[s.rindex('if (',0,s.rindex('subject'))if 0 else s.index('return n;\n        if (')+18 if 0 else s.rindex('>= n) return n;')+15:].strip()
for r,p,l,_,_ in k['same']:
    print('=====',r,p,l)
    for a,c in(('N','utf8'),('N','ub'),('P','ub'),('SK','ub')):
        t=comp(a,c,p)[1].decode('utf8','replace'); s=cond(t); pos=sorted({int(x) for x in re.findall(r'cand(?: \+ (\d+))?',s) if x}); print('--',a,c,'cost %.3f'%cost(a,c,p,O[p])[0],'positions named',pos,re.sub(r'\s+',' ',s) if a in('N','SK') and c in('utf8','ub') and (a,c)!=('N','ub') else '', 'same C as table alone' if a in('P','SK') and comp(a,c,p)[1]==comp('N','ub',p)[1] else '')
