"""r62cause: one-change texts from a bundle `near` text. mktext.py near OUTDIR
nearlow: upper case letters folded to lower (the \\w test's `c-58 > 36` jump then goes one way). neardig: each digit replaced by a
lower case xdigit (the compares' own digit jump then goes one way; the upper case positions stay). nearbig: 4 MB of the same shape, no repeat."""
import sys,random
s=open(sys.argv[1],'rb').read();o=sys.argv[2]
open(o+'/nearlow','wb').write(s.lower())
open(o+'/neardig','wb').write(bytes(97+(c-48)%6 if 48<=c<=57 else c for c in s))
r=random.Random(115);h=s[1:-1:2];open(o+'/nearbig','wb').write(b''.join(bytes((97,r.choice(h))) for _ in range(1<<21))+s[-2:])
