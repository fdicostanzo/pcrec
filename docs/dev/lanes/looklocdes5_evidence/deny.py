"""SPAN's own switch (PROTO_DENY) against rev 4's prototype with it set, PAIR and KEEP on: movers of the corpus"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
import lab5
lab5.ARM['OD']=(R+'bin/PG',{'PROTO_PAIR':'2','PROTO_DENY':'1','CURE':'G'},[])
for c in('byte','ub'): print(c,'switch set, against rev 4 prototype with it set: differ',len(movers('OD','PK',c,C)))
