import sys
m,w,c=map(int,sys.argv[1:4])
def cascade(n):
    r=lambda lo,hi:"[%c-%c]"%(0x20000+lo,0x20000+hi) if hi>lo else chr(0x20000+lo)
    b,x,y=[r(0,0)*2],1,1
    for i in range(n-1):
        if i%2==0:b.append(r(x,x)+r(0,y-1));x+=1
        else:b.append(r(0,x-1)+r(y,y));y+=1
    return b
b=[]
A=0x30000
for i in range(m):   # each pair folds to X^w [A..A+2m]; the pairs split it at different places
    k=2*i+1
    b+=["Q"*w+"[%c-%c]"%(A,A+k),"Q"*w+"[%c-%c]"%(A+k+1,A+2*m+3),"[Q-R]*"]
print("pattern "+"|".join(cascade(c)+b))
