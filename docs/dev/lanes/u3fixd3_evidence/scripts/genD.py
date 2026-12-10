import re
P = r"""item(?= done)|item, done,item done,i,x,d
y?(?=XYZ)|XYZ,y,yy,X,Y,Z,b
\b(?=XYZ)|XYZ,aXYZ, XYZ,a,X,Y, 
(?<!b)(?=XYZ)|XYZ,bXYZ,b,X,Y,a
(?<=ab)(?=cd)|ab,cd,abcd,a,b,c,d,x
(?<=xyz)a*|xyz,a,aa,x,y,z,b
(?<=xyz)a+|xyz,a,aa,x,y,z,b
\d{0,3}(?=abcd)|abcd,1,22,a,b,c,d,9
0x[0-9a-fA-F]+|0x,0,x,a,F,9,g,0xa
xy[a-z]users\d+|xy,users,xyzusers,a,1,9,u,x
(?:alpha|alps|alp)x|alpha,alps,alp,x,a,l,p
(?<=abc)(?<!xabc)y*|abc,xabc,y,x,c,a,?
(?<=abc)\b|abc,babc,xabc,b,c,x,y,?
(?<=bc)XYZ(?:bcXYZ)*d|XYZ,bcXYZ,bc,b,c,d,x
(?<!bc)XYZ(?:bcXYZ)*d|XYZ,bcXYZ,bc,b,c,d,x
\bfoo\w*|foo,afoo, foo,o,f,x, 
foo(?=bar)|foo,bar,foobar,f,b,x
(?<=a)b*|a,b,bb,x
(?:ab)*c(?=d)|ab,c,d,cd,a,b
q?(?=qq)|q,qq,qqq,x
z*(?=zab)|z,zab,zz,a,b
x{0,2}abc|x,abc,xx,a,b,c
\Bxy|xy,axy, xy,a,x,y, 
(?<!-)xyz?|xyz,-xy,xy,-,x,z
ab\b|ab,abc,ab ,a,b, 
(?<=\d)px|1px,px,p,x,1,a
[ab]?cde|cde,acde,bcde,c,d,a
abc$|abc,ab,c,x
(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]|YZQW,bYZQW,b,x,?,Y
(?<=mn)(?<!bmn)(?:bmn)?|mn,bmn,b,x,?,m
(?<=ab)c\b|ab,c,abc,acabc,a,b,x
(?<=xy)a{4,8}?|xy,a,aaaa,x,y,b
(?<=ab)c{3,}|ab,c,ccc,a,b
(?<=bc)a{3,6}?d|bc,a,aaa,d,b,c
(?<=c)a{4}(?:ba{4})*d|c,aaaa,baaaa,d,a,b
\w+(?=:)|ab,:,a:,x, 
(?=abc)a?|abc,a,ab,c,x
(?<=@)\w*|@,a,ab,@a, 
d?(?<=a)(?=bcd)|a,bcd,abcd,d,b"""
for i, ln in enumerate(P.splitlines()):
    pat, toks = ln.rsplit("|", 1)
    print("D%02d\t%s\t%s" % (i + 1, pat, toks))
print("D90\ta{200,500}?\t" + ",".join(["a" * 60, "a" * 100, "a", "b", "a" * 150]))
print("D91\t(?<=x)a{20,40}?\t" + ",".join(["a" * 10, "a" * 25, "x", "b", "xa"]))
