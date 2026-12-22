import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
k=pickle.load(open(D+'q5_K.pkl','rb')); O=dict((p,f) for n in('MAIN','PHRASE') for p,f,_ in pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes3/pair2_%s.pkl'%n,'rb')))
for r,p,l,o,_ in k['same']: print(p,'all units, no table = today:',comp('SK','utf8',p)[1]==comp('N','utf8',p)[1],'cost no table %.3f'%cost('SK','utf8',p,O[p])[0],'today %.3f'%cost('N','utf8',p,O[p])[0],'more instructions a find %.1f'%((cost('SK','ub',p,O[p])[0]-cost('N','utf8',p,O[p])[0])/(o/100)))
