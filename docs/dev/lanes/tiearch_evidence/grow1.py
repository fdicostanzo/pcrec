import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
p,l,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
x=Rx(p.encode(),l); t=b'a'*n
i=It(0x49540000|(3<<8)|1,1,0,t,len(t),0,None,0,None); k=0
if len(sys.argv)>4: sys.exit()
while x.l.rx_next(C.byref(i),x.sp)>0: k+=1
